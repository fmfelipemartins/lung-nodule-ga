"""Testes transversais da Fundação, exclusivamente com dados artificiais."""  # Delimita B8.1–B8.5.

import copy  # Confere preservação e independência.
import csv  # Escreve somente fixture temporária.
import json  # Lê contratos declarativos versionados.
from collections import Counter  # Reconcilia ocorrências.
from dataclasses import replace  # Simula alterações isoladas.
from pathlib import Path  # Localiza documentação.

import pytest  # Parametriza cenários.

from lung_nodule_ga.curation import curate_records  # Integra B5.
from lung_nodule_ga.eda import EDAError, PartitionEDAReport, describe_partition, describe_records, validate_representation  # Integra B6.
from lung_nodule_ga.expansion import expand_records  # Integra B4.
from lung_nodule_ga.loader import Diagnostic, load_records  # Integra B3.
from lung_nodule_ga.provenance import fingerprint_file, read_schema  # Integra B2.
from lung_nodule_ga.split import PARTITIONS, PartitionReceipt, SplitConfig, SplitError, prepare_partition, select_partition, split_records, validate_partition, validate_split  # Integra B7.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Restringe leitura a contratos.
PATIENT = "Patient ID"  # Agrupador candidato.
MALIGNANCY = "Nodule Malignancy"  # Atributo ordinal.
DIAMETER = "Nodule Diameter"  # Medida artificial.
CENTROID = "Nodule Centroid"  # Vetor artificial.
GROUPS = ("FAKE-A", "FAKE-B", "FAKE-A", "FAKE-C", "FAKE-D", "FAKE-E", "FAKE-F")  # Pacientes inventados.
LEVELS = ((1, 2), (9,), (3, 4, 5, 9, 2), (9,), (1, 3), (4,), (5,))  # Códigos fictícios e anomalias.
CONFIG = SplitConfig(123, (2, 1, 1))  # Somente demonstração artificial.
TRAIN_SOURCES = {1, 3, 5, 7}  # Vetor de referência já validado em B7.


@pytest.fixture  # Cria contrato independente.
def schema():  # Não abre dados da pesquisa.
    return read_schema(DOCS / "schema.json")  # Carrega schema documental.


def _make(tmp_path, schema, *, change=None):  # Constrói fixture inteiramente fictícia.
    path = tmp_path / "foundation_artificial.csv"  # Não referencia o CSV real.
    rows = []  # Acumula registros.
    offset = 0  # Controla sequência de medidas.
    for number, (patient, levels) in enumerate(zip(GROUPS, LEVELS, strict=True), 1):  # Gera grupos.
        row = dict(zip(schema["identifiers"], (patient, "FAKE-STUDY", "FAKE-SERIES", "FAKE-NODULE"), strict=True))  # Chave repetida para paciente A.
        for name, spec in schema["annotation_fields"].items():  # Gera atributos.
            values = []  # Acumula posições.
            for index, level in enumerate(levels):  # Mantém cardinalidade.
                position = offset + index + 1  # Define valor artificial.
                if name == MALIGNANCY:  # Preserva códigos de teste.
                    value = level  # Inclui inválidos sem correção.
                elif spec["type"] == "vector3":  # Cria vetor fictício.
                    value = [position, -position, position + 0.25]  # Não usa coordenadas reais.
                elif spec["type"] == "real":  # Cria medida.
                    value = position  # Usa sequência conhecida.
                else:  # Cria código de referência.
                    domain = spec["reference_domain"]  # Lê somente documentação.
                    value = domain[(position - 1) % len(domain)]  # Alterna categorias válidas.
                if change is not None and (number, name) == change[:2]:  # Intervenção controlada por registro e atributo.
                    value = change[2]  # Altera apenas fixture.
                values.append(value)  # Mantém ordem.
            row[name] = repr(values)  # Serializa lista.
        rows.append(row)  # Acumula registro.
        offset += len(levels)  # Avança posição.
    with path.open("w", encoding="utf-8", newline="") as stream:  # Escreve exclusivamente fixture.
        writer = csv.DictWriter(stream, fieldnames=[*schema["identifiers"], *schema["annotation_fields"]], lineterminator="\n")  # Mantém formato.
        writer.writeheader()  # Grava cabeçalho.
        writer.writerows(rows)  # Grava registros inventados.
    fingerprint = fingerprint_file(path)  # Identifica apenas arquivo artificial.
    ingested = load_records(path, schema)  # Executa B3.
    expanded = expand_records(ingested, schema)  # Executa B4.
    curated = curate_records(expanded, schema)  # Executa B5.
    return path, fingerprint, ingested, expanded, curated  # Devolve cadeia artificial.


