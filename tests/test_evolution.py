"""Testes tecnológicos F3 com valores exclusivamente inventados."""  # Declara escopo.
import json  # Verifica JSON estrito.
from math import inf, nan  # Exercita entradas inválidas.
from random import Random  # Injeta RNG explícito.

import pytest  # Parametriza os casos.

from lung_nodule_ga.artificial import comparators, describe, energy, fixture, ranks, run, spearman, strict_json, wasserstein  # Importa demonstração artificial.
from lung_nodule_ga.evolution import Config, Proposal, Scale, crowding, dominates, evolve, fit_scale, fronts, in_domain, objective, ranking, survive, tournament, vary, vector  # Importa núcleo puro.


@pytest.mark.parametrize("kwargs", [{"population": True}, {"population": 1}, {"population": 257}, {"generations": -1}, {"generations": 1.5}, {"seed": -1}, {"seed": True}, {"k": 0}, {"k": 4097}, {"crossover": -0.01}, {"crossover": True}, {"mutation": 1.01}, {"mutation": nan}, {"sigma": -1}, {"sigma": inf}, {"population": 256, "generations": 1000}])  # Exercita configuração inválida.
def test_config_invalid(kwargs):  # TF3-01.
    with pytest.raises(ValueError):  # Exige rejeição explícita.
        Config(**kwargs)  # Não executa configuração inválida.


@pytest.mark.parametrize("row", [(1, 2), (1, 2, 3, 4), (True, 1, 2), (nan, 0, 0), (0, inf, 0), ("1", 2, 3), "123", (10**1000, 0, 0)])  # Exercita linhas inválidas.
def test_vector_invalid(row):  # TF3-01.
    with pytest.raises(ValueError):  # Não aceita coerção silenciosa.
        vector(row)  # Confere validação.


@pytest.mark.parametrize("reference,config", [([], Config()), ([(0, 0, 0)] * 4, Config()), ([(5, 0, 0)] * 5, Config()), ([(0, 0, 0)] * 5, Config(k=6)), ([(False, 0, 0)] * 5, Config())])  # Exercita referência inválida.
def test_reference_invalid(reference, config):  # TF3-01.
    with pytest.raises(ValueError):  # Exige rejeição.
        evolve(reference, config)  # Não acessa fontes externas.


def test_fixture():  # TF3-02.
    points = fixture()  # Gera referência.
    assert len(points) == 96 and all(len(p) == 3 and in_domain(p) for p in points)  # Confere forma e limites.
    assert points == fixture()  # Confere determinismo.
    assert points[0] == pytest.approx((-2, -1.8, 1.7 + 0.4 * 7 / 88))  # Confere fórmula inicial.
    assert points[-1][0] == 2  # Confere extremo t.


def test_scale_and_roundtrip():  # TF3-03.
    reference = tuple((float(i), 2., float(-i)) for i in range(5))  # Constrói dados simples.
    scale = fit_scale(reference)  # Ajusta transformação.
    assert scale.center == (2., 2., -2.)  # Confere medianas.
    assert scale.width == (2., 1., 2.) and scale.zero_iqr == (False, True, False)  # Confere fallback.
    for point in reference:  # Confere cada linha.
        assert scale.inverse(scale.transform(point)) == pytest.approx(point, abs=1e-12)  # Confere reversibilidade.


def test_objective_analytic():  # TF3-04.
    scale = Scale((0., 0., 0.), (1., 1., 1.), (False, False, False))  # Define escala identidade.
    reference = tuple((float(i), 0., 0.) for i in range(5))  # Define distâncias conhecidas.
    assert objective((0., 0., 0.), reference, scale, 5) == (2., 0.)  # Verifica média e coincidência.
    assert objective((.5, 0., 0.), reference, scale, 2) == (.5, -.5)  # Verifica novidade.
    assert objective((.5, 0., 0.), tuple(reversed(reference)), scale, 2) == (.5, -.5)  # Confere invariância a ordem.
    with pytest.raises(ValueError):  # Exclui ponto fora do domínio.
        objective((5., 0., 0.), reference, scale, 2)  # Rejeita antes de avaliar.


@pytest.mark.parametrize("a,b,expected", [((1, 1), (2, 2), True), ((1, 1), (1, 1), False), ((1, 2), (2, 1), False), ((1, -2), (1, -1), True), ((3, 3), (1, 1), False)])  # Casos de minimização.
def test_dominance(a, b, expected):  # TF3-05.
    assert dominates(a, b) is expected  # Confere dominância estrita.


