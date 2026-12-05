"""Testes artificiais da curadoria não destrutiva."""  # Delimita B5.5.

import copy  # Confere independência das estruturas.
import csv  # Serializa apenas fixtures.
from collections import Counter  # Constrói relatórios alterados coerentes.
from dataclasses import replace  # Simula alterações isoladas.
from pathlib import Path  # Localiza contratos e diretórios temporários.

import pytest  # Fornece fixtures e parametrização.

from lung_nodule_ga.curation import CurationError, curate_records  # Importa B5.
from lung_nodule_ga.expansion import expand_records  # Integra B4.
from lung_nodule_ga.loader import Diagnostic, load_records  # Integra B3.
from lung_nodule_ga.provenance import fingerprint_file, read_schema  # Integra B2.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Localiza apenas o schema versionado.


@pytest.fixture  # Carrega contrato independente.
def schema() -> dict:  # Não lê o CSV real.
    return read_schema(DOCS / "schema.json")  # Obtém a minuta documental.


def _fixture(tmp_path, schema, counts=(1, 2, 5, 2), *, repeated=True, anomaly=True, variant="normal"):  # Gera FTB5-01 e variações.
    path = tmp_path / "artificial.csv"  # Usa somente diretório temporário.
    names = [*schema["identifiers"], *schema["annotation_fields"]]  # Deriva campos.
    rows = []  # Acumula registros artificiais.
    for number, count in enumerate(counts, 1):  # Gera cardinalidades conhecidas.
        nodule = 3 if repeated and number == 4 else number  # Repete a chave de R3 em R4.
        ids = (" ARTIFICIAL-A " if number <= 2 else "ARTIFICIAL-B", "STUDY-FAKE", "SERIES-FAKE", f"{nodule:04d}")  # Cria identificadores fictícios.
        row = dict(zip(schema["identifiers"], ids, strict=True))  # Preserva strings.
        for ordinal, (name, spec) in enumerate(schema["annotation_fields"].items(), 1):  # Constrói cada atributo.
            values = []  # Inicia lista de anotações.
            for index in range(count):  # Gera posições artificiais.
                marker = 100 * number + 10 * ordinal + index  # Distingue valores sem distribuição clínica.
                if spec["type"] == "vector3":  # Cria centroide.
                    value = [marker, marker + 0.5, -marker]  # Mistura tipos.
                    if variant == "tuple":  # Exercita vetor em tupla.
                        value = tuple(value)  # Preserva representação.
                elif spec["type"] == "real":  # Cria medida.
                    value = marker if index % 2 == 0 else marker + 0.25  # Preserva tipos distintos.
                else:  # Cria categoria.
                    domain = spec["reference_domain"]  # Usa somente domínio documental.
                    value = domain[(number + ordinal + index) % len(domain)]  # Alterna códigos.
                    if name == "Nodule Calcification":  # Exercita código válido 5.
                        value = 5  # Não sinaliza calcificação central.
                    if anomaly and number == 2 and index == 0 and name == "Nodule Internal Structure":  # Introduz anomalia artificial.
                        value = 5  # Preserva código fora do domínio.
                    if variant == "multiple" and number == 3 and index == 0 and name in ("Nodule Texture", "Nodule Margin"):  # Sobrepõe duas ocorrências à mesma posição.
                        value = 9  # Produz códigos fictícios fora do domínio.
                    if variant == "ordinal" and name == "Nodule Malignancy":  # Exercita fronteiras ordinais.
                        value = 1 if index % 2 == 0 else 5  # Mantém cinco níveis possíveis.
                values.append(value)  # Preserva a ordem.
            if variant == "identical" and values:  # Cria coincidência legítima de valores.
                values = [values[0]] * count  # Não remove posições.
            row[name] = repr(values)  # Serializa somente fixture.
        rows.append(row)  # Acumula registro.
    with path.open("w", encoding="utf-8", newline="") as stream:  # Escreve apenas fixture temporária.
        writer = csv.DictWriter(stream, fieldnames=names, lineterminator="\n")  # Usa gramática CSV.
        writer.writeheader()  # Grava cabeçalho.
        writer.writerows(rows)  # Grava dados fictícios.
    return path, expand_records(load_records(path, schema), schema)  # Integra B2–B4.


