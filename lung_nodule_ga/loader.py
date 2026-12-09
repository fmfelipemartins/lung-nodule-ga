"""Ingestão preliminar, estrita e não destrutiva de registros tabulares."""  # Delimita B3.1–B3.5.

import ast  # Analisa somente a gramática de literais autorizada.
import csv  # Interpreta a estrutura física tabular.
import io  # Mantém a entrada decodificada em memória.
import math  # Verifica a finitude das medidas.
import re  # Restringe os tokens antes de chamar o parser AST.
from collections import Counter  # Agrega diagnósticos por código.
from dataclasses import dataclass, field, fields  # Define os contratos de saída e limites.
from pathlib import Path  # Representa exclusivamente caminhos explícitos.
from typing import Any  # Descreve registros heterogêneos.

from .provenance import validate_schema  # Reutiliza o contrato preliminar de B2.

_MESSAGES = {  # Define mensagens fixas, sem interpolar conteúdo da entrada.
    "ING-E001": "Arquivo indisponível ou ilegível.",  # Distingue erros de acesso.
    "ING-E002": "Codificação incompatível.",  # Rejeita UTF-8 inválido.
    "ING-E003": "Estrutura CSV inválida.",  # Distingue problemas físicos.
    "ING-E004": "Cabeçalho incompatível.",  # Não reproduz cabeçalhos desconhecidos.
    "ING-E005": "Quantidade de células incompatível.",  # Rejeita registros incompletos ou excedentes.
    "ING-E006": "Identificador ausente ou vazio.",  # Preserva identificadores opacos.
    "ING-E007": "Literal ilegível ou não permitido.",  # Rejeita sintaxe não autorizada.
    "ING-E008": "Lista vazia.",  # Exige pelo menos uma anotação.
    "ING-E009": "Tipo ou representação numérica incompatível.",  # Evita coerções silenciosas.
    "ING-E010": "Estrutura de centroide inválida.",  # Exige três componentes.
    "ING-E011": "Valor numérico não finito ou fora da representação.",  # Rejeita magnitudes incompatíveis.
    "ING-E012": "Comprimentos incompatíveis.",  # Impede alinhamento estrutural inválido.
    "ING-E013": "Limite computacional inválido ou excedido.",  # Não constitui filtro científico.
    "ING-E014": "Contrato de schema inválido.",  # Encapsula falhas do contrato.
    "ING-E015": "Ausência de registros.",  # Não aceita dataset sem observações.
}  # Encerra o catálogo de erros.

_TOKEN = re.compile(r"\s+|[\[\](),]|[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", re.ASCII)  # Admite apenas espaços, delimitadores e números decimais.
_CEILINGS = {"max_file_bytes": 16 * 1024 * 1024, "max_cell_chars": 32768, "max_depth": 2, "max_tokens": 8192, "max_records": 20000}  # Limita configurações à capacidade prevista desta versão.


@dataclass(frozen=True)  # Impede mudanças acidentais nos limites durante a leitura.
class IngestionLimits:  # Agrupa exclusivamente salvaguardas computacionais.
    """Limites candidatos configuráveis; não representam domínios clínicos."""  # Explicita sua natureza operacional.
    max_file_bytes: int = 8 * 1024 * 1024  # Limita a leitura binária total.
    max_cell_chars: int = 8192  # Limita o texto de uma célula.
    max_depth: int = 2  # Admite lista externa e vetor interno.
    max_tokens: int = 4096  # Limita a quantidade de tokens não brancos.
    max_records: int = 10000  # Limita a quantidade de registros interpretados.

    def __post_init__(self) -> None:  # Verifica os limites antes de qualquer leitura.
        for definition in fields(self):  # Examina cada configuração declarada.
            value = getattr(self, definition.name)  # Obtém o limite sem inferir tipos.
            if type(value) is not int or not 1 <= value <= _CEILINGS[definition.name]:  # Rejeita booleanos, valores negativos e configurações excessivas.
                raise IngestionError("ING-E013")  # Mantém o erro controlado.