def test_fronts():  # TF3-05.
    assert fronts([(0, 2), (1, 1), (2, 0), (1, 1), (2, 2), (3, 3)]) == [[0, 1, 2, 3], [4], [5]]  # Confere duplicatas e trade-offs.
    assert fronts([]) == []  # Confere caso vazio.


@pytest.mark.parametrize("cost", [(nan, 1), (1, inf), (True, 0), (1, 2, 3)])  # Exercita custos inválidos.
def test_cost_invalid(cost):  # TF3-05.
    with pytest.raises(ValueError):  # Exige finitude e dimensão.
        fronts([cost])  # Rejeita custo inválido.


def test_crowding():  # TF3-06.
    assert crowding([(1, 1)] * 3, [0, 1, 2], [1, 2, 3]) == {0: 0., 1: 0., 2: 0.}  # Não cria extremos em eixo constante.
    assert crowding([(1, 1)] * 2, [0, 1], [1, 2]) == {0: inf, 1: inf}  # Protege frente pequena.
    distances = crowding([(0, 2), (1, 1), (2, 0)], [0, 1, 2], [0, 1, 2])  # Calcula frente não degenerada.
    assert distances == {0: inf, 1: 2., 2: inf}  # Confere normalização.


def test_tournament_and_survival():  # TF3-06 e TF3-08.
    pop = [Proposal(9, 0, (0., 0., 0.), (1., 1.)), Proposal(2, 0, (0., 0., 0.), (1., 1.))]  # Cria empate.
    keys = ranking(pop)  # Calcula ranking.
    assert tournament(pop, keys, Random(1)).id == 2  # Desempata por ID.
    assert survive(pop, 1)[0].id == 2  # Confere elitismo.
    assert [p.id for p in pop] == [9, 2]  # Não modifica pais.


def test_variation_copy_and_crossover():  # TF3-07.
    scale = Scale((0., 0., 0.), (1., 1., 1.), (False, False, False))  # Usa escala identidade.
    a, b = (1., 2., 3.), (2., 3., 4.)  # Define pais.
    assert vary(a, b, scale, Config(crossover=0, mutation=0), Random(3)) == (a, None, (False, False, False), True)  # Preserva cópia bruta.
    child, alpha, mask, unchanged = vary(a, b, scale, Config(crossover=1, mutation=0), Random(3))  # Exercita crossover convexo.
    assert alpha is not None and 0 <= alpha <= 1 and not unchanged  # Confere coeficiente.
    assert child == pytest.approx(tuple(alpha*x + (1-alpha)*y for x, y in zip(a, b)))  # Confere fórmula.
    assert mask == (False, False, False)  # Confere máscara.


def test_all_rejected(monkeypatch):  # TF3-07/08/09.
    monkeypatch.setattr("lung_nodule_ga.evolution.vary", lambda *args: ((5., 0., 0.), None, (True, False, False), False))  # Força rejeição artificial.
    result = evolve(fixture(), Config(population=4, generations=2))  # Executa orçamento reduzido.
    assert result.rejected == 8 and result.evaluated == 4  # Confere contadores.
    assert result.generations == ((0, 1, 2, 3),) * 3  # Preserva pais sem filhos válidos.
    assert all(p.rejection == "F3_DOMINIO" for p in result.proposals[4:])  # Confere códigos.


@pytest.fixture(scope="module", params=[11, 23, 47])  # Executa três sementes autorizadas.
def pilot(request):  # TF3-10.
    return evolve(fixture(), Config(seed=request.param))  # Gera piloto integral.


def test_pilot_ledger(pilot):  # TF3-09 e TF3-10.
    assert len(pilot.proposals) == 1984 == pilot.evaluated + pilot.rejected  # Confere orçamento.
    assert len(pilot.final) == 64 and len(pilot.generations) == 31  # Confere população completa.
    assert tuple(p.id for p in pilot.proposals) == tuple(range(1984))  # Confere IDs únicos.
    for generation, surviving in enumerate(pilot.generations):  # Confere todas as gerações.
        assert len(set(surviving)) == 64  # Confere identidade única.
        assert all(pilot.proposals[i].costs is not None and pilot.proposals[i].generation <= generation for i in surviving)  # Exclui rejeitados e nascimentos futuros.
    for p in pilot.proposals:  # Audita genealogia.
        if p.generation == 0:  # Verifica origem de G0.
            assert p.parents is None and p.genes == fixture()[p.source]  # Confere linha bruta.
        else:  # Verifica filhos.
            assert all(i in pilot.generations[p.generation-1] and i < p.id for i in p.parents)  # Exige pais sobreviventes anteriores.
        assert (p.costs is not None) == in_domain(p.genes)  # Confere rejeições.
    assert all(in_domain(p.genes) for p in pilot.final)  # Confere domínio final.


