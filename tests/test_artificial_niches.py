"""Testes de cobertura e discriminação artificial."""  # Delimita escopo.
import json  # Serializa resultados.
import pytest  # Fornece testes.
from lung_nodule_ga.evolution import Proposal, Scale  # Reutiliza tipos.
from lung_nodule_ga.artificial_niches import fit_niches, quotas, coverage, NicheSurvival, evaluate_logistic, study, ARMS  # Importa protocolo.


def test_niches_and_quotas():  # Confere partição determinística.
    ref = ((0.,0.,0.),(1.,0.,0.),(10.,0.,0.),(11.,0.,0.))  # Cria dois agrupamentos.
    assert fit_niches(ref,2)==((.5,0.,0.),(10.5,0.,0.))  # Confere centros.
    assert quotas((1,1,1),5)==(2,2,1)  # Confere desempate.
    assert sum(quotas((13,21,5,9),64))==64  # Confere conservação.
    with pytest.raises(ValueError):  # Rejeita quantidade inválida.
        fit_niches(ref,5)  # Excede pontos únicos.


def test_coverage_identity():  # Confere métricas analíticas.
    ref = ((0.,0.,0.),(1.,0.,0.))  # Cria referência.
    same = coverage(ref,ref,ref)  # Avalia identidade.
    assert same["niche_tv"]==0 and same["occupied_fraction"]==1 and same["reverse_nearest_mean"]==0  # Confere identidade.
    bad = coverage(ref,(ref[0],ref[0]),ref)  # Cria concentração.
    assert bad["niche_tv"]==.5 and bad["occupied_fraction"]==.5 and bad["reverse_nearest_mean"]==.5 and bad["unique_fraction"]==.5  # Confere perda de cobertura.


def test_niche_survival_shortfall():  # Confere fallback quando faltam candidatos.
    ref = tuple((float(i),0.,0.) for i in range(4))  # Cria quatro nichos.
    scale = Scale((0.,0.,0.),(1.,1.,1.),(False,False,False))  # Define identidade.
    selector = NicheSurvival(ref,4)  # Aloca uma vaga por nicho.
    pool = [Proposal(i,0,(0.,0.,0.),(float(i),float(i))) for i in range(8)]  # Concentra candidatos.
    output = selector(pool,4,scale,ref)  # Aplica fallback.
    assert [p.id for p in output]==[0,1,2,3] and selector.shortfall==[3]  # Confere preenchimento global.


def test_logistic_separation():  # Verifica controle analítico.
    scale = Scale((0.,0.,0.),(1.,1.,1.),(False,False,False))  # Define identidade.
    a = ((-1.,0.,0.),)*8  # Cria classe negativa.
    b = ((1.,0.,0.),)*8  # Cria classe positiva.
    assert evaluate_logistic(a,b,a,b,scale)["balanced_accuracy"]==1  # Confere separação.
    assert evaluate_logistic(a,a,a,a,scale)["roc_auc"]==.5  # Confere empates.


def test_niche_study(capsys):  # Executa protocolo pré-especificado.
    result = study()  # Gera somente fixture.
    assert len(result["rows"])==24 and len(result["diagnostics"])==3  # Confere completude.
    for seed in (11,23,47):  # Confere blocos.
        rows = [r for r in result["rows"] if r["seed"]==seed]  # Seleciona bloco.
        assert set(r["arm"] for r in rows)==set(ARMS)|{"negative_control","positive_control"}  # Confere braços.
        assert all(0<=r[m][k]<=1 for r in rows for m in ("knn","logistic") for k in ("balanced_accuracy","roc_auc"))  # Confere métricas.
        assert all(r.get("domain_violations",0)==0 for r in rows)  # Confere domínio.
        assert all(sum(r["population_counts"])==64 for r in rows if r["arm"] in ARMS)  # Confere ocupação.
    for d in result["diagnostics"]:  # Confere orçamento.
        for part in ("train","test"):  # Percorre conjuntos.
            assert all(r["proposals"]==1984==r["evaluated"]+r["rejected"] for r in d[part].values())  # Confere propostas.
            assert sum(d[part]["nsga2_niche"]["target"])==64  # Confere quotas.
    with capsys.disabled():  # Emite evidência artificial.
        print("A3_NICHE_ROWS "+json.dumps(result["rows"],allow_nan=False,sort_keys=True))  # Registra resultados.
        print("A3_NICHE_COST "+json.dumps(result["diagnostics"],allow_nan=False,sort_keys=True))  # Registra custos.