class IngestionError(ValueError):  # Representa uma falha estrutural sem resultado parcial.
    """Erro de ingestão com código e localizadores controlados."""  # Não inclui células, IDs ou caminhos.
    def __init__(self, code: str, record_number: int | None = None, attribute: str | None = None) -> None:  # Recebe apenas localizadores internos.
        self.code = code  # Preserva o código estável.
        self.record_number = record_number  # Localiza o registro lógico quando conhecido.
        self.attribute = attribute  # Usa somente nomes vindos do schema confiável.
        parts = [code, _MESSAGES[code]]  # Forma a mensagem a partir do catálogo fixo.
        if record_number is not None:  # Acrescenta a posição quando aplicável.
            parts.append(f"Registro lógico: {record_number}.")  # Não inclui o identificador original.
        if attribute is not None:  # Acrescenta apenas o atributo declarado.
            parts.append(f"Campo: {attribute}.")  # Não inclui o conteúdo da célula.
        super().__init__(" ".join(parts))  # Entrega o diagnóstico controlado.


@dataclass(frozen=True)  # Mantém os localizadores estáveis.
class Diagnostic:  # Representa uma sinalização não destrutiva.
    code: str  # Identifica a categoria da ocorrência.
    record_number: int  # Identifica a posição lógica começando em um.
    attribute: str | None = None  # Nome do atributo declarado, quando pertinente.
    annotation_index: int | None = None  # Índice posicional começando em zero.


@dataclass(frozen=True)  # Protege o contrato do relatório contra reatribuição.
class IngestionReport:  # Armazena somente metadados e diagnósticos da ingestão.
    schema_version: str  # Vincula o resultado ao contrato utilizado.
    record_count: int  # Conta registros originais, não amostras expandidas.
    field_count: int  # Conta campos de origem.
    candidate_annotation_count: int  # Soma comprimentos, sem afirmar alinhamento.
    warning_counts: dict[str, int]  # Agrega sinalizações locais por código.
    diagnostics: tuple[Diagnostic, ...] = field(repr=False)  # Evita incluir localizadores na representação padrão.
    global_limitations: tuple[str, ...] = ("ING-W004", "ING-W005", "ING-W006")  # Mantém lacunas de unidade, alinhamento e escalas.
    semantic_alignment_confirmed: bool = False  # Não promove P002.
    geometry_units_confirmed: bool = False  # Não confirma unidades do CSV.


@dataclass(frozen=True)  # Estabelece a saída do loader.
class IngestionResult:  # Só é devolvido após a leitura integral bem-sucedida.
    records: list[dict[str, Any]] = field(repr=False)  # Preserva os registros interpretados sem exibi-los no repr.
    report: IngestionReport  # Disponibiliza a descrição estrutural em memória.


def _guard_literal(text: str, limits: IngestionLimits) -> None:  # Limita recursos antes de analisar a sintaxe.
    if len(text) > limits.max_cell_chars:  # Impede células excessivamente grandes.
        raise IngestionError("ING-E013")  # Interrompe antes do parser.
    stack: list[str] = []  # Controla os delimitadores abertos.
    position = 0  # Registra o fim do último token reconhecido.
    count = 0  # Conta tokens significativos.
    for match in _TOKEN.finditer(text):  # Reconhece apenas o subconjunto lexical autorizado.
        if match.start() != position:  # Detecta qualquer caractere ou expressão fora da gramática.
            raise IngestionError("ING-E007")  # Não permite nomes, strings ou operadores arbitrários.
        token = match.group()  # Obtém o token para inspeção restrita.
        position = match.end()  # Avança de forma contígua.
        if token.isspace():  # Ignora espaços somente na gramática.
            continue  # Não altera valores dos identificadores.
        count += 1  # Conta delimitadores e números.
        if count > limits.max_tokens:  # Limita a complexidade sintática.
            raise IngestionError("ING-E013")  # Rejeita excesso de tokens.
        if token in ("[", "("):  # Registra a abertura de um contêiner.
            stack.append(token)  # Preserva o tipo de abertura.
            if len(stack) > limits.max_depth:  # Impede aninhamento excessivo.
                raise IngestionError("ING-E013")  # Protege o parser.
        elif token in ("]", ")"):  # Confere a correspondência de fechamento.
            if not stack or stack.pop() != {"]": "[", ")": "("}[token]:  # Rejeita fechamento incompatível.
                raise IngestionError("ING-E007")  # Não tenta reparar o literal.
        elif token != ",":  # O restante deve ser um token numérico.
            if len(token) > 128:  # Restringe a magnitude textual de um único literal.
                raise IngestionError("ING-E013")  # Não é um limite geométrico empírico.
            if "." in token or "e" in token.lower():  # Verifica números de ponto flutuante.
                mantissa = re.split("[eE]", token)[0]  # Isola a parte significativa.
                if float(token) == 0.0 and any(digit in "123456789" for digit in mantissa):  # Detecta subfluxo para zero.
                    raise IngestionError("ING-E009")  # Não aceita perda silenciosa do valor não nulo.
    if position != len(text) or stack or count == 0:  # Confere cobertura e fechamento completos.
        raise IngestionError("ING-E007")  # Rejeita sintaxe ausente ou incompleta.


