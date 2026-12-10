"""Testes da orquestração R-SEM9 com fonte inteiramente artificial."""  # Sem dados de pesquisa.
from dataclasses import replace  # Plano reduzido.
import json  # Confere serialização.

import pytest  # Testes.
from lung_nodule_ga import semantic_pilot as pilot, typed_integration as typed  # APIs.

PLAN = pilot.SemanticPlan(seeds=(101,),population=8,generations=2,reference_target=32,reference_maximum=36,mixture_iterations=10)  # Pequena execução com a mesma pipeline.


def test_semantic_integrated_pilot(tmp_path):  # Cinco métodos de ponta a ponta.
    report = pilot.run_artificial(plan=PLAN,patients=80)  # Fixture com 320 anotações.
    assert report["source"]["annotations"]==320 and report["reference_size"]==32 and report["reference_patients"]==8  # Expansão e seleção.
    assert report["flow_count"]==10 and report["final_individual_count"]==80 and report["evolution_count"]==2  # Contagens.
    assert report["holdout_used"] is False and len(report["conditions"])==5 and len(report["controls"])==2  # Papéis.
    assert tuple(r["method"] for r in report["conditions"])==pilot.METHODS  # Métodos.
    assert len({r[key] for r in report["conditions"] for key in ("fit_seed","test_seed")})==10  # Fluxos independentes.
    assert all(r["quality"]["population_size"]==8 and r["quality"]["domain_violations"]==0 for r in report["conditions"])  # Saídas completas.
    assert all(r["discrimination"]["role_sizes"]==(8,8,8,8) for r in report["conditions"])  # Papéis de pacientes completos.
    assert all(c["role_patients"]==(2,2,2,2) for c in report["controls"])  # Quatro grupos separados.
    assert len(report["conditions"][0]["generation_test"]["history"])==3  # G0–G2.
    assert len(report["mixture_fits"])==1 and len(report["medians"])==5  # Ajuste por seed.
    out = tmp_path/"pilot"  # Destino novo.
    pilot.write_artificial_report(report,out)  # Exporta agregados.
    assert set(p.name for p in out.iterdir())=={"report.json","discrimination.png","quality.png","evolution.png"}  # Artefatos esperados.
    assert json.loads((out/"report.json").read_text(encoding="utf-8"))["flow_count"]==10  # JSON legível.
    with pytest.raises(FileExistsError):  # Nunca sobrescreve.
        pilot.write_artificial_report(report,out)  # Destino existente.


def test_semantic_role_allocation():  # Preserva grupos variáveis sem truncamento.
    records = []  # Observações fictícias.
    for p in range(12):  # Pacientes.
        for _ in range(3):  # Grupos com três anotações.
            records.append({pilot.GROUP_BY:f"FAKE-{p}",**dict(zip(pilot.GENES,(1,)*9,strict=True))})  # Linha válida.
    roles,counts = pilot._allocate_roles(records,101,4,6)  # Prefixos atingem seis.
    assert tuple(map(len,roles))==(6,6,6,6) and counts==(2,2,2,2)  # Não trunca.
    with pytest.raises(typed.TypedError,match="SEM-P003"):  # Teto insuficiente.
        pilot._allocate_roles(records,101,4,5)  # Não pula nem divide paciente.
    with pytest.raises(typed.TypedError,match="SEM-P003"):  # Falta de grupos.
        pilot._allocate_roles(records[:9],101,4,6)  # Sem saída parcial.


def test_semantic_pilot_rejects_bad_plan():  # Sem parâmetros arbitrários.
    with pytest.raises(typed.TypedError,match="SEM-P001"):  # Seeds repetidas.
        replace(PLAN,seeds=(101,101))  # Recusa.
    with pytest.raises(typed.TypedError,match="SEM-P001"):  # População acima do limite.
        replace(PLAN,population=65)  # Recusa.
    with pytest.raises(typed.TypedError,match="SEM-P003"):  # Fixture insuficiente para quatro papéis.
        pilot.run_artificial(plan=replace(PLAN,population=16),patients=40)  # Não gera antes de alocar.


def test_semantic_full_above_reduced_limit():  # Fixture acima de 607, sem dados reais.
    plan = replace(PLAN,reference_mode="full",mixture_iterations=2)  # Agenda pequena com evolução efetiva.
    reduced = pilot.run_artificial(plan=replace(plan,reference_mode="reduced"),patients=240)  # Controle histórico.
    full = pilot.run_artificial(plan=plan,patients=240)  # 672 anotações de treino.
    assert full["reference_size"]==672 and full["reference_patients"]==168  # Todos os grupos.
    assert reduced["reference_size"]==32 and full["flow_count"]==reduced["flow_count"]==10  # Mesma agenda.
    assert full["reference_energy_work"]["distances"]==672**2  # Termo único.
    for a,b in zip(reduced["conditions"],full["conditions"],strict=True):  # Todos os métodos.
        assert (a["fit_seed"],a["test_seed"])==(b["fit_seed"],b["test_seed"])  # Sementes preservadas.
        assert a["discrimination"]["role_sizes"]==b["discrimination"]["role_sizes"]  # Papéis preservados.
        assert b["quality"]["quality_distances_total"]-b["quality"]["quality_distances_computed"]==672**2  # Custo separado.
    for a,b in zip(reduced["controls"],full["controls"],strict=True):  # Controles não dependem de R.
        assert a["role_patients"]==b["role_patients"] and a["diagnostic_pass"]==b["diagnostic_pass"]  # Mesmos papéis.
        assert all(a["metrics"][k]==b["metrics"][k] for k in ("knn","logistic"))  # Equivalência exata.


def test_full_budget_and_mode():  # Limites explícitos e regressão.
    assert pilot.budget_for_plan(PLAN)==typed.TypedBudget()  # Padrão preservado.
    budget = pilot.budget_for_plan(replace(PLAN,reference_mode="full"))  # Teto novo.
    assert budget==replace(typed.TypedBudget(),quality_distances=25_000_000)  # Só qualidade muda.
    with pytest.raises(typed.TypedError,match="SEM-P001"):  # Modalidade desconhecida.
        replace(PLAN,reference_mode="automatic")  # Não seleciona automaticamente.
    with pytest.raises(typed.TypedError,match="TYP-E004"):  # Teto continua finito.
        replace(budget,quality_distances=25_000_001)  # Recusa.