@pytest.fixture  # Fornece cadeia de referência.
def chain(tmp_path, schema):  # Constrói entrada independente por caso.
    return _make(tmp_path, schema)  # Usa apenas fixture.


@pytest.fixture  # Fornece seleção validada.
def prepared(chain, schema):  # Prepara partição de treino.
    curated = chain[-1]  # Recupera curadoria.
    result = split_records(curated, schema, CONFIG)  # Executa B7.
    view, receipt = prepare_partition(curated, result, schema, "train")  # Emite evidência.
    return curated, result, view, receipt  # Disponibiliza contexto artificial.


def _reject(operation, error, code):  # Confere rejeição sem dados na mensagem.
    with pytest.raises(error) as caught:  # Exige interrupção.
        operation()  # Executa cenário.
    assert caught.value.code == code  # Confere código.
    assert "FAKE-" not in str(caught.value)  # Protege conteúdo.


@pytest.mark.parametrize("case", ["fingerprint", "cardinality", "curation", "segregation", "selection", "eda"])  # TB8-01.
def test_end_to_end(chain, prepared, schema, case):  # Integra B2–B7 e EDA de treino.
    path, fingerprint, ingested, expanded, curated = chain  # Recupera origem artificial.
    _, result, view, receipt = prepared  # Recupera seleção.
    if case == "fingerprint":  # Confere integridade do arquivo de teste.
        assert fingerprint == fingerprint_file(path)  # Confere não alteração.
    elif case == "cardinality":  # Reconcilia unidades.
        assert ingested.report.record_count == 7 and len(expanded.records) == len(curated.records) == 13  # Confere expansão.
    elif case == "curation":  # Confere política preservadora.
        assert curated.records == expanded.records and curated.report.excluded_count == 0  # Não remove amostras.
        assert curated.report.warning_counts == {"ING-W001": 3, "ING-W002": 1, "ING-W003": 1}  # Confere diagnóstico global.
    elif case == "segregation":  # Confere manifesto e cobertura.
        validate_split(curated, schema, result)  # Audita origem.
        assert result.report.complete_coverage and not any(result.report.patient_overlap_counts.values())  # Confere disjunção.
    elif case == "selection":  # Confere preservação.
        assert view.records == [row for row in curated.records if row["source_record_number"] in TRAIN_SOURCES]  # Confere atribuição conhecida.
        assert len(view.records) == 10  # Confere anotações selecionadas.
    else:  # Integra interface nova.
        report = describe_partition(view, receipt, schema)  # Não recebe origem.
        assert type(report) is PartitionEDAReport and report.statistics.sample_count == 10  # Confere escopo.
        assert report.statistics.patient_count == 3 and report.statistics.source_record_count == 4  # Reconcilia unidades.