def _number(node: ast.AST, *, integer: bool) -> int | float:  # Interpreta somente um literal numérico simples.
    sign = 1  # Preserva o sinal do literal.
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):  # Admite um sinal unário simples.
        sign = -1 if isinstance(node.op, ast.USub) else 1  # Determina o sinal sem avaliar expressão.
        node = node.operand  # Examina apenas o operando direto.
    if not isinstance(node, ast.Constant) or type(node.value) not in (int, float):  # Exclui expressões, booleanos e outros objetos.
        raise IngestionError("ING-E007")  # Rejeita qualquer nó não autorizado.
    value = sign * node.value  # Interpreta o literal preservando inteiro ou float.
    if integer and type(value) is not int:  # Exige código categórico inteiro.
        raise IngestionError("ING-E009")  # Não converte 3.0 em 3.
    if not integer:  # Verifica compatibilidade das medidas e coordenadas.
        try:  # Protege a conversão interna usada por isfinite.
            finite = math.isfinite(value)  # Verifica a representação numérica sem alterá-la.
        except OverflowError:  # Trata magnitude inteira incompatível.
            raise IngestionError("ING-E011") from None  # Mantém diagnóstico controlado.
        if not finite:  # Rejeita infinitos e NaN.
            raise IngestionError("ING-E011")  # Não permite medidas não finitas.
    return value  # Devolve o tipo numérico interpretado.


def parse_annotation_list(text: str, logical_type: str, limits: IngestionLimits | None = None) -> list[Any]:  # Interpreta uma única célula conforme seu tipo.
    """Aceita lista externa e literais numéricos; vetores internos podem ser tuplas."""  # Explicita a gramática candidata.
    limits = IngestionLimits() if limits is None else limits  # Usa limites explícitos ou os padrões.
    if logical_type not in ("real", "integer", "vector3"):  # Restringe os tipos ao contrato.
        raise IngestionError("ING-E014")  # Rejeita tipo não suportado.
    _guard_literal(text, limits)  # Limita tamanho, tokens e profundidade antes do AST.
    try:  # Analisa sem executar código.
        root = ast.parse(text.strip(), mode="eval").body  # Obtém a árvore de uma única expressão.
    except (SyntaxError, ValueError, RecursionError):  # Encapsula erros de gramática ou profundidade.
        raise IngestionError("ING-E007") from None  # Não propaga detalhes textuais do parser.
    if not isinstance(root, ast.List):  # Exige uma lista externa.
        raise IngestionError("ING-E009")  # Não aceita escalar, tupla externa ou expressão.
    if not root.elts:  # Exige pelo menos um elemento.
        raise IngestionError("ING-E008")  # Rejeita lista vazia.
    values: list[Any] = []  # Acumula valores na ordem original.
    for node in root.elts:  # Interpreta cada elemento sem avaliação de expressões.
        if logical_type == "vector3":  # Trata os centroides como vetores.
            if not isinstance(node, (ast.List, ast.Tuple)) or len(node.elts) != 3:  # Exige três coordenadas.
                raise IngestionError("ING-E010")  # Não completa vetores incompletos.
            vector = [_number(component, integer=False) for component in node.elts]  # Preserva os valores e a ordem das coordenadas.
            values.append(tuple(vector) if isinstance(node, ast.Tuple) else vector)  # Preserva a representação interna do vetor.
        else:  # Trata atributos escalares por anotação.
            if isinstance(node, (ast.List, ast.Tuple)):  # Rejeita contêiner interno em atributo escalar.
                raise IngestionError("ING-E009")  # Não reduz ou achata a estrutura.
            values.append(_number(node, integer=logical_type == "integer"))  # Valida e preserva o valor.
    return values  # Retorna exclusivamente a lista interpretada.


