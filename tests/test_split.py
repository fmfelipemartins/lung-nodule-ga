"""Validação de segregação exclusivamente com fixtures artificiais."""  # Delimita B7.5.

import copy  # Exercita independência de contêineres.
import csv  # Serializa apenas fixtures temporárias.
import json  # Lê configuração e schema documentais.
from dataclasses import replace  # Simula inconsistências isoladas.
from pathlib import Path  # Localiza contratos versionados.

import pytest  # Parametriza cenários.

from lung_nodule_ga.curation import curate_records  # Integra B5.
from lung_nodule_ga.eda import EDAError, describe_records  # Verifica limite contratual de B6.
from lung_nodule_ga.expansion import expand_records  # Integra B4.
from lung_nodule_ga.loader import load_records  # Integra B3.
from lung_nodule_ga.provenance import read_schema  # Integra B2.
from lung_nodule_ga.split import PARTITIONS, PartitionView, SplitConfig, SplitError, select_partition, split_records, validate_split  # Importa B7.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Restringe leitura a contratos.
PATIENT = "Patient ID"  # Define agrupador.
MALIGNANCY = "Nodule Malignancy"  # Define atributo ordinal.
DIAMETER = "Nodule Diameter"  # Define medida artificial.
CENTROID = "Nodule Centroid"  # Define vetor artificial.
GROUPS = ("FAKE-A", "FAKE-B", "FAKE-A", "FAKE-C", "FAKE-D", "FAKE-E", "FAKE-F")  # Gera seis grupos fictícios.
COUNTS = (2, 1, 3, 1, 2, 1, 1)  # Gera onze anotações.
CONFIG = SplitConfig(123, (2, 1, 1))  # Configuração exclusivamente artificial.


@pytest.fixture  # Fornece contrato independente.
def schema():  # Não lê dataset.
    return read_schema(DOCS / "schema.json")  # Lê apenas schema.


def _make(tmp_path, schema, groups=GROUPS, counts=COUNTS, *, code_shift=0):  # Constrói FTB7-01 a FTB7-08.
    path = tmp_path / "artificial.csv"  # Restringe I/O à fixture.
    rows = []  # Acumula registros fictícios.
    offset = 0  # Controla posição artificial.
    for number, (patient, size) in enumerate(zip(groups, counts, strict=True), 1):  # Cria registros.
        row = dict(zip(schema["identifiers"], (patient, "FAKE-STUDY", "FAKE-SERIES", "FAKE-NODULE"), strict=True))  # Repete chave nos registros de um paciente.
        for name, spec in schema["annotation_fields"].items():  # Cria listas alinhadas.
            values = []  # Acumula posições.
            for index in range(offset, offset + size):  # Percorre anotações.
                if name == MALIGNANCY:  # Gera níveis e um código inválido.
                    value = (1, 2, 3, 4, 5, 9)[(index + code_shift) % 6]  # Usa ciclo artificial.
                elif spec["type"] == "vector3":  # Gera vetor.
                    value = [index, -index, index + 0.25]  # Não usa coordenadas clínicas.
                elif spec["type"] == "real":  # Gera medida.
                    value = index + 1  # Usa sequência conhecida.
                else:  # Gera código de referência.
                    domain = spec["reference_domain"]  # Lê domínio documental.
                    value = domain[index % len(domain)]  # Alterna códigos válidos.
                values.append(value)  # Preserva posição.
            row[name] = repr(values)  # Serializa lista fictícia.
        rows.append(row)  # Acumula registro.
        offset += size  # Avança posição artificial.
    with path.open("w", encoding="utf-8", newline="") as stream:  # Grava apenas arquivo temporário.
        writer = csv.DictWriter(stream, fieldnames=[*schema["identifiers"], *schema["annotation_fields"]], lineterminator="\n")  # Usa contrato CSV.
        writer.writeheader()  # Grava cabeçalho.
        writer.writerows(rows)  # Grava fixture.
    return curate_records(expand_records(load_records(path, schema), schema), schema)  # Executa B2–B5.


