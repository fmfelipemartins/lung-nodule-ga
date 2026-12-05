"""Testes exclusivamente artificiais da ingestão preliminar."""  # Delimita B3.5.

import csv  # Produz a serialização tabular das fixtures.
import io  # Constrói o CSV artificial em memória.
from dataclasses import replace  # Altera limites de forma isolada.
from pathlib import Path  # Localiza somente documentos e arquivos temporários.

import pytest  # Fornece fixtures e parametrização.

from lung_nodule_ga.loader import IngestionError, IngestionLimits, load_records, parse_annotation_list  # Importa os contratos candidatos.
from lung_nodule_ga.provenance import fingerprint_file, read_schema  # Reutiliza primitivas documentais e de integridade.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Localiza apenas o schema versionado.


@pytest.fixture  # Fornece uma cópia independente do contrato.
def schema() -> dict:  # Não lê registros de pesquisa.
    return read_schema(DOCS / "schema.json")  # Obtém a minuta documental.


def _row(schema: dict, patient: str, nodule: str, count: int) -> dict[str, str]:  # Gera um registro completamente fictício.
    row = dict(zip(schema["identifiers"], (patient, "STUDY-EXAMPLE", "SERIES-EXAMPLE", nodule)))  # Constrói identificadores artificiais.
    for name, definition in schema["annotation_fields"].items():  # Produz uma célula por definição.
        if definition["type"] == "vector3":  # Gera vetores distintos por posição.
            values = [[index + 1, index + 2, index + 3] for index in range(count)]  # Usa números arbitrários.
        elif definition["type"] == "real":  # Gera medidas artificiais.
            values = [index + 0.25 for index in range(count)]  # Não deriva distribuições reais.
        else:  # Gera códigos de referência fictícios.
            values = [definition["reference_domain"][index % len(definition["reference_domain"])] for index in range(count)]  # Percorre o domínio declarativo.
        row[name] = repr(values)  # Serializa a lista para a célula CSV.
    return row  # Entrega a fixture textual.


@pytest.fixture  # Produz a fixture FTB3-01.
def rows(schema: dict) -> list[dict[str, str]]:  # Cria três agrupamentos e dois pacientes fictícios.
    return [_row(schema, "ARTIFICIAL-A", "0001", 1), _row(schema, "ARTIFICIAL-A", "0002", 2), _row(schema, "ARTIFICIAL-B", "0003", 5)]  # Totaliza oito anotações candidatas.


def _write(tmp_path: Path, schema: dict, rows: list[dict[str, str]], header: list[str] | None = None, *, newline: str = "\n") -> Path:  # Materializa somente uma fixture temporária.
    columns = list(schema["identifiers"]) + list(schema["annotation_fields"]) if header is None else header  # Escolhe a ordem física artificial.
    stream = io.StringIO(newline="")  # Cria a serialização em memória.
    writer = csv.writer(stream, lineterminator=newline)  # Garante aspas para células com vírgulas.
    writer.writerow(columns)  # Grava o cabeçalho artificial.
    writer.writerows([[row.get(name, "ARTIFICIAL-EXTRA") for name in columns] for row in rows])  # Grava somente as linhas fornecidas.
    path = tmp_path / "artificial.csv"  # Restringe a saída à área temporária.
    path.write_bytes(stream.getvalue().encode("utf-8"))  # Preserva os bytes definidos pelo teste.
    return path  # Entrega a entrada explicitamente criada.


def _reject(path: Path, schema: dict, code: str, limits: IngestionLimits | None = None) -> IngestionError:  # Confere um erro de ingestão controlado.
    with pytest.raises(IngestionError) as caught:  # Exige interrupção estrita.
        load_records(path, schema, limits)  # Não aceita resultado parcial.
    assert caught.value.code == code  # Verifica o código específico.
    return caught.value  # Permite verificar localizadores e sigilo.


@pytest.mark.parametrize("newline", ["\n", "\r\n"], ids=["TB3-01A-LF", "TB3-01A-CRLF"])  # Verifica duas convenções de quebra.
def test_csv_valid(tmp_path: Path, schema: dict, rows: list, newline: str) -> None:  # TB3-01A: listas CSV entre aspas.
    path = _write(tmp_path, schema, rows, newline=newline)  # Cria a entrada artificial.
    assert b'"[' in path.read_bytes()  # Confirma o uso de aspas.
    assert load_records(path, schema).report.record_count == 3  # Verifica a leitura.


