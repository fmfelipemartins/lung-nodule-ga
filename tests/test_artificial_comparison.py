"""Testes do protocolo F6 com fixtures exclusivamente artificiais."""  # Delimita escopo.
import json  # Registra evidência.
from random import Random  # Fornece sorteios.
import pytest  # Valida propriedades.
from lung_nodule_ga.artificial import fixture  # Importa referência A3.
from lung_nodule_ga.artificial_mixed import mixed_fixture, valid  # Importa referência M5.
from lung_nodule_ga.artificial_baselines import fit_gaussian,fit_mixture,fit_conditional,sample  # Importa baselines.
from lung_nodule_ga.artificial_comparison import mixed_evaluate,study,A3_ARMS,M5_ARMS,CONTROLS  # Importa estudo.
from lung_nodule_ga.evolution import in_domain  # Confere domínio.


def test_gaussian():  # Confere fatoração regularizada.
    model=fit_gaussian(((0.,0.,0.),(2.,2.,2.)))  # Ajusta referência analítica.
    assert model.center==(1.,1.,1.)  # Confere média.
    for i in range(3):  # Verifica matriz reconstruída.
        for j in range(3):  # Percorre covariâncias.
            assert sum(model.lower[i][k]*model.lower[j][k] for k in range(3))==pytest.approx(1.01 if i==j else 1.)  # Confere Cholesky.
    assert model.draw(Random(3))==model.draw(Random(3))  # Confere repetibilidade.


def test_gmm():  # Confere EM e amostragem.
    model=fit_mixture(fixture())  # Ajusta mistura diagonal.
    assert sum(model.weights)==pytest.approx(1) and min(model.weights)>0  # Confere massas.
    assert len(model.log_likelihood)==51 and all(v>=.01 for c in model.variances for v in c)  # Confere piso.
    assert all(b>=a-1e-8 for a,b in zip(model.log_likelihood,model.log_likelihood[1:]))  # Confere progresso EM na fixture.
    rows,n=sample(model,11,in_domain)  # Gera população.
    assert len(rows)==64 and n>=64 and all(in_domain(r) for r in rows)  # Confere orçamento e domínio.


def test_conditional():  # Confere tipos e suporte discreto.
    ref=mixed_fixture()  # Cria referência.
    model=fit_conditional(ref)  # Ajusta condicional.
    assert set(model.pairs)=={r[3:] for r in ref}  # Confere suporte.
    rows,n=sample(model,11,valid)  # Gera população.
    assert len(rows)==64 and n>=64 and all(valid(r) and r[3:] in model.pairs for r in rows)  # Confere domínio e tipos.


def test_rejection_limit():  # Confere falha explícita.
    model=fit_gaussian(fixture())  # Cria modelo.
    with pytest.raises(ArithmeticError,match="F6_SAMPLE_EXHAUSTED"):  # Exige ausência de sucesso parcial.
        sample(model,11,lambda _:False,size=2,limit=3)  # Força rejeição.


def test_mixed_discriminator():  # Confere controles analíticos.
    a=((0.,0.,0.,1,"A"),)*8  # Cria classe negativa.
    b=((0.,0.,0.,5,"C"),)*8  # Cria classe positiva.
    equal=mixed_evaluate(a,a,a,a)  # Avalia classes idênticas.
    separated=mixed_evaluate(a,b,a,b)  # Avalia classes separadas.
    assert all(m["roc_auc"]==.5 and m["balanced_accuracy"]==.5 for m in equal.values())  # Confere controle nulo.
    assert all(m["roc_auc"]==1 and m["balanced_accuracy"]==1 for m in separated.values())  # Confere sensibilidade.


def test_comparison(capsys):  # Executa todos os braços.
    result=study()  # Executa F6 artificial.
    rows=result["rows"]  # Recupera condições.
    assert len(rows)==51 and len(result["costs"])==3  # Confere desenho.
    for space,arms in (("A3",A3_ARMS),("M5",M5_ARMS)):  # Audita representações.
        for seed in (11,23,47):  # Audita blocos.
            subset=[r for r in rows if r["seed"]==seed and r["space"]==space]  # Seleciona bloco.
            assert {r["arm"] for r in subset}==set(arms+CONTROLS)  # Confere braços.
            assert all(r.get("violations",0)==0 for r in subset)  # Confere domínio dos geradores.
            assert all(0<=r[m][k]<=1 for r in subset for m in ("knn","logistic") for k in ("roc_auc","balanced_accuracy"))  # Confere métricas.
    with capsys.disabled():  # Registra evidência artificial.
        print("F6_ROWS "+json.dumps(rows,allow_nan=False,sort_keys=True))  # Emite resumo completo.
        print("F6_COST "+json.dumps({k:v for k,v in result.items() if k!="rows"},allow_nan=False,sort_keys=True))  # Emite custos e ajuste.