@pytest.fixture  # Fornece expansão-base.
def expansion(tmp_path, schema):  # Gera dez amostras artificiais.
    return _fixture(tmp_path, schema)[1]  # Entrega somente objeto em memória.


def _reject(expansion, schema, code):  # Confere erro controlado.
    with pytest.raises(CurationError) as caught:  # Exige interrupção.
        curate_records(expansion, schema)  # Não aceita resultado parcial.
    assert caught.value.code == code  # Confere código.
    return caught.value  # Permite testar sigilo.


def _report_with(expansion, diagnostics):  # Constrói alteração coerente nas contagens.
    report = replace(expansion.report, diagnostics=tuple(diagnostics), warning_counts=dict(Counter(item.code for item in diagnostics)))  # Mantém agregação interna.
    return replace(expansion, report=report)  # Não modifica a fixture original.


@pytest.mark.parametrize(("case", "code"), [("valid", None), ("empty", "CUR-E002"), ("missing", "CUR-E003"), ("extra", "CUR-E003"), ("bool", "CUR-E005"), ("wrong-input", "CUR-E002"), ("bad-id", "CUR-E005"), ("nan", "CUR-E005"), ("vector", "CUR-E005"), ("float-code", "CUR-E005"), ("overflow", "CUR-E005"), ("infinite", "CUR-E005")])  # TB5-01: entrada e tipos.
def test_input(expansion, schema, case, code):  # Exercita falhas defensivas.
    if case == "valid":  # Confere caso normal.
        assert len(curate_records(expansion, schema).records) == 10  # Preserva cardinalidade.
        return  # Encerra cenário válido.
    row = expansion.records[-1]  # Altera último registro para verificar falha tardia.
    if case == "empty":  # Remove amostras.
        expansion.records.clear()  # Simula entrada vazia.
    elif case == "missing":  # Remove atributo.
        row.pop("Nodule Diameter")  # Simula campo ausente.
    elif case == "extra":  # Inclui atributo indevido.
        row["ARTIFICIAL-EXTRA"] = 1  # Não aceita campo extra.
    elif case == "bool":  # Insere booleano.
        row["Nodule Diameter"] = True  # Rejeita coerção.
    elif case == "wrong-input":  # Insere objeto incompatível.
        expansion = {}  # Não aceita entrada alternativa.
    elif case == "bad-id":  # Invalida identificador.
        row["Patient ID"] = " "  # Rejeita vazio.
    elif case == "nan":  # Insere NaN.
        row["Nodule Volume"] = float("nan")  # Rejeita não finito.
    elif case == "vector":  # Invalida dimensão.
        row["Nodule Centroid"] = [1, 2]  # Não completa vetor.
    elif case == "float-code":  # Insere categoria float.
        row["Nodule Texture"] = 3.0  # Não converte para inteiro.
    elif case == "overflow":  # Insere magnitude excessiva.
        row["Nodule Diameter"] = 10 ** 400  # Exercita proteção numérica.
    else:  # Insere infinito.
        row["Nodule Volume"] = float("inf")  # Rejeita infinito.
    _reject(expansion, schema, code)  # Confere erro esperado.


