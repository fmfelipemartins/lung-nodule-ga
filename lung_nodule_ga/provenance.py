"""Valida contratos preliminares de proveniência, sem executar operações automaticamente."""  # Delimita o escopo de B2.6.

import hashlib  # Calcula a impressão criptográfica de bytes explicitamente fornecidos.
import json  # Interpreta o contrato declarativo, não registros CSV.
import re  # Verifica o formato textual de hashes.
from datetime import datetime  # Confere datas do manifesto.
from pathlib import Path  # Representa caminhos fornecidos explicitamente.
from typing import Any  # Descreve dados declarativos heterogêneos.

_TYPE_BY_NATURE = {"geometric": "vector3", "continuous": "real", "ordinal": "integer", "nominal": "integer"}  # Define pares de tipos admitidos nesta minuta.
_HEADER = ("Atributo", "Tipo lógico", "Natureza", "Cardinalidade", "Unidade de referência", "Domínio de referência", "Evidência de referência")  # Define a projeção auditável do dicionário.


def _require(condition: bool, message: str) -> None:  # Centraliza rejeições de contratos inválidos.
    """Rejeita condições falsas com diagnóstico sem valores de registros."""  # Explica a finalidade.
    if not condition:  # Verifica a condição declarativa.
        raise ValueError(message)  # Interrompe sem corrigir o contrato.


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:  # Recebe pares antes de o JSON sobrescrever duplicatas.
    result: dict[str, Any] = {}  # Acumula as chaves únicas.
    for key, value in pairs:  # Examina cada chave do objeto.
        _require(key not in result, "Chave JSON duplicada.")  # Impede perda silenciosa de definições.
        result[key] = value  # Preserva o par original.
    return result  # Entrega o objeto sem duplicação.


def _reject_constant(value: str) -> Any:  # Recebe constantes não padronizadas de JSON.
    raise ValueError("Constante numérica não finita em JSON.")  # Rejeita NaN e infinitos.


def read_schema(path: Path) -> dict[str, Any]:  # Lê apenas o contrato explicitamente indicado.
    """Carrega e valida a minuta JSON; não lê o dataset."""  # Define a responsabilidade.
    try:  # Separa erros de sintaxe do conteúdo válido.
        schema = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object, parse_constant=_reject_constant)  # Preserva unicidade e JSON estrito.
    except (json.JSONDecodeError, UnicodeDecodeError):  # Identifica erros de codificação ou sintaxe.
        raise ValueError("Contrato JSON inválido.") from None  # Não reproduz conteúdo da entrada.
    validate_schema(schema)  # Confere os invariantes da minuta.
    return schema  # Retorna somente um contrato validado.


