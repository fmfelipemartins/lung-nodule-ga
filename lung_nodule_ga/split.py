"""Segregação agrupada candidata, em memória e sem acesso a arquivos."""  # Delimita B7.1–B7.5.

import hashlib  # Calcula chaves determinísticas e impressões de integridade.
import json  # Serializa valores tipados de modo canônico.
from collections import Counter  # Agrega cardinalidades e distribuições.
from dataclasses import asdict, dataclass, field, fields, is_dataclass  # Define e compara contratos.
from typing import Any  # Representa campos heterogêneos.

from .curation import CurationReport, CurationResult, curate_records  # Reutiliza validação pública de B5.
from .expansion import ExpansionReport, ExpansionResult  # Reconstrói entrada integral para auditoria.
from .provenance import validate_schema  # Confere contrato B2.

PARTITIONS = ("train", "validation", "holdout")  # Define ordem fixa de cotas e desempates.
STRATEGY = "SG01-sha256-v0.1"  # Identifica estratégia candidata.
GROUP_BY = "Patient ID"  # Usa identificador opaco, sem normalização.
MALIGNANCY = "Nodule Malignancy"  # Mantém suspeita radiológica ordinal.
_LEVELS = (1, 2, 3, 4, 5)  # Preserva domínio documental.
_MAX_SAMPLES = 200_000  # Mantém teto anterior, sem alegar benchmark.
_MAX_WEIGHT = 1_000_000  # Limita pesos operacionais, não proporções científicas.
_MAX_SEED = 2**64 - 1  # Delimita inteiro não negativo portátil.
_MESSAGES = {  # Define mensagens sem conteúdo da entrada.
    "SPL-E001": "Schema incompatível.",  # Rejeita contrato inesperado.
    "SPL-E002": "Resultado de curadoria inválido ou vazio.",  # Exige entrada integral.
    "SPL-E003": "Configuração de segregação incompatível.",  # Rejeita configuração inválida.
    "SPL-E004": "Registros ou relatório de curadoria inconsistentes.",  # Preserva contrato de origem.
    "SPL-E005": "Limite computacional excedido.",  # Não trunca.
    "SPL-E006": "Cotas de pacientes inviáveis.",  # Rejeita partições vazias.
    "SPL-E007": "Manifesto ou relatório de segregação inconsistente.",  # Não repara evidência.
    "SPL-E008": "Partição incompatível.",  # Rejeita seleção desconhecida.
    "SPL-E009": "Serialização canônica incompatível.",  # Não converte tipos arbitrários.
}  # Encerra catálogo.


class SplitError(ValueError):  # Representa interrupção controlada.
    """Erro fixo, sem registros, identificadores, valores ou caminhos."""  # Delimita proteção textual.
    def __init__(self, code: str) -> None:  # Recebe código interno.
        self.code = code  # Expõe localizador estável.
        super().__init__(f"{code} {_MESSAGES[code]}")  # Não reproduz dados externos.


@dataclass(frozen=True)  # Configuração de valores escalares e tupla.
class SplitConfig:  # Exige seed e pesos explícitos.
    seed: int  # Não fornece seed científica padrão.
    partition_weights: tuple[int, int, int]  # Ordem train, validation, holdout.
    strategy: str = STRATEGY  # Fixa método candidato.
    group_by: str = GROUP_BY  # Não permite segregação por anotação.
    max_samples: int = _MAX_SAMPLES  # Teto operacional configurável.
    config_version: str = "0.1-candidate"  # Identifica contrato.


@dataclass(frozen=True, repr=False)  # Omite inclusive hashes e atribuições no repr.
class SplitManifest:  # Vincula atribuições ao snapshot e à configuração.
    manifest_version: str  # Identifica formato.
    dataset_id: str  # Declara identidade documental, não autenticação.
    schema_version: str  # Declara contrato estrutural.
    schema_sha256: str  # Vincula conteúdo canônico do schema.
    snapshot_sha256: str  # Vincula registros curados tipados e ordenados.
    policy_version: str  # Vincula política de curadoria.
    config: SplitConfig  # Preserva configuração explícita.
    patient_quotas: dict[str, int]  # Registra cotas planejadas.
    assignments: dict[int, str]  # Atribui registros lógicos originais.
    global_limitations: tuple[str, ...]  # Preserva lacunas.
    semantic_alignment_confirmed: bool = False  # Não confirma alinhamento.
    geometry_units_confirmed: bool = False  # Não confirma unidades.


