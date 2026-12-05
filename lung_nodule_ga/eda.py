"""EDA descritiva preliminar em memória, sem treinamento ou acesso a arquivos."""  # Delimita B6.1–B6.5.

import math  # Confere finitude e calcula associações.
import statistics  # Calcula estatísticas contínuas sem dependências adicionais.
from collections import Counter  # Agrega frequências e grupos.
from dataclasses import dataclass, fields  # Define relatório e valida metadados.
from itertools import combinations  # Enumera pares sem repetição.
from typing import Any  # Descreve estruturas heterogêneas.

from .curation import CurationReport, CurationResult, curate_records  # Reutiliza o contrato público de B5.
from .expansion import ExpansionReport, ExpansionResult  # Reconstrói a entrada de B5 para verificação.
from .provenance import validate_schema  # Valida a minuta de B2.
from .split import PartitionReceipt, PartitionView, SplitError, validate_partition  # Reutiliza validação independente de B7.

_IDENTIFIERS = ("Patient ID", "Study UID", "Series UID", "Nodule ID")  # Define os quatro campos opacos.
_CONTINUOUS = ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume")  # Separa medidas.
_ORDINAL = ("Nodule Subtlety", "Nodule Sphericity", "Nodule Margin", "Nodule Lobulation", "Nodule Spiculation", "Nodule Texture", "Nodule Malignancy")  # Separa categorias ordenadas.
_NOMINAL = ("Nodule Internal Structure", "Nodule Calcification")  # Separa categorias sem ordem métrica.
_CENTROID = "Nodule Centroid"  # Mantém vetor fora de associações escalares.
_METADATA = (*_IDENTIFIERS, "source_record_number", "annotation_index")  # Exclui rastreabilidade dos candidatos.
_MAX_SAMPLES = 200_000  # Mantém o teto operacional anterior.
_MESSAGES = {  # Define erros sem informações da entrada.
    "EDA-E001": "Schema incompatível.",  # Rejeita contrato inesperado.
    "EDA-E002": "Resultado de curadoria inválido ou vazio.",  # Exige saída integral.
    "EDA-E003": "Relatório ou registros de curadoria inconsistentes.",  # Rejeita divergências.
    "EDA-E004": "Limite computacional excedido.",  # Não trunca.
    "EDA-E005": "Estatística fora da representação numérica.",  # Não retorna infinito ou NaN.
    "EDA-E006": "Representação candidata incompatível.",  # Não aprova genes.
    "EDA-E007": "Partição não permitida para EDA de desenvolvimento.",  # Rejeita reserva e validação.
    "EDA-E008": "Evidência ou seleção de partição inconsistente.",  # Não expõe conteúdo.
}  # Encerra catálogo.


class EDAError(ValueError):  # Representa interrupção controlada.
    """Erro fixo sem identificadores, caminhos ou valores individuais."""  # Delimita proteção textual.
    def __init__(self, code: str) -> None:  # Recebe código interno.
        self.code = code  # Expõe localizador do erro.
        super().__init__(f"{code} {_MESSAGES[code]}")  # Não propaga mensagens externas.


@dataclass(frozen=True)  # Impede reatribuição dos campos, não imutabilidade profunda.
class EDAReport:  # Reúne somente resultados agregados.
    schema_version: str  # Registra versão declarada.
    sample_count: int  # Conta anotações.
    source_record_count: int  # Conta registros lógicos.
    patient_count: int  # Conta pacientes distintos.
    distinct_source_key_count: int  # Conta chaves compostas, não lesões comprovadas.
    group_sizes: dict[str, dict[int, int]]  # Histogramas sem identificadores.
    continuous: dict[str, dict[str, Any]]  # Estatísticas de medidas.
    ordinal: dict[str, dict[str, Any]]  # Distribuições ordenadas.
    nominal: dict[str, dict[str, Any]]  # Distribuições não ordenadas.
    centroid: dict[str, Any]  # Caracterização estrutural sem coordenadas.
    spearman: dict[tuple[str, str], dict[str, Any]]  # Associações por par.
    contingency: dict[tuple[str, str], dict[str, Any]]  # Contingências por par.
    warning_counts: dict[str, int]  # Ocorrências herdadas reconciliadas.
    global_limitations: tuple[str, ...]  # Mantém lacunas globais.
    semantic_alignment_confirmed: bool = False  # Não resolve P002.
    geometry_units_confirmed: bool = False  # Não confirma unidades.
    analysis_unit: str = "annotation"  # Não implica independência.
    independent_observations_assumed: bool = False  # Não realiza inferência.