@pytest.mark.parametrize("case", ["valid", "invalid", "structure-five", "calcification-five", "ordinal", "multiple"])  # TB5-02: seis comportamentos de domínio.
def test_domains(tmp_path, schema, case):  # Confere domínios específicos.
    _, source = _fixture(tmp_path, schema, anomaly=case not in ("valid", "calcification-five", "ordinal"), variant=case)  # Gera variação.
    result = curate_records(source, schema)  # Reconcilia ocorrências.
    matches = [d for d in result.report.diagnostics if d.code == "ING-W001"]  # Seleciona sinais locais.
    assert result.records == source.records  # Não modifica valores.
    if case in ("valid", "calcification-five", "ordinal"):  # Confere códigos válidos.
        assert not matches  # Não sinaliza código de referência.
        if case == "calcification-five":  # Confere distinção nominal.
            assert all(row["Nodule Calcification"] == 5 for row in result.records)  # Preserva categoria válida.
        if case == "ordinal":  # Confere fronteiras.
            assert {row["Nodule Malignancy"] for row in result.records} == {1, 5}  # Não binariza.
    elif case == "multiple":  # Confere multiplicidade.
        assert len(matches) == 3 and result.report.affected_samples_by_code["ING-W001"] == 2  # Não conta atributos como amostras.
    else:  # Confere anomalia conhecida.
        assert matches == [Diagnostic("ING-W001", 2, "Nodule Internal Structure", 0)]  # Localiza ocorrência.
        assert result.records[1]["Nodule Internal Structure"] == 5  # Preserva código.


@pytest.mark.parametrize("counts", [(1,), (4,), (5,), (1, 5, 6)])  # TB5-03: cardinalidades.
def test_group_sizes(tmp_path, schema, counts):  # Confere sinalização por grupo.
    _, source = _fixture(tmp_path, schema, counts, repeated=False, anomaly=False)  # Gera grupos fictícios.
    result = curate_records(source, schema)  # Preserva todos.
    assert result.report.warning_counts.get("ING-W002", 0) == sum(count > 4 for count in counts)  # Conta grupos, não posições.
    assert result.report.affected_samples_by_code["ING-W002"] == sum(count for count in counts if count > 4)  # Conta amostras associadas.
    assert len(result.records) == sum(counts)  # Não trunca.


@pytest.mark.parametrize("case", ["duplicate-index", "gap", "order", "bool-index", "source-gap", "negative"])  # TB5-03: índices inválidos.
def test_bad_indexes(expansion, schema, case):  # Confere ordem e continuidade.
    if case == "duplicate-index":  # Duplica posição.
        expansion.records[2]["annotation_index"] = 0  # Não deduplica.
    elif case == "gap":  # Cria lacuna.
        expansion.records[2]["annotation_index"] = 2  # Não renumera.
    elif case == "order":  # Inverte registros.
        expansion.records.reverse()  # Não reordena.
    elif case == "bool-index":  # Insere booleano.
        expansion.records[0]["annotation_index"] = False  # Rejeita tipo.
    elif case == "source-gap":  # Cria lacuna de registro.
        expansion.records[-1]["source_record_number"] = 7  # Não renumera.
    else:  # Insere índice negativo.
        expansion.records[0]["annotation_index"] = -1  # Rejeita localizador.
    _reject(expansion, schema, "CUR-E004")  # Confere falha.


@pytest.mark.parametrize("case", ["distinct", "repeated", "expected-repetition", "identical", "inconsistent"])  # TB5-04: chaves e agrupamentos.
def test_keys(tmp_path, schema, case):  # Distingue repetição por origem e posição.
    _, source = _fixture(tmp_path, schema, repeated=case in ("repeated", "identical"), variant=case, anomaly=False)  # Cria cenário.
    if case == "inconsistent":  # Altera identidade intragrupo.
        source.records[2]["Patient ID"] = "ARTIFICIAL-OTHER"  # Simula agrupamento inconsistente.
        _reject(source, schema, "CUR-E004")  # Não aceita alteração.
    else:  # Confere grupos válidos.
        result = curate_records(source, schema)  # Preserva amostras.
        assert result.report.warning_counts.get("ING-W003", 0) == int(case in ("repeated", "identical"))  # Não multiplica pela cardinalidade.
        assert len(result.records) == 10  # Não elimina coincidências.
        if case == "identical":  # Confere valores coincidentes.
            assert result.records[1]["Nodule Diameter"] == result.records[2]["Nodule Diameter"]  # Preserva posições distintas.