def test_repeatability(pilot):  # TF3-10.
    repeated = evolve(fixture(), pilot.config)  # Repete mesma seed.
    assert repeated.proposals == pilot.proposals and repeated.generations == pilot.generations and repeated.final == pilot.final  # Exclui tempos da comparação.


def test_metrics_known():  # TF3-11.
    assert wasserstein([0., 1.], [1., 2.]) == 1.  # Confere deslocamento.
    assert wasserstein([0.], [0., 2.]) == 1.  # Confere tamanhos diferentes.
    a = ((0., 0., 0.),)  # Define ponto de referência.
    b = ((1., 0., 0.),)  # Define ponto deslocado.
    assert energy(a, a) == 0 and energy(a, b) == 2  # Confere energia V.
    assert ranks([2, 1, 2]) == [2.5, 1., 2.5]  # Confere empates.
    assert spearman([1, 2, 3], [3, 2, 1]) == -1  # Confere associação inversa.
    assert spearman([1, 1], [1, 2]) is None  # Não transforma constante em zero.


def test_metrics_identity():  # TF3-11.
    ref = fixture()  # Gera referência artificial.
    metric = describe(ref, ref, fit_scale(ref))  # Avalia identidade.
    assert metric["wasserstein"] == [0., 0., 0.] and metric["energy_v"] == pytest.approx(0., abs=1e-12)  # Confere fidelidade.
    assert metric["exact_match_rate"] == 1 and metric["domain_violations"] == 0  # Confere coincidências.
    assert all(x == 0 for x in metric["nearest"])  # Confere distâncias.


def test_comparators():  # TF3-11.
    ref = fixture()  # Gera referência artificial.
    controls = comparators(ref, 7, 3)  # Cria dois controles.
    assert controls == comparators(ref, 7, 3)  # Confere repetibilidade.
    assert all(len(rows) == 7 for rows in controls.values())  # Confere igualdade de tamanho.
    assert all(p in ref for p in controls["empirical"])  # Confere reamostragem.
    assert all(in_domain(p) for p in controls["independent_marginals"])  # Confere domínio.


def test_report_strict_json():  # TF3-12 parcial: serialização em memória.
    report = run(Config(population=4, generations=1))  # Executa piloto reduzido.
    decoded = json.loads(strict_json(report))  # Confere JSON.
    assert decoded["status"] == "ARTIFICIAL_COMPLETED" and len(decoded["proposals"]) == 8  # Confere completude.
    assert decoded["evaluated"] + decoded["rejected"] == 8  # Confere conservação.
    assert len(decoded["fixture_sha256"]) == 64 and len(decoded["final_ids"]) == 4  # Confere identidade e população.
    with pytest.raises(ValueError):  # Rejeita JSON não padrão.
        strict_json({"bad": inf})  # Exercita sentinela inválida.

def test_mutation_mask_and_zero_sigma():  # TF3-07.
    scale = Scale((0., 0., 0.), (1., 1., 1.), (False, False, False))  # Define transformação identidade.
    a, b = (1., 2., 3.), (2., 3., 4.)  # Preserva pais imutáveis.
    child, alpha, mask, unchanged = vary(a, b, scale, Config(crossover=0, mutation=1, sigma=0), Random(7))  # Exercita máscara total com sigma zero.
    assert child == a and alpha is None and all(mask) and unchanged  # Não presume mudança por máscara.
    child, _, mask, unchanged = vary(a, b, scale, Config(crossover=0, mutation=1, sigma=.15), Random(7))  # Exercita ruído efetivo.
    assert child != a and all(mask) and not unchanged  # Confere modificação.
    assert a == (1., 2., 3.) and b == (2., 3., 4.)  # Protege pais.


def test_dependence_metric():  # TF3-11.
    a = ((-1., -1., 0.), (1., 1., 0.))  # Constrói dependência positiva.
    b = ((-1., 1., 0.), (1., -1., 0.))  # Inverte dependência mantendo marginais.
    result = describe(a, b, fit_scale(a))  # Avalia conjunto completo.
    assert result["wasserstein"] == [0., 0., 0.] and result["energy_v"] > 0  # Distingue fidelidade marginal e conjunta.
    assert result["spearman"]["1-2"] == {"reference": 1., "population": -1.}  # Detecta inversão.


def test_reference_not_mutated():  # TF3-03 e TF3-08.
    ref = [list(p) for p in fixture()]  # Cria entrada mutável.
    before = [p[:] for p in ref]  # Preserva cópia independente.
    evolve(ref, Config(population=4, generations=2))  # Executa piloto reduzido.
    assert ref == before  # Confere ausência de mutação.