@dataclass(frozen=True, repr=False)  # Mantém resumos sob proteção.
class PartitionSummary:  # Caracteriza uma partição por unidades distintas.
    patient_count: int  # Conta grupos.
    source_record_count: int  # Conta registros lógicos.
    sample_count: int  # Conta anotações.
    patient_fraction: float  # Denominador: total de pacientes.
    source_record_fraction: float  # Denominador: total de registros.
    sample_fraction: float  # Denominador: total de anotações.
    malignancy_counts: dict[int, int]  # Inclui cinco níveis e códigos observados fora do domínio.
    malignancy_fractions: dict[int, float]  # Denominador: todas as anotações da partição.
    malignancy_patient_counts: dict[int, int]  # Pacientes por nível, não mutuamente exclusivos.
    absent_reference_levels: tuple[int, ...]  # Registra níveis de referência ausentes.
    out_of_domain_counts: dict[int, int]  # Não exclui códigos inválidos.


@dataclass(frozen=True, repr=False)  # Não expõe distribuições ou contagens em repr.
class SplitReport:  # Consolida auditoria descritiva.
    patient_count: int  # Total de pacientes distintos.
    source_record_count: int  # Total de registros lógicos.
    sample_count: int  # Total de anotações.
    partitions: dict[str, PartitionSummary]  # Resumos protegidos, inclusive holdout.
    patient_overlap_counts: dict[tuple[str, str], int]  # Interseções por par.
    source_overlap_counts: dict[tuple[str, str], int]  # Interseções por par.
    sample_overlap_counts: dict[tuple[str, str], int]  # Interseções de localizadores por par.
    complete_coverage: bool  # Indica união igual à origem.
    independent_observations_assumed: bool = False  # Não afirma independência.
    access_control_enforced: bool = False  # Não implementa controle de acesso.


@dataclass(frozen=True, repr=False)  # Não expõe dados e atribuições.
class SplitResult:  # Reúne manifesto e auditoria.
    manifest: SplitManifest  # Mantém vínculo de origem.
    report: SplitReport  # Mantém evidência descritiva.


@dataclass(frozen=True, repr=False)  # Não exibe conteúdo ou hashes.
class PartitionView:  # Representa seleção, não CurationResult integral.
    partition: str  # Identifica conjunto selecionado.
    records: list[dict[str, Any]]  # Copia amostras sem renumerar.
    snapshot_sha256: str  # Vincula origem integral.
    schema_sha256: str  # Vincula schema.
    manifest_sha256: str  # Vincula manifesto completo.
    access_control_enforced: bool = False  # Não certifica isolamento.


def _same(actual: Any, expected: Any) -> bool:  # Compara estruturalmente com tipos estritos.
    if type(actual) is not type(expected):  # Distingue bool de int e lista de tupla.
        return False  # Rejeita equivalência por coerção.
    if is_dataclass(expected):  # Compara apenas campos da estrutura esperada.
        return all(_same(getattr(actual, item.name), getattr(expected, item.name)) for item in fields(expected))  # Compara recursivamente.
    if type(expected) is dict:  # Trata chaves sem equivalências entre tipos.
        if len(actual) != len(expected):  # Confere cardinalidade.
            return False  # Não aceita omissões ou extras.
        actual_types = {(type(key), key) for key in actual}  # Registra tipo e chave.
        expected_types = {(type(key), key) for key in expected}  # Registra contrato esperado.
        return actual_types == expected_types and all(_same(actual[key], value) for key, value in expected.items())  # Confere valores.
    if type(expected) in (tuple, list):  # Confere sequência e multiplicidade.
        return len(actual) == len(expected) and all(_same(a, b) for a, b in zip(actual, expected))  # Preserva ordem.
    return actual == expected  # Compara escalares estritos.


def _schema(schema: dict[str, Any]) -> None:  # Confere classificação relevante.
    try:  # Encapsula falhas declarativas.
        validate_schema(schema)  # Reutiliza B2.
        if set(schema["identifiers"]) != {GROUP_BY, "Study UID", "Series UID", "Nodule ID"}:  # Exige identificadores canônicos.
            raise ValueError  # Não troca agrupador.
        spec = schema["annotation_fields"][MALIGNANCY]  # Recupera definição ordinal.
        if spec["nature"] != "ordinal" or spec["type"] != "integer" or spec["reference_domain"] != list(_LEVELS) or spec.get("clinical_diagnosis") is not False or "model_role" not in spec or spec["model_role"] is not None:  # Mantém P006 aberta.
            raise ValueError  # Não promove suspeita a diagnóstico.
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):  # Controla falhas usuais.
        raise SplitError("SPL-E001") from None  # Não expõe schema.


