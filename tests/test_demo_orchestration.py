"""Testes da agenda demonstrativa com origem exclusivamente inventada."""  # Nenhum dado real ou holdout materializado.

import csv  # Escreve apenas fixture temporária.
import json  # Lê contrato versionado.
import random  # Confere isolamento do RNG global.
from copy import deepcopy  # Fotografia protegida das entradas fictícias.
from dataclasses import replace  # Injeta inconsistências deliberadas.
from itertools import combinations  # Audita disjunção de papéis.
from random import Random  # RNG local da fixture.

import pytest  # Testes parametrizados.
from lung_nodule_ga import demo_orchestration as demo, demo_selection as selection  # Novas interfaces.
from lung_nodule_ga import geo_integration as geo, integrated_validation as iv, split  # Contratos canônicos.
from lung_nodule_ga.curation import curate_records  # Curadoria fictícia.
from lung_nodule_ga.expansion import expand_records  # Expansão fictícia.
from lung_nodule_ga.loader import load_records  # Ingestão fictícia.
from lung_nodule_ga.provenance import read_schema  # Lê contrato versionado.
from test_typed_integration import DOCS, FIELDS, law  # Lei inteiramente inventada do teste histórico.

DOMAIN = geo.GeoDomain((6, 30, 120), (18, 90, 380))  # Domínio exclusivamente artificial.
BUDGET = iv.IntegratedBudget(replace(geo.GeoBudget(), sampling_attempts=1600), iv.TOTALS)  # Tetos existentes.
PLAN = demo.DemoPlan(selection.DemoSelectionConfig(19, 64, 607), (101, 203), 5, .9, 1/3, .15)  # Parâmetros apenas da fixture; não são escolha científica real.


@pytest.fixture(scope="module")  # Gera uma única origem fictícia.
def chain(tmp_path_factory):  # Sem ler dados reais.
    schema = read_schema(DOCS / "schema.json")  # Contrato.
    representation = json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))  # Contrato.
    path = tmp_path_factory.mktemp("demo_orchestration") / "invented.csv"  # Temporário exclusivo.
    rng = Random(803)  # Lei independente da seleção e dos geradores.
    with path.open("x", encoding="utf-8", newline="") as stream:  # Escrita exclusivamente artificial.
        writer = csv.DictWriter(stream, fieldnames=[*schema["identifiers"], *schema["annotation_fields"]], lineterminator="\n")  # Estrutura canônica.
        writer.writeheader()  # Cabeçalho.
        for p in range(1, 321):  # 320 pacientes fictícios, dois registros de anotação cada.
            row = dict(zip(schema["identifiers"], (f"FAKE-DEMO-{p:04d}", "FAKE-STUDY", "FAKE-SERIES", "FAKE-NODULE"), strict=True))  # IDs inventados.
            pair = tuple(law(1+(p-1)%64, a, rng) for a in (0, 1))  # Lei histórica dentro do domínio fictício.
            for field, spec in schema["annotation_fields"].items():  # Preenche listas simultaneamente.
                values = [r[FIELDS.index(field)] for r in pair] if field in FIELDS else [[1, 2, 3], [1, 2, 3]] if spec["type"] == "vector3" else [1, 1]  # Metadados fictícios.
                row[field] = repr(values)  # Serializa listas.
            writer.writerow(row)  # Grava origem inventada.
    curated = curate_records(expand_records(load_records(path, schema), schema), schema)  # Fundação.
    result = split.split_records(curated, schema, split.SplitConfig(712, (2, 1, 1)))  # Segregação fictícia.
    parent, parent_receipt = split.prepare_partition(curated, result, schema, "train")  # Materializa treino fictício.
    validation, validation_receipt = split.prepare_partition(curated, result, schema, "validation")  # Materializa validação fictícia; nunca holdout.
    derived, receipt, evidence = selection.prepare_demo_reference(parent, parent_receipt, schema, PLAN.selection)  # Seleção 04.1.
    assert (len(parent.records), len(validation.records), len(derived.records)) == (320, 160, 64)  # Oráculo de cardinalidade.
    return parent, parent_receipt, derived, receipt, evidence, validation, validation_receipt, schema, representation  # Não retorna origem integral.


def test_nominal_budget():  # Verifica todos os contadores do desenho aprovado.
    plan = replace(PLAN, selection=selection.DemoSelectionConfig(19, 512, 607))  # Alvo nominal.
    expected = dict.fromkeys(dict(iv.TOTALS), 0)  # Inventário completo.
    expected.update(evolutions=4, proposals=640, fitness_distances=327680, dominance_pairs_bound=40192, populations=20, lines=640, attempts=13056, gmm_components_rows=78336, quality_reports=10, quality_distances=3153920, discrimination_reports=14, knn_distances=57344, gradient_terms=3584000, auc_pairs=14336, preparations=1, fits=1)  # Oráculo independente do cálculo.
    assert demo.preflight(plan, 512, BUDGET) == expected  # Contadores exatos.
    assert demo.preflight(plan, 607, BUDGET)["quality_distances"] == 4308170  # Última cardinalidade admissível.
    with pytest.raises(demo.DemoOrchestrationError, match="^DEM-O002$"):  # Não amplia teto.
        demo.preflight(plan, 608, BUDGET)  # Excedente.


