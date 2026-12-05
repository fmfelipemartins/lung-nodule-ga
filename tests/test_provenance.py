"""Verifica contratos documentais e primitivas usando apenas dados artificiais."""  # Declara o escopo de B2.6.

import copy  # Isola mutações de contratos.
from pathlib import Path  # Localiza somente documentos versionados e arquivos temporários.

import pytest  # Fornece fixtures e parametrização.

from lung_nodule_ga.provenance import fingerprint_file, read_schema, validate_dictionary, validate_manifest, validate_schema  # Importa as primitivas propostas.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Limita leituras do projeto às especificações versionadas.
ARTIFICIAL_SHA = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"  # SHA-256 conhecido de b"abc", sem origem clínica.


@pytest.fixture  # Entrega o contrato versionado, não registros reais.
def schema() -> dict:  # Obtém uma instância independente para cada caso.
    return read_schema(DOCS / "schema.json")  # Lê exclusivamente o schema documental.


@pytest.fixture  # Produz um manifesto fictício sem caminhos privados.
def manifest() -> dict:  # Constrói metadados de uma entrada artificial.
    return {"manifest_version": "0.1", "dataset_id": "ARTIFICIAL-001", "source_name": "example.bin", "scope": "artificial", "verified_at": "2026-01-01T00:00:00+00:00", "fingerprint": {"file_size_bytes": 3, "sha256": ARTIFICIAL_SHA}, "limitations": ["Fixture artificial; não comprova proveniência de dados reais."]}  # Define todos os campos exigidos.


def test_complete_schema(schema: dict) -> None:  # TB2-01: contrato completo.
    validate_schema(schema)  # Confere o contrato preliminar.
    assert set(schema["identifiers"]) == {"Patient ID", "Study UID", "Series UID", "Nodule ID"}  # Verifica o inventário independente.
    assert set(schema["annotation_fields"]) == {"Nodule Centroid", "Nodule Diameter", "Nodule Surface Area", "Nodule Volume", "Nodule Subtlety", "Nodule Internal Structure", "Nodule Calcification", "Nodule Sphericity", "Nodule Margin", "Nodule Lobulation", "Nodule Spiculation", "Nodule Texture", "Nodule Malignancy"}  # Confere os 13 nomes esperados.


@pytest.mark.parametrize("key", ["format", "identifiers", "annotation_fields", "sources", "constraints", "provenance", "open_issues"], ids=lambda key: "TB2-01-missing-" + key)  # Exercita seções ausentes.
def test_missing_section(schema: dict, key: str) -> None:  # TB2-01: omissão.
    del schema[key]  # Remove uma seção declarativa.
    with pytest.raises(ValueError, match="Seção obrigatória"):  # Exige rejeição explícita.
        validate_schema(schema)  # Valida a variante incompleta.


@pytest.mark.parametrize("content", ['{"field": 1, "field": 2}', '{"nested": {"field": 1, "field": 2}}'], ids=["TB2-02-top", "TB2-02-nested"])  # Simula duplicatas em dois níveis.
def test_duplicate_json_keys(tmp_path: Path, content: str) -> None:  # TB2-02: rejeição de chave repetida.
    path = tmp_path / "artificial.json"  # Cria um contrato de teste isolado.
    path.write_text(content, encoding="utf-8")  # Escreve apenas texto artificial.
    with pytest.raises(ValueError, match="duplicada"):  # Exige que não haja sobrescrita silenciosa.
        read_schema(path)  # Exercita o parser do contrato.


def test_duplicate_across_groups(schema: dict) -> None:  # TB2-02: nomes repetidos entre grupos.
    schema["annotation_fields"]["Patient ID"] = schema["annotation_fields"].pop("Nodule Centroid")  # Preserva a contagem, mas cria colisão.
    with pytest.raises(ValueError, match="duplicado"):  # Exige detecção da colisão.
        validate_schema(schema)  # Valida a declaração alterada.