@pytest.mark.parametrize("case", ["match", "absent", "extra", "duplicate", "wrong-location", "stale-value", "stale-group", "reordered", "bool-localizer", "unknown-code", "bad-attribute"])  # TB5-05: reconciliação independente.
def test_reconciliation(expansion, schema, case):  # Confere multiconjunto de ocorrências.
    diagnostics = list(expansion.report.diagnostics)  # Copia evidências.
    if case == "match":  # Confere correspondência.
        assert curate_records(expansion, schema).report.diagnostics_reconciled  # Confirma igualdade.
        return  # Encerra cenário.
    if case == "reordered":  # Reordena diagnósticos sem alterar multiplicidade.
        source = _report_with(expansion, list(reversed(diagnostics)))  # Muda ordem declarada.
        assert curate_records(source, schema).report.diagnostics == source.report.diagnostics  # Preserva ordem recebida.
        return  # Encerra cenário válido.
    if case == "absent":  # Remove ocorrência existente.
        diagnostics.pop(0)  # Mantém contagens coerentes depois.
    elif case == "extra":  # Acrescenta ocorrência falsa mas bem localizada.
        diagnostics.append(Diagnostic("ING-W001", 1, "Nodule Texture", 0))  # Simula falso positivo.
    elif case == "duplicate":  # Duplica ocorrência.
        diagnostics.append(diagnostics[0])  # Testa multiplicidade.
    elif case == "wrong-location":  # Muda localizador válido.
        diagnostics[0] = Diagnostic("ING-W001", 2, "Nodule Internal Structure", 1)  # Desloca sinal.
    elif case == "stale-value":  # Altera valor mantendo relatório anterior.
        expansion.records[1]["Nodule Internal Structure"] = 1  # Remove anomalia artificial.
    elif case == "stale-group":  # Elimina repetição sem alterar estrutura.
        for row in expansion.records[-2:]:  # Altera ambos os IDs do grupo R4.
            row["Nodule ID"] = "9999"  # Mantém estabilidade intragrupo.
    elif case == "bool-localizer":  # Insere posição booleana.
        diagnostics[0] = Diagnostic("ING-W001", 2, "Nodule Internal Structure", False)  # Não aceita equivalência com zero.
    elif case == "unknown-code":  # Insere código desconhecido.
        diagnostics[0] = Diagnostic("ARTIFICIAL-SECRET", 2)  # Não divulga texto.
    else:  # Insere atributo desconhecido.
        diagnostics[0] = Diagnostic("ING-W001", 2, "ARTIFICIAL-SECRET", 0)  # Não expõe campo.
    _reject(_report_with(expansion, diagnostics), schema, "CUR-E007")  # Não substitui diagnóstico.


@pytest.mark.parametrize("case", ["units", "alignment", "scales", "semantic-confirmed", "geometry-confirmed"])  # TB5-06: limitações.
def test_limitations(expansion, schema, case):  # Mantém incertezas globais.
    if case in ("units", "alignment", "scales"):  # Confere sinal global.
        expected = {"units": "ING-W004", "alignment": "ING-W005", "scales": "ING-W006"}[case]  # Seleciona código.
        result = curate_records(expansion, schema)  # Reconcilia.
        assert expected in result.report.global_limitations and expected not in result.report.warning_counts  # Não multiplica limitação por amostra.
    else:  # Simula confirmação indevida.
        changes = {"semantic_alignment_confirmed": True} if case == "semantic-confirmed" else {"geometry_units_confirmed": True}  # Escolhe flag.
        _reject(replace(expansion, report=replace(expansion.report, **changes)), schema, "CUR-E006")  # Não promove evidência.


