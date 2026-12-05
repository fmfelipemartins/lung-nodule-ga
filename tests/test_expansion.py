"""Testes exclusivamente artificiais da expansão preliminar."""  # Delimita B4.5.

import copy  # Confere independência de contêineres.
import csv  # Serializa a fixture artificial.
from dataclasses import replace  # Simula inconsistências controladas.
from pathlib import Path  # Localiza o schema e a área temporária.

import pytest  # Fornece parametrização e fixtures.

from lung_nodule_ga.expansion import ExpansionError, ExpansionLimits, expand_records  # Importa B4.
from lung_nodule_ga.loader import Diagnostic, IngestionError, load_records  # Reutiliza B3.
from lung_nodule_ga.provenance import fingerprint_file, read_schema  # Reutiliza B2.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Localiza somente o contrato versionado.


@pytest.fixture  # Fornece contrato independente.
def schema() -> dict:  # Não abre o dataset.
    return read_schema(DOCS / "schema.json")  # Lê apenas o schema.


def _fixture(tmp_path, schema, counts=(1, 2, 5), *, variant="normal"):  # Produz FTB4-01 e variações artificiais.
    path = tmp_path / "artificial.csv"  # Usa somente diretório temporário.
    names = [*schema["identifiers"], *schema["annotation_fields"]]  # Obtém a ordem declarada.
    rows = []  # Acumula registros fictícios.
    for number, count in enumerate(counts, start=1):  # Gera cardinalidades explícitas.
        identifiers = (" ARTIFICIAL-A " if number <= 2 else "ARTIFICIAL-B", "STUDY-FAKE", "SERIES-FAKE", f"{number:04d}")  # Preserva espaços e zeros fictícios.
        if variant == "duplicate-key":  # Simula repetição da chave composta.
            identifiers = ("ARTIFICIAL-A", "STUDY-FAKE", "SERIES-FAKE", "0001")  # Não usa identificadores reais.
        row = dict(zip(schema["identifiers"], identifiers, strict=True))  # Constrói os quatro IDs.
        for ordinal, (name, definition) in enumerate(schema["annotation_fields"].items(), start=1):  # Distingue campos e posições.
            values = []  # Produz uma lista externa por campo.
            for index in range(count):  # Gera valores independentes da distribuição real.
                marker = 100 * number + 10 * ordinal + index  # Identifica campo e posição artificialmente.
                if definition["type"] == "vector3":  # Trata geometria.
                    value = [marker, marker + 0.25, -marker]  # Mistura inteiros e floats.
                    if variant == "tuple":  # Exercita vetor interno em tupla.
                        value = tuple(value)  # Preserva representação alternativa.
                elif definition["type"] == "real":  # Trata medidas.
                    value = marker if index % 2 == 0 else marker + 0.5  # Distingue tipos interpretados.
                else:  # Trata códigos.
                    domain = definition["reference_domain"]  # Usa domínio documental.
                    value = domain[(number + ordinal + index) % len(domain)]  # Alterna por campo e posição.
                    if variant == "anomaly" and name == "Nodule Internal Structure" and index == 0:  # Introduz código artificial fora do domínio.
                        value = 5  # Não deriva ocorrência clínica.
                values.append(value)  # Preserva ordem.
            if variant == "identical" and values:  # Simula coincidência de anotações.
                values = [values[0]] * count  # Mantém todas as posições.
            row[name] = repr(values)  # Serializa apenas valores fictícios.
        rows.append(row)  # Acumula o registro artificial.
    with path.open("w", encoding="utf-8", newline="") as stream:  # Cria entrada temporária.
        writer = csv.DictWriter(stream, fieldnames=names, lineterminator="\n")  # Gera cabeçalho completo.
        writer.writeheader()  # Registra campos.
        writer.writerows(rows)  # Grava somente fixtures.
    return path, load_records(path, schema)  # Integra ingestão de B3.


@pytest.fixture  # Fornece a fixture-base.
def ingestion(tmp_path, schema):  # Produz três registros e oito anotações.
    return _fixture(tmp_path, schema)[1]  # Devolve apenas o objeto em memória.


