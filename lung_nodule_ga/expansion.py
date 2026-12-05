"""Expansão posicional preliminar, sem leitura ou escrita de arquivos."""  # Delimita B4.1–B4.5.

import math  # Confere a representação numérica recebida de B3.
from collections import Counter  # Confere a consistência das sinalizações.
from dataclasses import dataclass, field  # Define contratos de saída.
from typing import Any  # Descreve registros heterogêneos.

from .loader import Diagnostic, IngestionReport, IngestionResult  # Reutiliza as interfaces de B3.
from .provenance import validate_schema  # Reutiliza o contrato de B2.

_MESSAGES = {  # Mantém mensagens fixas, sem valores de origem.
    "EXP-E001": "Contrato de expansão ou schema incompatível.",  # Valida a configuração.
    "EXP-E002": "Resultado de ingestão ausente ou inválido.",  # Exige entrada integral.
    "EXP-E003": "Campos do registro incompatíveis.",  # Não aceita omissões ou extras.
    "EXP-E004": "Localizador de origem inválido, duplicado ou fora de ordem.",  # Preserva rastreabilidade.
    "EXP-E005": "Listas vazias ou comprimentos incompatíveis.",  # Impede expansão incorreta.
    "EXP-E006": "Tipo ou representação de atributo incompatível.",  # Não realiza coerções.
    "EXP-E007": "Relatório de ingestão inconsistente.",  # Confere metadados estruturais.
    "EXP-E008": "Limite computacional inválido ou excedido.",  # Impede truncamento.
}  # Encerra o catálogo de erros.
_GLOBAL_LIMITATIONS = ("ING-W004", "ING-W005", "ING-W006")  # Preserva lacunas de B3.
_RESERVED = {"source_record_number", "annotation_index"}  # Protege os localizadores técnicos.


class ExpansionError(ValueError):  # Representa uma falha sem saída parcial.
    """Erro com mensagem controlada e posição lógica opcional."""  # Não inclui dados individuais.
    def __init__(self, code: str, record_number: int | None = None) -> None:  # Recebe localizador interno.
        self.code = code  # Preserva o código estável.
        self.record_number = record_number  # Preserva a posição quando conhecida.
        suffix = "" if record_number is None else f" Registro lógico: {record_number}."  # Usa somente posição controlada.
        super().__init__(f"{code} {_MESSAGES[code]}{suffix}")  # Não reproduz valores ou caminhos.


@dataclass(frozen=True)  # Impede reatribuição de limites.
class ExpansionLimits:  # Delimita apenas o custo computacional.
    max_expanded_records: int = 100_000  # Define o limite inicial de saída.
    def __post_init__(self) -> None:  # Valida antes de qualquer transformação.
        if type(self.max_expanded_records) is not int or not 1 <= self.max_expanded_records <= 200_000:  # Rejeita booleanos e limites inválidos.
            raise ExpansionError("EXP-E008")  # Não ajusta o limite automaticamente.


@dataclass(frozen=True)  # Impede reatribuição do relatório.
class ExpansionReport:  # Conserva contagens e sinalizações da origem.
    schema_version: str  # Vincula a versão declarada.
    source_record_count: int  # Conta registros de ingestão.
    expanded_record_count: int  # Conta amostras produzidas.
    field_count: int  # Conta os campos lógicos da saída.
    warning_counts: dict[str, int]  # Copia as contagens de B3 sem multiplicá-las.
    diagnostics: tuple[Diagnostic, ...] = field(repr=False)  # Omite localizadores do repr.
    global_limitations: tuple[str, ...] = _GLOBAL_LIMITATIONS  # Mantém as limitações.
    semantic_alignment_confirmed: bool = False  # Não resolve P002.
    geometry_units_confirmed: bool = False  # Não confirma unidades.


@dataclass(frozen=True)  # Delimita o resultado integral.
class ExpansionResult:  # Reúne amostras e relatório.
    records: list[dict[str, Any]] = field(repr=False)  # Não exibe amostras no repr.
    report: ExpansionReport  # Expõe somente metadados no repr padrão.