@pytest.mark.parametrize(("payload", "code"), [(b"\xff", "ING-E002"), (b'"unclosed', "ING-E003"), (b"", "ING-E004"), (b"\x00", "ING-E003")], ids=["TB3-01B-encoding", "TB3-01C-quote", "TB3-01E-empty", "TB3-01C-nul"])  # Exercita falhas físicas.
def test_bad_csv(tmp_path: Path, schema: dict, payload: bytes, code: str) -> None:  # TB3-01: codificação e gramática.
    path = tmp_path / "artificial.csv"  # Localiza somente o arquivo temporário.
    path.write_bytes(payload)  # Escreve bytes artificiais inválidos.
    _reject(path, schema, code)  # Confere rejeição controlada.


@pytest.mark.parametrize("mode", ["short", "long", "blank", "header-only", "bad-quote"], ids=lambda mode: "TB3-01D/E-" + mode)  # Exercita estrutura de registro.
def test_bad_row(tmp_path: Path, schema: dict, mode: str) -> None:  # TB3-01D/E: largura e ausência.
    path = _write(tmp_path, schema, [])  # Cria o cabeçalho válido.
    suffix = {"short": b"x,y\n", "long": b"x," * 17 + b"y\n", "blank": b"\n", "header-only": b"", "bad-quote": b'"x"junk\n'}[mode]  # Seleciona o defeito artificial.
    path.write_bytes(path.read_bytes() + suffix)  # Acrescenta a linha incompatível.
    code = "ING-E015" if mode == "header-only" else "ING-E003" if mode == "bad-quote" else "ING-E005"  # Define a falha esperada.
    _reject(path, schema, code)  # Não aceita reparo silencioso.


def test_missing_file(tmp_path: Path, schema: dict) -> None:  # TB3-01: acesso inexistente.
    _reject(tmp_path / "absent.csv", schema, "ING-E001")  # Não expõe o caminho na mensagem.


@pytest.mark.parametrize("mode", ["exact", "reverse", "missing", "duplicate", "extra", "case", "space", "bom"], ids=lambda mode: "TB3-02-" + mode)  # Exercita os cabeçalhos.
def test_headers(tmp_path: Path, schema: dict, rows: list, mode: str) -> None:  # TB3-02A/E: conjunto de nomes.
    header = list(schema["identifiers"]) + list(schema["annotation_fields"])  # Obtém os nomes candidatos.
    if mode == "reverse":  # Altera apenas a ordem física.
        header.reverse()  # Mantém o conjunto de nomes.
    elif mode == "missing":  # Simula coluna ausente.
        header.pop()  # Remove o último campo.
    elif mode == "duplicate":  # Simula duplicata sem alterar largura.
        header[-1] = header[0]  # Duplica um nome.
    elif mode == "extra":  # Simula coluna desconhecida.
        header.append("ARTIFICIAL-UNKNOWN")  # Acrescenta um nome artificial.
    elif mode == "case":  # Simula alteração de capitalização.
        header[0] = header[0].lower()  # Não normaliza silenciosamente.
    elif mode == "space":  # Simula espaço adicional.
        header[0] += " "  # Altera o nome de forma explícita.
    elif mode == "bom":  # Simula BOM não aprovado.
        header[0] = "\ufeff" + header[0]  # Acrescenta a marca.
    path = _write(tmp_path, schema, rows, header)  # Materializa a variante.
    if mode in ("exact", "reverse"):  # Aceita apenas conjunto completo.
        result = load_records(path, schema)  # Interpreta a ordem física.
        assert result.records[0]["Nodule ID"] == "0001"  # Confirma mapeamento pelo nome.
    else:  # Rejeita divergências do conjunto.
        _reject(path, schema, "ING-E004")  # Não inclui o nome desconhecido.


def test_opaque_identifiers(tmp_path: Path, schema: dict, rows: list) -> None:  # TB3-03A/C: preservação literal.
    rows[0]["Study UID"] = " Étude fictícia "  # Introduz espaços e caracteres UTF-8.
    result = load_records(_write(tmp_path, schema, rows), schema)  # Interpreta somente a fixture.
    assert result.records[0]["Nodule ID"] == "0001"  # Preserva os zeros.
    assert result.records[0]["Study UID"] == " Étude fictícia "  # Preserva o conteúdo textual.
    assert result.records[0]["Patient ID"] == result.records[1]["Patient ID"]  # Mantém a dependência por paciente.
    assert len(result.records) == 3  # Não elimina registros relacionados.