def _config(config: SplitConfig) -> None:  # Confere configuração sem coerção.
    if type(config) is not SplitConfig or type(config.seed) is not int or not 0 <= config.seed <= _MAX_SEED:  # Exige seed portátil.
        raise SplitError("SPL-E003")  # Não fornece fallback.
    if type(config.partition_weights) is not tuple or len(config.partition_weights) != 3 or any(type(w) is not int or not 1 <= w <= _MAX_WEIGHT for w in config.partition_weights):  # Exige três pesos positivos.
        raise SplitError("SPL-E003")  # Não normaliza configuração.
    if type(config.max_samples) is not int or not 1 <= config.max_samples <= _MAX_SAMPLES:  # Mantém teto operacional.
        raise SplitError("SPL-E003")  # Não trunca.
    if any(type(value) is not str or value != expected for value, expected in ((config.strategy, STRATEGY), (config.group_by, GROUP_BY), (config.config_version, "0.1-candidate"))):  # Exige versão e estratégia conhecidas.
        raise SplitError("SPL-E003")  # Não executa alternativas.


def _validate_input(curation: CurationResult, schema: dict[str, Any], config: SplitConfig) -> None:  # Revalida resultado integral.
    _schema(schema)  # Confere contrato.
    _config(config)  # Confere configuração.
    if type(curation) is not CurationResult or type(curation.records) is not list or not curation.records or type(curation.report) is not CurationReport:  # Exige entrada integral.
        raise SplitError("SPL-E002")  # Não aceita subconjunto.
    if len(curation.records) > config.max_samples:  # Rejeita antes de copiar.
        raise SplitError("SPL-E005")  # Não trunca.
    report = curation.report  # Recupera evidência herdada.
    try:  # Reutiliza B5 sem importar interfaces privadas.
        expansion_report = ExpansionReport(report.schema_version, report.source_record_count, report.input_sample_count, report.field_count, report.warning_counts, report.diagnostics, report.global_limitations, report.semantic_alignment_confirmed, report.geometry_units_confirmed)  # Reconstrói contrato de expansão.
        checked = curate_records(ExpansionResult(curation.records, expansion_report), schema).report  # Recalcula estrutura e diagnósticos.
        if not _same(report, checked):  # Confere relatório integral com tipos estritos.
            raise ValueError  # Não substitui evidências.
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):  # Controla falhas estruturais.
        raise SplitError("SPL-E004") from None  # Não expõe registros.


def _encoded(value: Any) -> list[Any]:  # Codifica tipos explicitamente.
    kind = type(value)  # Distingue representação original.
    if value is None:  # Codifica ausência.
        return ["null"]  # Mantém tag própria.
    if kind is bool:  # Distingue booleanos.
        return ["bool", value]  # Preserva valor.
    if kind is int:  # Evita limites de conversão decimal.
        return ["int", hex(value)]  # Usa hexadecimal com sinal.
    if kind is float:  # Preserva representação binária, inclusive zero negativo.
        return ["float", value.hex()]  # Usa hexadecimal exato.
    if kind is str:  # Preserva texto opaco.
        return ["str", value.encode("utf-8", errors="surrogatepass").hex()]  # Distingue pontos de código sem normalizar Unicode.
    if kind in (list, tuple):  # Distingue os contêineres.
        return [kind.__name__, [_encoded(item) for item in value]]  # Preserva ordem e tipos.
    if kind is dict:  # Canonicaliza a ordem das chaves.
        pairs = [(_encoded(key), _encoded(item)) for key, item in value.items()]  # Codifica chaves e valores.
        return ["dict", sorted(pairs, key=lambda pair: _json(pair[0]))]  # Ordena por representação ASCII da chave.
    raise SplitError("SPL-E009")  # Rejeita objetos sem representação prevista.


def _json(value: Any) -> str:  # Define representação JSON estável.
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), allow_nan=False)  # Não depende de locale.


def _canonical(value: Any) -> bytes:  # Serializa objeto tipado.
    return _json(_encoded(value)).encode("ascii")  # Usa bytes ASCII determinísticos.


def _digest(value: Any) -> str:  # Imprime objeto canônico.
    return hashlib.sha256(_canonical(value)).hexdigest()  # Não autentica origem.


