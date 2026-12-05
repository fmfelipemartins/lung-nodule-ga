"""Testes exclusivamente artificiais de EDA e representação candidata."""  # Delimita B6.5.

import ast  # Confere sintaxe do notebook.
import copy  # Verifica preservação e alterações defensivas.
import csv  # Serializa fixtures temporárias.
import json  # Lê somente contratos e notebook versionados.
from dataclasses import replace  # Simula relatórios alterados.
from pathlib import Path  # Localiza arquivos declarativos.

import pytest  # Parametriza cenários.

import lung_nodule_ga.eda as eda  # Importa módulo para controle de limites.
from lung_nodule_ga.curation import curate_records  # Integra B5.
from lung_nodule_ga.eda import EDAError, describe_records, validate_representation  # Importa interfaces públicas.
from lung_nodule_ga.expansion import expand_records  # Integra B4.
from lung_nodule_ga.loader import load_records  # Integra B3.
from lung_nodule_ga.provenance import read_schema  # Integra B2.

ROOT = Path(__file__).resolve().parents[1]  # Localiza checkout de testes.
DOCS = ROOT / "docs" / "dados"  # Restringe leitura aos contratos.
DIAMETER = "Nodule Diameter"  # Nome canônico.
AREA = "Nodule Surface Area"  # Nome canônico.
TEXTURE = "Nodule Texture"  # Nome canônico.
MALIGNANCY = "Nodule Malignancy"  # Nome canônico.
STRUCTURE = "Nodule Internal Structure"  # Nome canônico.
CALCIFICATION = "Nodule Calcification"  # Nome canônico.


@pytest.fixture  # Fornece schema independente.
def schema():  # Não abre dados de pesquisa.
    return read_schema(DOCS / "schema.json")  # Lê contrato.


def _make(tmp_path, schema, counts=(2, 2), overrides=None, repeated=False):  # FTB6-01 a FTB6-06: gera apenas dados fictícios.
    overrides = overrides or {}  # Permite marginais conhecidas.
    path = tmp_path / "artificial.csv"  # Cria arquivo temporário artificial.
    names = [*schema["identifiers"], *schema["annotation_fields"]]  # Deriva cabeçalho.
    rows = []  # Acumula registros.
    offset = 0  # Controla posição global da fixture.
    for number, count in enumerate(counts, 1):  # Cria grupos fictícios.
        nodule = 1 if repeated and number == 2 else number  # Exercita chave repetida.
        row = dict(zip(schema["identifiers"], ("FAKE-A" if number <= 2 else "FAKE-B", "FAKE-STUDY", "FAKE-SERIES", str(nodule)), strict=True))  # Cria IDs inventados.
        for name, spec in schema["annotation_fields"].items():  # Cria listas alinhadas.
            values = []  # Inicia atributo.
            for index in range(offset, offset + count):  # Percorre posições.
                if name in overrides:  # Aplica cenário especificado.
                    value = overrides[name][index]  # Usa valor artificial explícito.
                elif spec["type"] == "vector3":  # Cria vetor.
                    value = [index, -index, index + 0.25]  # Não usa coordenadas reais.
                elif spec["type"] == "real":  # Cria medida.
                    value = index + 1  # Usa sequência conhecida.
                else:  # Cria categoria.
                    domain = spec["reference_domain"]  # Lê domínio documental.
                    value = domain[index % len(domain)]  # Alterna categorias válidas.
                values.append(value)  # Preserva posição.
            row[name] = repr(values)  # Serializa lista artificial.
        rows.append(row)  # Acumula registro lógico.
        offset += count  # Avança posição.
    with path.open("w", encoding="utf-8", newline="") as stream:  # Escreve apenas fixture.
        writer = csv.DictWriter(stream, fieldnames=names, lineterminator="\n")  # Configura serialização.
        writer.writeheader()  # Escreve cabeçalho.
        writer.writerows(rows)  # Escreve registros fictícios.
    return curate_records(expand_records(load_records(path, schema), schema), schema)  # Executa B3–B5.