@pytest.mark.parametrize("case", ["immutability", "independent", "types", "order", "determinism", "shared-vector", "report-copy"])  # TB5-07: preservação.
def test_preservation(tmp_path, schema, expansion, case):  # Confere cópias independentes.
    if case == "types":  # Gera centroide em tupla.
        _, expansion = _fixture(tmp_path, schema, variant="tuple")  # Produz representação alternativa.
    if case == "shared-vector":  # Simula contêiner compartilhado.
        expansion.records[2]["Nodule Centroid"] = expansion.records[1]["Nodule Centroid"]  # Cria alias artificial.
    before = copy.deepcopy(expansion)  # Guarda estado completo.
    result = curate_records(expansion, schema)  # Curadoria sem intervenção.
    assert expansion == before and result.records == before.records  # Confere igualdade.
    if case == "independent":  # Modifica vetor de saída.
        result.records[0]["Nodule Centroid"][0] = -999  # Não modifica fonte.
        assert expansion == before  # Fonte intacta.
        expansion.records[1]["Nodule Centroid"][0] = -888  # Modifica entrada depois.
        assert result.records[1]["Nodule Centroid"] == before.records[1]["Nodule Centroid"]  # Saída intacta.
    elif case == "types":  # Confere tipos de todos os campos.
        assert all(type(row[name]) is type(original[name]) for row, original in zip(result.records, before.records, strict=True) for name in row)  # Não coerção.
        assert all(type(row["Nodule Centroid"]) is tuple and tuple(map(type, row["Nodule Centroid"])) == (int, float, int) for row in result.records)  # Preserva componentes.
    elif case == "order":  # Confere ordem e localizadores.
        assert [(row["source_record_number"], row["annotation_index"]) for row in result.records] == [(1, 0), (2, 0), (2, 1), (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (4, 0), (4, 1)]  # Confere posições.
    elif case == "determinism":  # Repete operação.
        assert result == curate_records(expansion, schema)  # Não usa aleatoriedade.
    elif case == "shared-vector":  # Confere separação entre amostras.
        assert result.records[1]["Nodule Centroid"] is not result.records[2]["Nodule Centroid"]  # Copia cada vetor.
    elif case == "report-copy":  # Modifica contagens de saída.
        result.report.warning_counts.clear()  # Simula alteração posterior.
        assert expansion.report.warning_counts == before.report.warning_counts  # Não compartilha dicionário.
    else:  # Confere contêineres.
        assert result.records is not expansion.records and all(row is not original for row, original in zip(result.records, expansion.records, strict=True))  # Saída independente.


@pytest.mark.parametrize("case", ["input", "output", "occurrences", "affected", "interventions", "overlap", "clean"])  # TB5-08: contagens.
def test_counts(tmp_path, schema, expansion, case):  # Confere unidades de contabilização.
    if case == "overlap":  # Cria ocorrências sobrepostas.
        _, expansion = _fixture(tmp_path, schema, variant="multiple")  # Duas ocorrências adicionais no grupo grande.
    if case == "clean":  # Cria entrada sem ocorrências.
        _, expansion = _fixture(tmp_path, schema, (1, 2), repeated=False, anomaly=False)  # Gera grupos pequenos.
    report = curate_records(expansion, schema).report  # Obtém relatório.
    if case == "input":  # Confere entrada.
        assert (report.source_record_count, report.input_sample_count) == (4, 10)  # Distingue unidades.
    elif case == "output":  # Confere saída.
        assert (report.preserved_sample_count, report.field_count) == (10, 19)  # Mantém estrutura.
    elif case == "occurrences":  # Confere contagens herdadas.
        assert report.warning_counts == {"ING-W001": 1, "ING-W002": 1, "ING-W003": 1}  # Uma ocorrência por categoria.
    elif case == "affected":  # Confere amostras associadas.
        assert report.affected_source_records_by_code == {"ING-W001": 1, "ING-W002": 1, "ING-W003": 1}  # Conta registros distintos.
        assert report.affected_samples_by_code == {"ING-W001": 1, "ING-W002": 5, "ING-W003": 2}  # Conta amostras por código.
        assert (report.affected_source_record_count, report.affected_sample_count) == (3, 8)  # Une impactos.
    elif case == "interventions":  # Confere política.
        assert report.policy_version == "preserve-only-v0.1" and (report.excluded_count, report.corrected_count, report.imputed_count) == (0, 0, 0)  # Não altera dados.
    elif case == "overlap":  # Confere união sem soma indevida.
        assert report.warning_counts["ING-W001"] == 3 and report.affected_samples_by_code["ING-W001"] == 2  # Duas posições distintas.
        assert (report.affected_source_record_count, report.affected_sample_count) == (3, 8)  # Não duplica grupo grande.
    else:  # Confere ausência de sinais.
        assert report.warning_counts == {} and report.affected_sample_count == report.affected_source_record_count == 0  # Não inventa ocorrências.


@pytest.mark.parametrize("case", ["limit", "schema", "collision", "controlled", "no-partial", "record-count", "sample-count", "field-count", "schema-version", "warning-counts", "count-bool", "global-missing"])  # TB5-09: controles.
def test_controls(expansion, schema, case, monkeypatch):  # Exercita rejeições e fronteiras.
    if case == "limit":  # Simula fronteira com baixo custo.
        monkeypatch.setattr("lung_nodule_ga.curation._MAX_SAMPLES", 10)  # Testa exatamente o limite.
        assert len(curate_records(expansion, schema).records) == 10  # Aceita igualdade.
        monkeypatch.setattr("lung_nodule_ga.curation._MAX_SAMPLES", 9)  # Simula excesso.
        _reject(expansion, schema, "CUR-E008")  # Rejeita sem truncar.
    elif case == "schema":  # Altera versão.
        schema["schema_version"] = "wrong"  # Simula contrato incompatível.
        _reject(expansion, schema, "CUR-E001")  # Não promove revisão.
    elif case == "collision":  # Simula colisão.
        schema["identifiers"]["annotation_index"] = schema["identifiers"].pop("Patient ID")  # Mantém cardinalidade mas colide.
        _reject(expansion, schema, "CUR-E001")  # Não sobrescreve localizador.
    elif case == "controlled":  # Confere sigilo.
        expansion.records[-1]["ARTIFICIAL-SECRET"] = "ARTIFICIAL-SECRET"  # Insere conteúdo inválido.
        error = _reject(expansion, schema, "CUR-E003")  # Obtém erro.
        assert "ARTIFICIAL" not in str(error)  # Não divulga conteúdo.
    elif case == "no-partial":  # Simula erro no último registro.
        expansion.records[-1]["Nodule Volume"] = None  # Invalida tipo.
        before = copy.deepcopy(expansion)  # Guarda entrada inválida.
        _reject(expansion, schema, "CUR-E005")  # Exige interrupção.
        assert expansion == before  # Não modifica parcialmente a entrada.
    else:  # Simula relatório internamente inválido.
        changes = {"record-count": {"source_record_count": 5}, "sample-count": {"expanded_record_count": 9}, "field-count": {"field_count": 18}, "schema-version": {"schema_version": "wrong"}, "warning-counts": {"warning_counts": {}}, "count-bool": {"warning_counts": {"ING-W001": True, "ING-W002": 1, "ING-W003": 1}}, "global-missing": {"global_limitations": ()}}  # Define inconsistências.
        _reject(replace(expansion, report=replace(expansion.report, **changes[case])), schema, "CUR-E006")  # Rejeita relatório.


@pytest.mark.parametrize("case", ["integration", "bytes", "sigil", "no-write"])  # TB5-10: integração e proteção.
def test_integration(tmp_path, schema, case, capsys):  # Confere pipeline completa.
    path, source = _fixture(tmp_path, schema)  # Cria somente CSV fictício.
    before = fingerprint_file(path)  # Guarda identidade artificial.
    result = curate_records(source, schema)  # Integra B2–B5.
    if case == "integration":  # Confere resultado integral.
        assert len(result.records) == 10 and result.report.diagnostics_reconciled  # Valida pipeline.
    elif case == "bytes":  # Confere arquivo artificial.
        assert fingerprint_file(path) == before  # Preserva bytes.
    elif case == "sigil":  # Confere representação.
        assert "ARTIFICIAL" not in repr(result) and "Diagnostic(" not in repr(result.report)  # Omite dados e localizadores.
    else:  # Confere ausência de escrita adicional.
        assert sorted(p.name for p in tmp_path.iterdir()) == ["artificial.csv"]  # Não produz artefatos.
    captured = capsys.readouterr()  # Obtém emissões automáticas.
    assert captured.out == captured.err == ""  # Não imprime amostras.