def _validate_contract(schema: dict[str, Any]) -> None:  # Verifica a configuração sem ler arquivos.
    try:  # Encapsula falhas do contrato preliminar.
        validate_schema(schema)  # Aplica a validação declarativa de B2.
        if _RESERVED.intersection((*schema["identifiers"], *schema["annotation_fields"])):  # Impede colisões com metadados.
            raise ValueError("Colisão de campos.")  # Não altera nomes.
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):  # Controla erros da configuração.
        raise ExpansionError("EXP-E001") from None  # Não expõe detalhes externos.


def _finite_number(value: Any) -> bool:  # Confere medidas ou coordenadas sem conversão.
    if type(value) not in (int, float):  # Exclui booleanos e outros tipos.
        return False  # Rejeita representação incompatível.
    try:  # Protege magnitudes inteiras excessivas.
        return math.isfinite(value)  # Confere finitude.
    except OverflowError:  # Trata conversão interna fora da representação.
        return False  # Rejeita sem alterar o valor.


def _valid_value(value: Any, kind: str) -> bool:  # Confere o tipo interpretado.
    if kind == "integer":  # Trata códigos ordinais e nominais.
        return type(value) is int  # Não restringe domínio de curadoria.
    if kind == "real":  # Trata medidas.
        return _finite_number(value)  # Preserva inteiros e floats.
    return type(value) in (list, tuple) and len(value) == 3 and all(_finite_number(item) for item in value)  # Confere vetor de três componentes.


def _validate_records(records: list[dict[str, Any]], schema: dict[str, Any], limit: int) -> tuple[list[int], int]:  # Confere a entrada antes de materializar a saída.
    identifiers, definitions = schema["identifiers"], schema["annotation_fields"]  # Deriva os campos de B2.
    expected = set(identifiers) | set(definitions) | {"source_record_number"}  # Exige os 18 campos de B3.
    lengths: list[int] = []  # Guarda uma cardinalidade por registro.
    total = 0  # Acumula o tamanho da saída.
    for number, record in enumerate(records, start=1):  # Preserva a ordem lógica de B3.
        if type(record) is not dict or record.keys() != expected:  # Rejeita campos extras ou ausentes.
            raise ExpansionError("EXP-E003", number)  # Não reproduz o registro.
        position = record["source_record_number"]  # Obtém o localizador existente.
        if type(position) is not int or position != number:  # Exige sequência lógica 1..N.
            raise ExpansionError("EXP-E004", number)  # Não renumera nem ordena.
        if any(type(record[name]) is not str or not record[name].strip() for name in identifiers):  # Confere IDs opacos.
            raise ExpansionError("EXP-E006", number)  # Não corrige identificadores.
        lists = [record[name] for name in definitions]  # Reúne as listas simultaneamente.
        if any(type(values) is not list or not values for values in lists):  # Exige listas externas não vazias.
            raise ExpansionError("EXP-E005", number)  # Não interpreta novamente texto.
        count = len(lists[0])  # Obtém cardinalidade candidata.
        if any(len(values) != count for values in lists):  # Verifica todos os comprimentos.
            raise ExpansionError("EXP-E005", number)  # Não usa zip truncante.
        total += count  # Soma antes de alocar amostras.
        if total > limit:  # Aplica limite global, não por nódulo.
            raise ExpansionError("EXP-E008", number)  # Rejeita integralmente.
        for name, definition in definitions.items():  # Confere todos os valores interpretados.
            if not all(_valid_value(value, definition["type"]) for value in record[name]):  # Não realiza curadoria.
                raise ExpansionError("EXP-E006", number)  # Rejeita tipo incompatível.
        lengths.append(count)  # Registra somente após validação do registro.
    return lengths, total  # Entrega cardinalidades estruturais.