@pytest.mark.parametrize("change", [{"reference": 63}, {"population": 31}, {"generations": 3}, {"proposals": 159}, {"fitness_distances": 10239}, {"dominance_pairs": 10047}, {"sampling_attempts": 1599}, {"gmm_components_rows": 9791}, {"quality_distances": 14335}, {"knn_distances": 4095}, {"gradient_terms": 255999}, {"auc_pairs": 1023}])  # Tetos por operação.
def test_per_call_refusal(change):  # Recusa antes de motores.
    with pytest.raises(demo.DemoOrchestrationError, match="^DEM-O002$"):  # Falha fixa.
        demo.preflight(PLAN, 64, replace(BUDGET, per_call=replace(BUDGET.per_call, **change)))  # Um recurso insuficiente.


@pytest.mark.parametrize("resource", ["evolutions", "proposals", "fitness_distances", "dominance_pairs_bound", "populations", "lines", "attempts", "gmm_components_rows", "quality_reports", "quality_distances", "discrimination_reports", "knn_distances", "gradient_terms", "auc_pairs", "preparations", "fits"])  # Cada recurso não nulo.
def test_aggregate_refusal(resource):  # Recusa qualquer excedente agregado.
    planned = demo.preflight(PLAN, 64, BUDGET)  # Agenda válida.
    aggregate = tuple((key, planned[key]-1 if key == resource else cap) for key, cap in iv.TOTALS)  # Reduz apenas um teto.
    with pytest.raises(demo.DemoOrchestrationError, match="^DEM-O002$"):  # Sem execução parcial.
        demo.preflight(PLAN, 64, replace(BUDGET, aggregate=aggregate))  # Orçamento insuficiente.


@pytest.mark.parametrize("changes", [{"seeds": (101, 101)}, {"seeds": (True, 203)}, {"seeds": (19, 203)}, {"seeds": (101, 2**64)}, {"k": 0}, {"crossover": 1.1}, {"mutation": -1.}, {"sigma": float("nan")}])  # Tipos, colisões e operadores.
def test_plan_invalid(changes):  # Sem parâmetros silenciosos.
    with pytest.raises(demo.DemoOrchestrationError, match="^DEM-O001$"):  # Falha fixa.
        replace(PLAN, **changes)  # Configuração inválida.


def test_seed_flows():  # Sementes independentes em RNG, sem consumo global.
    state = random.getstate()  # Fotografia anterior.
    values = [demo.derive_seed(s, p, m) for s in PLAN.seeds for p in ("train", "test") for m in demo.METHODS]  # Vinte gerações.
    values += [demo.derive_seed(s, "roles") for s in PLAN.seeds]  # Dois fluxos de papéis.
    assert len(set(values)) == 22 and all(0 <= v < 2**64 for v in values)  # Não reutiliza fluxos.
    assert values[0] == demo.derive_seed(PLAN.seeds[0], "train", demo.METHODS[0])  # Determinismo.
    assert random.getstate() == state  # Sem RNG global.


def test_group_roles_with_omissions():  # Exercita truncamento apenas avaliativo.
    rows = [{split.GROUP_BY: f"FAKE-{p}", "source_record_number": p+1, "annotation_index": a, **dict(zip(demo.GENES, (12., 60., 250.), strict=True))} for p in range(44) for a in range(3)]  # 132 linhas, grupos de três.
    first = demo._allocate_roles(rows, 123, DOMAIN)  # Onze grupos reservados por papel.
    second = demo._allocate_roles(rows, 123, DOMAIN)  # Replay somente da seleção.
    assert first == second and first.omitted == (1, 1, 1, 1)  # Excedente explícito.
    assert all(len(r) == 32 for r in first.rows)  # Classes balanceadas.
    assert all(not (a & b) for a, b in combinations(first.patients, 2))  # Disjunção total de pacientes.
    assert all(tuple(sorted(loc)) == loc for loc in first.localizers)  # Ordem original.
    assert len(set().union(*first.patients)) == 44  # Nenhum excedente migra de papel.
    with pytest.raises(demo.DemoOrchestrationError, match="^DEM-O003$"):  # Não completa com reposição.
        demo._allocate_roles(rows[:-3], 123, DOMAIN)  # Grupos insuficientes.


