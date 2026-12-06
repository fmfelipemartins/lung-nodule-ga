"""Testes tecnológicos da intervenção artificial F2/F4."""  # Define escopo.
import json  # Serializa evidências.
import pytest  # Fornece testes.
from lung_nodule_ga.evolution import Proposal, Scale, survive, Config, evolve, fit_scale  # Reutiliza núcleo.
from lung_nodule_ga.artificial import energy, fixture  # Reutiliza métricas.
from lung_nodule_ga.artificial_fidelity import EnergySwap, discrimination_metrics, scores_knn, sample_reference, study, ARMS  # Importa intervenção.


def test_energy_swap_exact():  # Compara delta com energia calculada diretamente.
    scale = Scale((0.,0.,0.), (1.,1.,1.), (False,False,False))  # Define transformação identidade.
    pool = [Proposal(i,0,(float(x),0.,0.),(float(i),float(i))) for i,x in enumerate((3,4,0,1))]  # Cria seleção inicial ruim.
    ref = ((0.,0.,0.),(1.,0.,0.))  # Define referência inventada.
    initial = survive(pool,2)  # Recupera seleção NSGA.
    selector = EnergySwap()  # Cria intervenção.
    output = selector(pool,2,scale,ref)  # Executa troca.
    before, after = energy(ref,tuple(p.genes for p in initial)), energy(ref,tuple(p.genes for p in output))  # Calcula energias.
    options = [energy(ref,tuple((new if p.id==old.id else p).genes for p in initial)) for old in initial for new in pool if new not in initial]  # Enumera trocas.
    assert after == pytest.approx(min(options)) and after < before  # Confere melhor troca.
    assert selector.deltas[0] == pytest.approx(after-before) and selector.attempts == 4  # Confere delta e orçamento.


def test_discrimination_metrics():  # Confere valores analíticos.
    assert discrimination_metrics([0,0],[1,1])["roc_auc"] == 1  # Confere separação perfeita.
    assert discrimination_metrics([.5,.5],[.5,.5])["roc_auc"] == .5  # Confere empates.
    assert discrimination_metrics([.5],[.5])["balanced_accuracy"] == .5  # Confere BA nula.
    assert discrimination_metrics([1],[0])["roc_auc"] == 0  # Confere inversão.


def test_knn_ties():  # Confere independência da ordem em empates.
    scale = Scale((0.,0.,0.),(1.,1.,1.),(False,False,False))  # Define identidade.
    p = ((0.,0.,0.),)  # Usa pontos coincidentes.
    assert scores_knn(p,p,p,scale,k=1) == [.5]  # Fraciona empate.


def test_reference_seed():  # Confere separação dos sorteios.
    assert sample_reference(1) == sample_reference(1) != sample_reference(2)  # Confere determinismo local.


def test_study(capsys):  # Executa e registra piloto completo.
    result = study()  # Usa apenas fixture artificial.
    rows = result["rows"]  # Recupera métricas.
    assert len(rows) == 18 and len(result["diagnostics"]) == 3  # Confere todos os blocos.
    for seed in (11,23,47):  # Confere cada bloco.
        subset = [r for r in rows if r["seed"] == seed]  # Seleciona seed.
        assert set(r["arm"] for r in subset) == set(ARMS)|{"negative_control","positive_control"}  # Confere controles.
        assert all(0 <= r["balanced_accuracy"] <= 1 and 0 <= r["roc_auc"] <= 1 for r in subset)  # Confere domínio métrico.
        assert all(r.get("domain_violations",0)==0 for r in subset)  # Confere domínio gerativo.
    for block in result["diagnostics"]:  # Confere orçamento.
        for part in ("train","test"):  # Audita ambas as populações.
            d = block[part]  # Recupera diagnóstico.
            assert d["proposals"] == [1984,1984] and all(a+b==1984 for a,b in zip(d["evaluated"],d["rejected"]))  # Confere conservação.
            assert 0 <= d["accepted"] <= 30 and len(d["deltas"])==d["accepted"] and all(x<0 for x in d["deltas"])  # Confere intervenção.
    with capsys.disabled():  # Registra evidência exclusivamente artificial.
        print("A3_FID_DISC " + json.dumps(rows, allow_nan=False, sort_keys=True))  # Publica resumo em log privado.
        print("A3_FID_COST " + json.dumps(result["diagnostics"], allow_nan=False, sort_keys=True))  # Registra custo.
