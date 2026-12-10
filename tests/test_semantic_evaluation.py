"""Oráculos artificiais da avaliação pós-geração R-SEM9."""  # Sem dados reais.
from dataclasses import replace  # Limites dirigidos.
from math import sqrt  # Distâncias analíticas.

import pytest  # Testes.
from lung_nodule_ga import semantic_evaluation as sem, typed_integration as typed, typed_evaluation as ev  # APIs.
from test_typed_integration import SEM9, BUDGET, _ctx  # Fixture artificial.

LOW = (1,)*9  # Extremo documental.
HIGH = (5,4,6,5,5,5,5,5,5)  # Extremo oposto.


def _repeat(row,n):  # Objetos de papel distintos.
    return tuple(row for _ in range(n))  # Preserva multiplicidade.


def test_semantic_quality():  # Identidade, novidade e dispersão.
    ctx = _ctx((LOW,)*6,SEM9)  # Referência constante fictícia.
    pop = (LOW,HIGH)  # Metade inédita.
    report = sem.describe_semantic(ctx,pop,comparison=_repeat(HIGH,6),budget=BUDGET)  # Comparação externa.
    assert report["internal_distance_mean"] == pytest.approx(1) and report["internal_pairs"]==1  # Distância máxima.
    assert report["exact_match_rate"]==report["novel_profile_fraction"]==.5 and report["unique_fraction"]==1  # Novidade e diversidade.
    assert report["train"]["profile_tv"]==report["comparison"]["profile_tv"]==.5  # TV conjunta.
    assert report["train"]["ordinal_w1"]==pytest.approx((.5,)*7) and report["train"]["nominal_tv"]==(.5,.5)  # Todos os genes.
    assert report["nearest_mean"]==pytest.approx(.5) and report["reverse_mean"]==0  # Ida e volta.
    freq = report["frequencies"]["population"]  # Frequências completas.
    assert freq["Nodule Internal Structure"]=={1:.5,2:0.,3:0.,4:.5} and freq["Nodule Malignancy"]=={1:.5,2:0.,3:0.,4:0.,5:.5}  # Nominal e último ordinal.
    assert report["quality_distances_total"]==report["quality_distances"]+1  # Custo.
    with pytest.raises(typed.TypedError,match="TYP-E004"):  # Limite adicional.
        sem.describe_semantic(ctx,pop,comparison=_repeat(HIGH,6),budget=replace(BUDGET,quality_distances=report["quality_distances"]))  # Falha antes de cálculo.
    assert sem.describe_semantic(ctx,(LOW,),budget=BUDGET)["internal_distance_mean"] is None  # Sem pares.


def test_semantic_dependence():  # Marginais iguais, dependência invertida, inclui malignidade.
    a,b = LOW,LOW[:-1]+(5,)  # Dois níveis.
    c,d = (1,4)+a[2:],(1,4)+b[2:]  # Segundo nível nominal.
    ctx = _ctx((a,)*3+(d,)*3,SEM9)  # Concordantes.
    quality = sem.describe_semantic(ctx,(b,c),budget=BUDGET)["train"]  # Discordantes.
    assert quality["ordinal_w1"]==(0.,)*7 and quality["nominal_tv"]==(0.,0.)  # Marginais idênticas.
    assert quality["discrete_contingency_tv"]["2-9"]==quality["profile_tv"]==1  # Dependência perdida.
    assert quality["energy_v"]>0  # Métrica multivariada.


def test_semantic_positive_control_64():  # Tamanho nominal do piloto.
    ctx = _ctx((LOW,)*6,SEM9)  # Referência fictícia.
    groups = tuple(_repeat(row,64) for row in (LOW,HIGH,LOW,HIGH))  # Quatro objetos separados.
    report = sem.discriminate_semantic(ctx,*groups,budget=BUDGET,control="positive")  # 64 por papel.
    assert report["features"]==171 and report["gradient_terms"]==400*128*171 and report["knn_distances"]==128**2  # Orçamento.
    for name in ("knn","logistic"):  # Separação conhecida.
        assert report[name]["balanced_accuracy"]==report[name]["roc_auc"]==1  # Oráculo.


def test_semantic_negative_control_unequal():  # Mesma distribuição, tamanhos distintos.
    ctx = _ctx((LOW,)*6,SEM9)  # Referência fictícia.
    groups = tuple(_repeat(LOW,n) for n in (7,6,9,8))  # Nenhum truncamento.
    report = sem.discriminate_semantic(ctx,*groups,budget=BUDGET,control="negative")  # Empates exatos.
    assert report["role_sizes"]==(7,6,9,8)  # Preserva cardinalidade.
    for name in ("knn","logistic"):  # Sem separabilidade.
        assert report[name]["balanced_accuracy"]==report[name]["roc_auc"]==.5  # Oráculo.