@pytest.mark.parametrize("tamper", ["config", "receipt", "foreign_manifest", "patient_overlap", "holdout_label", "domain", "budget", "k"] )  # Falhas antes da preparação do motor.
def test_early_refusal(chain, monkeypatch, tamper):  # Sentinelas fictícias; sem acesso a holdout.
    args = list(deepcopy(chain))  # Isola alteração.
    plan, domain, budget = PLAN, DOMAIN, BUDGET  # Valores autorizados da fixture.
    if tamper == "config":  # Derivação válida mas configuração diferente da esperada.
        args[2:5] = selection.prepare_demo_reference(args[0], args[1], args[7], replace(PLAN.selection, seed=21))  # Não falsifica recibo.
    elif tamper == "receipt":  # Recibo da validação adulterado.
        args[6] = replace(args[6], partition_sha256="0"*64)  # Inconsistência.
    elif tamper == "foreign_manifest":  # Vínculos estruturalmente compatíveis mas de outro manifesto.
        args[5] = replace(args[5], manifest_sha256="0"*64)  # Origem incompatível.
        args[6] = replace(args[6], manifest_sha256="0"*64)  # Recibo compatível internamente.
    elif tamper == "patient_overlap":  # Reapresenta treino fictício como validação.
        args[5] = replace(args[0], partition="validation")  # Mesmo conteúdo.
        args[6] = replace(args[1], partition="validation")  # Recibo consistente, não autenticado.
    elif tamper == "holdout_label":  # Apenas sentinela textual, sem linhas.
        args[5] = replace(args[5], partition="holdout", records=[])  # Não materializa partição.
    elif tamper == "domain":  # Nenhum valor da validação cabe.
        domain = geo.GeoDomain((1, 1, 1), (2, 2, 2))  # Domínio fictício incompatível.
    elif tamper == "budget":  # Recurso insuficiente.
        budget = replace(BUDGET, per_call=replace(BUDGET.per_call, population=31))  # Recusa precoce.
    else:  # Vizinhança maior que referência.
        plan = replace(PLAN, k=65)  # Parâmetro inviável.
    def forbidden(*args, **kwargs):  # Espião de fronteira.
        raise AssertionError("motor chamado antes de validar agenda")  # Não deve ser alcançado.
    monkeypatch.setattr(iv, "prepare_integrated", forbidden)  # Bloqueia preparação.
    with pytest.raises(demo.DemoOrchestrationError, match="^DEM-O00[234]$") as error:  # Recusa sanitizada.
        demo.run_demo(*args, plan=plan, domain=domain, budget=budget)  # Não executa motores.
    assert error.value.__cause__ is None  # Sem exceção encadeada com dados.


def test_full_artificial_agenda(chain, monkeypatch):  # Única execução integral planejada do ensaio fictício.
    calls = {name: 0 for name in ("prepare_integrated", "fit_integrated", "generate_integrated", "describe_integrated", "evaluate_integrated")}  # Audita chamadas.
    def track(name, original):  # Encapsula apenas no teste.
        def counted(*args, **kwargs):  # Preserva a implementação real.
            calls[name] += 1  # Registra chamada.
            return original(*args, **kwargs)  # Não simula resultado.
        return counted  # Espião.
    for name in calls:  # Instrumenta fronteiras.
        monkeypatch.setattr(iv, name, track(name, getattr(iv, name)))  # Restaura após teste.
    before = deepcopy(chain)  # Confere não mutação das entradas.
    state = random.getstate()  # RNG global.
    result = demo.run_demo(*chain, plan=PLAN, domain=DOMAIN, budget=BUDGET)  # Motor e avaliadores reais, dados inventados.
    assert calls == dict(prepare_integrated=1, fit_integrated=1, generate_integrated=20, describe_integrated=10, evaluate_integrated=14)  # Sem refit ou repetição oculta.
    assert len(result.conditions) == 10 and len(result.controls) == 4 and len(result.reference) == 64  # Agenda completa.
    assert tuple((c.seed, c.method) for c in result.conditions) == tuple((s, m) for s in PLAN.seeds for m in demo.METHODS)  # Ordem fixa.
    assert tuple((s, name) for s, name, _ in result.controls) == tuple((s, n) for s in PLAN.seeds for n in ("negative", "positive"))  # Controles completos.
    assert all(len(c.train_population) == len(c.test_population) == 32 and c.train_population is not c.test_population for c in result.conditions)  # Papéis separados.
    assert all({"knn", "logistic"} <= c.discrimination.keys() for c in result.conditions)  # Ambos avaliadores.
    assert all(c.quality["domain_violations"] == 0 for c in result.conditions)  # Domínio, não plausibilidade clínica.
    assert all(result.actual[k] <= result.planned[k] for k in result.planned)  # Contabilidade.
    assert result.actual["proposals"] == 640 and result.actual["populations"] == 20  # Sem população parcial.
    assert all(not (a & b) for role in result.roles for a, b in combinations(role.patients, 2))  # Pacientes disjuntos por semente.
    assert not any({r[split.GROUP_BY] for r in chain[0].records} & groups for role in result.roles for groups in role.patients)  # Disjunção do treino completo.
    assert split._same(chain, before) and random.getstate() == state  # Sem mutação ou RNG global.
    assert not result.native_evidence.real_data_authorized and not result.selection_evidence.real_data_authorized  # Não promove autorização.
    assert "FAKE-" not in repr(result) and "FAKE-" not in repr(result.roles[0])  # Repr não expõe grupos.