def _read_text(path: Path, limits: IngestionLimits) -> str:  # Lê um arquivo explicitamente fornecido.
    try:  # Encapsula falhas de acesso sem expor o caminho.
        if not path.is_file():  # Não aceita diretórios ou tipos de arquivo não regulares.
            raise IngestionError("ING-E001")  # Impede leitura de uma entrada inadequada.
        with path.open("rb") as stream:  # Abre somente para leitura binária.
            data = stream.read(limits.max_file_bytes + 1)  # Lê no máximo o limite mais um byte de controle.
    except OSError:  # Trata falhas de acesso ao sistema de arquivos.
        raise IngestionError("ING-E001") from None  # Não inclui caminhos ou exceções brutas.
    return _decode_text(data, limits)


def _decode_text(data: bytes, limits: IngestionLimits) -> str:
    if len(data) > limits.max_file_bytes:  # Confere o tamanho efetivamente lido.
        raise IngestionError("ING-E013")  # Não tenta ingerir uma entrada excessiva.
    try:  # Interpreta exclusivamente UTF-8 estrito.
        text = data.decode("utf-8")  # Não substitui bytes inválidos ou remove BOM.
    except UnicodeDecodeError:  # Trata codificação incompatível.
        raise IngestionError("ING-E002") from None  # Não reproduz bytes da entrada.
    if "\x00" in text:  # Rejeita NUL como incompatibilidade física.
        raise IngestionError("ING-E003")  # Não remove caracteres da entrada.
    return text  # Entrega o texto sem normalizar quebras de linha.


def _validate_contract(schema: dict[str, Any]) -> None:  # Reutiliza a validação de proveniência.
    try:  # Encapsula erros de contrato.
        validate_schema(schema)  # Verifica a minuta canônica.
        if "source_record_number" in (*schema["identifiers"], *schema["annotation_fields"]):  # Reserva o metadado interno.
            raise ValueError("Colisão com metadado interno.")  # Impede sobrescrita de um atributo.
    except (ValueError, TypeError, KeyError, AttributeError):  # Converte falhas declarativas em diagnóstico fixo.
        raise IngestionError("ING-E014") from None  # Não expõe conteúdo do contrato incompatível.


def _interpret_record(raw: dict[str, str], schema: dict[str, Any], number: int, limits: IngestionLimits) -> tuple[dict[str, Any], int, list[Diagnostic]]:  # Interpreta um registro completo.
    record: dict[str, Any] = {"source_record_number": number}  # Preserva a posição lógica de origem.
    for name in schema["identifiers"]:  # Percorre identificadores definidos no schema.
        value = raw[name]  # Obtém o texto original.
        if not value.strip():  # Rejeita apenas identificador vazio ou branco.
            raise IngestionError("ING-E006", number, name)  # Não revela o identificador.
        record[name] = value  # Preserva inclusive espaços externos e zeros à esquerda.
    lengths: list[int] = []  # Acumula cardinalidades de todas as listas.
    warnings: list[Diagnostic] = []  # Acumula sinalizações locais sem valores individuais.
    for name, definition in schema["annotation_fields"].items():  # Seleciona o tipo a partir do contrato.
        try:  # Interpreta a célula com diagnóstico localizado.
            values = parse_annotation_list(raw[name], definition["type"], limits)  # Não altera a ordem das listas.
        except IngestionError as error:  # Encapsula apenas o código controlado.
            raise IngestionError(error.code, number, name) from None  # Acrescenta localizadores sem conteúdo bruto.
        record[name] = values  # Preserva a lista interpretada.
        lengths.append(len(values))  # Registra a cardinalidade.
        domain = definition["reference_domain"]  # Obtém apenas o domínio de referência.
        if domain is not None:  # Aplica sinalização a códigos categóricos.
            warnings.extend(Diagnostic("ING-W001", number, name, index) for index, value in enumerate(values) if value not in domain)  # Preserva códigos fora do domínio sem correção.
    if len(set(lengths)) != 1:  # Confere igualdade entre todos os 13 comprimentos.
        raise IngestionError("ING-E012", number)  # Impede retorno de um registro incompatível.
    count = lengths[0]  # Obtém a cardinalidade comum não vazia.
    if count > 4:  # Sinaliza a ocorrência histórica sem impor um teto científico.
        warnings.append(Diagnostic("ING-W002", number))  # Não rejeita o agrupamento.
    return record, count, warnings  # Entrega registro, cardinalidade e diagnósticos.