def _snapshot(records: list[dict[str, Any]]) -> str:  # Imprime sequência curada sem concatenar todo o dataset.
    digest = hashlib.sha256(b"lung-nodule-ga:snapshot:v0.1\n")  # Separa domínio da impressão.
    for row in records:  # Preserva ordem das amostras.
        digest.update(_canonical(row))  # Inclui valores, tipos e localizadores.
        digest.update(b"\n")  # Delimita objetos JSON sem novas linhas literais.
    return digest.hexdigest()  # Retorna somente impressão.


def _quotas(group_count: int, weights: tuple[int, int, int]) -> dict[str, int]:  # Aplica maiores restos com aritmética inteira.
    total = sum(weights)  # Calcula denominador.
    divisions = [divmod(group_count * weight, total) for weight in weights]  # Evita arredondamento float.
    counts = [quotient for quotient, _ in divisions]  # Obtém pisos.
    remaining = group_count - sum(counts)  # Conta grupos restantes.
    order = sorted(range(3), key=lambda index: (-divisions[index][1], index))  # Desempata pela ordem fixa.
    for index in order[:remaining]:  # Distribui sobras.
        counts[index] += 1  # Acrescenta um grupo.
    if min(counts) < 1:  # Exige partições não vazias.
        raise SplitError("SPL-E006")  # Não modifica pesos nem seed.
    return dict(zip(PARTITIONS, counts, strict=True))  # Entrega cotas exatas.


def _assign(records: list[dict[str, Any]], config: SplitConfig) -> tuple[dict[str, int], dict[int, str]]:  # Atribui pacientes sem consultar atributos.
    patient_ids = {row[GROUP_BY] for row in records}  # Obtém identidades exatas.
    quotas = _quotas(len(patient_ids), config.partition_weights)  # Calcula cotas por paciente.
    ranked = sorted(patient_ids, key=lambda patient: (_digest(("lung-nodule-ga:SG01:v0.1", config.seed, patient)), patient))  # Ordena por hash e desempata por texto.
    patient_partitions = {}  # Mapeia pacientes apenas temporariamente.
    start = 0  # Inicia intervalo.
    for name in PARTITIONS:  # Percorre ordem fixa.
        end = start + quotas[name]  # Define limite exclusivo.
        patient_partitions.update((patient, name) for patient in ranked[start:end])  # Atribui grupos inteiros.
        start = end  # Avança intervalo.
    assignments = {row["source_record_number"]: patient_partitions[row[GROUP_BY]] for row in records}  # Propaga a registros originais.
    return quotas, assignments  # Não devolve identificadores de pacientes.


def _report(records: list[dict[str, Any]], assignments: dict[int, str], quotas: dict[str, int]) -> SplitReport:  # Audita cobertura e distribuições.
    patients = {name: set() for name in PARTITIONS}  # Acumula grupos por partição.
    sources = {name: set() for name in PARTITIONS}  # Acumula registros.
    samples = {name: set() for name in PARTITIONS}  # Acumula localizadores únicos.
    counts = {name: Counter() for name in PARTITIONS}  # Acumula códigos observados.
    coverage = {name: {} for name in PARTITIONS}  # Acumula pacientes por código.
    for row in records:  # Percorre todas as amostras.
        patient, source, index, code = row[GROUP_BY], row["source_record_number"], row["annotation_index"], row[MALIGNANCY]  # Recupera unidades e código.
        name = assignments[source]  # Obtém partição de origem.
        patients[name].add(patient)  # Conta paciente uma vez.
        sources[name].add(source)  # Conta registro uma vez.
        samples[name].add((source, index))  # Conta posição uma vez.
        counts[name][code] += 1  # Preserva inclusive código inválido.
        coverage[name].setdefault(code, set()).add(patient)  # Permite paciente em múltiplos códigos.
    pairs = (("train", "validation"), ("train", "holdout"), ("validation", "holdout"))  # Define pares auditáveis.
    overlaps = [{(a, b): len(collection[a] & collection[b]) for a, b in pairs} for collection in (patients, sources, samples)]  # Mede interseções reais.
    expected_samples = {(row["source_record_number"], row["annotation_index"]) for row in records}  # Obtém cobertura de origem.
    expected_sources = {row["source_record_number"] for row in records}  # Obtém registros de origem.
    expected_patients = {row[GROUP_BY] for row in records}  # Obtém pacientes de origem.
    complete = set.union(*samples.values()) == expected_samples and len(expected_samples) == len(records) and set.union(*sources.values()) == expected_sources and set(assignments) == expected_sources and set.union(*patients.values()) == expected_patients  # Confere união e unicidade.
    if not complete or any(any(values.values()) for values in overlaps) or any(len(patients[name]) != quotas[name] or not samples[name] for name in PARTITIONS):  # Exige invariantes.
        raise SplitError("SPL-E007")  # Não fornece resultado parcial.
    summaries = {}  # Acumula relatórios protegidos.
    for name in PARTITIONS:  # Percorre conjuntos.
        n_patients, n_sources, n_samples = len(patients[name]), len(sources[name]), len(samples[name])  # Calcula denominadores.
        codes = sorted(set(_LEVELS) | set(counts[name]))  # Inclui ausentes e inválidos.
        frequencies = {code: counts[name][code] for code in codes}  # Conta anotações por código.
        summaries[name] = PartitionSummary(n_patients, n_sources, n_samples, n_patients / len(expected_patients), n_sources / len(expected_sources), n_samples / len(records), frequencies, {code: value / n_samples for code, value in frequencies.items()}, {code: len(coverage[name].get(code, ())) for code in codes}, tuple(code for code in _LEVELS if not frequencies[code]), {code: value for code, value in frequencies.items() if code not in _LEVELS})  # Consolida distribuição.
    return SplitReport(len(expected_patients), len(expected_sources), len(records), summaries, *overlaps, complete)  # Entrega auditoria sem IDs.


