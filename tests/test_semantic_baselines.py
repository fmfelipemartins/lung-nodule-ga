"""Testes artificiais dos quatro baselines R-SEM9."""  # Nenhuma observação clínica.
from collections import Counter  # Oráculos de frequência.
from dataclasses import replace  # Testa parâmetros malformados.
from math import fsum, log, prod  # Oráculo independente do objetivo.
from random import Random, getstate  # Confere determinismo e isolamento.

import pytest  # Casos dirigidos.

from lung_nodule_ga import semantic_baselines as sem, typed_integration as typed  # APIs em teste.
from test_typed_integration import SEM9, SEM, BUDGET, _ctx  # Contextos fictícios existentes.

PROFILES = ((1,1,1,1,1,1,1,1,1),(3,2,3,3,3,3,3,3,3),(5,4,6,5,5,5,5,5,5))  # Três regimes artificiais.
ROWS = PROFILES[0:1]*48+PROFILES[1:2]*32+PROFILES[2:3]*16  # Frequências desiguais e dependências conhecidas.


@pytest.fixture(scope="module")  # Ajuste reutilizável.
def fitted():  # Contexto e quatro baselines.
    context = _ctx(ROWS, SEM9)  # Não lê arquivos.
    return context, sem.fit_semantic_baselines(context, seed=101)  # Ajuste exclusivo em referência.


def test_sem9_baselines(fitted):  # Comparação com oráculos para os três métodos existentes.
    ctx, models = fitted  # Mesma referência.
    assert tuple(m.method for m in models) == ("empirical", "independent_marginals", "joint_discrete", "categorical_mixture")  # Quatro métodos.
    assert models[2].profiles == PROFILES and models[2].weights == (49,33,17)  # Suaviza somente suporte observado.
    rng = Random(203)  # Oráculo empírico.
    expected = tuple(rng.choice(ROWS) for _ in range(64))  # Reamostragem conjunta.
    rng = Random(203)  # Oráculo marginal.
    columns = tuple(zip(*ROWS))  # Preserva multiplicidade.
    independent = tuple(tuple(rng.choice(c) for c in columns) for _ in range(64))  # Sorteios independentes.
    rng = Random(203)  # Oráculo conjunto suavizado.
    joint = tuple(rng.choices(PROFILES, weights=(49,33,17), k=1)[0] for _ in range(64))  # Apenas perfis observados.
    state = getstate()  # RNG global antes de amostrar.
    for model, oracle in zip(models[:3], (expected, independent, joint), strict=True):  # Verifica emissão histórica.
        sample = sem.sample_semantic(ctx, model, size=64, seed=203, budget=BUDGET)  # Interface comum.
        assert sample.population == oracle and sample.accepted == sample.attempts == 64 and sample.rejected == 0  # Saída integral.
    assert getstate() == state  # Sem interferência no RNG global.


def _probability(model, row):  # Oráculo direto da probabilidade conjunta.
    return fsum(w*prod(g[v-1] for g,v in zip(component,row,strict=True)) for w,component in zip(model.weights,model.probabilities,strict=True))  # Códigos começam em 1.