@pytest.fixture  # Fornece entrada integral.
def curated(tmp_path, schema):  # Cria fixture padrão.
    return _make(tmp_path, schema)  # Retorna curadoria artificial.


def _reject(operation, code):  # Confere erro fixo.
    with pytest.raises(SplitError) as caught:  # Exige falha integral.
        operation()  # Executa cenário.
    assert caught.value.code == code  # Confere código.
    return str(caught.value)  # Permite verificar proteção textual.


def _patients(curated, result):  # Reconstrói atribuição por grupo somente nos testes.
    return {row[PATIENT]: result.manifest.assignments[row["source_record_number"]] for row in curated.records}  # Não publica IDs reais.


@pytest.mark.parametrize("case", ["valid", "wrong", "empty", "schema", "report", "records"])  # TB7-01.
def test_input(curated, schema, case):  # Confere entrada e evidências.
    if case == "valid":  # Exercita caminho integral.
        assert split_records(curated, schema, CONFIG).report.sample_count == 11  # Confere total.
    elif case == "wrong":  # Rejeita contrato alternativo.
        _reject(lambda: split_records({}, schema, CONFIG), "SPL-E002")  # Exige CurationResult.
    elif case == "empty":  # Rejeita ausência.
        _reject(lambda: split_records(replace(curated, records=[]), schema, CONFIG), "SPL-E002")  # Não retorna partições vazias.
    elif case == "schema":  # Rejeita domínio alterado.
        schema["annotation_fields"][MALIGNANCY]["reference_domain"].append(6)  # Altera minuta.
        _reject(lambda: split_records(curated, schema, CONFIG), "SPL-E001")  # Preserva cinco níveis.
    elif case == "report":  # Rejeita relatório inconsistente.
        for report in (replace(curated.report, preserved_sample_count=10), replace(curated.report, excluded_count=False), replace(curated.report, affected_sample_count=999), replace(curated.report, diagnostics_reconciled=1)):  # Exercita tipos e impactos.
            _reject(lambda: split_records(replace(curated, report=report), schema, CONFIG), "SPL-E004")  # Não repara relatório.
    else:  # Rejeita alteração de registros.
        curated.records[-1]["annotation_index"] = 2  # Introduz lacuna.
        _reject(lambda: split_records(curated, schema, CONFIG), "SPL-E004")  # Preserva localizador.


@pytest.mark.parametrize("case", ["seed", "weights", "shape", "strategy", "group", "limit"])  # TB7-02.
def test_config(curated, schema, case):  # Confere configuração estrita.
    invalid = {  # Define variações incompatíveis.
        "seed": [replace(CONFIG, seed=value) for value in (True, -1, 2**64, 1.5)],  # Rejeita seeds inválidas.
        "weights": [replace(CONFIG, partition_weights=value) for value in ((True, 1, 1), (0, 1, 1), (-1, 1, 1), (1.0, 1, 1), (1_000_001, 1, 1))],  # Rejeita pesos inválidos.
        "shape": [replace(CONFIG, partition_weights=value) for value in ([2, 1, 1], (1, 1), (1, 1, 1, 1))] + [{}],  # Rejeita formatos.
        "strategy": [replace(CONFIG, strategy="SG03"), replace(CONFIG, config_version="1.0")],  # Rejeita estratégia/versão.
        "group": [replace(CONFIG, group_by="Nodule ID"), replace(CONFIG, group_by="annotation_index")],  # Não divide pacientes.
        "limit": [replace(CONFIG, max_samples=value) for value in (True, 0, 200_001)],  # Rejeita limites.
    }[case]  # Seleciona família.
    for config in invalid:  # Confere todas as variações.
        _reject(lambda: split_records(curated, schema, config), "SPL-E003")  # Não usa fallback.


