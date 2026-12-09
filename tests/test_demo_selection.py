"""Testes da seleção demonstrativa; somente dados explicitamente inventados."""  # Nunca lê CSV real.

from collections import Counter  # Compara grupos completos.
from copy import deepcopy  # Preserva fotografia da origem.
from dataclasses import replace  # Injeta inconsistências controladas.
from hashlib import sha256  # Calcula oráculo independente de ordenação.
import json  # Reproduz codificação documentada.
import random  # Audita isolamento do RNG global.

import pytest  # Parametriza cenários negativos.
from lung_nodule_ga import demo_selection as demo, split as splitting  # Testa contratos reais.
from lung_nodule_ga import geo_integration as geo, integrated_validation as iv  # Confere integração do recibo.
from test_split import DOCS, _make  # Reutiliza fixture canônica inteiramente fictícia.
from test_typed_integration import _chain  # Reutiliza cadeia artificial já existente.
from lung_nodule_ga.provenance import read_schema  # Lê somente o contrato versionado.


@pytest.fixture  # Constrói origem exclusivamente fictícia.
def parent_chain(tmp_path):  # Não lê dados de pesquisa.
    schema = read_schema(DOCS / "schema.json")  # Lê contrato estrutural.
    groups = tuple(f"FAKE-DEMO-{i:02d}" for i in range(16)) * 2  # Repete registros por paciente.
    counts = tuple(2 + i % 3 for i in range(len(groups)))  # Varia multiplicidade.
    curated = _make(tmp_path, schema, groups, counts)  # Inclui diagnósticos artificiais e vetores.
    result = splitting.split_records(curated, schema, splitting.SplitConfig(123, (2, 1, 1)))  # Partições fictícias.
    parent, receipt = splitting.prepare_partition(curated, result, schema, "train")  # Materializa somente treino.
    return parent, receipt, schema  # Não retorna outras partições.


def test_full_groups_and_provenance(parent_chain):  # Verifica regra, conteúdo e integridade.
    parent, receipt, schema = parent_chain  # Origem fictícia.
    before = deepcopy((parent, receipt))  # Fotografia independente.
    config = demo.DemoSelectionConfig(19, 20, 25)  # Alvo menor para teste unitário.
    derived, new_receipt, evidence = demo.prepare_demo_reference(parent, receipt, schema, config)  # Seleciona.
    counts = Counter(row[splitting.GROUP_BY] for row in parent.records)  # Oráculo de grupos.
    order = sorted(counts, key=lambda p: (sha256(json.dumps([demo.STRATEGY, 19, p], ensure_ascii=True, separators=(",", ":")).encode("ascii")).digest(), p))  # Regra independente.
    prefixes = [(sum(counts[p] for p in order[:i]), i) for i in range(1, len(order) + 1)]  # Enumera prefixos.
    _, best = min((pair for pair in prefixes if 6 <= pair[0] <= 25), key=lambda pair: (abs(pair[0] - 20), pair[0]))  # Seleciona o ótimo permitido.
    chosen = set(order[:best])  # Identifica grupos esperados.
    assert derived.records == [r for r in parent.records if r[splitting.GROUP_BY] in chosen]  # Preserva todos os registros na ordem original.
    assert len(derived.records) == new_receipt.sample_count == evidence.sample_count  # Confere denominadores.
    assert new_receipt.patient_count == evidence.patient_count == len(chosen)  # Confere pacientes.
    assert evidence.parent_partition_sha256 == receipt.partition_sha256  # Vincula pai.
    assert evidence.derived_partition_sha256 == new_receipt.partition_sha256  # Vincula filho.
    assert new_receipt.partition_sha256 != receipt.partition_sha256  # Recibo não reaproveitado.
    assert (derived.snapshot_sha256, derived.schema_sha256, derived.manifest_sha256) == (parent.snapshot_sha256, parent.schema_sha256, parent.manifest_sha256)  # Preserva origem.
    assert evidence.parent_sample_count == receipt.sample_count and evidence.parent_patient_count == receipt.patient_count  # Preserva denominadores originais.
    sources = {r["source_record_number"] for r in derived.records}  # Identifica registros selecionados.
    assert new_receipt.diagnostics == tuple(d for d in receipt.diagnostics if d.record_number in sources)  # Preserva diagnósticos.
    assert not evidence.real_data_authorized and not evidence.access_control_enforced  # Não habilita uso real.
    splitting.validate_partition(derived, new_receipt, schema)  # Valida recibo nativo.
    demo.validate_demo_reference(parent, receipt, schema, derived, new_receipt, evidence)  # Valida derivação.
    assert splitting._same((parent, receipt), before)  # Origem permanece intacta.
    assert all(r is not p for r in derived.records for p in parent.records)  # Não compartilha dicionários.
    vector = next(name for name, spec in schema["annotation_fields"].items() if spec["type"] == "vector3")  # Identifica vetor pelo schema.
    matching = next(r for r in parent.records if (r["source_record_number"], r["annotation_index"]) == (derived.records[0]["source_record_number"], derived.records[0]["annotation_index"]))  # Localiza pai fictício.
    if type(matching[vector]) is list:  # Verifica independência de vetor mutável.
        assert derived.records[0][vector] is not matching[vector]  # Não compartilha lista.