def validate_schema(schema: dict[str, Any]) -> None:  # Verifica a estrutura, não a veracidade das fontes.
    """Confere invariantes declarativos da revisão 0.1 preliminar."""  # Delimita o contrato.
    _require(isinstance(schema, dict), "Schema deve ser objeto.")  # Exige um objeto de topo.
    required = {"schema_version", "status", "dataset_id", "source_file", "format", "historical_reference", "identifiers", "identifier_evidence", "annotation_fields", "sources", "constraints", "provenance", "open_issues"}  # Enumera seções obrigatórias.
    _require(required <= schema.keys(), "Seção obrigatória ausente.")  # Detecta seções faltantes.
    _require(schema["schema_version"] == "0.1-draft" and schema["status"] == "preliminary", "Revisão não suportada.")  # Não promove a minuta a contrato final.
    for key in ("dataset_id", "source_file"):  # Confere os localizadores declarativos.
        _require(isinstance(schema[key], str) and bool(schema[key].strip()), "Localizador ausente.")  # Exige valores textuais não vazios.
    identifiers, fields = schema["identifiers"], schema["annotation_fields"]  # Recupera os grupos de campos.
    _require(isinstance(identifiers, dict) and isinstance(fields, dict), "Grupos devem ser objetos.")  # Confere o formato dos grupos.
    _require(len(identifiers) == 4 and len(fields) == 13, "Quantidade de campos incompatível.")  # Preserva a composição de 17 campos.
    _require(not (identifiers.keys() & fields.keys()), "Atributo duplicado entre grupos.")  # Impede classificação dupla.
    _require(all(isinstance(name, str) and bool(name.strip()) for name in (*identifiers, *fields)), "Nome de atributo inválido.")  # Exige nomes utilizáveis.
    _require(all(kind == "string" for kind in identifiers.values()), "Identificador deve ser string.")  # Preserva identificadores opacos.
    _require(schema["identifier_evidence"] == {"existence": "HIST", "logical_type": "PROP", "nodule_id_rule": "PEND"}, "Evidência de identificadores incompatível.")  # Mantém lacunas.
    fmt = schema["format"]  # Recupera a declaração física.
    _require(isinstance(fmt, dict) and fmt == {"type": "csv", "encoding": "utf-8", "delimiter": ",", "column_count": 17, "column_order_confirmed": False} and fmt["column_order_confirmed"] is False, "Formato preliminar incompatível.")  # Confere formato sem alegar ordem.
    sources = schema["sources"]  # Recupera as referências declaradas.
    _require(isinstance(sources, dict) and bool(sources) and all(isinstance(v, str) and bool(v.strip()) for v in sources.values()), "Referências ausentes.")  # Exige referências textuais, não valida URLs.
    for field in fields.values():  # Valida cada contrato de anotação.
        _require(isinstance(field, dict), "Campo deve ser objeto.")  # Confere a estrutura da declaração.
        required_field = {"type", "nature", "cardinality", "source_reference_unit", "csv_unit", "reference_domain", "csv_domain_confirmed", "evidence"}  # Enumera definições obrigatórias.
        _require(required_field <= field.keys(), "Definição de atributo incompleta.")  # Exige inclusive lacunas explícitas.
        nature = field["nature"]  # Recupera a natureza semântica.
        _require(isinstance(nature, str) and nature in _TYPE_BY_NATURE and field["type"] == _TYPE_BY_NATURE[nature], "Tipo lógico incompatível com natureza.")  # Distingue nominais, ordinais e medidas.
        _require(field["cardinality"] == "annotation_list", "Cardinalidade incompatível.")  # Preserva as listas.
        _require(field["csv_unit"] is None and field["csv_domain_confirmed"] is False, "Confirmação do CSV não autorizada nesta minuta.")  # Não transforma referência em confirmação.
        evidence = field["evidence"]  # Recupera o estado das evidências.
        _require(isinstance(evidence, dict) and {"existence", "logical_type", "reference", "source", "actual_mapping"} <= evidence.keys(), "Evidência incompleta.")  # Exige estados por propriedade.
        _require(evidence["existence"] == "HIST" and evidence["logical_type"] == "PROP" and evidence["actual_mapping"] == "PEND", "Estado da evidência incompatível.")  # Preserva a natureza preliminar.
        _require(evidence["reference"] in ("FONTE", "INF", "DIV", "PEND") and isinstance(evidence["source"], str) and evidence["source"] in sources, "Referência não declarada.")  # Exige vínculo documental.
        domain, unit = field["reference_domain"], field["source_reference_unit"]  # Distingue domínio de unidade.
        if nature in ("ordinal", "nominal"):  # Trata categorias numéricas como códigos.
            _require(unit is None and isinstance(domain, list) and bool(domain), "Domínio categórico inválido.")  # Não associa unidade física a códigos.
            _require(all(type(code) is int for code in domain), "Código de referência deve ser inteiro.")  # Exclui booleanos e reais.
            _require(len(domain) == len(set(domain)), "Código de referência duplicado.")  # Rejeita domínios ambíguos.
            if nature == "ordinal":  # Confere a ordem declarada.
                _require(domain == sorted(domain), "Domínio ordinal fora de ordem.")  # Preserva ordenação, sem assumir métrica.
        else:  # Trata medidas e vetores.
            _require(domain is None and (unit is None or (isinstance(unit, str) and bool(unit.strip()))), "Referência geométrica inválida.")  # Mantém unidade apenas como referência.
    constraints = schema["constraints"]  # Recupera as salvaguardas da minuta.
    _require(isinstance(constraints, dict), "Restrições ausentes.")  # Exige um objeto de restrições.
    expected = {"required_identifiers": 4, "required_annotation_fields": 13, "minimum_annotations_per_record": 1, "maximum_annotations_per_record": None, "annotation_list_lengths_must_match": True, "semantic_alignment_confirmed": False, "allow_automatic_correction": False, "allow_automatic_imputation": False, "preserve_source_values": True, "allow_raw_data_mutation": False}  # Define a configuração aprovada.
    _require(all(key in constraints and type(constraints[key]) is type(value) and constraints[key] == value for key, value in expected.items()), "Salvaguarda estrutural incompatível.")  # Não admite teto ou correção arbitrários.
    provenance = schema["provenance"]  # Recupera declarações de origem.
    expected_provenance = {"source_collection": "LIDC-IDRI", "extraction_library_confirmed": False, "extraction_version": None, "extraction_script": None, "dataset_specific_usage_conditions_confirmed": False, "institutional_clearance_confirmed": False}  # Preserva as pendências de origem e uso.
    _require(isinstance(provenance, dict) and all(key in provenance and type(provenance[key]) is type(value) and provenance[key] == value for key, value in expected_provenance.items()), "Proveniência não confirmada nesta minuta.")  # Bloqueia promoção silenciosa.
    history = schema["historical_reference"]  # Recupera somente metadados documentais.
    _require(isinstance(history, dict) and history.get("revalidated") is False, "Referência histórica não foi revalidada.")  # Não alega nova leitura.
    _require(schema["open_issues"] == [f"P{number:03d}" for number in range(1, 11)], "Pendências não preservadas.")  # Mantém P001–P010 abertas.