@pytest.mark.parametrize(("n", "weights", "expected"), [(3, (1, 1, 1), (1, 1, 1)), (4, (1, 1, 1), (2, 1, 1)), (5, (1, 1, 1), (2, 2, 1)), (6, (2, 1, 1), (3, 2, 1)), (10, (6, 2, 2), (6, 2, 2)), (7, (3, 2, 2), (3, 2, 2)), (2, (1, 1, 1), None), (3, (98, 1, 1), None)])  # TB7-03.
def test_quotas(tmp_path, schema, n, weights, expected):  # Confere maiores restos e inviabilidade.
    source = _make(tmp_path, schema, tuple(f"FAKE-{i}" for i in range(n)), (1,) * n)  # Cria grupos unitários.
    config = SplitConfig(123, weights)  # Define pesos artificiais explícitos.
    if expected is None:  # Verifica partição vazia.
        _reject(lambda: split_records(source, schema, config), "SPL-E006")  # Não corrige pesos.
    else:  # Verifica cotas exatas.
        result = split_records(source, schema, config)  # Atribui grupos.
        assert result.manifest.patient_quotas == dict(zip(PARTITIONS, expected, strict=True))  # Confere arredondamento.
        assert tuple(result.report.partitions[name].patient_count for name in PARTITIONS) == expected  # Confere realização.


@pytest.mark.parametrize("case", ["patient", "source", "sample", "repeated", "coverage", "skew", "opaque"])  # TB7-04.
def test_groups(tmp_path, curated, schema, case):  # Verifica invariantes de agrupamento.
    if case == "skew":  # Cria desbalanceamento de cardinalidades.
        curated = _make(tmp_path, schema, ("FAKE-A", "FAKE-B", "FAKE-C"), (1, 2, 7))  # Gera grupos de tamanhos diferentes.
        config = SplitConfig(123, (1, 1, 1))  # Atribui um paciente por conjunto.
    elif case == "opaque":  # Exercita distinção textual.
        curated = _make(tmp_path, schema, ("FAKE-A", " FAKE-A", "FAKE-A "), (1, 1, 1))  # Preserva espaços.
        config = SplitConfig(123, (1, 1, 1))  # Não normaliza.
    else:  # Usa cenário padrão.
        config = CONFIG  # Mantém configuração.
    result = split_records(curated, schema, config)  # Atribui pacientes.
    views = [select_partition(curated, result, schema, name) for name in PARTITIONS]  # Materializa seleções artificiais.
    key = {"patient": lambda row: row[PATIENT], "source": lambda row: row["source_record_number"], "sample": lambda row: (row["source_record_number"], row["annotation_index"])}.get(case)  # Escolhe unidade.
    if key is not None:  # Confere interseções por unidade.
        sets = [{key(row) for row in view.records} for view in views]  # Reconstrói conjuntos.
        assert not (sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2])  # Exige disjunção.
        reported = {"patient": result.report.patient_overlap_counts, "source": result.report.source_overlap_counts, "sample": result.report.sample_overlap_counts}[case]  # Seleciona auditoria.
        assert len(reported) == 3 and not any(reported.values())  # Confere interseções relatadas.
    elif case == "repeated":  # Verifica chaves repetidas entre registros.
        assert result.manifest.assignments[1] == result.manifest.assignments[3]  # Mantém paciente A unido.
        assert curated.report.warning_counts["ING-W003"] == 1  # Não deduplica.
    elif case == "coverage":  # Confere união com multiplicidade.
        union = sorted((row for view in views for row in view.records), key=lambda row: (row["source_record_number"], row["annotation_index"]))  # Restaura ordem global.
        assert union == curated.records and result.report.complete_coverage  # Confere igualdade de conteúdo.
    elif case == "skew":  # Distingue pacientes de anotações.
        assert sorted(len(view.records) for view in views) == [1, 2, 7]  # Não ajusta por tamanho.
        assert all(summary.patient_count == 1 for summary in result.report.partitions.values())  # Confere cotas.
    else:  # Confere strings opacas.
        assert result.report.patient_count == 3 and len(set(_patients(curated, result).values())) == 3  # Não funde IDs.