@pytest.mark.parametrize("content", ['{"field": NaN}', '{"field": Infinity}', '{"field":'], ids=["TB2-02-nan", "TB2-02-infinity", "TB2-02-malformed"])  # Verifica entradas JSON inválidas.
def test_invalid_json(tmp_path: Path, content: str) -> None:  # TB2-02: sintaxe e constantes.
    path = tmp_path / "artificial.json"  # Define arquivo temporário.
    path.write_text(content, encoding="utf-8")  # Escreve somente o cenário artificial.
    with pytest.raises(ValueError):  # Exige falha segura.
        read_schema(path)  # Interpreta o contrato inválido.


def test_dictionary_matches(schema: dict) -> None:  # TB2-03: projeção coerente.
    validate_dictionary(schema, (DOCS / "DICIONARIO_DE_DADOS.md").read_text(encoding="utf-8"))  # Compara os documentos versionados.


@pytest.mark.parametrize("mode", ["missing", "duplicated", "type", "domain", "marker"], ids=lambda mode: "TB2-03-" + mode)  # Exercita divergências da tabela.
def test_dictionary_drift(schema: dict, mode: str) -> None:  # TB2-03: inconsistência.
    text = (DOCS / "DICIONARIO_DE_DADOS.md").read_text(encoding="utf-8")  # Lê apenas documentação.
    row = next(line for line in text.splitlines() if line.startswith("| Nodule Calcification |"))  # Seleciona uma definição.
    if mode == "missing":  # Simula omissão.
        text = text.replace(row, "", 1)  # Remove a linha contratual.
    elif mode == "duplicated":  # Simula duplicação.
        text = text.replace(row, row + "\n" + row, 1)  # Duplica a linha.
    elif mode == "type":  # Simula divergência de natureza.
        text = text.replace(row, row.replace(" | nominal | ", " | continuous | "), 1)  # Altera somente a natureza declarada.
    elif mode == "domain":  # Simula domínio inconsistente.
        text = text.replace(row, row.replace("1,2,3,4,5,6", "1,2,3,4,6"), 1)  # Remove a categoria central.
    else:  # Simula ausência de delimitador.
        text = text.replace("<!-- END CONTRACT -->", "", 1)  # Invalida o recorte.
    with pytest.raises(ValueError):  # Exige identificação da inconsistência.
        validate_dictionary(schema, text)  # Compara a variante em memória.


def test_natures_and_domains(schema: dict) -> None:  # TB2-04/05: classificação de referência.
    fields = schema["annotation_fields"]  # Obtém o inventário lógico.
    assert fields["Nodule Centroid"]["type"] == "vector3"  # Verifica o vetor.
    assert {name for name, field in fields.items() if field["nature"] == "continuous"} == {"Nodule Diameter", "Nodule Surface Area", "Nodule Volume"}  # Confere as medidas escalares.
    assert {name for name, field in fields.items() if field["nature"] == "nominal"} == {"Nodule Internal Structure", "Nodule Calcification"}  # Confere os nominais.
    assert sum(field["nature"] == "ordinal" for field in fields.values()) == 7  # Confere os ordinais.
    assert all(field["reference_domain"] == [1, 2, 3, 4, 5] for field in fields.values() if field["nature"] == "ordinal")  # Preserva os cinco níveis de referência.
    assert fields["Nodule Internal Structure"]["reference_domain"] == [1, 2, 3, 4]  # Distingue a anomalia.
    assert fields["Nodule Internal Structure"]["historical_anomaly"] == [5]  # Documenta sem corrigir.
    assert fields["Nodule Calcification"]["reference_domain"] == [1, 2, 3, 4, 5, 6]  # Preserva a categoria central.
    assert fields["Nodule Malignancy"]["clinical_diagnosis"] is False and fields["Nodule Malignancy"]["model_role"] is None  # Não transforma suspeita em diagnóstico ou alvo aprovado.
    assert all(fields[name]["source_scale_issue"] is True for name in ("Nodule Lobulation", "Nodule Spiculation"))  # Preserva as divergências de escala.