def validate_dictionary(schema: dict[str, Any], markdown: str) -> None:  # Verifica a projeção tabular, não toda a prosa.
    """Compara a tabela delimitada do dicionário com o schema preliminar."""  # Descreve a checagem.
    validate_schema(schema)  # Exige contrato coerente antes da comparação.
    begin, end = "<!-- BEGIN CONTRACT -->", "<!-- END CONTRACT -->"  # Identifica os delimitadores estáveis.
    _require(markdown.count(begin) == 1 and markdown.count(end) == 1, "Delimitadores do dicionário inválidos.")  # Exige uma única projeção.
    before, _, tail = markdown.partition(begin)  # Separa a tabela do texto introdutório.
    _require(end not in before, "Ordem dos delimitadores inválida.")  # Impede término anterior ao início.
    body = tail.partition(end)[0]  # Isola a região verificável.
    lines = [line.strip() for line in body.splitlines() if line.strip()]  # Ignora linhas vazias.
    _require(len(lines) >= 2 and all(line.startswith("| ") and line.endswith(" |") for line in lines), "Tabela de contrato inválida.")  # Confere o formato.
    rows = [tuple(line[2:-2].split(" | ")) for line in lines]  # Extrai as células da projeção fixa.
    _require(rows[0] == _HEADER and rows[1] == ("---",) * len(_HEADER), "Cabeçalho de contrato incompatível.")  # Confere a estrutura da tabela.
    expected_rows = [(name, "string", "identifier", "scalar", "—", "—", "INF" if name == "Nodule ID" else "FONTE") for name in schema["identifiers"]]  # Projeta os identificadores.
    for name, field in schema["annotation_fields"].items():  # Projeta as definições de anotação.
        domain = field["reference_domain"]  # Obtém o domínio de referência.
        domain_text = ",".join(map(str, domain)) if domain is not None else "—"  # Formata sem inferir valores.
        expected_rows.append((name, field["type"], field["nature"], field["cardinality"], field["source_reference_unit"] or "—", domain_text, field["evidence"]["reference"]))  # Reúne as sete colunas.
    _require(sorted(rows[2:]) == sorted(expected_rows), "Dicionário e schema divergentes.")  # Detecta omissões, duplicações e alterações.