@pytest.mark.parametrize("case", ["counts", "fractions", "patient_coverage", "absent", "invalid", "totals"])  # TB7-05.
def test_distributions(curated, schema, case):  # Compara relatórios a contagens independentes.
    result = split_records(curated, schema, CONFIG)  # Calcula segregação.
    for name in PARTITIONS:  # Percorre conjuntos.
        rows = select_partition(curated, result, schema, name).records  # Seleciona dados fictícios.
        summary = result.report.partitions[name]  # Obtém relatório protegido.
        codes = set(range(1, 6)) | {row[MALIGNANCY] for row in rows}  # Inclui categorias ausentes.
        counts = {code: sum(row[MALIGNANCY] == code for row in rows) for code in codes}  # Conta níveis independentemente.
        if case == "counts":  # Confere frequências.
            assert summary.malignancy_counts == counts and sum(counts.values()) == len(rows)  # Preserva todos os códigos.
        elif case == "fractions":  # Confere denominadores.
            assert summary.malignancy_fractions == {code: count / len(rows) for code, count in counts.items()}  # Usa todas as anotações.
            assert summary.sample_fraction == len(rows) / 11  # Usa total global.
            assert summary.patient_fraction == len({row[PATIENT] for row in rows}) / 6  # Usa pacientes.
            assert summary.source_record_fraction == len({row["source_record_number"] for row in rows}) / 7  # Usa registros.
        elif case == "patient_coverage":  # Confere cobertura não exclusiva.
            assert summary.malignancy_patient_counts == {code: len({row[PATIENT] for row in rows if row[MALIGNANCY] == code}) for code in codes}  # Conta pacientes distintos por nível.
        elif case == "absent":  # Confere categorias ausentes.
            assert summary.absent_reference_levels == tuple(code for code in range(1, 6) if counts[code] == 0)  # Preserva níveis.
        elif case == "invalid":  # Confere anomalia.
            assert summary.out_of_domain_counts == {code: count for code, count in counts.items() if code not in range(1, 6)}  # Não exclui.
        else:  # Confere unidades distintas.
            assert (summary.patient_count, summary.source_record_count, summary.sample_count) == (len({row[PATIENT] for row in rows}), len({row["source_record_number"] for row in rows}), len(rows))  # Reconcilia partição.
    assert (result.report.patient_count, result.report.source_record_count, result.report.sample_count) == (6, 7, 11)  # Confere origem.