def test_semantic_logistic_balanced_oracle():  # Gradiente analítico com classes desiguais.
    weights,scores = sem._logistic_balanced(((0.,),(0.,)),((1.,),),((0.,),(1.,)),steps=1)  # Duas negativas e uma positiva.
    assert weights==pytest.approx((0.,.025,.025)) and scores[0]==.5 and scores[1]>.5  # Massa 1/2 por classe.
    other,_ = sem._logistic_balanced(((0.,),(0.,)),((1.,),),((8.,),),steps=1)  # Muda apenas teste.
    assert other==weights  # Não ajusta pelo teste.
    historical,_ = ev._logistic((((0.,),0),((1.,),1)),((0.,),),steps=1)  # Precedente balanceado.
    assert historical==pytest.approx(weights)  # Mesma convenção.


def test_semantic_discrimination_guards(monkeypatch):  # Limites e papéis.
    ctx = _ctx((LOW,)*6,SEM9)  # Referência fictícia.
    groups = tuple(_repeat(row,4) for row in (LOW,HIGH,LOW,HIGH))  # Papéis separados.
    def forbidden(*args,**kwargs):  # Detecta ajuste antes do preflight.
        raise AssertionError("ajuste indevido")  # Falha.
    monkeypatch.setattr(sem,"_logistic_balanced",forbidden)  # Não deve executar.
    with pytest.raises(typed.TypedError,match="TYP-E004"):  # Custo um abaixo.
        sem.discriminate_semantic(ctx,*groups,budget=BUDGET,gradient_limit=400*8*171-1)  # Recusa.
    with pytest.raises(typed.TypedError,match="TYP-E007"):  # Alias de papéis.
        sem.discriminate_semantic(ctx,groups[0],groups[1],groups[0],groups[3],budget=BUDGET)  # Recusa.
    bad = (LOW[:-1]+(6,),)*4  # Malignidade inválida.
    with pytest.raises(typed.TypedError,match="TYP-E007"):  # Domínio.
        sem.discriminate_semantic(ctx,*groups[:3],bad,budget=BUDGET)  # Recusa.


def test_semantic_genealogy(monkeypatch):  # Avaliação do histórico sem nova evolução.
    ctx = _ctx((LOW,)*3+(HIGH,)*3,SEM9)  # Referência fictícia.
    cfg = typed.TypedConfig(8,3,101,5,.9,1/9,0.)  # Evolução pequena.
    result = typed.evolve_typed(ctx,cfg)  # Gera uma vez.
    def forbidden(*args,**kwargs):  # Bloqueia reexecução.
        raise AssertionError("nova evolução")  # Falha.
    monkeypatch.setattr(typed,"evolve_typed",forbidden)  # Avaliação somente externa.
    report = sem.summarize_evolution(ctx,result)  # Agrega histórico.
    assert len(report["history"])==4 and report["history"][0]["novelty_mean"]==0  # G0–G3.
    assert report["proposals"]==report["evaluated"]==32 and report["rejected"]==0  # Contagem.
    assert report["mutated_loci"]==tuple(sum(q.mask[i] for q in result.proposals if q.generation) for i in range(9))  # Genealogia.
    assert all(1<=g["distinct_founder_sources"]<=6 and 0<g["unique_fraction"]<=1 for g in report["history"])  # Agregados válidos.


@pytest.mark.parametrize("rows",[(LOW,)*6,(LOW,)*3+(HIGH,)*3,(LOW,HIGH,LOW,HIGH,HIGH,LOW)])  # Constantes e multiplicidades.
def test_reference_energy_reuse(rows):  # Equivalência com a definição histórica.
    ctx = _ctx(rows,SEM9)  # Contexto inventado.
    cache = ev._prepare_reference_energy(ctx,BUDGET)  # Termo único.
    for pop in ((LOW,),(LOW,HIGH),(HIGH,HIGH,LOW)):  # Vários tamanhos.
        expected = sem.describe_semantic(ctx,pop,comparison=(LOW,HIGH),budget=BUDGET)  # Caminho histórico.
        actual = sem.describe_semantic(ctx,pop,comparison=(LOW,HIGH),budget=BUDGET,_reference_energy=cache)  # Reutiliza.
        assert actual["train"]==expected["train"] and actual["comparison"]==expected["comparison"]  # Igualdade numérica integral.
        assert actual["quality_distances_computed"]==actual["quality_distances_total"]-len(rows)**2  # Contabilidade.
    with pytest.raises(typed.TypedError,match="TYP-E007"):  # Não reutiliza outro contexto.
        sem.describe_semantic(_ctx(rows,SEM9),(LOW,),budget=BUDGET,_reference_energy=cache)  # Mesmo conteúdo, outra identidade.


def test_integral_quality_budget():  # Escala analítica sem dados clínicos.
    budget = replace(BUDGET,quality_distances=25_000_000)  # Limite explícito.
    logical,_,terms = ev._quality_counts(4817,64,256,0,budget,9)  # Pior papel admissível.
    assert logical+2016==24_220_481 and terms==187_236  # Oráculo independente.
    with pytest.raises(typed.TypedError,match="TYP-E004"):  # Limite histórico.
        ev._quality_counts(4817,64,256,0,BUDGET,9)  # Recusa antes de cálculo.
