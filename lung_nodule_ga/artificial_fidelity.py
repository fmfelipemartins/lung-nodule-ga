"""Controles artificiais de fidelidade populacional e discriminação."""  # Restringe escopo.
from math import dist  # Calcula distâncias euclidianas.
from random import Random  # Isola sementes.
from statistics import mean, median  # Resume métricas.
from time import perf_counter  # Mede custo de seleção.
from .evolution import Config, Proposal, Scale, evolve, survive, fit_scale  # Reutiliza núcleo.
from .artificial import fixture, describe, comparators  # Reutiliza referência e métricas.
from .artificial_study import SEEDS  # Preserva sementes planejadas.

PROTOCOL = "A3-FID-DISC-v0.1"  # Identifica protocolo.
ARMS = ("empirical", "independent_marginals", "nsga2", "nsga2_energy_swap")  # Define condições.


class EnergySwap:  # Implementa uma intervenção de sobrevivência.
    def __init__(self):  # Inicializa contadores por execução.
        self.attempts = 0  # Conta avaliações de troca.
        self.accepted = 0  # Conta trocas aceitas.
        self.seconds = 0.0  # Acumula tempo adicional.
        self.deltas = []  # Registra reduções previstas.

    def __call__(self, pool: list[Proposal], size: int, scale: Scale, reference_z: tuple) -> list[Proposal]:  # Seleciona uma troca por geração.
        selected = survive(pool, size)  # Preserva seleção NSGA-II inicial.
        start = perf_counter()  # Mede apenas trabalho adicional.
        chosen = {p.id for p in selected}  # Identifica sobreviventes.
        remaining = sorted((p for p in pool if p.id not in chosen), key=lambda p: p.id)  # Ordena alternativas.
        z = {p.id: scale.transform(p.genes) for p in pool}  # Escalona candidatos.
        cross = {p.id: mean(dist(z[p.id], r) for r in reference_z) for p in pool}  # Calcula média cruzada.
        sums = {p.id: sum(dist(z[p.id], z[q.id]) for q in selected) for p in pool}  # Calcula somas internas.
        best = None  # Retém melhor troca estritamente favorável.
        for old in sorted(selected, key=lambda p: p.id):  # Percorre sobreviventes.
            for new in remaining:  # Percorre rejeitados pela seleção.
                self.attempts += 1  # Conta par avaliado.
                delta = 2 * (cross[new.id] - cross[old.id]) / size - 2 * (sums[new.id] - dist(z[new.id], z[old.id]) - sums[old.id]) / size**2  # Calcula variação exata da energia V.
                key = (delta, old.id, new.id)  # Define desempate determinístico.
                if delta < -1e-12 and (best is None or key < best[0]):  # Exige melhora estrita.
                    best = (key, old, new)  # Guarda troca.
        if best is not None:  # Aplica no máximo uma troca.
            key, old, new = best  # Recupera candidatos.
            selected = [new if p.id == old.id else p for p in selected]  # Substitui um sobrevivente.
            self.accepted += 1  # Conta troca efetiva.
            self.deltas.append(key[0])  # Registra diferença prevista.
        self.seconds += perf_counter() - start  # Registra custo adicional.
        return selected  # Entrega população completa.


def sample_reference(seed: int, size: int = 64) -> tuple:  # Gera amostra independente de uma lei artificial análoga.
    rng = Random(seed)  # Isola fluxo aleatório.
    rows = []  # Acumula pontos.
    for _ in range(size):  # Sorteia observações independentes.
        t, u, v = rng.uniform(-2, 2), rng.uniform(-.5, .5), rng.uniform(-.5, .5)  # Gera latentes independentes.
        rows.append((t, .75*t + .6*u, -.45*t + .25*t*t + .4*v))  # Aplica fórmula artificial.
    return tuple(rows)  # Retorna amostra.


def scores_knn(reference_train: tuple, generated_train: tuple, test: tuple, scale: Scale, k: int = 5) -> list[float]:  # Calcula escores externos.
    training = [(scale.transform(row), label) for label, rows in enumerate((reference_train, generated_train)) for row in rows]  # Rotula referência 0 e gerado 1.
    if type(k) is not int or not 1 <= k <= len(training):  # Confere vizinhança.
        raise ValueError("DISC_K")  # Rejeita configuração inválida.
    scores = []  # Armazena escores.
    for row in test:  # Percorre teste completo.
        z = scale.transform(row)  # Usa escala ajustada somente na fixture.
        distances = sorted((dist(z, r), label) for r, label in training)  # Ordena distâncias.
        cutoff = distances[k-1][0]  # Localiza fronteira.
        closer = [label for d, label in distances if d < cutoff]  # Inclui vizinhos estritos.
        tied = [label for d, label in distances if d == cutoff]  # Trata empates de fronteira.
        scores.append((sum(closer) + (k-len(closer))*mean(tied))/k)  # Fraciona massa empatada.
    return scores  # Retorna probabilidades empíricas.