@pytest.mark.parametrize("case", ["valid", "snapshot", "schema", "assignment", "quota", "report", "types", "hash_type"])  # TB7-06.
def test_manifest(curated, schema, case):  # Confere integridade e adulterações.
    result = split_records(curated, schema, CONFIG)  # Cria evidência.
    if case == "valid":  # Verifica manifesto íntegro.
        validate_split(curated, schema, result)  # Recalcula sem modificar.
        assert len(result.manifest.snapshot_sha256) == len(result.manifest.schema_sha256) == 64  # Confere formato.
        assert result.manifest.policy_version == curated.report.policy_version and result.manifest.global_limitations == curated.report.global_limitations  # Vincula curadoria.
    elif case == "snapshot":  # Altera dado sem mudar diagnóstico.
        curated.records[0][DIAMETER] += 1  # Simula modificação estruturalmente válida.
        _reject(lambda: validate_split(curated, schema, result), "SPL-E007")  # Detecta snapshot diferente.
    elif case == "schema":  # Altera metadado permitido.
        schema["artificial_note"] = "FAKE"  # Não muda invariantes B2.
        _reject(lambda: validate_split(curated, schema, result), "SPL-E007")  # Detecta schema diferente.
    elif case == "assignment":  # Adultera atribuição.
        old = result.manifest.assignments[1]  # Obtém partição.
        result.manifest.assignments[1] = next(name for name in PARTITIONS if name != old)  # Move registro de paciente.
        _reject(lambda: validate_split(curated, schema, result), "SPL-E007")  # Detecta divergência.
    elif case == "quota":  # Adultera cotas.
        result.manifest.patient_quotas["train"] += 1  # Altera contagem.
        _reject(lambda: validate_split(curated, schema, result), "SPL-E007")  # Detecta divergência.
    elif case == "report":  # Adultera resumo.
        summary = result.report.partitions["train"]  # Obtém relatório.
        summary.malignancy_counts[1] += 1  # Altera frequência.
        _reject(lambda: validate_split(curated, schema, result), "SPL-E007")  # Recalcula distribuição.
    elif case == "types":  # Confere tipos e cobertura do manifesto.
        for manifest in (replace(result.manifest, assignments={**result.manifest.assignments, 99: "train"}), replace(result.manifest, semantic_alignment_confirmed=0), replace(result.manifest, snapshot_sha256="0" * 64)):  # Simula divergências.
            _reject(lambda: validate_split(curated, schema, replace(result, manifest=manifest)), "SPL-E007")  # Rejeita.
        _reject(lambda: validate_split(curated, schema, replace(result, report=replace(result.report, complete_coverage=1))), "SPL-E007")  # Distingue bool/int.
    else:  # Confere hash sensível a tipos e sinal.
        for name, value_a, value_b in ((DIAMETER, 1, 1.0), (CENTROID, [1, 2, 3], (1, 2, 3)), (DIAMETER, 0.0, -0.0)):  # Exercita representações distintas.
            curated.records[0][name] = value_a  # Define primeira representação.
            first = split_records(curated, schema, CONFIG)  # Imprime snapshot.
            curated.records[0][name] = value_b  # Altera somente representação.
            second = split_records(curated, schema, CONFIG)  # Imprime snapshot.
            assert first.manifest.snapshot_sha256 != second.manifest.snapshot_sha256  # Distingue tipos.
            assert first.manifest.assignments == second.manifest.assignments  # Não usa atributos.


@pytest.mark.parametrize("case", ["train", "validation", "holdout", "unknown", "copy", "binding", "nonconsecutive"])  # TB7-07.
def test_selection(curated, schema, case):  # Confere seleção e vínculos.
    result = split_records(curated, schema, CONFIG)  # Cria manifesto.
    if case in PARTITIONS:  # Exercita cada partição.
        view = select_partition(curated, result, schema, case)  # Seleciona grupo.
        assert type(view) is PartitionView and view.partition == case  # Confere contrato.
        assert view.records == [row for row in curated.records if result.manifest.assignments[row["source_record_number"]] == case]  # Preserva ordem.
    elif case == "unknown":  # Rejeita seleção inválida.
        _reject(lambda: select_partition(curated, result, schema, "FAKE-SECRET"), "SPL-E008")  # Não divulga entrada.
    elif case == "copy":  # Confere independência.
        view = select_partition(curated, result, schema, "train")  # Cria cópia.
        original = copy.deepcopy(curated.records)  # Preserva referência.
        view.records[0][CENTROID][0] = 999  # Muda vetor da seleção.
        view.records[0][DIAMETER] = 999  # Muda medida.
        assert curated.records == original  # Não propaga mutação.
    elif case == "binding":  # Confere vínculo criptográfico.
        views = [select_partition(curated, result, schema, name) for name in PARTITIONS]  # Seleciona conjuntos.
        assert all(view.snapshot_sha256 == result.manifest.snapshot_sha256 and view.schema_sha256 == result.manifest.schema_sha256 for view in views)  # Confere origem.
        assert len({view.manifest_sha256 for view in views}) == 1 and len(views[0].manifest_sha256) == 64  # Vincula mesmo manifesto.
    else:  # Verifica preservação de índices com lacunas.
        name = result.manifest.assignments[1]  # Seleciona paciente de registros 1 e 3.
        view = select_partition(curated, result, schema, name)  # Recupera grupos.
        assert {row["source_record_number"] for row in view.records} == {1, 3, 5, 7}  # Confere lacunas e números originais.
        assert [(row["source_record_number"], row["annotation_index"]) for row in view.records] == [(row["source_record_number"], row["annotation_index"]) for row in curated.records if result.manifest.assignments[row["source_record_number"]] == name]  # Não renumera.


