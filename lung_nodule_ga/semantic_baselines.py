"""Baselines discretos da R-SEM9; ajuste em referência de treino, sem I/O."""  # Não autoriza uso ou transferência de dados reais.
from dataclasses import dataclass  # Congela os parâmetros.
from math import exp, fsum, isclose, log  # Avalia probabilidades em escala estável.
from random import Random  # Isola os fluxos aleatórios.
from time import perf_counter  # Mede ajuste e geração.

from . import typed_integration as typed  # Reutiliza contexto, validação e amostragem.
from .typed_integration import TypedBaseline, TypedBudget, TypedSample, TypedTrainingContext  # Contratos compartilhados.

COMPONENTS = 3  # Configuração inicial, não otimizada.
TOLERANCE = 1e-7  # Tolerância relativa do objetivo penalizado.


@dataclass(frozen=True, repr=False)  # Não inclui parâmetros ou referência na representação textual.
class CategoricalMixture:  # Mistura de produtos de distribuições categóricas.
    context: TypedTrainingContext  # Vínculo com a referência de ajuste.
    weights: tuple[float, ...]  # Probabilidades dos componentes.
    probabilities: tuple[tuple[tuple[float, ...], ...], ...]  # Componente, gene, categoria.
    fit_seed: int  # Semente da inicialização.
    iterations: int  # Passos EM efetivos.
    max_iterations: int  # Limite explícito.
    converged: bool  # Indica critério de parada satisfeito.
    objective_history: tuple[float, ...]  # Log-verossimilhança penalizada, incluindo inicialização.
    fit_seconds: float  # Tempo de ajuste.

    @property  # Mantém interface comum com os demais baselines.
    def method(self) -> str:  # Identifica o novo método.
        return "categorical_mixture"  # M05 semântico.


def _domains(context: TypedTrainingContext) -> tuple[tuple[int, ...], ...]:  # Deriva categorias em ordem canônica.
    typed._require(context.domain.spec.name == "R-SEM9", "TYP-E001")  # Não altera recortes históricos.
    return tuple(g.reference_domain for g in context.domain.spec.genes)  # Nove domínios declarados.


def _normalize(counts) -> tuple[float, ...]:  # Normaliza contagens positivas.
    total = fsum(counts)  # Massa total.
    return tuple(value / total for value in counts)  # Distribuição categórica.


def _expectation(encoded, weights, probabilities):  # E-step e objetivo MAP.
    log_weights = tuple(log(w) for w in weights)  # Evita produtos pequenos.
    log_probs = tuple(tuple(tuple(log(p) for p in gene) for gene in component) for component in probabilities)  # Log por categoria.
    responsibilities, likelihood = [], []  # Posteriores e contribuições marginais.
    for row in encoded:  # Preserva multiplicidade de anotações.
        scores = tuple(w + fsum(gene[v] for gene, v in zip(component, row, strict=True)) for w, component in zip(log_weights, log_probs, strict=True))  # Log da conjunta por componente.
        maximum = max(scores)  # Estabiliza log-sum-exp.
        shifted = tuple(exp(s - maximum) for s in scores)  # Massas relativas.
        total = fsum(shifted)  # Normalizador.
        responsibilities.append(tuple(s / total for s in shifted))  # Probabilidades posteriores.
        likelihood.append(maximum + log(total))  # Log-verossimilhança marginal.
    penalty = fsum(log_weights) + fsum(p for component in log_probs for gene in component for p in gene)  # Prior Dirichlet simétrico alfa=2.
    return tuple(responsibilities), fsum(likelihood) + penalty  # Objetivo penalizado, não log-verossimilhança pura.


def _maximization(encoded, responsibilities, domains):  # M-step com pseudocontagem +1.
    masses = [1.0] * COMPONENTS  # Prior alfa=2 para pesos.
    counts = [[[1.0] * len(domain) for domain in domains] for _ in range(COMPONENTS)]  # Prior alfa=2 para categorias.
    for row, posterior in zip(encoded, responsibilities, strict=True):  # Cada anotação contribui uma vez.
        for k, weight in enumerate(posterior):  # Atualiza componentes.
            masses[k] += weight  # Massa posterior do componente.
            for axis, category in enumerate(row):  # Atualiza nove genes.
                counts[k][axis][category] += weight  # Contagem ponderada.
    return _normalize(masses), tuple(tuple(_normalize(gene) for gene in component) for component in counts)  # Parâmetros MAP.


def _stopped(previous: float, current: float) -> bool:  # Critério relativo de convergência.
    return abs(current - previous) <= TOLERANCE * max(1.0, abs(previous))  # Escala independente do tamanho da referência.


def _distribution(values, size):  # Confere distribuição estritamente positiva.
    return type(values) is tuple and len(values) == size and all(typed._number(v) and 0 < v <= 1 for v in values) and isclose(fsum(values), 1.0, rel_tol=1e-12, abs_tol=1e-12)  # Não normaliza parâmetros inválidos.