def _reject(ingestion, schema, code, limits=None):  # Confere falha controlada.
    with pytest.raises(ExpansionError) as caught:  # Exige interrupção.
        expand_records(ingestion, schema, limits)  # Não admite resultado parcial.
    assert caught.value.code == code  # Verifica o diagnóstico.
    return caught.value  # Permite conferir sigilo.


@pytest.mark.parametrize("counts", [(1,), (1, 2), (1, 2, 5), (8, 1)], ids=["single", "mixed", "base", "over-four"])  # TB4-01: quatro cenários.
def test_cardinality(tmp_path, schema, counts):  # Confere a soma, não produto cartesiano.
    _, source = _fixture(tmp_path, schema, counts)  # Produz cardinalidade conhecida.
    result = expand_records(source, schema)  # Expande por posição.
    assert len(result.records) == result.report.expanded_record_count == sum(counts)  # Confere total.
    assert result.report.source_record_count == len(counts) and result.report.field_count == 19  # Confere relatório.
    assert [row["source_record_number"] for row in result.records] == [n for n, count in enumerate(counts, 1) for _ in range(count)]  # Confere ordem.


@pytest.mark.parametrize("group", ["all", "geometry", "continuous", "ordinal", "nominal"])  # TB4-02: cinco cenários.
def test_position(ingestion, schema, group):  # Confere os treze campos por posição.
    result = expand_records(ingestion, schema)  # Produz saída.
    names = [name for name, definition in schema["annotation_fields"].items() if group == "all" or definition["nature"] == ("geometric" if group == "geometry" else group)]  # Seleciona família.
    assert names  # Impede verificação vacuamente verdadeira.
    for row in result.records:  # Confere cada amostra.
        source = ingestion.records[row["source_record_number"] - 1]  # Localiza registro de origem.
        for name in names:  # Confere atributos aplicáveis.
            expected = source[name][row["annotation_index"]]  # Obtém a posição exata.
            assert row[name] == expected and type(row[name]) is type(expected)  # Não admite troca ou coerção.


@pytest.mark.parametrize("case", ["ids", "keys", "index", "groups", "duplicate-key"])  # TB4-03: cinco cenários.
def test_traceability(tmp_path, schema, ingestion, case):  # Confere vínculos e localizadores.
    if case == "duplicate-key":  # Usa chaves de origem coincidentes.
        _, ingestion = _fixture(tmp_path, schema, variant=case)  # Cria repetição artificial.
    result = expand_records(ingestion, schema)  # Expande integralmente.
    rows = result.records  # Obtém saída.
    if case == "ids":  # Verifica preservação textual.
        assert all(all(row[name] == ingestion.records[row["source_record_number"] - 1][name] for name in schema["identifiers"]) for row in rows)  # Confere todos os IDs.
        assert rows[0]["Patient ID"] == " ARTIFICIAL-A " and rows[0]["Nodule ID"] == "0001"  # Confere espaços e zeros.
    elif case == "keys":  # Verifica unicidade técnica.
        assert len({(row["source_record_number"], row["annotation_index"]) for row in rows}) == 8  # Preserva posições.
        assert all(set(row) == {*schema["identifiers"], *schema["annotation_fields"], "source_record_number", "annotation_index"} for row in rows)  # Exige exatamente 19 campos.
    elif case == "index":  # Verifica reinício por registro.
        assert [row["annotation_index"] for row in rows] == [0, 0, 1, 0, 1, 2, 3, 4]  # Confere ordem.
    elif case == "groups":  # Verifica agrupamento de paciente.
        assert [row["Patient ID"] for row in rows] == [" ARTIFICIAL-A "] * 3 + ["ARTIFICIAL-B"] * 5  # Mantém dependência.
    else:  # Verifica chave composta repetida.
        assert len(rows) == 8 and len({tuple(row[name] for name in schema["identifiers"]) for row in rows}) == 1  # Não deduplica.
        assert len({(row["source_record_number"], row["annotation_index"]) for row in rows}) == 8  # Distingue posições.