@pytest.mark.parametrize("case", ["repeat", "seed", "order", "attributes", "preserve", "canonical"])  # TB7-08.
def test_determinism(tmp_path, curated, schema, case):  # Confere reprodutibilidade e independência.
    first = split_records(curated, schema, CONFIG)  # Cria referência.
    if case == "repeat":  # Confere repetição.
        assert split_records(curated, schema, CONFIG) == first  # Compara resultado integral.
    elif case == "seed":  # Confere seed explícita.
        other = split_records(curated, schema, replace(CONFIG, seed=124))  # Usa segunda seed artificial.
        assert other.manifest.config.seed == 124 and other.manifest.snapshot_sha256 == first.manifest.snapshot_sha256  # Mantém origem.
        assert other.manifest.patient_quotas == first.manifest.patient_quotas  # Mantém cotas.
        assert _patients(curated, first) == {"FAKE-A": "train", "FAKE-D": "train", "FAKE-F": "train", "FAKE-B": "validation", "FAKE-E": "validation", "FAKE-C": "holdout"}  # Vetor de referência independente para seed 123.
        assert _patients(curated, other) == {"FAKE-D": "train", "FAKE-E": "train", "FAKE-A": "train", "FAKE-C": "validation", "FAKE-F": "validation", "FAKE-B": "holdout"}  # Vetor de referência independente para seed 124.
    elif case == "order":  # Reconstrói ingestão na ordem inversa.
        other_source = _make(tmp_path, schema, GROUPS[::-1], COUNTS[::-1])  # Mantém grupos, muda localizadores.
        other = split_records(other_source, schema, CONFIG)  # Atribui por paciente.
        assert _patients(curated, first) == _patients(other_source, other)  # Independe de encontro.
        assert other.manifest.snapshot_sha256 != first.manifest.snapshot_sha256  # Detecta ordem alterada.
    elif case == "attributes":  # Muda distribuição de malignidade.
        other_source = _make(tmp_path, schema, code_shift=1)  # Altera apenas códigos fictícios.
        other = split_records(other_source, schema, CONFIG)  # Calcula segregação.
        assert other.manifest.assignments == first.manifest.assignments and other.manifest.snapshot_sha256 != first.manifest.snapshot_sha256  # Não seleciona pelo atributo.
    elif case == "preserve":  # Confere entrada e configuração.
        original, original_schema = copy.deepcopy(curated), copy.deepcopy(schema)  # Copia entrada.
        validate_split(curated, schema, first)  # Reaudita.
        select_partition(curated, first, schema, "train")  # Seleciona sem alteração.
        assert curated == original and schema == original_schema and first.manifest.config == CONFIG  # Preserva origem.
    else:  # Confere ordem irrelevante das chaves.
        reordered = dict(reversed(tuple(schema.items())))  # Inverte chaves de topo.
        curated.records[0] = dict(reversed(tuple(curated.records[0].items())))  # Inverte chaves de registro.
        assert split_records(curated, reordered, CONFIG) == first  # Canonicaliza mapas.