def _reject(curation, schema, code):  # Verifica interrupção controlada.
    with pytest.raises(EDAError) as caught:  # Não aceita saída parcial.
        describe_records(curation, schema)  # Executa B6.
    assert caught.value.code == code  # Confere erro.
    return str(caught.value)  # Permite conferir proteção.


@pytest.mark.parametrize("case", ["valid", "wrong", "empty", "schema", "count", "impact"])  # TB6-01: entrada e relatório.
def test_input(tmp_path, schema, case):  # Verifica fronteiras.
    source = _make(tmp_path, schema)  # Gera quatro amostras.
    if case == "valid":  # Exercita caminho válido.
        assert describe_records(source, schema).sample_count == 4  # Confere cardinalidade.
    elif case == "wrong":  # Rejeita objeto alternativo.
        _reject({}, schema, "EDA-E002")  # Exige CurationResult.
    elif case == "empty":  # Rejeita entrada vazia.
        _reject(replace(source, records=[]), schema, "EDA-E002")  # Não aceita ausência.
    elif case == "schema":  # Rejeita semântica alterada.
        schema["annotation_fields"][STRUCTURE]["reference_domain"].append(5)  # Simula alteração indevida.
        _reject(source, schema, "EDA-E001")  # Não admite novo domínio.
    elif case == "count":  # Rejeita divergência de contagem.
        _reject(replace(source, report=replace(source.report, preserved_sample_count=3)), schema, "EDA-E003")  # Recalcula relatório.
    else:  # Rejeita divergência de impacto.
        _reject(replace(source, report=replace(source.report, affected_sample_count=True)), schema, "EDA-E003")  # Exige tipo estrito.


@pytest.mark.parametrize(("values", "mean", "median", "q1", "q3", "std"), [([1, 2, 3, 4], 2.5, 2.5, 1.75, 3.25, 1.2909944487358056), ([0, 0, 0, 0], 0, 0, 0, 0, 0), ([-2, 0, 2, 4], 1, 1, -0.5, 2.5, 2.581988897471611), ([1], 1, 1, 1, 1, None), ([1, 3], 2, 2, 1.5, 2.5, 1.4142135623730951), ([4, 1, 3], 8 / 3, 3, 2, 3.5, 1.5275252316519468)])  # TB6-02: valores analíticos.
def test_continuous(tmp_path, schema, values, mean, median, q1, q3, std):  # Confere medidas.
    source = _make(tmp_path, schema, (len(values),), {DIAMETER: values})  # Cria marginal conhecida.
    result = describe_records(source, schema).continuous[DIAMETER]  # Obtém painel.
    assert result["count"] == len(values) and result["minimum"] == min(values) and result["maximum"] == max(values)  # Confere limites.
    assert [result[key] for key in ("mean", "median", "q1", "q3", "iqr")] == pytest.approx([mean, median, q1, q3, q3 - q1])  # Confere interpolação.
    assert result["sample_std"] is None if std is None else result["sample_std"] == pytest.approx(std)  # Confere desvio amostral.
    assert result["zero_count"] == values.count(0) and result["negative_count"] == sum(value < 0 for value in values)  # Preserva anomalias.


@pytest.mark.parametrize(("values", "median", "valid", "modes"), [([1, 2, 4, 5], 2, 4, (1, 2, 4, 5)), ([5, 5, 1], 5, 3, (5,)), ([9, 9, 1, 5], 1, 2, (9,)), ([8, 9], None, 0, (8, 9)), ([3], 3, 1, (3,)), ([1, 2, 3, 4, 5], 3, 5, (1, 2, 3, 4, 5))])  # TB6-03: ordinais.
def test_ordinal(tmp_path, schema, values, median, valid, modes):  # Confere distribuição e mediana discreta.
    source = _make(tmp_path, schema, (len(values),), {MALIGNANCY: values})  # Preserva todos os níveis.
    result = describe_records(source, schema).ordinal[MALIGNANCY]  # Obtém distribuição.
    assert result["ordinal_median"] == median and result["valid_count"] == valid and result["modes"] == modes  # Confere mediana e modas.
    assert result["excluded_count"] == len(values) - valid and sum(result["frequencies"].values()) == len(values)  # Confere denominadores.
    assert sum(result["relative_frequencies"].values()) == pytest.approx(1)  # Inclui inválidos.
    assert result["out_of_domain"] == {v: values.count(v) for v in set(values) if v not in range(1, 6)}  # Distingue códigos.
    assert result["cumulative_relative_frequencies"] == {v: sum(1 <= x <= v for x in values) / valid if valid else None for v in range(1, 6)}  # Confere cada acumulado.