def discrimination_metrics(negative: list[float], positive: list[float]) -> dict:  # Calcula BA e AUC binárias.
    if not negative or not positive or any(not 0 <= x <= 1 for x in negative+positive):  # Confere escores.
        raise ValueError("DISC_SCORES")  # Rejeita métricas indefinidas.
    specificity = mean(x < .5 for x in negative)  # Classifica empate como positivo.
    sensitivity = mean(x >= .5 for x in positive)  # Calcula sensibilidade.
    auc = mean(1.0 if p > n else .5 if p == n else 0.0 for p in positive for n in negative)  # Calcula AUC por pares.
    return {"balanced_accuracy": (specificity+sensitivity)/2, "roc_auc": auc, "specificity": specificity, "sensitivity": sensitivity}  # Preserva componentes.


def evaluate(reference_train: tuple, generated_train: tuple, reference_test: tuple, generated_test: tuple, scale: Scale) -> dict:  # Avalia populações de teste completas.
    return discrimination_metrics(scores_knn(reference_train, generated_train, reference_test, scale), scores_knn(reference_train, generated_train, generated_test, scale))  # Não treina em teste.


def _populations(seed: int, reference: tuple) -> tuple[dict, dict]:  # Gera braços com mesma configuração.
    config = Config(seed=seed)  # Preserva parâmetros.
    base = evolve(reference, config)  # Executa NSGA-II original.
    selector = EnergySwap()  # Inicializa intervenção.
    variant = evolve(reference, config, survivor=selector)  # Executa variante.
    if base.proposals[:64] != variant.proposals[:64]:  # Confere G0.
        raise ArithmeticError("FID_G0")  # Rejeita pareamento inválido.
    controls = comparators(reference, config.population, seed)  # Gera comparadores.
    populations = {**controls, "nsga2": tuple(p.genes for p in base.final), "nsga2_energy_swap": tuple(p.genes for p in variant.final)}  # Retém todos os sobreviventes.
    diagnostics = {"attempts": selector.attempts, "accepted": selector.accepted, "deltas": selector.deltas, "extra_seconds": selector.seconds, "evaluated": [base.evaluated, variant.evaluated], "rejected": [base.rejected, variant.rejected], "proposals": [len(base.proposals), len(variant.proposals)], "evolution_seconds": [base.evolution_seconds, variant.evolution_seconds]}  # Registra custos.
    return populations, diagnostics  # Entrega populações e evidências.


def study() -> dict:  # Executa desenho pré-especificado.
    reference = fixture()  # Cria referência determinística de ajuste.
    scale = fit_scale(reference)  # Ajusta transformação sem teste.
    rows = []  # Acumula resultados.
    diagnostics = []  # Acumula custos.
    for seed in SEEDS:  # Percorre três blocos.
        test, diag = _populations(seed, reference)  # Gera populações de avaliação.
        train, train_diag = _populations(seed+1000, reference)  # Gera populações separadas para treino discriminativo.
        rtrain = sample_reference(seed+2000)  # Gera referência de treino independente.
        rtest = sample_reference(seed+3000)  # Gera referência de teste independente.
        negative_train, negative_test = sample_reference(seed+4000), sample_reference(seed+5000)  # Gera controle nulo.
        positive_train = tuple((x+4,y,z) for x,y,z in negative_train)  # Desloca artificialmente primeiro gene.
        positive_test = tuple((x+4,y,z) for x,y,z in negative_test)  # Aplica mesmo deslocamento.
        for arm in ARMS:  # Avalia todos os braços.
            metric = describe(reference, test[arm], scale)  # Mede fidelidade à fixture.
            independent = describe(rtest, test[arm], scale)  # Mede discrepância à referência independente.
            rows.append({"seed": seed, "arm": arm, "energy_v": metric["energy_v"], "energy_independent": independent["energy_v"], "wasserstein_mean": mean(metric["wasserstein"]), "novelty_median": median(metric["nearest"]), "exact_match_rate": metric["exact_match_rate"], "domain_violations": metric["domain_violations"], **evaluate(rtrain, train[arm], rtest, test[arm], scale)})  # Avalia sem retroalimentação.
        for name, tr, te in (("negative_control", negative_train, negative_test), ("positive_control", positive_train, positive_test)):  # Avalia sensibilidade.
            rows.append({"seed": seed, "arm": name, **evaluate(rtrain, tr, rtest, te, scale)})  # Registra controle.
        diagnostics.append({"seed": seed, "test": diag, "train": train_diag})  # Registra custos de ambas as execuções.
    return {"protocol": PROTOCOL, "rows": rows, "diagnostics": diagnostics}  # Retorna estudo completo.
