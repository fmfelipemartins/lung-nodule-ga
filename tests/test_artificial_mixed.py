"""Testes exclusivamente artificiais de F5 e rastreabilidade."""  # Delimita escopo.
import json  # Serializa evidência.
from math import nan, sqrt  # Exercita domínios e distâncias.
from random import Random  # Injeta RNG.
import pytest  # Fornece testes.
from lung_nodule_ga.evolution import Config  # Reutiliza configuração.
from lung_nodule_ga.artificial_mixed import mixed_fixture, valid, mixed_distance, vary_mixed, evolve_mixed, describe_mixed, study, ARMS  # Importa motor misto.
from lung_nodule_ga.artificial_repro import inspect  # Importa diagnóstico.


@pytest.mark.parametrize("row",[(0.,0.,0.,True,"A"),(0.,0.,0.,1.0,"A"),(0.,0.,0.,0,"A"),(0.,0.,0.,6,"A"),(0.,0.,0.,1,1),(0.,0.,0.,1,"D"),(nan,0.,0.,1,"A"),(5.,0.,0.,1,"A")])  # Exercita tipos e domínio.
def test_invalid(row):  # Confere rejeição.
    assert not valid(row)  # Não interpreta nominal como número.


def test_fixture_distance():  # Confere representação mista.
    ref = mixed_fixture()  # Cria referência.
    assert len(ref)==96 and all(valid(r) for r in ref) and ref==mixed_fixture()  # Confere determinismo.
    a=(0.,0.,0.,1,"A")  # Define ponto.
    assert mixed_distance(a,a)==0  # Confere identidade.
    assert mixed_distance(a,(0.,0.,0.,1,"B"))==pytest.approx(1/sqrt(5))  # Confere peso nominal.
    assert mixed_distance(a,(0.,0.,0.,1,"C"))==pytest.approx(mixed_distance(a,(0.,0.,0.,1,"B")))  # Confere ausência de ordem.
    assert mixed_distance(a,(0.,0.,0.,5,"A"))==pytest.approx(1/sqrt(5))  # Confere escala ordinal.


def test_operators():  # Confere operadores por tipo.
    a,b=(0.,0.,0.,1,"A"),(1.,1.,1.,5,"B")  # Define pais.
    child,alpha,donors,mask=vary_mixed(a,b,Config(crossover=1,mutation=0),Random(1))  # Exercita herança.
    assert valid(child) and child[3]==(a,b)[donors[0]][3] and child[4]==(a,b)[donors[1]][4]  # Confere herança discreta.
    child,_,_,mask=vary_mixed(a,b,Config(crossover=0,mutation=1,sigma=0),Random(1))  # Exercita mutação discreta.
    assert child[3]==2 and child[4]!="A" and all(mask)  # Confere passo e troca.
    child,_,_,mask=vary_mixed(a,b,Config(crossover=0,mutation=1,sigma=0),Random(1),False)  # Exercita ablação.
    assert child==a and mask==(True,True,True,False,False)  # Confere efeito isolado.


def test_metrics_joint():  # Confere dependência sem alteração de marginais.
    a=((0.,0.,0.,1,"A"),(1.,1.,1.,5,"B"))  # Cria associação.
    b=((0.,0.,0.,1,"B"),(1.,1.,1.,5,"A"))  # Inverte nominal.
    m=describe_mixed(a,b)  # Avalia troca.
    assert m["nominal_tv"]==m["ordinal_w1"]==m["continuous_w1_mean"]==0  # Confere marginais iguais.
    assert m["ordinal_nominal_tv"]==1 and m["energy_v"]>0  # Confere dependência alterada.


def test_ledger_and_repeat():  # Confere genealogia e determinismo local.
    config=Config(population=8,generations=3,seed=11,mutation=.2)  # Usa orçamento pequeno.
    a,b=evolve_mixed(config),evolve_mixed(config)  # Repete execução.
    assert a["ledger"]==b["ledger"] and a["history"]==b["history"]  # Confere resultado sem tempos.
    assert len(a["ledger"])==32==a["evaluated"]+a["rejected"]  # Confere conservação.
    assert all(valid(p) for p in a["final"])  # Confere domínio.
    for p in a["ledger"][8:]:  # Confere filhos.
        assert all(i in a["history"][p.generation-1] for i in p.parents)  # Verifica progenitores.


def test_mixed_study(capsys):  # Executa protocolo completo.
    r=study()  # Gera dados inventados.
    assert len(r["rows"])==12 and len(r["diagnostics"])==3  # Confere condições.
    for seed in (11,23,47):  # Confere blocos.
        subset=[x for x in r["rows"] if x["seed"]==seed]  # Seleciona seed.
        assert {x["arm"] for x in subset}==set(ARMS) and all(x["domain_violations"]==0 for x in subset)  # Confere completude.
    for d in r["diagnostics"]:  # Confere orçamento.
        assert all(d[k]["evaluated"]+d[k]["rejected"]==1984 for k in ARMS[2:])  # Confere propostas.
    with capsys.disabled():  # Registra resumo artificial.
        print("M5_ROWS "+json.dumps(r["rows"],allow_nan=False,sort_keys=True))  # Emite resultados.
        print("M5_COST "+json.dumps(r["diagnostics"],allow_nan=False,sort_keys=True))  # Emite contadores.


def test_repro_trace(capsys):  # Executa diagnóstico de etapas.
    r=inspect()  # Reproduz seed 11 e treino 1011.
    assert all(len(s["ids"])==len(s["genes"])==len(s["costs"])==31 for s in r["stages"].values())  # Confere trajetória.
    assert all(0<=r[m][k]<=1 for m in ("knn","logistic") for k in ("balanced_accuracy","roc_auc"))  # Confere métricas.
    with capsys.disabled():  # Emite hashes da fixture artificial.
        print("A3_REPRO_TRACE "+json.dumps(r,allow_nan=False,sort_keys=True))  # Registra diagnóstico.