@pytest.mark.parametrize("value", ["", "   "], ids=["TB3-03B-empty", "TB3-03B-whitespace"])  # Exercita identificadores ausentes.
def test_blank_identifier(tmp_path: Path, schema: dict, rows: list, value: str) -> None:  # TB3-03B: ausência.
    rows[1]["Patient ID"] = value  # Introduz o defeito artificial.
    error = _reject(_write(tmp_path, schema, rows), schema, "ING-E006")  # Rejeita a entrada.
    assert error.record_number == 2 and error.attribute == "Patient ID"  # Confere o localizador controlado.


def test_duplicate_key(tmp_path: Path, schema: dict, rows: list) -> None:  # TB3-03D: chave repetida.
    rows.append(dict(rows[0]))  # Acrescenta uma cópia artificial.
    result = load_records(_write(tmp_path, schema, rows), schema)  # Preserva a duplicata.
    assert len(result.records) == 4  # Não deduplica.
    assert result.report.warning_counts["ING-W003"] == 1  # Sinaliza uma repetição.
    assert any(d.code == "ING-W003" and d.record_number == 4 for d in result.report.diagnostics)  # Localiza a ocorrência.


@pytest.mark.parametrize(("text", "kind", "expected"), [("[1, 2, 3]", "integer", [1, 2, 3]), ("[1.5, 2.7]", "real", [1.5, 2.7]), ("[1e-3, +2.5e2, -4, -0.0]", "real", [0.001, 250.0, -4, -0.0]), ("[[1, 2, 3], [4, 5, 6]]", "vector3", [[1, 2, 3], [4, 5, 6]]), ("[(1, 2, 3),]", "vector3", [(1, 2, 3)])], ids=["TB3-04A-int", "TB3-05A-real", "TB3-05A-exponent", "TB3-06A-vector", "TB3-06A-tuple"])  # Exercita a gramática permitida.
def test_valid_literals(text: str, kind: str, expected: list) -> None:  # TB3-04/05/06: interpretação válida.
    actual = parse_annotation_list(text, kind)  # Interpreta sem executar expressões.
    assert actual == expected  # Confere valores e ordem.
    assert [type(value) for value in actual] == [type(value) for value in expected]  # Confere tipos preservados.


@pytest.mark.parametrize(("text", "kind", "code"), [("[1,", "integer", "ING-E007"), ("[float('nan')]", "real", "ING-E007"), ("[1 + 2]", "integer", "ING-E007"), ('{"a": 1}', "integer", "ING-E007"), ("(1, 2)", "integer", "ING-E009"), ("[1,[2,3]]", "real", "ING-E009"), ("[True]", "integer", "ING-E007"), ("[None]", "real", "ING-E007"), ('["1"]', "integer", "ING-E007"), ("[3.0]", "integer", "ING-E009"), ("[3.5]", "integer", "ING-E009"), ("[1e309]", "real", "ING-E011"), ("[nan]", "real", "ING-E007"), ("[1e-999]", "real", "ING-E009"), ("[[1,2]]", "vector3", "ING-E010"), ("[1]", "vector3", "ING-E010"), ("[]", "integer", "ING-E008"), ("[1_000]", "integer", "ING-E007"), ("[0x10]", "integer", "ING-E007"), ("[--1]", "integer", "ING-E007"), ("[1e]", "real", "ING-E007")], ids=["TB3-04B", "TB3-04C", "TB3-04D", "TB3-04E-dict", "TB3-04E-tuple", "TB3-04E-nested", "TB3-05C", "TB3-05E", "TB3-05B-string", "TB3-05B-float", "TB3-05B-fraction", "TB3-05D-overflow", "TB3-05D-nan", "TB3-05A-underflow", "TB3-06B-short", "TB3-06B-scalar", "TB3-06C", "TB3-04E-underscore", "TB3-04E-hex", "TB3-04D-sign", "TB3-04B-exponent"])  # Exercita sintaxe, tipos e limites numéricos.
def test_invalid_literals(text: str, kind: str, code: str) -> None:  # TB3-04/05/06: rejeição segura.
    with pytest.raises(IngestionError) as caught:  # Exige diagnóstico controlado.
        parse_annotation_list(text, kind)  # Interpreta apenas a entrada artificial.
    assert caught.value.code == code  # Confere a categoria esperada.