@pytest.mark.parametrize(("name", "values", "invalid", "absent", "modes"), [(STRUCTURE, [1, 1, 4], {}, (2, 3), (1,)), (STRUCTURE, [5, 5, 2], {5: 2}, (1, 3, 4), (5,)), (CALCIFICATION, [5, 5], {}, (1, 2, 3, 4, 6), (5,)), (CALCIFICATION, [1, 6], {}, (2, 3, 4, 5), (1, 6)), (STRUCTURE, [8], {8: 1}, (1, 2, 3, 4), (8,))])  # TB6-04: nominais.
def test_nominal(tmp_path, schema, name, values, invalid, absent, modes):  # Confere natureza nominal.
    result = describe_records(_make(tmp_path, schema, (len(values),), {name: values}), schema).nominal[name]  # Obtém marginal.
    assert result["out_of_domain"] == invalid and result["absent_categories"] == absent and result["modes"] == modes  # Confere categorias.
    assert result["observed_cardinality"] == len(set(values)) and result["frequencies"] == {v: values.count(v) for v in set(values)}  # Confere suporte.
    assert sum(result["relative_frequencies"].values()) == pytest.approx(1)  # Confere frequência total.
    assert not {"mean", "sample_std", "ordinal_median"} & result.keys()  # Não calcula magnitude.


@pytest.mark.parametrize(("counts", "repeated", "patient_hist", "source_hist", "record_hist", "keys"), [((1,), False, {1: 1}, {1: 1}, {1: 1}, 1), ((2, 2), False, {4: 1}, {2: 2}, {2: 1}, 2), ((1, 2, 5), False, {3: 1, 5: 1}, {1: 1, 2: 1, 5: 1}, {1: 1, 2: 1}, 3), ((2, 2), True, {4: 1}, {2: 2}, {2: 1}, 1), ((1, 1, 2), False, {2: 2}, {1: 2, 2: 1}, {1: 1, 2: 1}, 3), ((5, 6, 1), False, {1: 1, 11: 1}, {1: 1, 5: 1, 6: 1}, {1: 1, 2: 1}, 3)])  # TB6-05: agrupamentos.
def test_groups(tmp_path, schema, counts, repeated, patient_hist, source_hist, record_hist, keys):  # Verifica unidades.
    result = describe_records(_make(tmp_path, schema, counts, repeated=repeated), schema)  # Calcula grupos.
    assert result.sample_count == sum(counts) and result.source_record_count == len(counts) and result.distinct_source_key_count == keys  # Distingue entidades.
    assert result.patient_count == sum(patient_hist.values())  # Conta pacientes.
    assert result.group_sizes == {"annotations_per_patient": patient_hist, "annotations_per_source_record": source_hist, "source_records_per_patient": record_hist}  # Confere histogramas.
    assert result.independent_observations_assumed is False  # Não assume independência.