@dataclass(frozen=True, repr=False)  # Protege metadados e estatísticas no repr.
class PartitionEDAReport:  # Contextualiza estatísticas sem incorporar amostras.
    partition: str  # Declara escopo de treino.
    partition_sha256: str  # Vincula conteúdo selecionado.
    schema_sha256: str  # Vincula contrato.
    snapshot_sha256: str  # Vincula origem integral.
    manifest_sha256: str  # Vincula atribuições.
    statistics: EDAReport  # Reutiliza contrato estatístico sem alterar sua interface.
    access_control_enforced: bool = False  # Não alega isolamento institucional.


def _schema(schema: dict[str, Any]) -> None:  # Confere a estrutura e a semântica candidata exata.
    try:  # Encapsula erros declarativos.
        validate_schema(schema)  # Aplica B2.
        expected = {name: ("continuous", None) for name in _CONTINUOUS}  # Declara medidas.
        expected.update({name: ("ordinal", [1, 2, 3, 4, 5]) for name in _ORDINAL})  # Declara ordinais.
        expected.update({_NOMINAL[0]: ("nominal", [1, 2, 3, 4]), _NOMINAL[1]: ("nominal", [1, 2, 3, 4, 5, 6]), _CENTROID: ("geometric", None)})  # Declara nominais e vetor.
        actual = {name: (spec["nature"], spec["reference_domain"]) for name, spec in schema["annotation_fields"].items()}  # Obtém classificação.
        if set(schema["identifiers"]) != set(_IDENTIFIERS) or actual != expected:  # Exige campos canônicos.
            raise ValueError  # Interrompe configuração divergente.
        malignancy = schema["annotation_fields"][_ORDINAL[-1]]  # Obtém semântica de malignidade.
        if malignancy.get("clinical_diagnosis") is not False or "model_role" not in malignancy or malignancy["model_role"] is not None:  # Preserva deliberação.
            raise ValueError  # Não admite promoção de papel.
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):  # Controla falhas usuais.
        raise EDAError("EDA-E001") from None  # Não expõe configuração.


def _same(left: Any, right: Any) -> bool:  # Compara metadados sem equivalência bool/int.
    if type(left) is not type(right):  # Exige identidade de tipos.
        return False  # Rejeita coerção.
    if type(left) is dict:  # Compara contagens.
        return left.keys() == right.keys() and all(_same(key, next_key) for key, next_key in zip(sorted(left), sorted(right), strict=True)) and all(_same(value, right[key]) for key, value in left.items())  # Confere chaves e valores.
    if type(left) is tuple:  # Compara limitações e diagnósticos.
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))  # Preserva multiplicidade.
    return left == right  # Compara escalares ou diagnósticos já validados por B5.


def _validate(curation: CurationResult, schema: dict[str, Any]) -> None:  # Revalida defensivamente sem alterar entrada.
    _schema(schema)  # Confere contrato.
    if type(curation) is not CurationResult or type(curation.records) is not list or not curation.records or type(curation.report) is not CurationReport:  # Exige resultado integral.
        raise EDAError("EDA-E002")  # Não aceita alternativas.
    if len(curation.records) > _MAX_SAMPLES:  # Protege antes de materializar resultados.
        raise EDAError("EDA-E004")  # Não trunca.
    report = curation.report  # Obtém relatório herdado.
    try:  # Usa exclusivamente a interface pública de B5.
        expansion_report = ExpansionReport(report.schema_version, report.source_record_count, report.input_sample_count, report.field_count, report.warning_counts, report.diagnostics, report.global_limitations, report.semantic_alignment_confirmed, report.geometry_units_confirmed)  # Reconstrói metadados de expansão.
        checked = curate_records(ExpansionResult(curation.records, expansion_report), schema).report  # Recalcula estrutura, diagnósticos e impactos.
        if not all(_same(getattr(report, item.name), getattr(checked, item.name)) for item in fields(CurationReport)):  # Confere relatório completo.
            raise ValueError  # Não substitui evidências divergentes.
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):  # Encapsula inconsistências.
        raise EDAError("EDA-E003") from None  # Não revela conteúdo.