def fingerprint_file(path: Path) -> dict[str, int | str]:  # Recebe arquivo explícito; não procura dados.
    """Calcula tamanho e SHA-256 dos bytes lidos, sem escrever no arquivo."""  # Documenta a primitiva de integridade.
    digest = hashlib.sha256()  # Inicia o estado do hash.
    size = 0  # Conta os bytes efetivamente lidos.
    with path.open("rb") as stream:  # Abre somente para leitura binária.
        while chunk := stream.read(65536):  # Processa blocos com memória limitada.
            digest.update(chunk)  # Incorpora os bytes ao hash.
            size += len(chunk)  # Atualiza a contagem da mesma leitura.
    return {"file_size_bytes": size, "sha256": digest.hexdigest()}  # Retorna a impressão, sem caminho ou conteúdo.


def validate_manifest(manifest: dict[str, Any]) -> None:  # Valida metadados em memória sem acessar arquivos.
    """Confere a forma do manifesto candidato, sem autenticar a origem."""  # Explicita o limite.
    required = {"manifest_version", "dataset_id", "source_name", "scope", "verified_at", "fingerprint", "limitations"}  # Define os campos do contrato.
    _require(isinstance(manifest, dict) and manifest.keys() == required, "Campos do manifesto incompatíveis.")  # Evita omissões ou conteúdo adicional não previsto.
    _require(manifest["manifest_version"] == "0.1" and manifest["scope"] in ("artificial", "protected"), "Versão ou escopo inválido.")  # Confere a declaração, não a autorização.
    for key in ("dataset_id", "source_name"):  # Confere identificadores textuais.
        value = manifest[key]  # Obtém o campo sem utilizá-lo como caminho.
        _require(isinstance(value, str) and bool(value.strip()) and not any(char in value for char in ("/", chr(92), ":", chr(0))) and value not in (".", ".."), "Identificador ou nome inválido.")  # Não admite caminhos ou NUL.
    timestamp = manifest["verified_at"]  # Recupera o instante declarado.
    _require(isinstance(timestamp, str), "Instante inválido.")  # Exige texto.
    try:  # Verifica a sintaxe ISO 8601.
        instant = datetime.fromisoformat(timestamp)  # Interpreta sem inferir fuso.
    except ValueError:  # Trata formato não reconhecido.
        raise ValueError("Instante inválido.") from None  # Não reproduz o conteúdo da entrada.
    _require(instant.utcoffset() is not None, "Instante sem fuso.")  # Exige deslocamento temporal explícito.
    fingerprint = manifest["fingerprint"]  # Recupera a impressão declarada.
    _require(isinstance(fingerprint, dict) and fingerprint.keys() == {"file_size_bytes", "sha256"}, "Impressão incompleta.")  # Exige tamanho e hash.
    _require(type(fingerprint["file_size_bytes"]) is int and fingerprint["file_size_bytes"] >= 0, "Tamanho inválido.")  # Rejeita booleanos e tamanhos negativos.
    sha = fingerprint["sha256"]  # Recupera a impressão textual.
    _require(isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha) is not None, "Formato SHA-256 inválido.")  # Confere somente o formato.
    limitations = manifest["limitations"]  # Obtém os limites declarados.
    _require(isinstance(limitations, list) and bool(limitations) and all(isinstance(item, str) and bool(item.strip()) for item in limitations), "Limitações ausentes.")  # Exige registro explícito de limites.