def load_records(path: Path, schema: dict[str, Any], limits: IngestionLimits | None = None) -> IngestionResult:  # Interface principal de ingestão.
    """Lê a entrada explícita e devolve o resultado integral ou lança IngestionError."""  # Delimita a política fail closed.
    limits = IngestionLimits() if limits is None else limits  # Resolve limites operacionais.
    _validate_contract(schema)  # Valida o contrato antes de acessar a entrada.
    text = _read_text(path, limits)  # Obtém uma cópia em memória sem modificar o bruto.
    return _parse_records(text, schema, limits)


def _parse_records(text: str, schema: dict[str, Any], limits: IngestionLimits) -> IngestionResult:
    records: list[dict[str, Any]] = []  # Acumula registros, sem devolver resultados parciais.
    diagnostics: list[Diagnostic] = []  # Acumula sinalizações estruturadas.
    seen_keys: set[tuple[str, ...]] = set()  # Detecta possíveis duplicidades sem deduplicar.
    annotation_count = 0  # Soma as cardinalidades compatíveis.
    expected = set(schema["identifiers"]) | set(schema["annotation_fields"])  # Deriva os cabeçalhos do schema.
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=schema["format"]["delimiter"], strict=True)  # Interpreta a gramática CSV padrão estrita do Python.
    number = 0  # Mantém a posição lógica independente da linha física.
    try:  # Encapsula falhas físicas de leitura.
        header = next(reader, None)  # Lê o cabeçalho sem inferir tipos.
        if header is None:  # Distingue arquivo sem cabeçalho.
            raise IngestionError("ING-E004")  # Não inventa colunas.
        if any(len(value) > limits.max_cell_chars for value in header):  # Aplica limite também aos cabeçalhos.
            raise IngestionError("ING-E013")  # Não reproduz cabeçalhos excessivos.
        if len(header) != len(expected) or len(set(header)) != len(header) or set(header) != expected:  # Detecta duplicatas, ausências e extras.
            raise IngestionError("ING-E004")  # Não normaliza nomes.
        for number, row in enumerate(reader, start=1):  # Percorre os registros em ordem lógica.
            if number > limits.max_records:  # Limita o volume de registros.
                raise IngestionError("ING-E013", number)  # Não retorna um subconjunto truncado.
            if len(row) != len(header):  # Rejeita linhas vazias, incompletas ou excedentes.
                raise IngestionError("ING-E005", number)  # Não imprime a linha.
            if any(len(value) > limits.max_cell_chars for value in row):  # Limita todos os campos, inclusive identificadores.
                raise IngestionError("ING-E013", number)  # Não imprime a célula.
            record, count, warnings = _interpret_record(dict(zip(header, row)), schema, number, limits)  # Mapeia pelo nome e interpreta as listas.
            key = tuple(record[name] for name in schema["identifiers"])  # Constrói a chave composta candidata.
            if key in seen_keys:  # Detecta repetição da chave completa.
                warnings.append(Diagnostic("ING-W003", number))  # Preserva todos os registros.
            seen_keys.add(key)  # Registra a chave sem divulgá-la.
            records.append(record)  # Preserva a ordem de entrada.
            annotation_count += count  # Soma anotações candidatas, sem expansão.
            diagnostics.extend(warnings)  # Acumula somente os diagnósticos estruturados.
    except csv.Error as error:  # Encapsula erros físicos do leitor CSV.
        code = "ING-E013" if "field larger than field limit" in str(error) else "ING-E003"  # Distingue o limite interno do leitor.
        raise IngestionError(code, number + 1 if number else None) from None  # Não reproduz a mensagem bruta.
    if not records:  # Exige pelo menos um registro interpretado.
        raise IngestionError("ING-E015")  # Não aceita somente o cabeçalho.
    report = IngestionReport(schema_version=schema["schema_version"], record_count=len(records), field_count=len(expected), candidate_annotation_count=annotation_count, warning_counts=dict(Counter(item.code for item in diagnostics)), diagnostics=tuple(diagnostics))  # Consolida os resultados sem escrever arquivos.
    return IngestionResult(records=records, report=report)  # Só retorna após sucesso integral.