@pytest.mark.parametrize("case", ["train", "validation", "holdout", "hashes", "counts", "compatibility"])  # TB8-02.
def test_receipt(prepared, schema, case):  # Audita emissão e vinculação.
    curated, result, view, receipt = prepared  # Obtém contexto.
    if case in PARTITIONS:  # Exercita emissão em custódia.
        selected, evidence = prepare_partition(curated, result, schema, case)  # Seleciona partição.
        assert type(evidence) is PartitionReceipt and evidence.partition == selected.partition == case  # Confere contrato.
        validate_partition(selected, evidence, schema)  # Valida sem origem.
        assert evidence.sample_count == len(selected.records)  # Confere cardinalidade.
    elif case == "hashes":  # Confere vínculos.
        assert (receipt.schema_sha256, receipt.snapshot_sha256, receipt.manifest_sha256) == (view.schema_sha256, view.snapshot_sha256, view.manifest_sha256)  # Compara origem.
        assert len(receipt.partition_sha256) == 64 and receipt.partition_sha256 != receipt.snapshot_sha256  # Separa domínios.
    elif case == "counts":  # Confere contagens.
        assert (receipt.sample_count, receipt.source_record_count, receipt.patient_count) == (10, 4, 3)  # Confere unidades.
    else:  # Preserva interface anterior.
        assert select_partition(curated, result, schema, "train") == view  # Não modifica seleção anterior.
        assert describe_records(curated, schema).sample_count == 13  # Mantém EDA integral artificial.


@pytest.mark.parametrize("case", ["valid", "wrong_view", "wrong_receipt", "empty", "fields", "index", "order", "types"])  # TB8-03.
def test_validation(prepared, schema, case):  # Exercita fronteiras independentes.
    _, _, view, receipt = prepared  # Não necessita origem.
    if case == "valid":  # Confere seleção válida.
        assert validate_partition(view, receipt, schema) is None  # Não retorna população integral.
        return  # Encerra cenário.
    if case == "wrong_view":  # Rejeita alternativa.
        view = {}  # Simula contrato errado.
    elif case == "wrong_receipt":  # Rejeita alternativa.
        receipt = {}  # Simula evidência inexistente.
    elif case == "empty":  # Rejeita ausência.
        view = replace(view, records=[])  # Simula seleção vazia.
    elif case == "fields":  # Rejeita omissão.
        del view.records[0][DIAMETER]  # Remove campo.
    elif case == "index":  # Rejeita posição repetida.
        view.records[1]["annotation_index"] = 0  # Duplica localizador.
    elif case == "order":  # Rejeita inversão.
        view.records.reverse()  # Altera ordem.
    else:  # Rejeita tipos inválidos.
        view.records[0][MALIGNANCY] = True  # Simula coerção.
    _reject(lambda: validate_partition(view, receipt, schema), SplitError, "SPL-E010")  # Confere falha integral.


@pytest.mark.parametrize("case", ["continuous", "ordinal", "nominal", "groups", "spearman", "contingency", "centroid", "representation"])  # TB8-04.
def test_eda_statistics(prepared, schema, case):  # Verifica núcleo reutilizado sobre treino.
    _, _, view, receipt = prepared  # Recupera apenas seleção.
    report = describe_partition(view, receipt, schema).statistics  # Calcula estatísticas.
    if case == "continuous":  # Confere medidas independentes.
        values = [row[DIAMETER] for row in view.records]  # Extrai fixture.
        assert report.continuous[DIAMETER]["mean"] == sum(values) / len(values)  # Confere média.
        assert report.continuous[DIAMETER]["minimum"] == min(values) and report.continuous[DIAMETER]["maximum"] == max(values)  # Confere extremos.
    elif case == "ordinal":  # Confere cinco níveis e inválido.
        assert report.ordinal[MALIGNANCY]["frequencies"] == dict(Counter(row[MALIGNANCY] for row in view.records))  # Conta independentemente.
        assert report.ordinal[MALIGNANCY]["valid_count"] == 9  # Exclui inválido apenas do domínio.
    elif case == "nominal":  # Confere categoria.
        name = "Nodule Internal Structure"  # Seleciona nominal.
        assert report.nominal[name]["frequencies"] == dict(Counter(row[name] for row in view.records))  # Não trata como métrica.
    elif case == "groups":  # Confere histogramas.
        assert report.group_sizes["annotations_per_patient"] == {1: 1, 2: 1, 7: 1}  # Conta grupos desiguais.
        assert report.group_sizes["annotations_per_source_record"] == {1: 1, 2: 2, 5: 1}  # Conta registros.
    elif case == "spearman":  # Confere associação conhecida.
        assert len(report.spearman) == 45  # Mantém pares.
        assert report.spearman[(DIAMETER, "Nodule Surface Area")]["rho"] == pytest.approx(1.0)  # Medidas artificiais iguais.
    elif case == "contingency":  # Confere exclusão por domínio.
        assert len(report.contingency) == 36  # Mantém pares.
        pairs = [value for pair, value in report.contingency.items() if MALIGNANCY in pair]  # Seleciona pares pertinentes.
        assert len(pairs) == 8 and all(value["used_count"] == 9 for value in pairs)  # Não usa holdout.
    elif case == "centroid":  # Confere limite geométrico.
        assert report.centroid == {"count": 10, "dimension": 3, "pooled_coordinates": False, "reference_frame_confirmed": False}  # Não agrega coordenadas.
    else:  # Preserva representação candidata.
        representation = json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))  # Lê somente contrato.
        validate_representation(representation, schema)  # Preserva interface.
        assert report.independent_observations_assumed is False  # Não afirma independência.