@pytest.mark.parametrize("case", ["limit", "empty_group", "bad_value", "repr", "error"])  # TB7-09.
def test_protection(tmp_path, curated, schema, case):  # Confere limites e sigilo textual.
    if case == "limit":  # Exercita limite sem alocação massiva.
        _reject(lambda: split_records(curated, schema, replace(CONFIG, max_samples=10)), "SPL-E005")  # Não trunca.
    elif case == "empty_group":  # Simula um único paciente.
        source = _make(tmp_path, schema, ("FAKE-A",), (5,))  # Gera cinco anotações, um grupo.
        _reject(lambda: split_records(source, schema, CONFIG), "SPL-E006")  # Não divide grupo.
    elif case == "bad_value":  # Insere valor estruturalmente inválido.
        curated.records[0][DIAMETER] = float("inf")  # Simula alteração.
        _reject(lambda: split_records(curated, schema, CONFIG), "SPL-E004")  # Não corrige.
    elif case == "repr":  # Inspeciona representações protegidas.
        result = split_records(curated, schema, CONFIG)  # Cria resultado.
        view = select_partition(curated, result, schema, "train")  # Cria seleção.
        for obj in (result, result.manifest, result.report, result.report.partitions["train"], view):  # Confere contêineres.
            assert all(token not in repr(obj) for token in ("FAKE-", "assignments", "source_record_number", result.manifest.snapshot_sha256, "malignancy_counts"))  # Não expõe conteúdo.
    else:  # Exercita mensagens fixas.
        curated.records[0]["FAKE-SECRET"] = "FAKE-SECRET-VALUE"  # Introduz campo fictício indevido.
        assert "FAKE-SECRET" not in _reject(lambda: split_records(curated, schema, CONFIG), "SPL-E004")  # Protege erro.
        assert "FAKE-SECRET" not in _reject(lambda: select_partition(curated, None, schema, "FAKE-SECRET"), "SPL-E008")  # Protege seleção.


@pytest.mark.parametrize("case", ["configuration", "integration", "holdout", "eda_boundary", "policy"])  # TB7-10.
def test_integration(curated, schema, case):  # Confere cadeia e limites.
    result = split_records(curated, schema, CONFIG)  # Segrega fixture integral.
    if case == "configuration":  # Lê somente exemplo declarativo.
        example = json.loads((DOCS / "configuracao_split_artificial.json").read_text(encoding="utf-8"))  # Recupera configuração artificial.
        assert example.pop("scope") == "artificial" and example.pop("real_data_authorized") is False  # Verifica escopo.
        example["partition_weights"] = tuple(example["partition_weights"])  # Converte representação JSON explicitamente.
        assert SplitConfig(**example) == CONFIG  # Confere todos os campos.
    elif case == "integration":  # Verifica cadeia completa e regressão de EDA integral.
        validate_split(curated, schema, result)  # Reaudita.
        assert describe_records(curated, schema).sample_count == result.report.sample_count == 11  # Integra B6 somente artificial.
        assert sum(len(select_partition(curated, result, schema, name).records) for name in PARTITIONS) == 11  # Preserva cardinalidade.
    elif case == "holdout":  # Confere limites explícitos do isolamento.
        view = select_partition(curated, result, schema, "holdout")  # Seleciona apenas fixture.
        assert not result.report.access_control_enforced and not view.access_control_enforced  # Não alega autorização.
        assert result.report.independent_observations_assumed is False  # Preserva dependência.
    elif case == "eda_boundary":  # Não transforma partição em curadoria integral.
        view = select_partition(curated, result, schema, "validation")  # Obtém subconjunto.
        with pytest.raises(EDAError):  # Exige rejeição no contrato atual.
            describe_records(replace(curated, records=view.records), schema)  # Não renumera nem inventa relatório.
    else:  # Confere salvaguardas documentadas.
        contract = (DOCS / "CONTRATO_DE_SEGREGACAO.md").read_text(encoding="utf-8")  # Lê documento.
        assert all(token in contract for token in ("exploração global histórica", "P007", "DC008", "holdout", "PartitionView", "sem renumerar", "B6.6", "B7.6"))  # Preserva dependências.