def test_replay_and_rng(parent_chain):  # Verifica reprodução sem RNG global.
    config = demo.DemoSelectionConfig(19, 20, 25)  # Configuração fixa.
    state = random.getstate()  # Captura estado anterior.
    first = demo.prepare_demo_reference(*parent_chain, config)  # Primeira seleção.
    second = demo.prepare_demo_reference(*parent_chain, config)  # Replay.
    assert splitting._same(first, second)  # Igualdade estrita, não só contagens.
    assert random.getstate() == state  # Sem consumo global.


@pytest.mark.parametrize("args", [(True, 20, 25), (-1, 20, 25), (2**64, 20, 25), (1, 20.0, 25), (1, 5, 25), (1, 26, 25), (1, 512, 608), (1, 20, 25, 21)])  # Limites e tipos.
def test_config_refusals(args):  # Não aceita parâmetros inválidos.
    with pytest.raises(demo.DemoSelectionError, match="^DEM-S001$"):  # Erro fixo.
        demo.DemoSelectionConfig(*args)  # Configuração inválida.


@pytest.mark.parametrize("label", ["validation", "holdout", "unknown"])  # Somente rótulos sentinela, sem partições materializadas.
def test_non_train_rejected_early(parent_chain, label, monkeypatch):  # Não examina registros de outros papéis.
    parent, receipt, schema = parent_chain  # Origem fictícia de treino.
    def forbidden(*args, **kwargs):  # Espião de validação.
        raise AssertionError("validação indevida")  # Não deve ser alcançado.
    monkeypatch.setattr(demo, "validate_partition", forbidden)  # Bloqueia chamada.
    with pytest.raises(demo.DemoSelectionError, match="^DEM-S002$"):  # Recusa precoce.
        demo.prepare_demo_reference(replace(parent, partition=label, records=[]), receipt, schema, demo.DemoSelectionConfig(1, 20, 25))  # Sentinela vazia.
    with pytest.raises(demo.DemoSelectionError, match="^DEM-S002$"):  # Recibo não autorizado.
        demo.prepare_demo_reference(parent, replace(receipt, partition=label), schema, demo.DemoSelectionConfig(1, 20, 25))  # Apenas rótulo.


@pytest.mark.parametrize("tamper", ["parent_digest", "parent_count", "parent_record"])  # Corrompe vínculo original.
def test_parent_refusals(parent_chain, tamper):  # Não emite recibo de origem inválida.
    parent, receipt, schema = deepcopy(parent_chain)  # Isola alteração fictícia.
    if tamper == "parent_digest":  # Altera impressão.
        receipt = replace(receipt, partition_sha256="0" * 64)  # Divergência.
    elif tamper == "parent_count":  # Altera contador.
        receipt = replace(receipt, sample_count=receipt.sample_count + 1)  # Divergência.
    else:  # Altera valor protegido na fixture.
        parent.records[0]["Nodule Diameter"] += 1  # Divergência.
    with pytest.raises(demo.DemoSelectionError, match="^DEM-S002$") as err:  # Recusa sanitizada.
        demo.prepare_demo_reference(parent, receipt, schema, demo.DemoSelectionConfig(1, 20, 25))  # Não gera seleção.
    assert err.value.__cause__ is None  # Não propaga erro canônico.