@pytest.mark.parametrize(("key", "value"), [("type", "real"), ("nature", "continuous"), ("cardinality", "scalar")], ids=["TB2-04-real", "TB2-04-continuous", "TB2-04-scalar"])  # Introduz tipos incompatíveis.
def test_invalid_type(schema: dict, key: str, value: str) -> None:  # TB2-04: incompatibilidade de classificação.
    schema["annotation_fields"]["Nodule Calcification"][key] = value  # Altera apenas a declaração.
    with pytest.raises(ValueError):  # Exige rejeição da incompatibilidade.
        validate_schema(schema)  # Confere o contrato mutado.


@pytest.mark.parametrize("domain", [[], [1, 1], [1, True], [1, 2.5], [2, 1]], ids=["TB2-05-empty", "TB2-05-duplicate", "TB2-05-bool", "TB2-05-real", "TB2-05-order"])  # Exercita domínios inválidos.
def test_invalid_domain(schema: dict, domain: list) -> None:  # TB2-05: forma do domínio.
    schema["annotation_fields"]["Nodule Malignancy"]["reference_domain"] = domain  # Substitui o domínio declarado.
    with pytest.raises(ValueError):  # Exige rejeição sem correção.
        validate_schema(schema)  # Valida a variante.


def test_explicit_unknowns(schema: dict) -> None:  # TB2-06: preserva lacunas.
    fields = schema["annotation_fields"]  # Obtém apenas declarações.
    assert all(field["csv_unit"] is None and field["evidence"]["actual_mapping"] == "PEND" for field in fields.values())  # Mantém unidades e mapeamento pendentes.
    assert schema["constraints"]["maximum_annotations_per_record"] is None  # Não rejeita grupos acima de quatro por contrato.
    assert schema["constraints"]["semantic_alignment_confirmed"] is False  # Não confunde estrutura com alinhamento.
    assert schema["constraints"]["allow_automatic_correction"] is False  # Impede correção silenciosa.
    validate_schema(schema)  # Aceita explicitamente a minuta com lacunas.


@pytest.mark.parametrize("mode", ["unit", "domain", "evidence", "source", "alignment", "maximum", "correction", "permission", "historical", "issues"], ids=lambda mode: "TB2-06-" + mode)  # Simula promoções indevidas.
def test_unjustified_confirmation(schema: dict, mode: str) -> None:  # TB2-06: barreiras declaratórias.
    field = schema["annotation_fields"]["Nodule Volume"]  # Seleciona uma definição de medida.
    if mode == "unit":  # Simula unidade confirmada.
        field["csv_unit"] = "mm3"  # Altera a lacuna.
    elif mode == "domain":  # Simula domínio confirmado.
        field["csv_domain_confirmed"] = True  # Promove indevidamente o estado.
    elif mode == "evidence":  # Simula confirmação do mapeamento.
        field["evidence"]["actual_mapping"] = "HIST"  # Remove a pendência.
    elif mode == "source":  # Simula referência ausente.
        field["evidence"]["source"] = "unknown-source"  # Invalida a ligação.
    elif mode == "alignment":  # Simula alinhamento comprovado.
        schema["constraints"]["semantic_alignment_confirmed"] = True  # Promove indevidamente P002.
    elif mode == "maximum":  # Simula limite arbitrário.
        schema["constraints"]["maximum_annotations_per_record"] = 4  # Introduz rejeição indevida.
    elif mode == "correction":  # Simula correção automática.
        schema["constraints"]["allow_automatic_correction"] = True  # Altera a salvaguarda.
    elif mode == "permission":  # Simula autorização inexistente.
        schema["provenance"]["institutional_clearance_confirmed"] = True  # Promove indevidamente P010.
    elif mode == "historical":  # Simula nova autenticação.
        schema["historical_reference"]["revalidated"] = True  # Falsifica o estado.
    else:  # Simula encerramento de pendência.
        schema["open_issues"].remove("P002")  # Retira uma pendência aberta.
    with pytest.raises(ValueError):  # Exige rejeição da promoção.
        validate_schema(schema)  # Valida o contrato alterado.