def _validate(context, model, domains):  # Verifica estrutura, proveniência local e diagnóstico.
    typed._require(type(model) is CategoricalMixture and model.context is context, "TYP-E001")  # Recusa modelo de outra referência.
    typed._require(_distribution(model.weights, COMPONENTS) and type(model.probabilities) is tuple and len(model.probabilities) == COMPONENTS, "TYP-E005")  # Pesos e número de componentes.
    typed._require(all(type(component) is tuple and len(component) == len(domains) and all(_distribution(gene, len(domain)) for gene, domain in zip(component, domains, strict=True)) for component in model.probabilities), "TYP-E005")  # Domínios completos.
    typed._require(typed._integer(model.fit_seed, 0, 2**64-1) and typed._integer(model.max_iterations, 1, 100) and typed._integer(model.iterations, 1, model.max_iterations), "TYP-E005")  # Limites de ajuste.
    history = model.objective_history  # Histórico penalizado.
    typed._require(type(history) is tuple and len(history) == model.iterations+1 and all(typed._number(v) for v in history), "TYP-E005")  # Inclui estado inicial.
    typed._require(all(b >= a-1e-9*max(1., abs(a)) for a, b in zip(history, history[1:])), "TYP-E005")  # Monotonicidade com tolerância numérica.
    typed._require(type(model.converged) is bool and model.converged == _stopped(history[-2], history[-1]) and (model.converged or model.iterations == model.max_iterations), "TYP-E005")  # Parada explícita.
    typed._require(typed._number(model.fit_seconds) and model.fit_seconds >= 0, "TYP-E005")  # Tempo válido.


@typed._guard("TYP-E005")  # Sanitiza falhas numéricas.
def fit_categorical_mixture(context: TypedTrainingContext, *, seed: int, max_iterations: int = 100) -> CategoricalMixture:  # Ajusta M05 exclusivamente em R.
    rows = typed._raw(context)  # Valida referência integral.
    domains = _domains(context)  # Recorte R-SEM9.
    typed._require(typed._integer(seed, 0, 2**64-1) and typed._integer(max_iterations, 1, 100), "TYP-E004")  # Orçamento finito.
    start = perf_counter()  # Inicia cronômetro.
    encoded = tuple(tuple(domain.index(value) for domain, value in zip(domains, row, strict=True)) for row in rows)  # Índices não métricos.
    rng = Random(seed)  # RNG local.
    profiles = tuple(sorted(set(encoded)))  # Perfis únicos apenas para inicialização.
    centers = rng.sample(profiles, min(len(profiles), COMPONENTS))  # Centros distintos quando disponíveis.
    centers.extend(rng.choice(profiles) for _ in range(COMPONENTS-len(centers)))  # Referência degenerada ainda válida.
    weights = (1.0 / COMPONENTS,) * COMPONENTS  # Mistura inicialmente uniforme.
    probabilities = tuple(tuple(_normalize(tuple(6. if j == v else 1. for j in range(len(domain)))) for domain, v in zip(domains, center, strict=True)) for center in centers)  # Distribuições iniciais positivas.
    responsibilities, objective = _expectation(encoded, weights, probabilities)  # E-step inicial.
    history = [objective]  # Guarda objetivo inicial.
    converged = False  # Não presume convergência.
    for iteration in range(1, max_iterations+1):  # EM limitado.
        weights, probabilities = _maximization(encoded, responsibilities, domains)  # M-step MAP.
        responsibilities, objective = _expectation(encoded, weights, probabilities)  # Novo E-step.
        typed._require(typed._number(objective) and objective >= history[-1]-1e-9*max(1., abs(history[-1])), "TYP-E005")  # Detecta instabilidade.
        converged = _stopped(history[-1], objective)  # Testa objetivo penalizado.
        history.append(objective)  # Preserva trajetória.
        if converged:  # Encerra sem novas iterações.
            break  # Mantém último ajuste.
    model = CategoricalMixture(context, weights, probabilities, seed, iteration, max_iterations, converged, tuple(history), perf_counter()-start)  # Congela.
    _validate(context, model, domains)  # Confere resultado.
    return model  # Não declara convergência se atingiu somente o teto.


def fit_semantic_baselines(context: TypedTrainingContext, *, seed: int, max_iterations: int = 100) -> tuple[TypedBaseline | CategoricalMixture, ...]:  # Interface dos quatro baselines.
    _domains(context)  # Restringe a nova representação.
    return (*typed.fit_typed_baselines(context), fit_categorical_mixture(context, seed=seed, max_iterations=max_iterations))  # Preserva métodos existentes.


@typed._guard("TYP-E006")  # Sem saída parcial.
def sample_semantic(context: TypedTrainingContext, model: TypedBaseline | CategoricalMixture, *, size: int, seed: int, budget: TypedBudget) -> TypedSample:  # Interface comum M02–M05.
    domains = _domains(context)  # Exige R-SEM9.
    if type(model) is TypedBaseline:  # Métodos históricos reaproveitados.
        return typed.sample_typed(context, model, size=size, seed=seed, budget=budget)  # Mesma semântica de emissão.
    typed._require(type(budget) is TypedBudget, "TYP-E004")  # Exige orçamento explícito.
    limits = typed._budget(context, budget)  # Verifica limite efetivo.
    typed._raw(context, limits)  # Revalida referência sem ajuste.
    _validate(context, model, domains)  # Verifica parâmetros.
    typed._require(typed._integer(size, 2, min(limits.population, limits.sampling_attempts)) and typed._integer(seed, 0, 2**64-1), "TYP-E004")  # Orçamento de amostragem.
    rng = Random(seed)  # Fluxo independente do ajuste.
    start = perf_counter()  # Mede emissão.
    population = []  # Acumula saída.
    for _ in range(size):  # Um componente por indivíduo.
        k = rng.choices(range(COMPONENTS), weights=model.weights, k=1)[0]  # Sorteia perfil latente.
        population.append(tuple(rng.choices(domain, weights=prob, k=1)[0] for domain, prob in zip(domains, model.probabilities[k], strict=True)))  # Sorteia nove categorias.
    typed._require(len(population) == size and all(context.domain.contains(row) for row in population), "TYP-E008")  # Emissão integral válida.
    return TypedSample(model.method, tuple(population), size, size, 0, 0, 0, perf_counter()-start)  # Sem rejeição ou fallback.