def test_sem9_mixture_em(fitted):  # Ajuste probabilístico e dependências.
    ctx, models = fitted  # Modelo ajustado.
    model = models[-1]  # Mistura.
    state = getstate()  # RNG global.
    replay = sem.fit_categorical_mixture(ctx, seed=101)  # Mesmo ajuste.
    assert replace(model, fit_seconds=0.) == replace(replay, fit_seconds=0.) and getstate() == state  # Reprodutível.
    assert model.converged and 1 <= model.iterations <= 100  # Fixture separável.
    assert len(model.objective_history) == model.iterations+1  # Inclui inicialização.
    assert all(b >= a-1e-8 for a,b in zip(model.objective_history,model.objective_history[1:]))  # MAP não decresce.
    assert model.objective_history[-1] > model.objective_history[0]  # Ajuste melhor que inicialização.
    assert fsum(model.weights) == pytest.approx(1)  # Pesos válidos.
    for component in model.probabilities:  # Verifica todos os genes.
        assert tuple(map(len,component)) == (5,4,6,5,5,5,5,5,5)  # Domínios de nove genes.
        assert all(fsum(g) == pytest.approx(1) and min(g)>0 for g in component)  # Suavização positiva.
    ll = fsum(log(_probability(model,row)) for row in ROWS)  # Verossimilhança por fórmula direta.
    prior = fsum(log(w) for w in model.weights)+fsum(log(p) for c in model.probabilities for g in c for p in g)  # Penalidade Dirichlet.
    assert model.objective_history[-1] == pytest.approx(ll+prior, abs=1e-10)  # Objetivo reportado corretamente.
    for row in PROFILES:  # Dependências observadas, não teste de superioridade geral.
        marginal_product = prod(Counter(r[i] for r in ROWS)[v]/len(ROWS) for i,v in enumerate(row))  # Independência empírica.
        assert _probability(model,row) > marginal_product  # Perfis coerentes mais prováveis nesta fixture.
    assert _probability(model,(2,1,2,2,2,2,2,2,2)) > 0  # Suporte de combinação inédita.


def test_sem9_mixture_sampling(fitted):  # Emissão completa e fluxos independentes.
    ctx, models = fitted  # Modelo ajustado.
    model = models[-1]  # M05.
    first = sem.sample_semantic(ctx, model, size=256, seed=307, budget=BUDGET)  # Amostragem.
    replay = sem.sample_semantic(ctx, model, size=256, seed=307, budget=BUDGET)  # Replay.
    assert replace(first,sampling_seconds=0.) == replace(replay,sampling_seconds=0.)  # Igualdade sem tempos.
    assert first.method == "categorical_mixture" and first.accepted == first.attempts == 256 and first.rejected == 0  # Completa.
    assert all(SEM9.contains(row) for row in first.population) and any(row not in PROFILES for row in first.population)  # Domínio e novidade na fixture.
    other = sem.sample_semantic(ctx, model, size=256, seed=409, budget=BUDGET)  # Fluxo distinto.
    assert first.population != other.population  # Seeds distintas nesta fixture.


def test_sem9_mixture_degenerate():  # Referência constante continua modelável.
    ctx = _ctx((PROFILES[0],)*6, SEM9)  # Um único perfil.
    model = sem.fit_categorical_mixture(ctx, seed=1, max_iterations=1)  # Orçamento mínimo.
    assert model.iterations == 1 and len(model.objective_history) == 2  # Parada limitada.
    sample = sem.sample_semantic(ctx, model, size=8, seed=2, budget=BUDGET)  # Emite mesmo se não convergiu.
    assert all(SEM9.contains(row) for row in sample.population)  # Não produz categorias inválidas.


def test_sem9_mixture_invalid(fitted):  # Rejeita entradas incompatíveis sem dados na mensagem.
    ctx, models = fitted  # Vínculo correto.
    model = models[-1]  # Modelo válido.
    with pytest.raises(typed.TypedError, match="TYP-E001"):  # Outro contexto.
        sem.sample_semantic(replace(ctx),model,size=2,seed=1,budget=BUDGET)  # Mesmo conteúdo não basta.
    with pytest.raises(typed.TypedError, match="TYP-E005"):  # Pesos adulterados.
        sem.sample_semantic(ctx,replace(model,weights=(1.,0.,0.)),size=2,seed=1,budget=BUDGET)  # Zero inválido.
    with pytest.raises(typed.TypedError, match="TYP-E004"):  # Orçamento excedido.
        sem.sample_semantic(ctx,model,size=4,seed=1,budget=replace(BUDGET,sampling_attempts=3))  # Não trunca.
    with pytest.raises(typed.TypedError, match="TYP-E004"):  # Iterações inválidas.
        sem.fit_categorical_mixture(ctx,seed=1,max_iterations=101)  # Teto.
    with pytest.raises(typed.TypedError, match="TYP-E001"):  # R-SEM histórico não é promovido.
        sem.fit_categorical_mixture(_ctx(((1,)*8,)*6,SEM),seed=1)  # Outro recorte.