@pytest.mark.parametrize("case", ["localizers", "warning1", "warning2", "warning3", "limitations", "restricted"])  # TB8-05.
def test_diagnostics(prepared, schema, case):  # Confere rastreabilidade e escopo.
    curated, result, view, receipt = prepared  # Recupera evidências.
    if case == "localizers":  # Confere lacunas originais.
        assert {row["source_record_number"] for row in view.records} == TRAIN_SOURCES  # Não renumera.
        assert [row["annotation_index"] for row in view.records if row["source_record_number"] == 3] == list(range(5))  # Preserva posições.
    elif case == "warning1":  # Confere ocorrência por atributo.
        assert [item for item in receipt.diagnostics if item.code == "ING-W001"] == [Diagnostic("ING-W001", 3, MALIGNANCY, 3)]  # Preserva localizador.
    elif case == "warning2":  # Confere registro extenso.
        assert [item for item in receipt.diagnostics if item.code == "ING-W002"] == [Diagnostic("ING-W002", 3)]  # Não multiplica.
    elif case == "warning3":  # Confere repetição de chave.
        assert [item for item in receipt.diagnostics if item.code == "ING-W003"] == [Diagnostic("ING-W003", 3)]  # Preserva ocorrência original.
    elif case == "limitations":  # Confere limitações.
        report = describe_partition(view, receipt, schema).statistics  # Calcula treino.
        assert report.global_limitations == curated.report.global_limitations == receipt.global_limitations  # Preserva lacunas.
        assert report.semantic_alignment_confirmed is False and report.geometry_units_confirmed is False  # Não promove confirmações.
    else:  # Confere contagens separadas.
        assert receipt.warning_counts == {"ING-W001": 1, "ING-W002": 1, "ING-W003": 1}  # Apenas treino.
        assert describe_partition(view, receipt, schema).statistics.warning_counts == receipt.warning_counts  # Não copia globais.
        _, hold = prepare_partition(curated, result, schema, "holdout")  # Emite em custódia artificial.
        assert hold.warning_counts == {"ING-W001": 1, "ING-W002": 0, "ING-W003": 0}  # Explicita zeros.
        assert all(item.record_number in TRAIN_SOURCES for item in receipt.diagnostics)  # Não inclui reserva.