@pytest.mark.parametrize(("attribute", "text", "code"), [("Nodule Diameter", "[]", "ING-E008"), ("Nodule Diameter", "[1, 2]", "ING-E012"), ("Nodule Centroid", "[[1, 2]]", "ING-E010"), ("Nodule Texture", "[3.0]", "ING-E009")], ids=["TB3-06C-empty", "TB3-06D-mismatch", "TB3-06B-centroid", "TB3-05B-code"])  # Exercita falhas dentro do CSV completo.
def test_invalid_record(tmp_path: Path, schema: dict, rows: list, attribute: str, text: str, code: str) -> None:  # TB3-06/10: validação lógica.
    rows[0][attribute] = text  # Muta uma única célula artificial.
    error = _reject(_write(tmp_path, schema, rows), schema, code)  # Rejeita o arquivo completo.
    assert error.record_number == 1  # Localiza o registro lógico.


def test_domain_warnings(tmp_path: Path, schema: dict, rows: list) -> None:  # TB3-07A/B/C/D: domínio e agrupamento.
    rows[0]["Nodule Internal Structure"] = "[5]"  # Introduz o código anômalo como teste artificial.
    rows[0]["Nodule Calcification"] = "[5]"  # Exercita uma categoria nominal válida.
    rows[0]["Nodule Malignancy"] = "[3]"  # Exercita a categoria ordinal intermediária.
    result = load_records(_write(tmp_path, schema, rows), schema)  # Interpreta sem curadoria.
    assert result.records[0]["Nodule Internal Structure"] == [5]  # Preserva a anomalia.
    assert result.records[0]["Nodule Calcification"] == [5]  # Preserva a categoria válida.
    assert result.records[0]["Nodule Malignancy"] == [3]  # Preserva o nível de suspeita.
    assert result.report.warning_counts == {"ING-W001": 1, "ING-W002": 1}  # Sinaliza apenas as ocorrências esperadas.
    assert any(d.code == "ING-W001" and d.attribute == "Nodule Internal Structure" and d.annotation_index == 0 for d in result.report.diagnostics)  # Confere a localização da anomalia.
    assert result.report.global_limitations == ("ING-W004", "ING-W005", "ING-W006")  # Mantém as lacunas globais.


def test_order_and_origin(tmp_path: Path, schema: dict, rows: list) -> None:  # TB3-08A/B/C: rastreabilidade.
    rows[1]["Nodule Diameter"] = "[9, 2.5]"  # Introduz valores fora de ordem crescente.
    rows[0]["Study UID"] = "STUDY\nARTIFICIAL"  # Exercita identificador em múltiplas linhas físicas.
    result = load_records(_write(tmp_path, schema, rows), schema)  # Interpreta sem ordenar.
    assert [record["Nodule ID"] for record in result.records] == ["0001", "0002", "0003"]  # Preserva a ordem dos registros.
    assert result.records[1]["Nodule Diameter"] == [9, 2.5]  # Preserva a ordem dos elementos.
    assert [record["source_record_number"] for record in result.records] == [1, 2, 3]  # Preserva posição lógica, não linha física.
    assert result.records[0]["Study UID"] == "STUDY\nARTIFICIAL"  # Preserva o identificador multilinear.


@pytest.mark.parametrize(("text", "limits"), [("[[1,2,3]]", IngestionLimits(max_depth=1)), ("[[[1]]]", IngestionLimits()), ("[1,2,3]", IngestionLimits(max_tokens=6)), ("[1,2,3]", IngestionLimits(max_cell_chars=6)), ("[" + "9" * 129 + "]", IngestionLimits())], ids=["TB3-09B-depth-config", "TB3-09B-depth", "TB3-09A-tokens", "TB3-09A-cell", "TB3-09A-digit"])  # Exercita limites antes do AST.
def test_literal_limits(text: str, limits: IngestionLimits) -> None:  # TB3-09A/B: proteção computacional.
    with pytest.raises(IngestionError) as caught:  # Exige interrupção controlada.
        parse_annotation_list(text, "vector3", limits)  # Exercita a barreira anterior à interpretação.
    assert caught.value.code == "ING-E013"  # Confere o código operacional.


@pytest.mark.parametrize("kwargs", [{"max_file_bytes": 0}, {"max_depth": 3}, {"max_tokens": True}, {"max_cell_chars": 32769}, {"max_records": 20001}], ids=["TB3-09-limit-zero", "TB3-09-limit-depth", "TB3-09-limit-bool", "TB3-09-limit-cell", "TB3-09-limit-records"])  # Rejeita configurações inválidas.
def test_invalid_limits(kwargs: dict) -> None:  # TB3-09: configurações.
    with pytest.raises(IngestionError) as caught:  # Exige rejeição anterior à leitura.
        IngestionLimits(**kwargs)  # Constrói uma configuração inválida.
    assert caught.value.code == "ING-E013"  # Confere a falha operacional.