def _quantile(ordered: list[int | float], probability: float) -> float:  # Usa interpolação linear tipo 7.
    position = (len(ordered) - 1) * probability  # Calcula índice de base zero.
    lower = math.floor(position)  # Localiza limite inferior.
    upper = math.ceil(position)  # Localiza limite superior.
    fraction = position - lower  # Obtém peso de interpolação.
    return math.fsum((ordered[lower] * (1 - fraction), ordered[upper] * fraction))  # Evita diferença intermediária extrema.


def _continuous(values: list[int | float]) -> dict[str, Any]:  # Descreve medidas sem corrigir valores.
    ordered = sorted(values)  # Ordena cópia para quantis.
    q1, median, q3 = (_quantile(ordered, p) for p in (0.25, 0.5, 0.75))  # Calcula quartis.
    result = {"count": len(values), "minimum": ordered[0], "maximum": ordered[-1], "mean": statistics.mean(values), "median": median, "sample_std": statistics.stdev(values) if len(values) > 1 else None, "q1": q1, "q3": q3, "iqr": q3 - q1, "zero_count": sum(value == 0 for value in values), "negative_count": sum(value < 0 for value in values)}  # Calcula painel marginal.
    if any(value is not None and not math.isfinite(value) for value in result.values()):  # Detecta resultados não representáveis.
        raise EDAError("EDA-E005")  # Não satura estatísticas.
    return result  # Retorna apenas agregados.


def _categorical(values: list[int], domain: list[int], ordinal: bool) -> dict[str, Any]:  # Descreve categorias sem tratar códigos como medidas.
    counts = dict(sorted(Counter(values).items()))  # Inclui todos os códigos observados.
    valid = sum(counts.get(code, 0) for code in domain)  # Conta observações no domínio.
    invalid = {code: count for code, count in counts.items() if code not in domain}  # Separa códigos fora da referência.
    maximum_frequency = max(counts.values())  # Calcula a moda em tempo linear.
    result = {"count": len(values), "frequencies": counts, "relative_frequencies": {code: count / len(values) for code, count in counts.items()}, "modes": tuple(code for code, count in counts.items() if count == maximum_frequency), "observed_cardinality": len(counts), "absent_categories": tuple(code for code in domain if code not in counts), "out_of_domain": invalid, "valid_count": valid, "excluded_count": len(values) - valid}  # Mantém denominadores explícitos.
    if ordinal:  # Acrescenta estatísticas com ordenação válida.
        running = 0  # Inicia acumulador.
        cumulative: dict[int, float | None] = {}  # Armazena proporções acumuladas.
        median = None  # Declara mediana indefinida se não houver válidos.
        for code in domain:  # Percorre ordem de referência.
            running += counts.get(code, 0)  # Soma ocorrências válidas.
            cumulative[code] = running / valid if valid else None  # Usa denominador válido.
            if valid and median is None and 2 * running >= valid:  # Seleciona categoria central inferior.
                median = code  # Não interpola códigos.
        result.update({"cumulative_relative_frequencies": cumulative, "ordinal_median": median})  # Registra a convenção.
    return result  # Entrega distribuição completa.


def _ranks(values: list[int | float]) -> list[float]:  # Calcula postos médios nos empates.
    order = sorted(range(len(values)), key=values.__getitem__)  # Ordena índices sem alterar entrada.
    ranks = [0.0] * len(values)  # Reserva postos.
    start = 0  # Inicia bloco de empates.
    while start < len(order):  # Percorre valores ordenados.
        end = start + 1  # Inicia limite exclusivo.
        while end < len(order) and values[order[end]] == values[order[start]]:  # Identifica empate exato.
            end += 1  # Amplia bloco.
        rank = (start + 1 + end) / 2  # Calcula posto médio de base um.
        for index in order[start:end]:  # Atribui o posto a todas as posições empatadas.
            ranks[index] = rank  # Preserva correspondência.
        start = end  # Avança ao próximo bloco.
    return ranks  # Entrega postos na ordem original.


