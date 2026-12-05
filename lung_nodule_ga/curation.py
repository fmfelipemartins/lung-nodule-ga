"""Curadoria preliminar não destrutiva, exclusivamente em memória."""  # Delimita B5.1–B5.5.

import math  # Confere a representação numérica sem coerção.
from collections import Counter  # Reconcilia ocorrências e multiplicidades.
from dataclasses import dataclass, field  # Define contratos de saída.
from typing import Any  # Representa amostras heterogêneas.

from .expansion import ExpansionReport, ExpansionResult  # Reutiliza as interfaces de B4.
from .loader import Diagnostic  # Preserva o catálogo de B3.
from .provenance import validate_schema  # Reutiliza o contrato de B2.

POLICY_VERSION = "preserve-only-v0.1"  # Identifica a única política implementada.
_MAX_SAMPLES = 200_000  # Mantém o teto operacional de B4.
_LOCAL_CODES = ("ING-W001", "ING-W002", "ING-W003")  # Distingue ocorrências locais.
_GLOBAL_LIMITATIONS = ("ING-W004", "ING-W005", "ING-W006")  # Mantém as lacunas documentais.
_RESERVED = {"source_record_number", "annotation_index"}  # Protege os localizadores.
_MESSAGES = {  # Define mensagens fixas, sem conteúdo de origem.
    "CUR-E001": "Schema incompatível.",  # Rejeita configuração inválida.
    "CUR-E002": "Resultado de expansão inválido ou vazio.",  # Exige entrada integral.
    "CUR-E003": "Campos incompatíveis.",  # Rejeita omissões e extras.
    "CUR-E004": "Localizadores, ordem ou agrupamentos inconsistentes.",  # Protege rastreabilidade.
    "CUR-E005": "Valores ou tipos estruturalmente inválidos.",  # Não corrige valores.
    "CUR-E006": "Relatório de expansão inconsistente.",  # Confere metadados.
    "CUR-E007": "Divergência entre diagnósticos herdados e recalculados.",  # Não substitui evidências.
    "CUR-E008": "Limite computacional excedido.",  # Não trunca entrada.
}  # Encerra o catálogo.


class CurationError(ValueError):  # Representa falha sem resultado parcial.
    """Erro controlado sem valores, identificadores ou caminhos."""  # Delimita a proteção textual.
    def __init__(self, code: str) -> None:  # Recebe somente código interno.
        self.code = code  # Preserva identificador estável.
        super().__init__(f"{code} {_MESSAGES[code]}")  # Não reproduz conteúdo da entrada.


@dataclass(frozen=True)  # Impede reatribuição do relatório.
class CurationReport:  # Consolida evidências sem alterar amostras.
    schema_version: str  # Vincula a versão declarada.
    source_record_count: int  # Conta registros lógicos originais.
    input_sample_count: int  # Conta amostras recebidas.
    preserved_sample_count: int  # Conta amostras preservadas.
    field_count: int  # Conta campos lógicos por amostra.
    warning_counts: dict[str, int]  # Conta ocorrências locais, não amostras.
    affected_source_records_by_code: dict[str, int]  # Conta registros distintos por código.
    affected_samples_by_code: dict[str, int]  # Conta amostras distintas por código.
    affected_source_record_count: int  # Conta a união dos registros associados.
    affected_sample_count: int  # Conta a união das amostras associadas.
    diagnostics: tuple[Diagnostic, ...] = field(repr=False)  # Omite localizadores do repr.
    policy_version: str = POLICY_VERSION  # Identifica preservação exclusiva.
    diagnostics_reconciled: bool = True  # Indica comparação interna bem-sucedida.
    excluded_count: int = 0  # Não exclui amostras.
    corrected_count: int = 0  # Não corrige atributos.
    imputed_count: int = 0  # Não imputa valores.
    global_limitations: tuple[str, ...] = _GLOBAL_LIMITATIONS  # Preserva limitações globais.
    semantic_alignment_confirmed: bool = False  # Não resolve P002.
    geometry_units_confirmed: bool = False  # Não confirma unidades.


@dataclass(frozen=True)  # Delimita o resultado integral.
class CurationResult:  # Reúne saída independente e relatório.
    records: list[dict[str, Any]] = field(repr=False)  # Omite amostras do repr.
    report: CurationReport  # Expõe apenas metadados no repr padrão.


def _validate_contract(schema: dict[str, Any]) -> None:  # Confere o contrato confiável fornecido.
    try:  # Encapsula falhas declarativas.
        validate_schema(schema)  # Reutiliza B2 sem abrir arquivos.
        if _RESERVED.intersection((*schema["identifiers"], *schema["annotation_fields"])):  # Rejeita colisões.
            raise ValueError("Colisão de campos.")  # Não renomeia atributos.
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):  # Controla falhas usuais do contrato.
        raise CurationError("CUR-E001") from None  # Não reproduz configuração inválida.