def test_valid_artificial_manifest(manifest: dict) -> None:  # TB2-07: manifesto válido.
    validate_manifest(manifest)  # Confere os campos artificiais.


def test_known_artificial_fingerprint(tmp_path: Path) -> None:  # TB2-08: SHA-256 conhecido.
    path = tmp_path / "example.bin"  # Seleciona caminho temporário.
    path.write_bytes(b"abc")  # Cria somente bytes artificiais.
    assert fingerprint_file(path) == {"file_size_bytes": 3, "sha256": ARTIFICIAL_SHA}  # Compara com a referência independente.
    assert path.read_bytes() == b"abc"  # Confere que a primitiva não alterou a entrada.


def test_changed_artificial_fingerprint(tmp_path: Path) -> None:  # TB2-09: alteração de um byte.
    path = tmp_path / "example.bin"  # Seleciona caminho temporário.
    path.write_bytes(b"abc")  # Cria a primeira versão artificial.
    first = fingerprint_file(path)  # Calcula a impressão inicial.
    path.write_bytes(b"abd")  # Altera um único byte de propósito.
    second = fingerprint_file(path)  # Calcula a impressão subsequente.
    assert first["file_size_bytes"] == second["file_size_bytes"] == 3  # Demonstra que tamanho igual não basta.
    assert first["sha256"] != second["sha256"]  # Detecta a alteração de bytes.


@pytest.mark.parametrize("mode", ["missing", "extra", "hash", "uppercase", "size", "bool", "time", "no-zone", "path", "limitations", "scope"], ids=lambda mode: "TB2-10-" + mode)  # Exercita manifestos inconsistentes.
def test_invalid_manifest(manifest: dict, mode: str) -> None:  # TB2-10: rejeição de metadados inválidos.
    candidate = copy.deepcopy(manifest)  # Isola a variante.
    if mode == "missing":  # Simula campo ausente.
        del candidate["fingerprint"]  # Retira a impressão.
    elif mode == "extra":  # Simula campo não previsto.
        candidate["extra"] = "artificial"  # Acrescenta metadado fictício.
    elif mode == "hash":  # Simula hash malformado.
        candidate["fingerprint"]["sha256"] = "not-a-hash"  # Invalida o formato.
    elif mode == "uppercase":  # Simula formato não canônico.
        candidate["fingerprint"]["sha256"] = ARTIFICIAL_SHA.upper()  # Altera a capitalização.
    elif mode == "size":  # Simula tamanho negativo.
        candidate["fingerprint"]["file_size_bytes"] = -1  # Invalida a contagem.
    elif mode == "bool":  # Simula booleano em campo inteiro.
        candidate["fingerprint"]["file_size_bytes"] = True  # Confere tipagem estrita.
    elif mode == "time":  # Simula data impossível.
        candidate["verified_at"] = "invalid"  # Invalida a sintaxe.
    elif mode == "no-zone":  # Simula instante sem fuso.
        candidate["verified_at"] = "2026-01-01T00:00:00"  # Remove deslocamento.
    elif mode == "path":  # Simula caminho em nome opaco.
        candidate["source_name"] = "../example.bin"  # Introduz separador.
    elif mode == "limitations":  # Simula omissão das limitações.
        candidate["limitations"] = []  # Remove os limites declarados.
    else:  # Simula escopo não previsto.
        candidate["scope"] = "unknown"  # Invalida o rótulo.
    with pytest.raises(ValueError):  # Exige rejeição da variante.
        validate_manifest(candidate)  # Valida apenas metadados artificiais.