@pytest.mark.parametrize("case", ["value", "numeric_type", "vector_type", "schema", "binding", "counts", "diagnostics", "version"])  # TB8-06.
def test_integrity(prepared, schema, case):  # Exercita adulterações.
    _, _, view, receipt = prepared  # Recupera seleção.
    if case == "value":  # Muda medida válida.
        view.records[0][DIAMETER] += 1  # Preserva estrutura.
    elif case == "numeric_type":  # Muda tipo sem mudar valor.
        view.records[0][DIAMETER] = float(view.records[0][DIAMETER])  # Exercita representação.
    elif case == "vector_type":  # Muda contêiner.
        view.records[0][CENTROID] = tuple(view.records[0][CENTROID])  # Preserva elementos.
    elif case == "schema":  # Muda metadado válido.
        schema["artificial_note"] = "FAKE"  # Altera impressão.
    elif case == "binding":  # Muda vínculos.
        for field in ("snapshot_sha256", "schema_sha256", "manifest_sha256", "partition_sha256"):  # Exercita quatro impressões.
            _reject(lambda: validate_partition(view, replace(receipt, **{field: "0" * 64}), schema), SplitError, "SPL-E010")  # Detecta divergência.
        return  # Encerra cenário.
    elif case == "counts":  # Adultera contagem.
        receipt = replace(receipt, sample_count=11)  # Altera total.
    elif case == "diagnostics":  # Adultera ocorrências.
        receipt = replace(receipt, diagnostics=receipt.diagnostics[:-1])  # Remove ocorrência.
    else:  # Adultera versão.
        receipt = replace(receipt, receipt_version="unknown")  # Rejeita versão.
    _reject(lambda: validate_partition(view, receipt, schema), SplitError, "SPL-E010")  # Confere rejeição.
    _reject(lambda: describe_partition(view, receipt, schema), EDAError, "EDA-E008")  # Confere fronteira EDA.


@pytest.mark.parametrize("case", ["holdout_value", "holdout_warning", "validation_value", "holdout_rejected", "validation_rejected", "unknown", "no_full_origin", "receipt_mismatch"])  # TB8-07.
def test_isolation(tmp_path, prepared, schema, monkeypatch, case):  # Verifica separação informacional artificial.
    curated, result, view, receipt = prepared  # Recupera origem de custódia.
    if case in ("holdout_value", "holdout_warning", "validation_value"):  # Muda somente atributo fora do treino.
        change = {"holdout_value": (4, DIAMETER, 999), "holdout_warning": (4, MALIGNANCY, 1), "validation_value": (2, DIAMETER, 777)}[case]  # Define intervenção.
        other_curated = _make(tmp_path, schema, change=change)[-1]  # Reexecuta cadeia artificial.
        other_result = split_records(other_curated, schema, CONFIG)  # Recalcula atribuição.
        other_view, other_receipt = prepare_partition(other_curated, other_result, schema, "train")  # Seleciona treino.
        assert result.manifest.assignments == other_result.manifest.assignments and view.records == other_view.records  # Mantém conteúdo.
        assert receipt.partition_sha256 == other_receipt.partition_sha256  # Mantém hash local.
        assert receipt.snapshot_sha256 != other_receipt.snapshot_sha256 and receipt.manifest_sha256 != other_receipt.manifest_sha256  # Muda vínculo global.
        assert receipt.diagnostics == other_receipt.diagnostics  # Não incorpora diagnósticos externos.
        assert describe_partition(view, receipt, schema).statistics == describe_partition(other_view, other_receipt, schema).statistics  # Mantém todas as estatísticas.
    elif case in ("holdout_rejected", "validation_rejected"):  # Rejeita partições reservadas.
        name = case.split("_")[0]  # Identifica partição.
        selected, evidence = prepare_partition(curated, result, schema, name)  # Emite em custódia.
        _reject(lambda: describe_partition(selected, evidence, schema), EDAError, "EDA-E007")  # Rejeita antes de cálculo.
    elif case == "unknown":  # Rejeita nome desconhecido.
        _reject(lambda: describe_partition(replace(view, partition="FAKE-SECRET"), receipt, schema), EDAError, "EDA-E007")  # Não divulga nome.
    elif case == "no_full_origin":  # Bloqueia caminhos que exigem origem integral.
        def forbidden(*args, **kwargs):  # Simula operação indisponível.
            raise AssertionError("Acesso integral proibido.")  # Detecta chamada indevida.
        monkeypatch.setattr("lung_nodule_ga.split.validate_split", forbidden)  # Bloqueia auditoria integral.
        monkeypatch.setattr("lung_nodule_ga.eda.curate_records", forbidden)  # Bloqueia revalidação global.
        assert describe_partition(view, receipt, schema).statistics.sample_count == 10  # Usa apenas seleção.
    else:  # Tenta trocar evidência entre partições.
        _, other_receipt = prepare_partition(curated, result, schema, "holdout")  # Obtém evidência distinta.
        _reject(lambda: describe_partition(view, other_receipt, schema), EDAError, "EDA-E008")  # Rejeita troca.