def _finite(value: Any) -> bool:  # Confere medidas e coordenadas interpretadas.
    if type(value) not in (int, float):  # Rejeita booleanos e coerções.
        return False  # Mantém tipos estritos.
    try:  # Protege conversão interna de inteiros muito grandes.
        return math.isfinite(value)  # Confere finitude sem alterar o objeto.
    except OverflowError:  # Rejeita magnitude incompatível.
        return False  # Mantém erro controlado.


def _valid_value(value: Any, kind: str) -> bool:  # Confere os tipos do contrato.
    if kind == "integer":  # Trata códigos categóricos.
        return type(value) is int  # Não usa domínio como filtro.
    if kind == "real":  # Trata medidas.
        return _finite(value)  # Preserva inteiro ou float.
    return type(value) in (list, tuple) and len(value) == 3 and all(_finite(item) for item in value)  # Preserva vetor interno.


def _inspect(records: list[dict[str, Any]], schema: dict[str, Any]) -> tuple[dict[int, int], list[Diagnostic]]:  # Valida estrutura e recalcula ocorrências.
    identifiers, definitions = schema["identifiers"], schema["annotation_fields"]  # Deriva os campos de B2.
    expected_fields = set(identifiers) | set(definitions) | _RESERVED  # Exige os 19 campos.
    lengths: dict[int, int] = {}  # Conta anotações por registro lógico.
    seen_keys: set[tuple[str, ...]] = set()  # Detecta repetição entre registros, não entre anotações.
    diagnostics: list[Diagnostic] = []  # Acumula ocorrências recalculadas.
    current_number = 0  # Representa ausência inicial de grupo.
    current_key: tuple[str, ...] = ()  # Mantém os identificadores do grupo atual.
    for row in records:  # Percorre ordem recebida sem ordenar.
        if type(row) is not dict or row.keys() != expected_fields:  # Confere campos exatos.
            raise CurationError("CUR-E003")  # Não divulga campos desconhecidos.
        number, index = row["source_record_number"], row["annotation_index"]  # Obtém localizadores.
        if type(number) is not int or type(index) is not int or number < 1 or index < 0:  # Rejeita índices não inteiros ou negativos.
            raise CurationError("CUR-E004")  # Não renumera registros.
        if any(type(row[name]) is not str or not row[name].strip() for name in identifiers):  # Confere IDs opacos.
            raise CurationError("CUR-E005")  # Não altera identificadores.
        key = tuple(row[name] for name in identifiers)  # Obtém chave candidata.
        if number == current_number + 1 and index == 0:  # Abre o próximo grupo consecutivo.
            current_number, current_key = number, key  # Preserva identidade do grupo.
            lengths[number] = 0  # Inicia cardinalidade.
            if key in seen_keys:  # Reproduz W003 somente nos registros posteriores.
                diagnostics.append(Diagnostic("ING-W003", number))  # Não deduplica.
            seen_keys.add(key)  # Registra a chave de origem.
        elif number != current_number or index != lengths.get(number) or key != current_key:  # Confere continuidade e estabilidade intragrupo.
            raise CurationError("CUR-E004")  # Não aceita posições repetidas ou lacunas.
        lengths[number] += 1  # Conta a anotação exatamente uma vez.
        for name, definition in definitions.items():  # Confere cada atributo.
            value = row[name]  # Obtém valor interpretado.
            if not _valid_value(value, definition["type"]):  # Rejeita erro estrutural.
                raise CurationError("CUR-E005")  # Não realiza reparo.
            domain = definition["reference_domain"]  # Recupera domínio de referência.
            if domain is not None and value not in domain:  # Sinaliza, sem descartar.
                diagnostics.append(Diagnostic("ING-W001", number, name, index))  # Registra ocorrência por atributo e posição.
    diagnostics.extend(Diagnostic("ING-W002", number) for number, count in lengths.items() if count > 4)  # Sinaliza cada grupo uma vez.
    return lengths, diagnostics  # Entrega contagens e ocorrências independentes.