@pytest.mark.parametrize("case", ["list", "tuple", "scalar", "categories"])  # TB4-04: quatro cenários.
def test_types(tmp_path, schema, case):  # Confere representação interpretada.
    _, source = _fixture(tmp_path, schema, variant="tuple" if case == "tuple" else "normal")  # Seleciona vetor.
    rows = expand_records(source, schema).records  # Expande.
    if case in ("list", "tuple"):  # Confere representação interna.
        expected = tuple if case == "tuple" else list  # Seleciona tipo esperado.
        assert all(type(row["Nodule Centroid"]) is expected and len(row["Nodule Centroid"]) == 3 for row in rows)  # Preserva vetores.
        assert all(tuple(map(type, row["Nodule Centroid"])) == (int, float, int) for row in rows)  # Confere componentes.
    elif case == "scalar":  # Confere medidas sem conversão.
        assert {type(row["Nodule Diameter"]) for row in rows} == {int, float}  # Mantém ambos os tipos.
    else:  # Confere códigos.
        assert all(type(row[name]) is int for row in rows for name, spec in schema["annotation_fields"].items() if spec["type"] == "integer")  # Não promove categoria a float.


@pytest.mark.parametrize("case", ["identical", "anomaly", "over-four", "duplicate-key", "global"])  # TB4-05: cinco cenários.
def test_diagnostics(tmp_path, schema, case):  # Preserva anomalias e sinais.
    _, source = _fixture(tmp_path, schema, variant=case)  # Gera variação fictícia.
    result = expand_records(source, schema)  # Expande sem curadoria.
    assert result.report.warning_counts == source.report.warning_counts and result.report.diagnostics == source.report.diagnostics  # Não multiplica sinais.
    if case == "identical":  # Verifica coincidências.
        assert len(result.records) == 8 and result.records[-1]["Nodule Diameter"] == result.records[-2]["Nodule Diameter"]  # Mantém ambas as amostras.
    elif case == "anomaly":  # Verifica domínio.
        assert result.report.warning_counts["ING-W001"] == 3 and sum(row["Nodule Internal Structure"] == 5 for row in result.records) == 3  # Preserva código fora do domínio.
    elif case == "over-four":  # Verifica tamanho do agrupamento.
        assert result.report.warning_counts["ING-W002"] == 1 and len(result.records) == 8  # Não corta quatro.
    elif case == "duplicate-key":  # Verifica duplicidade.
        assert result.report.warning_counts["ING-W003"] == 2  # Mantém ocorrência por registro.
    else:  # Verifica limitações.
        assert result.report.global_limitations == source.report.global_limitations and not result.report.semantic_alignment_confirmed and not result.report.geometry_units_confirmed  # Não promove lacunas.


@pytest.mark.parametrize(("case", "code"), [("missing", "EXP-E003"), ("extra", "EXP-E003"), ("duplicate", "EXP-E004"), ("empty-list", "EXP-E005"), ("mismatch", "EXP-E005"), ("boolean", "EXP-E006"), ("float-category", "EXP-E006"), ("nan", "EXP-E006"), ("vector", "EXP-E006"), ("bad-id", "EXP-E006"), ("position-bool", "EXP-E004"), ("order", "EXP-E004"), ("tuple-outer", "EXP-E005"), ("empty-input", "EXP-E002"), ("wrong-input", "EXP-E002"), ("infinite", "EXP-E006"), ("overflow", "EXP-E006")])  # TB4-06: estruturas e tipos inválidos.
def test_invalid_structure(ingestion, schema, case, code):  # Simula mutações após B3.
    row = ingestion.records[1]  # Usa segundo registro para exercitar falha após uma origem válida.
    if case == "missing":  # Remove campo.
        row.pop("Nodule Diameter")  # Simula omissão.
    elif case == "extra":  # Adiciona campo.
        row["ARTIFICIAL-EXTRA"] = 1  # Simula chave desconhecida.
    elif case == "duplicate":  # Duplica posição.
        row["source_record_number"] = 1  # Não renumera.
    elif case == "empty-list":  # Remove anotações.
        row["Nodule Diameter"] = []  # Simula cardinalidade zero.
    elif case == "mismatch":  # Desalinha comprimentos.
        row["Nodule Diameter"].pop()  # Não trunca os demais campos.
    elif case == "boolean":  # Insere booleano.
        row["Nodule Diameter"][0] = True  # Não aceita bool como int.
    elif case == "float-category":  # Insere código real.
        row["Nodule Texture"][0] = 3.0  # Não converte categoria.
    elif case == "nan":  # Insere medida não finita.
        row["Nodule Diameter"][0] = float("nan")  # Rejeita NaN.
    elif case == "vector":  # Remove componente.
        row["Nodule Centroid"][0].pop()  # Não completa vetor.
    elif case == "bad-id":  # Invalida ID.
        row["Patient ID"] = " "  # Rejeita vazio.
    elif case == "position-bool":  # Invalida localizador.
        row["source_record_number"] = True  # Rejeita booleano.
    elif case == "order":  # Troca registros.
        ingestion.records.reverse()  # Não ordena silenciosamente.
    elif case == "tuple-outer":  # Invalida lista externa.
        row["Nodule Diameter"] = tuple(row["Nodule Diameter"])  # Rejeita estrutura divergente.
    elif case == "empty-input":  # Remove todos os registros.
        ingestion.records.clear()  # Não aceita entrada vazia.
    elif case == "wrong-input":  # Usa outro tipo.
        ingestion = {}  # Rejeita objeto incompatível.
    elif case == "infinite":  # Insere infinito.
        row["Nodule Diameter"][0] = float("inf")  # Rejeita representação.
    else:  # Insere inteiro excessivo.
        row["Nodule Diameter"][0] = 10 ** 400  # Exercita OverflowError.
    _reject(ingestion, schema, code)  # Exige diagnóstico controlado.