@pytest.mark.parametrize("tamper", ["derived_record", "derived_digest", "parent_link", "derived_link", "count", "strategy", "flag", "order"])  # Corrompe derivação.
def test_derived_refusals(parent_chain, tamper):  # Reaudita prova de seleção.
    parent, original_receipt, schema = parent_chain  # Origem fictícia.
    derived, receipt, evidence = demo.prepare_demo_reference(*parent_chain, demo.DemoSelectionConfig(19, 20, 25))  # Seleção válida.
    if tamper == "derived_record":  # Altera conteúdo.
        derived.records[0]["Nodule Diameter"] += 1  # Divergência.
    elif tamper == "derived_digest":  # Altera recibo.
        receipt = replace(receipt, partition_sha256="0" * 64)  # Divergência.
    elif tamper == "parent_link":  # Altera vínculo de origem.
        evidence = replace(evidence, parent_partition_sha256="0" * 64)  # Divergência.
    elif tamper == "derived_link":  # Altera vínculo de destino.
        evidence = replace(evidence, derived_partition_sha256="0" * 64)  # Divergência.
    elif tamper == "count":  # Altera cardinalidade.
        evidence = replace(evidence, sample_count=True)  # Tipo estrito.
    elif tamper == "strategy":  # Altera versão.
        evidence = replace(evidence, strategy="unknown")  # Divergência.
    elif tamper == "flag":  # Tenta conferir autorização.
        evidence = replace(evidence, real_data_authorized=True)  # Divergência.
    else:  # Altera ordem.
        derived.records.reverse()  # Divergência.
    with pytest.raises(demo.DemoSelectionError, match="^DEM-S004$"):  # Recusa determinística.
        demo.validate_demo_reference(parent, original_receipt, schema, derived, receipt, evidence)  # Não corrige evidência.


def test_forged_compatible_receipt(parent_chain):  # Recibo nativo sozinho não comprova derivação.
    parent, original_receipt, schema = parent_chain  # Origem fictícia.
    derived, receipt, evidence = demo.prepare_demo_reference(*parent_chain, demo.DemoSelectionConfig(19, 20, 25))  # Seleção válida.
    derived.records[0]["Nodule Diameter"] += 1  # Altera valor sem mudar cardinalidade ou diagnóstico.
    receipt = replace(receipt, partition_sha256=splitting._partition_digest(derived.records))  # Simula reemissão incorreta.
    evidence = replace(evidence, derived_partition_sha256=receipt.partition_sha256)  # Simula vínculo adulterado.
    splitting.validate_partition(derived, receipt, schema)  # Pode verificar consistência interna, não origem.
    with pytest.raises(demo.DemoSelectionError, match="^DEM-S004$"):  # Reauditoria detecta adulteração.
        demo.validate_demo_reference(parent, original_receipt, schema, derived, receipt, evidence)  # Compara contra origem confiável.


@pytest.mark.parametrize("sizes,target,maximum,expected", [((4, 4, 4), 10, 12, 8), ((5, 7, 20), 10, 12, 12), ((512, 95, 1), 607, 607, 607), ((512, 96), 607, 607, 512), ((608, 10), 512, 607, None), ((2, 3), 6, 10, None)])  # Empate, teto e inviabilidade.
def test_prefix_oracles(sizes, target, maximum, expected):  # Usa contagens fictícias, sem partições.
    order = sorted((f"FAKE-{i}" for i in range(len(sizes))), key=lambda p: demo._patient_order(p, 7))  # Fixa sequência.
    counts = Counter(dict(zip(order, sizes, strict=True)))  # Associa tamanhos na ordem calculada.
    config = demo.DemoSelectionConfig(7, target, maximum)  # Configuração explícita.
    if expected is None:  # Não existe prefixo admissível.
        with pytest.raises(demo.DemoSelectionError, match="^DEM-S003$"):  # Falha sem truncar.
            demo._choose_patients(counts, config)  # Regra.
    else:  # Existe candidato admissível.
        chosen = demo._choose_patients(counts, config)  # Seleciona grupos.
        assert sum(counts[p] for p in chosen) == expected  # Oráculo de cardinalidade.
        assert chosen == frozenset(order[:len(chosen)])  # Exige prefixo, sem saltos.


def test_integrated_compatibility(tmp_path):  # Testa consumidor real com fixture inventada.
    _, _, parent, receipt, schema, representation = _chain(tmp_path)  # Cadeia artificial canônica.
    derived, new_receipt, evidence = demo.prepare_demo_reference(parent, receipt, schema, demo.DemoSelectionConfig(19, 32, 40))  # Subconjunto.
    demo.validate_demo_reference(parent, receipt, schema, derived, new_receipt, evidence)  # Reaudita na custódia.
    domain = geo.GeoDomain((6, 30, 120), (18, 90, 380))  # Domínio da fixture histórica.
    budget = iv.IntegratedBudget(replace(geo.GeoBudget(), sampling_attempts=1600), iv.TOTALS)  # Limites históricos.
    context, native_evidence = iv.prepare_integrated(derived, new_receipt, schema, representation, recorte="R-GEO", domain=domain, budget=budget)  # Prepara sem evoluir.
    assert len(context.native.reference.generator_rows()) == new_receipt.sample_count  # Confere referência derivada.
    assert native_evidence.partition_sha256 == evidence.derived_partition_sha256  # Confere vínculo.
    assert not native_evidence.real_data_authorized and not native_evidence.access_control_enforced  # Não promove autorização.