@pytest.mark.parametrize("case", ["repeat", "copy", "immutable_input", "repr", "limit", "flags"])  # TB8-08.
def test_invariants(prepared, schema, monkeypatch, case):  # Confere determinismo e limites.
    curated, result, view, receipt = prepared  # Obtém contexto.
    if case == "repeat":  # Confere determinismo.
        assert prepare_partition(curated, result, schema, "train") == (view, receipt)  # Reproduz evidência.
        assert describe_partition(view, receipt, schema) == describe_partition(view, receipt, schema)  # Reproduz estatísticas.
    elif case == "copy":  # Confere independência.
        original = copy.deepcopy(curated.records)  # Preserva referência.
        view.records[0][CENTROID][0] = 999  # Altera seleção.
        assert curated.records == original  # Não altera origem.
        _reject(lambda: validate_partition(view, receipt, schema), SplitError, "SPL-E010")  # Detecta alteração.
    elif case == "immutable_input":  # Confere ausência de efeitos colaterais.
        original = copy.deepcopy((curated, result, view, receipt, schema))  # Congela referência de teste.
        describe_partition(view, receipt, schema)  # Calcula estatísticas.
        assert (curated, result, view, receipt, schema) == original  # Confere preservação.
    elif case == "repr":  # Confere proteção textual.
        report = describe_partition(view, receipt, schema)  # Obtém relatório.
        for obj in (receipt, view, report):  # Inspeciona contêineres.
            assert all(token not in repr(obj) for token in ("FAKE-", receipt.partition_sha256, "diagnostics", "statistics"))  # Omite conteúdo.
    elif case == "limit":  # Exercita teto sem alocação grande.
        monkeypatch.setattr("lung_nodule_ga.split._MAX_SAMPLES", 9)  # Reduz limite artificialmente.
        _reject(lambda: validate_partition(view, receipt, schema), SplitError, "SPL-E005")  # Não trunca.
        monkeypatch.setattr("lung_nodule_ga.eda._MAX_SAMPLES", 9)  # Reduz limite EDA.
        _reject(lambda: describe_partition(view, receipt, schema), EDAError, "EDA-E004")  # Não trunca.
    else:  # Confere ausência de certificação.
        assert view.access_control_enforced is False and describe_partition(view, receipt, schema).access_control_enforced is False  # Não alega autorização.
        _reject(lambda: validate_partition(replace(view, access_control_enforced=True), receipt, schema), SplitError, "SPL-E010")  # Rejeita promoção.


@pytest.mark.parametrize("case", ["scope", "trust", "diagnostics", "release"])  # TB8-09.
def test_contract(case):  # Confere salvaguardas documentais.
    contract = (DOCS / "CONTRATO_DE_CONSOLIDACAO.md").read_text(encoding="utf-8")  # Lê contrato novo.
    expected = {"scope": ("exclusivamente artificiais", "holdout", "F1"), "trust": ("custódia confiável", "não autentica", "partition_sha256"), "diagnostics": ("ING-W001", "ING-W002", "ING-W003", "sem renumerar"), "release": ("0.1.0.dev0", "47 pendências", "CB8-19", "CB8-20")}[case]  # Define marcadores.
    assert all(token in contract for token in expected)  # Preserva limitações.