def _spearman(x: list[int | float], y: list[int | float]) -> float | None:  # Correlaciona postos com tratamento de constantes.
    if len(x) < 2:  # Exige dois pares.
        return None  # Declara indefinido.
    center = (len(x) + 1) / 2  # Média dos postos.
    rx, ry = ([rank - center for rank in _ranks(values)] for values in (x, y))  # Centraliza postos.
    xx, yy = (math.fsum(rank * rank for rank in ranks) for ranks in (rx, ry))  # Calcula somas quadráticas.
    if not xx or not yy:  # Detecta variância nula.
        return None  # Não confunde com zero.
    correlation = math.fsum(a * b for a, b in zip(rx, ry, strict=True)) / math.sqrt(xx * yy)  # Calcula Pearson sobre postos.
    return max(-1.0, min(1.0, correlation))  # Limita somente arredondamento da correlação.


def _associations(columns: dict[str, list], definitions: dict) -> tuple[dict, dict]:  # Calcula pares descritivos.
    spearman, contingency = {}, {}  # Separa tipos de associação.
    categorical = (*_ORDINAL, *_NOMINAL)  # Define pares categóricos.
    for names, output, ranked in (((*_CONTINUOUS, *_ORDINAL), spearman, True), (categorical, contingency, False)):  # Enumera famílias.
        for a, b in combinations(names, 2):  # Processa cada par uma vez.
            da, db = (definitions[name]["reference_domain"] for name in (a, b))  # Obtém domínios.
            x, y = [], []  # Acumula apenas pares elegíveis.
            invalid_a = invalid_b = 0  # Conta exclusões por lado.
            for va, vb in zip(columns[a], columns[b], strict=True):  # Preserva alinhamento.
                bad_a, bad_b = da is not None and va not in da, db is not None and vb not in db  # Detecta códigos inválidos.
                invalid_a += bad_a  # Conta lado A.
                invalid_b += bad_b  # Conta lado B.
                if not bad_a and not bad_b:  # Exige validade conjunta.
                    x.append(va)  # Preserva par.
                    y.append(vb)  # Preserva par.
            result = {"total_count": len(columns[a]), "used_count": len(x), "excluded_count": len(columns[a]) - len(x), "out_of_domain_a": invalid_a, "out_of_domain_b": invalid_b}  # Explicita união e marginais.
            if ranked:  # Trata medidas e ordinais.
                result["rho"] = _spearman(x, y)  # Não calcula significância.
            else:  # Trata pares categóricos.
                counts = Counter(zip(x, y, strict=True))  # Conta células válidas.
                result["table"] = {i: {j: counts[i, j] for j in db} for i in da}  # Inclui categorias ausentes.
            output[a, b] = result  # Registra par sem simetria redundante.
    return spearman, contingency  # Entrega associações descritivas.


def _histogram(counts: Counter) -> dict[int, int]:  # Remove chaves individuais dos agrupamentos.
    return dict(sorted(Counter(counts.values()).items()))  # Frequência de tamanhos de grupos.


def _describe(records: list[dict[str, Any]], schema: dict[str, Any], warning_counts: dict[str, int], global_limitations: tuple[str, ...]) -> EDAReport:  # Núcleo compartilhado após validação.
    definitions = schema["annotation_fields"]  # Acessa contrato em memória.
    columns = {name: [row[name] for row in records] for name in (*_CONTINUOUS, *_ORDINAL, *_NOMINAL)}  # Extrai somente escalares.
    patients = Counter(row["Patient ID"] for row in records)  # Conta anotações por paciente.
    sources = Counter(row["source_record_number"] for row in records)  # Conta anotações por registro lógico.
    source_patients = Counter(row["Patient ID"] for row in records if row["annotation_index"] == 0)  # Conta registros por paciente.
    keys = {tuple(row[name] for name in _IDENTIFIERS) for row in records}  # Conta chaves compostas distintas.
    groups = {"annotations_per_patient": _histogram(patients), "annotations_per_source_record": _histogram(sources), "source_records_per_patient": _histogram(source_patients)}  # Não expõe chaves.
    try:  # Controla magnitudes não representáveis.
        continuous = {name: _continuous(columns[name]) for name in _CONTINUOUS}  # Calcula medidas.
        ordinal = {name: _categorical(columns[name], definitions[name]["reference_domain"], True) for name in _ORDINAL}  # Calcula distribuições ordinais.
        nominal = {name: _categorical(columns[name], definitions[name]["reference_domain"], False) for name in _NOMINAL}  # Calcula distribuições nominais.
        spearman, contingency = _associations(columns, definitions)  # Calcula dependências descritivas.
    except (OverflowError, ArithmeticError, ValueError):  # Rejeita saída não representável.
        raise EDAError("EDA-E005") from None  # Não expõe valores.
    centroid = {"count": len(records), "dimension": 3, "pooled_coordinates": False, "reference_frame_confirmed": False}  # Não agrega coordenadas não comparáveis.
    return EDAReport(schema["schema_version"], len(records), len(sources), len(patients), len(keys), groups, continuous, ordinal, nominal, centroid, spearman, contingency, dict(warning_counts), global_limitations)  # Entrega agregados independentes.