@pytest.mark.parametrize(("x", "y", "rho", "used"), [([1, 2, 3, 4], [1, 2, 3, 4], 1, 4), ([1, 2, 3, 4], [4, 3, 2, 1], -1, 4), ([1, 2, 3, 4], [2, 4, 1, 3], 0, 4), ([1, 1, 2, 3], [1, 2, 2, 3], 5 / 6, 4), ([1, 1, 1, 1], [1, 2, 3, 4], None, 4), ([1, 2, 3, 4], [9, 2, 8, 4], 1, 2)])  # TB6-06: Spearman e contingência.
def test_associations(tmp_path, schema, x, y, rho, used):  # Confere postos e filtros.
    result = describe_records(_make(tmp_path, schema, (4,), {DIAMETER: x, TEXTURE: y, STRUCTURE: [1, 5, 2, 5], CALCIFICATION: [5, 5, 9, 6]}), schema)  # Cria exclusões sobrepostas.
    pair = result.spearman[DIAMETER, TEXTURE]  # Seleciona par conhecido.
    assert pair["rho"] is None if rho is None else pair["rho"] == pytest.approx(rho)  # Distingue indefinido de zero.
    assert pair["used_count"] == used and pair["excluded_count"] == 4 - used and pair["out_of_domain_b"] == 4 - used  # Confere exclusões.
    table = result.contingency[STRUCTURE, CALCIFICATION]  # Obtém contingência nominal.
    assert table["used_count"] == 1 and table["excluded_count"] == 3 and table["out_of_domain_a"] == 2 and table["out_of_domain_b"] == 1  # Confere filtros.
    assert table["table"][1][5] == 1 and sum(sum(row.values()) for row in table["table"].values()) == 1  # Confere célula e total.
    assert len(result.spearman) == 45 and len(result.contingency) == 36  # Confere famílias completas.


@pytest.mark.parametrize("case", ["valid", "genes", "metadata", "malignancy", "nature", "holdout"])  # TB6-07: contrato separado.
def test_representation(schema, case):  # Confere candidato.
    representation = json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))  # Lê apenas JSON declarativo.
    if case == "valid":  # Verifica contrato esperado.
        validate_representation(representation, schema)  # Aceita minuta.
        assert len(representation["candidate_attributes"]) == 11  # Não define quantidade definitiva de genes.
        return  # Encerra cenário válido.
    if case == "genes":  # Simula decisão não autorizada.
        representation["definitive_genes"] = 11  # Promove hipótese.
    elif case == "metadata":  # Simula identificador incluído.
        representation["candidate_attributes"]["Patient ID"] = "nominal"  # Rejeita vazamento.
    elif case == "malignancy":  # Simula perda de nível.
        representation["malignancy_reference_levels"].remove(3)  # Não binariza.
    elif case == "nature":  # Simula interpretação nominal inadequada.
        representation["candidate_attributes"][STRUCTURE] = "continuous"  # Rejeita codificação.
    else:  # Simula vazamento.
        representation["holdout_policy"] = "after-eda"  # Viola proteção.
    with pytest.raises(EDAError, match="EDA-E006"):  # Exige falha controlada.
        validate_representation(representation, schema)  # Não corrige.


@pytest.mark.parametrize("case", ["limit", "nan", "bad-vector", "overflow", "singleton"])  # TB6-08: casos-limite.
def test_limits(tmp_path, schema, monkeypatch, case):  # Confere finitude e limites.
    source = _make(tmp_path, schema, (1,) if case == "singleton" else (2,))  # Cria entrada pequena.
    if case == "limit":  # Exercita limite sem alocação de massa.
        monkeypatch.setattr(eda, "_MAX_SAMPLES", 1)  # Reduz limite exclusivamente no teste.
        _reject(source, schema, "EDA-E004")  # Não trunca.
    elif case == "nan":  # Simula alteração pós-curadoria.
        source.records[0][DIAMETER] = float("nan")  # Insere não finito.
        _reject(source, schema, "EDA-E003")  # Revalida estrutura.
    elif case == "bad-vector":  # Simula dimensão incompatível.
        source.records[0]["Nodule Centroid"] = [1, 2]  # Altera vetor fictício.
        _reject(source, schema, "EDA-E003")  # Não completa vetor.
    elif case == "overflow":  # Simula estatística não representável.
        source.records[0][DIAMETER], source.records[1][DIAMETER] = -1.7e308, 1.7e308  # Ambos finitos, desvio excede float.
        _reject(source, schema, "EDA-E005")  # Não devolve infinito.
    else:  # Caso unitário válido.
        result = describe_records(source, schema)  # Descreve sem inferência.
        assert all(pair["rho"] is None for pair in result.spearman.values())  # Não inventa correlação.
        assert result.centroid == {"count": 1, "dimension": 3, "pooled_coordinates": False, "reference_frame_confirmed": False}  # Não agrega coordenadas.