@pytest.mark.parametrize("case", ["record-count", "field-count", "annotation-count", "schema-version", "warning-counts", "diagnostic-index", "diagnostic-record", "global", "confirmed", "diagnostic-type", "count-bool"])  # TB4-07: consistência do relatório.
def test_report(ingestion, schema, case):  # Simula relatório alterado.
    changes = {"record-count": {"record_count": 4}, "field-count": {"field_count": 18}, "annotation-count": {"candidate_annotation_count": 7}, "schema-version": {"schema_version": "wrong"}, "warning-counts": {"warning_counts": {}}, "diagnostic-index": {"diagnostics": (Diagnostic("ING-W001", 1, "Nodule Texture", 10),)}, "diagnostic-record": {"diagnostics": (Diagnostic("ING-W002", 99),)}, "global": {"global_limitations": ()}, "confirmed": {"semantic_alignment_confirmed": True}, "diagnostic-type": {"diagnostics": ("ARTIFICIAL-SECRET",)}, "count-bool": {"record_count": True}}  # Define inconsistências.
    source = replace(ingestion, report=replace(ingestion.report, **changes[case]))  # Preserva a fixture original.
    _reject(source, schema, "EXP-E007")  # Não corrige metadados.


@pytest.mark.parametrize("limit", [0, -1, True, 1.0, 200_001])  # TB4-08: limites inválidos.
def test_invalid_limit(limit):  # Confere configuração defensiva.
    with pytest.raises(ExpansionError) as caught:  # Exige rejeição.
        ExpansionLimits(limit)  # Não ajusta configuração.
    assert caught.value.code == "EXP-E008"  # Confere código.


@pytest.mark.parametrize("case", ["exact", "exceeded", "default", "wrong-type", "ceiling"])  # TB4-08: fronteiras e padrão.
def test_limits(ingestion, schema, case):  # Não aloca volumes grandes.
    if case == "exceeded":  # Exercita limite menor que saída.
        _reject(ingestion, schema, "EXP-E008", ExpansionLimits(7))  # Rejeita integralmente.
    elif case == "wrong-type":  # Exercita configuração incorreta.
        _reject(ingestion, schema, "EXP-E008", {})  # Não normaliza.
    else:  # Exercita valores aceitos.
        limits = {"exact": ExpansionLimits(8), "default": None, "ceiling": ExpansionLimits(200_000)}[case]  # Seleciona configuração.
        assert len(expand_records(ingestion, schema, limits).records) == 8  # Preserva cardinalidade.
        assert ExpansionLimits().max_expanded_records == 100_000  # Confere padrão.