def split_records(curation: CurationResult, schema: dict[str, Any], config: SplitConfig) -> SplitResult:  # Interface de segregação candidata.
    """Atribui pacientes integralmente, sem I/O, ajustes ou autorização de acesso."""  # Delimita responsabilidade.
    _validate_input(curation, schema, config)  # Confere entrada integral.
    quotas, assignments = _assign(curation.records, config)  # Calcula atribuições independentes dos atributos.
    report = _report(curation.records, assignments, quotas)  # Audita invariantes e distribuições.
    try:  # Controla falhas de serialização.
        manifest = SplitManifest("0.1-candidate", schema["dataset_id"], schema["schema_version"], _digest(schema), _snapshot(curation.records), curation.report.policy_version, config, quotas, assignments, curation.report.global_limitations)  # Vincula snapshot e configuração.
    except (ValueError, TypeError, OverflowError, RecursionError):  # Encapsula falhas de representação.
        raise SplitError("SPL-E009") from None  # Não divulga valores.
    return SplitResult(manifest, report)  # Retorna apenas segregação integral.


def validate_split(curation: CurationResult, schema: dict[str, Any], result: SplitResult) -> None:  # Reaudita resultado em memória.
    """Recalcula atribuições, integridade e relatório; não autentica uma aprovação externa."""  # Delimita verificação.
    if type(result) is not SplitResult or type(result.manifest) is not SplitManifest or type(result.report) is not SplitReport:  # Exige contratos exatos.
        raise SplitError("SPL-E007")  # Não aceita formato alternativo.
    expected = split_records(curation, schema, result.manifest.config)  # Recalcula candidato da configuração declarada.
    try:  # Compara conteúdo completo com tipos estritos.
        if not _same(result, expected):  # Confere manifesto e relatório integral.
            raise ValueError  # Não repara evidência.
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):  # Encapsula divergências.
        raise SplitError("SPL-E007") from None  # Não reproduz conteúdo.


def select_partition(curation: CurationResult, result: SplitResult, schema: dict[str, Any], partition: str) -> PartitionView:  # Seleciona amostras por manifesto.
    """Devolve cópia independente, preservando ordem e localizadores de origem."""  # Não implementa autorização.
    if type(partition) is not str or partition not in PARTITIONS:  # Confere nome permitido.
        raise SplitError("SPL-E008")  # Não divulga nome fornecido.
    validate_split(curation, schema, result)  # Reaudita antes de selecionar.
    manifest = result.manifest  # Recupera atribuições validadas.
    records = [{key: value.copy() if type(value) is list else value for key, value in row.items()} for row in curation.records if manifest.assignments[row["source_record_number"]] == partition]  # Copia registros e vetores.
    return PartitionView(partition, records, manifest.snapshot_sha256, manifest.schema_sha256, _digest(asdict(manifest)))  # Vincula seleção à evidência.