def _reconcile(report: ExpansionReport, schema: dict[str, Any], lengths: dict[int, int], size: int, expected: list[Diagnostic]) -> None:  # Confere relatório e multiplicidades.
    actual_counts = (report.source_record_count, report.expanded_record_count, report.field_count)  # Obtém contagens herdadas.
    if any(type(value) is not int for value in actual_counts) or actual_counts != (len(lengths), size, len(schema["identifiers"]) + len(schema["annotation_fields"]) + 2):  # Confere cardinalidades.
        raise CurationError("CUR-E006")  # Não corrige relatório.
    if type(report.schema_version) is not str or report.schema_version != schema["schema_version"]:  # Confere versão declarada.
        raise CurationError("CUR-E006")  # Não autentica schema.
    if report.semantic_alignment_confirmed is not False or report.geometry_units_confirmed is not False or report.global_limitations != _GLOBAL_LIMITATIONS:  # Não promove lacunas.
        raise CurationError("CUR-E006")  # Preserva condições preliminares.
    if type(report.diagnostics) is not tuple or type(report.warning_counts) is not dict:  # Exige estruturas de B4.
        raise CurationError("CUR-E006")  # Não normaliza metadados.
    if len(report.diagnostics) > len(schema["annotation_fields"]) * size + 2 * len(lengths):  # Limita ocorrências possíveis.
        raise CurationError("CUR-E007")  # Rejeita relatório excedente.
    for item in report.diagnostics:  # Valida localizadores antes de usar Counter.
        if type(item) is not Diagnostic or type(item.code) is not str or item.code not in _LOCAL_CODES:  # Exige ocorrência conhecida.
            raise CurationError("CUR-E007")  # Não expõe código arbitrário.
        if type(item.record_number) is not int or item.record_number not in lengths:  # Confere origem.
            raise CurationError("CUR-E007")  # Não aceita posição inexistente.
        if item.code == "ING-W001":  # Verifica ocorrência por atributo.
            if type(item.attribute) is not str or item.attribute not in schema["annotation_fields"] or schema["annotation_fields"][item.attribute]["type"] != "integer":  # Confere campo categórico.
                raise CurationError("CUR-E007")  # Não divulga atributo inválido.
            if type(item.annotation_index) is not int or not 0 <= item.annotation_index < lengths[item.record_number]:  # Confere índice.
                raise CurationError("CUR-E007")  # Não aceita posição incompatível.
        elif item.attribute is not None or item.annotation_index is not None:  # W002/W003 são por registro.
            raise CurationError("CUR-E007")  # Não aceita localizador adicional.
    counts = dict(Counter(item.code for item in report.diagnostics))  # Agrega ocorrências herdadas.
    if any(type(key) is not str or type(value) is not int for key, value in report.warning_counts.items()) or report.warning_counts != counts:  # Confere consistência interna.
        raise CurationError("CUR-E006")  # Não substitui contagens.
    if Counter(report.diagnostics) != Counter(expected):  # Compara multiconjuntos, inclusive multiplicidade.
        raise CurationError("CUR-E007")  # Interrompe se as evidências divergem.


def _impact(lengths: dict[int, int], diagnostics: tuple[Diagnostic, ...]) -> tuple[dict[str, int], dict[str, int], int, int]:  # Calcula impacto sem dupla contagem.
    groups: dict[str, set[int]] = {code: set() for code in _LOCAL_CODES}  # Separa grupos por código.
    positions: set[tuple[int, int]] = set()  # Reúne posições distintas W001.
    for item in diagnostics:  # Percorre somente ocorrências reconciliadas.
        groups[item.code].add(item.record_number)  # Conta registro uma vez por código.
        if item.code == "ING-W001":  # Trata ocorrência localizada em anotação.
            positions.add((item.record_number, item.annotation_index))  # Une atributos sinalizados na mesma amostra.
    source_counts = {code: len(numbers) for code, numbers in groups.items()}  # Conta registros por código.
    sample_counts = {"ING-W001": len(positions)}  # Conta amostras distintas W001.
    for code in ("ING-W002", "ING-W003"):  # Trata ocorrências por grupo.
        sample_counts[code] = sum(lengths[number] for number in groups[code])  # Conta todas as posições do grupo sinalizado.
    whole_groups = groups["ING-W002"] | groups["ING-W003"]  # Une grupos sem duplicação.
    all_groups = whole_groups | groups["ING-W001"]  # Une registros associados.
    sample_total = sum(lengths[number] for number in whole_groups) + sum(number not in whole_groups for number, _ in positions)  # Soma posições fora dos grupos já contados.
    return source_counts, sample_counts, len(all_groups), sample_total  # Entrega contagens explícitas.


def curate_records(expansion: ExpansionResult, schema: dict[str, Any]) -> CurationResult:  # Interface de curadoria preliminar.
    """Reconcilia diagnósticos e preserva todas as amostras em memória."""  # Não executa intervenções científicas.
    _validate_contract(schema)  # Confere contrato fornecido.
    if type(expansion) is not ExpansionResult or type(expansion.records) is not list or not expansion.records or type(expansion.report) is not ExpansionReport:  # Exige entrada integral.
        raise CurationError("CUR-E002")  # Não busca fonte alternativa.
    size = len(expansion.records)  # Obtém tamanho antes de alocar a saída.
    if size > _MAX_SAMPLES:  # Preserva teto aprovado.
        raise CurationError("CUR-E008")  # Não trunca entrada.
    lengths, diagnostics = _inspect(expansion.records, schema)  # Recalcula ocorrências sem curadoria destrutiva.
    source = expansion.report  # Recupera relatório herdado.
    _reconcile(source, schema, lengths, size, diagnostics)  # Exige igualdade das evidências.
    by_source, by_sample, affected_sources, affected_samples = _impact(lengths, source.diagnostics)  # Calcula impacto sem multiplicação.
    preserved = [{name: value.copy() if type(value) is list else value for name, value in row.items()} for row in expansion.records]  # Copia vetores mutáveis e preserva escalares.
    report = CurationReport(source.schema_version, len(lengths), size, len(preserved), source.field_count, dict(source.warning_counts), by_source, by_sample, affected_sources, affected_samples, source.diagnostics)  # Consolida política sem intervenções.
    return CurationResult(preserved, report)  # Entrega somente resultado integral.