@pytest.mark.parametrize("case", ["preserve", "repeat", "alias", "privacy", "error"])  # TB6-09: invariantes.
def test_invariants(tmp_path, schema, case):  # Confere preservação e sigilo.
    source = _make(tmp_path, schema, overrides={STRUCTURE: [5, 1, 2, 3]})  # Inclui código fictício sinalizado.
    if case == "preserve":  # Verifica ausência de mutação.
        original, original_schema = copy.deepcopy(source), copy.deepcopy(schema)  # Copia entrada.
        describe_records(source, schema)  # Calcula EDA.
        assert source == original and schema == original_schema  # Preserva tudo.
    elif case == "repeat":  # Verifica determinismo.
        assert describe_records(source, schema) == describe_records(source, schema)  # Compara execuções.
    elif case == "alias":  # Verifica independência das saídas.
        first, second = describe_records(source, schema), describe_records(source, schema)  # Cria relatórios independentes.
        first.warning_counts.clear()  # Altera somente saída.
        first.nominal[STRUCTURE]["frequencies"].clear()  # Altera distribuição.
        assert second.warning_counts == source.report.warning_counts and second.nominal[STRUCTURE]["frequencies"]  # Não propaga mutação.
    elif case == "privacy":  # Verifica ausência de localizadores.
        report = repr(describe_records(source, schema))  # Inspeciona representação textual.
        assert "FAKE-" not in report and "source_record_number" not in report and "annotation_index" not in report  # Não expõe IDs nem posições.
    else:  # Simula erro com marcador privado artificial.
        source.records[0]["SECRET-FAKE-FIELD"] = "SECRET-FAKE-VALUE"  # Insere campo indevido.
        assert "SECRET-FAKE" not in _reject(source, schema, "EDA-E003")  # Não vaza conteúdo.


@pytest.mark.parametrize("case", ["format", "outputs", "syntax", "safeguards", "integration"])  # TB6-10: notebook e integração.
def test_notebook(tmp_path, schema, case):  # Distingue validação de execução Jupyter.
    notebook = json.loads((ROOT / "notebooks" / "01_eda_artificial.ipynb").read_text(encoding="utf-8"))  # Lê notebook versionado.
    cells = notebook["cells"]  # Obtém células.
    code = [cell for cell in cells if cell["cell_type"] == "code"]  # Seleciona código.
    if case == "format":  # Confere estrutura básica.
        assert notebook["nbformat"] == 4 and notebook["nbformat_minor"] == 5 and len({cell["id"] for cell in cells}) == len(cells) and code  # Exige identificadores.
    elif case == "outputs":  # Confere ausência de resultados.
        assert all(cell["execution_count"] is None and cell["outputs"] == [] for cell in code)  # Não versiona execuções.
    elif case == "syntax":  # Confere sintaxe Python.
        for cell in code:  # Percorre células.
            ast.parse("".join(cell["source"]))  # Não exige Jupyter.
    elif case == "safeguards":  # Confere limites documentados.
        content = " ".join("".join(cell["source"]) for cell in cells)  # Reúne texto.
        assert all(word in content for word in ("artificial", "holdout", "P006", "P007", "exploração global histórica"))  # Exige salvaguardas.
    else:  # Exercita integração do código do notebook em Python puro.
        namespace = {}  # Cria contexto isolado.
        for cell in code:  # Executa somente código artificial, não kernel Jupyter.
            exec(compile("".join(cell["source"]), "<notebook-artificial>", "exec"), namespace)  # Verifica módulos e exemplo.
        assert namespace["report"].sample_count == 3 and namespace["report"].patient_count == 2  # Confere cardinalidade conhecida.