def test_file_and_record_limits(tmp_path: Path, schema: dict, rows: list) -> None:  # TB3-09A: limites da entrada integral.
    path = _write(tmp_path, schema, rows)  # Materializa a fixture.
    size = path.stat().st_size  # Obtém apenas o tamanho do arquivo artificial.
    limits = IngestionLimits(max_file_bytes=size, max_records=3)  # Configura a fronteira inclusiva.
    assert load_records(path, schema, limits).report.record_count == 3  # Aceita os limites exatos.
    _reject(path, schema, "ING-E013", replace(limits, max_file_bytes=size - 1))  # Rejeita um byte acima do limite.
    _reject(path, schema, "ING-E013", replace(limits, max_records=2))  # Não retorna um subconjunto truncado.


def test_safe_diagnostics(tmp_path: Path, schema: dict, rows: list, capsys: pytest.CaptureFixture) -> None:  # TB3-09C/D: mensagens sem dados brutos.
    rows[1]["Patient ID"] = "ARTIFICIAL-PRIVATE-ID"  # Usa um marcador artificial de sigilo.
    rows[1]["Nodule Diameter"] = "[ARTIFICIAL-PRIVATE-CELL]"  # Introduz uma expressão proibida.
    path = _write(tmp_path, schema, rows)  # Materializa apenas a fixture.
    error = _reject(path, schema, "ING-E007")  # Obtém o diagnóstico controlado.
    assert error.record_number == 2 and error.attribute == "Nodule Diameter"  # Mantém localizadores úteis.
    assert "ARTIFICIAL-PRIVATE" not in str(error) and str(path) not in str(error)  # Não expõe conteúdo nem caminho.
    header = list(schema["identifiers"]) + list(schema["annotation_fields"])  # Obtém os nomes esperados.
    header[0] = "ARTIFICIAL-PRIVATE-HEADER"  # Introduz cabeçalho desconhecido.
    error = _reject(_write(tmp_path, schema, rows, header), schema, "ING-E004")  # Rejeita o cabeçalho.
    assert "ARTIFICIAL-PRIVATE" not in str(error)  # Não reproduz o cabeçalho.
    captured = capsys.readouterr()  # Verifica as saídas padrão.
    assert captured.out == captured.err == ""  # Não imprime dados nem diagnósticos automaticamente.


def test_complete_fixture_and_immutability(tmp_path: Path, schema: dict, rows: list) -> None:  # TB3-10A/B: integração e bruto imutável.
    path = _write(tmp_path, schema, rows)  # Cria somente bytes artificiais.
    before = path.read_bytes()  # Registra a entrada original artificial.
    fingerprint = fingerprint_file(path)  # Calcula impressão exclusivamente da fixture.
    result = load_records(path, schema)  # Executa a ingestão integral.
    assert len(result.records) == 3 and result.report.record_count == 3  # Preserva a granularidade.
    assert result.report.field_count == 17 and result.report.candidate_annotation_count == 8  # Confere cardinalidades artificiais.
    assert len({record["Patient ID"] for record in result.records}) == 2  # Preserva os vínculos fictícios.
    assert all(len(record) == 18 for record in result.records)  # Inclui 17 campos e um localizador.
    assert result.report.semantic_alignment_confirmed is False and result.report.geometry_units_confirmed is False  # Não promove lacunas.
    assert result.report.schema_version == "0.1-draft"  # Preserva a natureza preliminar.
    assert path.read_bytes() == before and fingerprint_file(path) == fingerprint  # Comprova imutabilidade da fixture.
    assert "ARTIFICIAL-A" not in repr(result)  # Evita exposição acidental dos registros.


def test_fail_closed(tmp_path: Path, schema: dict, rows: list) -> None:  # TB3-10C: erro após registro válido.
    rows[1]["Nodule Volume"] = "[]"  # Invalida o registro intermediário.
    path = _write(tmp_path, schema, rows)  # Materializa a entrada artificial.
    before = path.read_bytes()  # Registra os bytes anteriores.
    error = _reject(path, schema, "ING-E008")  # Exige exceção em vez de retorno parcial.
    assert error.record_number == 2  # Confere o registro afetado.
    assert path.read_bytes() == before  # Confere que nem a falha altera a entrada.


def test_invalid_schema(tmp_path: Path, schema: dict, rows: list) -> None:  # TB3-10D: contrato inválido.
    path = _write(tmp_path, schema, rows)  # Cria uma entrada artificial válida.
    schema["constraints"]["semantic_alignment_confirmed"] = True  # Simula promoção indevida de P002.
    _reject(path, schema, "ING-E014")  # Rejeita o contrato antes da leitura.