def describe_records(curation: CurationResult, schema: dict[str, Any]) -> EDAReport:  # Preserva interface pública integral de B6.
    """Descreve anotações preservadas, sem I/O, ajustes ou inferência."""  # Exige entrada integral autorizada.
    _validate(curation, schema)  # Revalida contrato anterior sem relaxamento.
    return _describe(curation.records, schema, curation.report.warning_counts, curation.report.global_limitations)  # Reutiliza núcleo estatístico.


def describe_partition(view: PartitionView, receipt: PartitionReceipt, schema: dict[str, Any]) -> PartitionEDAReport:  # Caracteriza somente treino autorizado.
    """Descreve seleção de treino contra evidência confiável, sem origem integral."""  # Não controla acesso institucional.
    if type(view) is not PartitionView or type(view.partition) is not str or view.partition != "train":  # Rejeita validação, reserva e nomes desconhecidos antes de estatísticas.
        raise EDAError("EDA-E007")  # Não divulga nome fornecido.
    _schema(schema)  # Preserva exigências semânticas de B6.
    if type(view.records) is list and len(view.records) > _MAX_SAMPLES:  # Preserva limite operacional de B6.
        raise EDAError("EDA-E004")  # Não trunca.
    try:  # Confere evidência sem acesso à população completa.
        validate_partition(view, receipt, schema)  # Reutiliza contrato público de seleção.
    except SplitError:  # Encapsula falha da seleção.
        raise EDAError("EDA-E008") from None  # Mantém erro fixo.
    statistics = _describe(view.records, schema, receipt.warning_counts, receipt.global_limitations)  # Calcula somente sobre treino.
    return PartitionEDAReport(view.partition, receipt.partition_sha256, receipt.schema_sha256, receipt.snapshot_sha256, receipt.manifest_sha256, statistics)  # Vincula contexto sem registros.


def validate_representation(representation: dict[str, Any], schema: dict[str, Any]) -> None:  # Valida contrato candidato separado de B2.
    """Confere classificação e ausência de decisões gerativas definitivas."""  # Não ajusta transformações.
    _schema(schema)  # Confere referência estrutural.
    expected = {"version": "0.1-candidate", "schema_version": schema["schema_version"], "status": "candidate", "candidate_attributes": {name: schema["annotation_fields"][name]["nature"] for name in (*_CONTINUOUS, *_ORDINAL[:-1], *_NOMINAL)}, "under_deliberation": {_ORDINAL[-1]: "P006", _CENTROID: "P006"}, "metadata": list(_METADATA), "definitive_genes": None, "fitted_transformations": None, "malignancy_reference_levels": [1, 2, 3, 4, 5], "holdout_policy": "reserve-before-adaptive-real-eda", "real_data_authorized": False}  # Declara contrato esperado.
    try:  # Rejeita objetos incompatíveis.
        if type(representation) is not dict or representation.keys() != expected.keys() or any(type(representation[key]) is not type(value) or representation[key] != value for key, value in expected.items()):  # Confere estrutura e valores.
            raise ValueError  # Não normaliza candidato.
        if any(type(level) is not int for level in representation["malignancy_reference_levels"]):  # Rejeita equivalências booleanas.
            raise ValueError  # Preserva códigos inteiros.
    except (ValueError, TypeError, KeyError, AttributeError):  # Controla erro de contrato.
        raise EDAError("EDA-E006") from None  # Não reproduz conteúdo.