@pytest.mark.parametrize("case", ["source", "output", "determinism", "reversible", "report"])  # TB4-09: cinco cenários.
def test_preservation(ingestion, schema, case):  # Confere independência e reconstrução.
    original = copy.deepcopy(ingestion)  # Guarda estado interpretado.
    result = expand_records(ingestion, schema)  # Produz saída.
    assert ingestion == original  # Confere entrada imutável durante operação.
    if case == "source":  # Muda fonte após expansão.
        ingestion.records[0]["Nodule Centroid"][0][0] = -999  # Simula mutação posterior.
        assert result.records[0]["Nodule Centroid"] == original.records[0]["Nodule Centroid"][0]  # Saída independente.
    elif case == "output":  # Muda saída.
        result.records[0]["Nodule Centroid"][0] = -999  # Modifica somente a cópia.
        assert ingestion == original  # Fonte permanece intacta.
        assert result.records[1]["Nodule Centroid"] == original.records[1]["Nodule Centroid"][0]  # Outra amostra permanece intacta.
    elif case == "determinism":  # Repete a transformação.
        assert result == expand_records(ingestion, schema)  # Não usa aleatoriedade.
    elif case == "reversible":  # Reconstrói listas interpretadas.
        for source in original.records:  # Percorre origem.
            rows = [row for row in result.records if row["source_record_number"] == source["source_record_number"]]  # Reagrupa pela posição.
            rows.sort(key=lambda row: row["annotation_index"])  # Ordena índices.
            reconstructed = {name: [row[name] for row in rows] for name in schema["annotation_fields"]}  # Recupera listas.
            assert reconstructed == {name: source[name] for name in schema["annotation_fields"]}  # Confere valores.
    else:  # Muda contagens copiadas.
        result.report.warning_counts.clear()  # Simula mutação de metadado.
        assert ingestion.report.warning_counts == original.report.warning_counts  # Não compartilha dicionário.


@pytest.mark.parametrize("case", ["integration", "sigil", "schema", "collision", "upstream-failure", "shared-vector"])  # TB4-10: integração e sigilo.
def test_integration(tmp_path, schema, ingestion, case, capsys):  # Confere fronteiras entre módulos.
    if case == "integration":  # Integra a fixture física artificial.
        path, source = _fixture(tmp_path, schema)  # Lê somente fixture.
        before = fingerprint_file(path)  # Guarda identidade artificial.
        result = expand_records(source, schema)  # Expande.
        assert len(result.records) == 8 and fingerprint_file(path) == before  # Preserva bytes.
        assert sorted(p.name for p in tmp_path.iterdir()) == ["artificial.csv"]  # Não gera arquivos extras.
    elif case == "sigil":  # Confere representações e mensagens.
        result = expand_records(ingestion, schema)  # Obtém resultado.
        ingestion.records[1]["ARTIFICIAL-SECRET"] = "ARTIFICIAL-SECRET"  # Simula chave inválida.
        error = _reject(ingestion, schema, "EXP-E003")  # Obtém erro controlado.
        assert "ARTIFICIAL" not in repr(result) and "ARTIFICIAL" not in str(error)  # Não exibe IDs ou campos desconhecidos.
    elif case == "schema":  # Invalida a versão.
        schema["schema_version"] = "wrong"  # Não promove revisão.
        _reject(ingestion, schema, "EXP-E001")  # Rejeita contrato.
    elif case == "collision":  # Simula metadado reservado.
        schema["identifiers"]["annotation_index"] = schema["identifiers"].pop("Patient ID")  # Mantém quantidade, mas colide.
        _reject(ingestion, schema, "EXP-E001")  # Não sobrescreve índices.
    elif case == "upstream-failure":  # Confere falha em B3.
        path = tmp_path / "invalid.csv"  # Cria entrada fictícia inválida.
        path.write_bytes(b"invalid\n")  # Não lê dados reais.
        with pytest.raises(IngestionError):  # B3 impede resultado.
            load_records(path, schema)  # Não chega à expansão.
    else:  # Exercita contêineres compartilhados na entrada.
        vector = ingestion.records[1]["Nodule Centroid"][0]  # Obtém vetor artificial.
        ingestion.records[1]["Nodule Centroid"][1] = vector  # Simula alias de entrada.
        rows = expand_records(ingestion, schema).records  # Expande sem compartilhar.
        assert rows[1]["Nodule Centroid"] == rows[2]["Nodule Centroid"] and rows[1]["Nodule Centroid"] is not rows[2]["Nodule Centroid"]  # Separa amostras.
    captured = capsys.readouterr()  # Confere ausência de emissão automática.
    assert captured.out == captured.err == ""  # Mantém sigilo.