def _validate_report(report: IngestionReport, schema: dict[str, Any], lengths: list[int], total: int) -> None:  # Confere coerência de metadados, não autenticidade.
    expected = (len(lengths), len(schema["identifiers"]) + len(schema["annotation_fields"]), total)  # Deriva as contagens esperadas.
    actual = (report.record_count, report.field_count, report.candidate_annotation_count)  # Obtém as contagens relatadas.
    if any(type(value) is not int for value in actual) or actual != expected or report.schema_version != schema["schema_version"]:  # Rejeita divergências estruturais.
        raise ExpansionError("EXP-E007")  # Não promove o relatório.
    if report.semantic_alignment_confirmed is not False or report.geometry_units_confirmed is not False or report.global_limitations != _GLOBAL_LIMITATIONS:  # Preserva lacunas explícitas.
        raise ExpansionError("EXP-E007")  # Não aceita confirmação não autorizada.
    if type(report.diagnostics) is not tuple or type(report.warning_counts) is not dict:  # Exige contratos de B3.
        raise ExpansionError("EXP-E007")  # Não normaliza metadados inválidos.
    counts: Counter[str] = Counter()  # Agrega códigos sem reavaliar curadoria.
    for item in report.diagnostics:  # Confere cada localização declarada.
        if type(item) is not Diagnostic or type(item.code) is not str or item.code not in ("ING-W001", "ING-W002", "ING-W003"):  # Exige sinalização local conhecida.
            raise ExpansionError("EXP-E007")  # Não divulga códigos externos.
        if type(item.record_number) is not int or not 1 <= item.record_number <= len(lengths):  # Confere registro lógico.
            raise ExpansionError("EXP-E007")  # Não referencia posição inexistente.
        if item.code == "ING-W001":  # Exige localização de uma categoria.
            if type(item.attribute) is not str or item.attribute not in schema["annotation_fields"] or schema["annotation_fields"][item.attribute]["type"] != "integer":  # Confere campo categórico declarado.
                raise ExpansionError("EXP-E007")  # Não reproduz campo desconhecido.
            if type(item.annotation_index) is not int or not 0 <= item.annotation_index < lengths[item.record_number - 1]:  # Confere posição da anotação.
                raise ExpansionError("EXP-E007")  # Não aceita índice inválido.
        elif item.attribute is not None or item.annotation_index is not None:  # W002 e W003 são por registro.
            raise ExpansionError("EXP-E007")  # Não inventa índices.
        counts[item.code] += 1  # Mantém contagem por ocorrência original.
    if any(type(key) is not str or type(value) is not int for key, value in report.warning_counts.items()) or dict(counts) != report.warning_counts:  # Confere agregação sem coerção.
        raise ExpansionError("EXP-E007")  # Não corrige diagnósticos silenciosamente.


def expand_records(ingestion: IngestionResult, schema: dict[str, Any], limits: ExpansionLimits | None = None) -> ExpansionResult:  # Interface preliminar em memória.
    """Expande posições simultâneas, sem curadoria ou autenticação da origem."""  # Delimita o escopo artificial validável.
    _validate_contract(schema)  # Confere o schema fornecido explicitamente.
    if limits is not None and type(limits) is not ExpansionLimits:  # Rejeita configuração de outro tipo.
        raise ExpansionError("EXP-E008")  # Não aceita limites implícitos inválidos.
    limits = ExpansionLimits() if limits is None else limits  # Aplica o padrão autorizado.
    if type(ingestion) is not IngestionResult or type(ingestion.records) is not list or not ingestion.records or type(ingestion.report) is not IngestionReport:  # Exige resultado integral.
        raise ExpansionError("EXP-E002")  # Não acessa entrada alternativa.
    lengths, total = _validate_records(ingestion.records, schema, limits.max_expanded_records)  # Faz preflight estrutural.
    _validate_report(ingestion.report, schema, lengths, total)  # Confere as contagens e localizadores.
    expanded: list[dict[str, Any]] = []  # Só aloca a saída após validar a entrada completa.
    for record, count in zip(ingestion.records, lengths, strict=True):  # Mantém ordem de origem.
        identifiers = {name: record[name] for name in schema["identifiers"]}  # Preserva strings opacas.
        for index in range(count):  # Cria exatamente uma amostra por posição.
            sample = {**identifiers, "source_record_number": record["source_record_number"], "annotation_index": index}  # Inclui rastreabilidade.
            for name in schema["annotation_fields"]:  # Seleciona a mesma posição em todos os campos.
                value = record[name][index]  # Obtém o valor interpretado.
                sample[name] = value.copy() if type(value) is list else value  # Copia vetor mutável, preserva tuplas e escalares.
            expanded.append(sample)  # Preserva inclusive anotações coincidentes.
    source = ingestion.report  # Recupera o relatório de origem validado.
    report = ExpansionReport(source.schema_version, len(lengths), len(expanded), len(schema["identifiers"]) + len(schema["annotation_fields"]) + 2, dict(source.warning_counts), source.diagnostics)  # Copia contagens, reutiliza diagnósticos imutáveis.
    return ExpansionResult(expanded, report)  # Entrega somente o resultado integral.
