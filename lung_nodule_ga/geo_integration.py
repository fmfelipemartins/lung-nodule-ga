"""Integração contínua R-GEO, exclusivamente para engenharia artificial."""  # Não autoriza dados reais.
from dataclasses import dataclass  # Congela contratos e resultados.
from functools import wraps  # Preserva assinaturas das fronteiras.
from math import comb, dist, isclose, isfinite  # Valida orçamento e aritmética.
from random import Random  # Mantém fluxos privados.
from statistics import mean  # Calcula custos sem alterar o núcleo Pareto.
from time import perf_counter  # Registra tempos por responsabilidade.

from . import artificial_baselines as baselines  # Compartilha ajuste numérico histórico.
from . import integration as adapter  # Reutiliza exclusivamente a fronteira T3.2.
from .evolution import ranking, survive, tournament, vary  # Reutiliza matemática e operadores históricos.
from .split import PartitionReceipt, PartitionView  # Tipos de seleção validada.

Vector = tuple[int | float, int | float, int | float]  # Representa três medidas brutas ou z.
Rows = tuple[Vector, ...]  # Mantém ordem e multiplicidade.
_METHODS = ("empirical", "independent_marginals", "gaussian", "gmm_diagonal")  # Define métodos explícitos.


class GeoError(ValueError):  # Expõe somente código fixo.
    """Falha controlada de integração, sem conteúdo de entrada."""  # Não inclui dados protegidos.
    def __init__(self, code: str):  # Recebe código interno.
        self.code = code  # Permite classificação da falha.
        super().__init__(code)  # Não propaga valores.


def _guard(code):  # Define fronteira de erro sanitizada.
    def decorate(function):  # Recebe função interna.
        @wraps(function)  # Mantém metadados da interface.
        def wrapped(*args, **kwargs):  # Intercepta falhas previsíveis.
            try:  # Protege conteúdo externo.
                return function(*args, **kwargs)  # Entrega apenas sucesso integral.
            except GeoError:  # Preserva código já sanitizado.
                raise  # Não altera categoria.
            except (ValueError, TypeError, ArithmeticError, AttributeError, KeyError, IndexError, RecursionError):  # Encapsula erros numéricos e estruturais.
                raise GeoError(code) from None  # Suprime causa externa.
        return wrapped  # Devolve interface protegida.
    return decorate  # Devolve decorador.


def _require(condition: bool, code: str) -> None:  # Valida sem interpolar valores.
    if not condition:  # Detecta contrato inválido.
        raise GeoError(code)  # Interrompe sem resultado parcial.


def _number(value) -> bool:  # Exige escalar finito estrito.
    try:  # Intercepta inteiros não representáveis.
        return type(value) in (int, float) and isfinite(value)  # Exclui bool e coerção.
    except (OverflowError, TypeError):  # Protege conversão.
        return False  # Sinaliza incompatibilidade.


def _row(row) -> bool:  # Verifica vetor imutável 3D.
    return type(row) is tuple and len(row) == 3 and all(_number(x) for x in row)  # Não normaliza nem arredonda.


def _integer(value, lower, upper) -> bool:  # Valida intervalo discreto.
    return type(value) is int and lower <= value <= upper  # Recusa bool.


@dataclass(frozen=True, repr=False)  # Impede exposição dos limites.
class GeoDomain:  # Domínio de emissão explícito em escala bruta.
    lower: Vector  # Três limites inferiores.
    upper: Vector  # Três limites superiores.

    def __post_init__(self):  # Valida contrato inicial.
        _require(_row(self.lower) and _row(self.upper), "GEO-E002")  # Exige vetores finitos.
        _require(all(a < b for a, b in zip(self.lower, self.upper, strict=True)), "GEO-E002")  # Exige intervalos não degenerados.

    def contains(self, row: Vector) -> bool:  # Valida sem reparar.
        return _row(row) and all(a <= x <= b for a, x, b in zip(self.lower, row, self.upper, strict=True))  # Usa limites inclusivos.


@dataclass(frozen=True)  # Limites tecnológicos, não parâmetros científicos.
class GeoBudget:  # Permite configuração mais restritiva que os tetos.
    reference: int = 8192  # Limita cardinalidade.
    population: int = 256  # Limita saída.
    generations: int = 1000  # Limita ciclos.
    proposals: int = 100000  # Limita ledger.
    fitness_distances: int = 10000000  # Limita distâncias no fitness.
    dominance_pairs: int = 20000000  # Limita pares Pareto.
    sampling_attempts: int = 6400  # Limita tentativas paramétricas.
    gmm_components_rows: int = 1253376  # Limita avaliações de componentes.
    quality_distances: int = 10000000  # Limita avaliação de qualidade.
    knn_distances: int = 1000000  # Limita avaliação kNN.
    gradient_terms: int = 2000000  # Limita treinamento logístico.
    auc_pairs: int = 1000000  # Limita pares para AUC.

    def __post_init__(self):  # Valida limites inclusive em contextos reconstituídos.
        for name, minimum, maximum in (("reference", 6, 8192), ("population", 2, 256), ("generations", 0, 1000), ("proposals", 1, 100000), ("fitness_distances", 1, 10000000), ("dominance_pairs", 0, 20000000), ("sampling_attempts", 1, 6400), ("gmm_components_rows", 1, 1253376), ("quality_distances", 1, 10000000), ("knn_distances", 1, 1000000), ("gradient_terms", 1, 2000000), ("auc_pairs", 1, 1000000)):  # Aplica tetos aprovados.
            _require(_integer(getattr(self, name), minimum, maximum), "GEO-E004")  # Não admite limite ilimitado.


@dataclass(frozen=True)  # Exige parâmetros explícitos por execução.
class GeoConfig:  # Não carrega defaults científicos.
    population: int  # Tamanho da população.
    generations: int  # Número de gerações.
    seed: int  # Semente local.
    k: int  # Vizinhança.
    crossover: float  # Probabilidade de cruzamento.
    mutation: float  # Probabilidade por gene.
    sigma: float  # Desvio em z.

    def __post_init__(self):  # Confere tipo e domínio.
        _require(_integer(self.population, 2, 256) and _integer(self.generations, 0, 1000) and _integer(self.seed, 0, 2**64-1) and _integer(self.k, 1, 4096), "GEO-E004")  # Valida inteiros.
        _require(all(_number(x) and 0 <= x <= 1 for x in (self.crossover, self.mutation)) and _number(self.sigma) and self.sigma >= 0, "GEO-E001")  # Valida operadores.


@dataclass(frozen=True, repr=False)  # Não expõe referência ou parâmetros.
class GeoTrainingContext:  # Armazena exclusivamente entrada de treino.
    reference: adapter.TrainingReference  # Mantém referência bruta tipada.
    domain: GeoDomain  # Conserva domínio declarado.
    transform: adapter.ContinuousTransform  # Escala congelada de T3.2.
    reference_z: Rows  # Mantém projeção transformada.
    budget: GeoBudget  # Fixa limites da preparação.
    fit_seconds: float  # Registra tempo de ajuste.


def _budget(context: GeoTrainingContext, budget: GeoBudget | None = None) -> GeoBudget:  # Confere restrição da operação.
    _require(type(context) is GeoTrainingContext and type(context.budget) is GeoBudget, "GEO-E001")  # Confere contexto.
    context.budget.__post_init__()  # Revalida tetos.
    chosen = context.budget if budget is None else budget  # Usa limite explícito ou do contexto.
    _require(type(chosen) is GeoBudget, "GEO-E004")  # Exige tipo correto.
    chosen.__post_init__()  # Revalida configuração.
    _require(all(getattr(chosen, name) <= getattr(context.budget, name) for name in GeoBudget.__dataclass_fields__), "GEO-E004")  # Impede ampliar orçamento do contexto.
    return chosen  # Entrega limites efetivos.


@_guard("GEO-E001")  # Sanitiza entrada externa.
def _raw(context: GeoTrainingContext) -> Rows:  # Confere referência e escala sem refazer ajuste.
    _require(type(context) is GeoTrainingContext and type(context.reference) is adapter.TrainingReference, "GEO-E001")  # Recusa contextos arbitrários.
    _require(context.reference.spec.name == "R-GEO", "GEO-E001")  # Exige recorte contínuo.
    _require(type(context.domain) is GeoDomain and type(context.transform) is adapter.ContinuousTransform, "GEO-E001")  # Confere contratos.
    context.domain.__post_init__()  # Revalida domínio.
    budget = _budget(context)  # Confere teto.
    _require(_number(context.fit_seconds) and context.fit_seconds >= 0, "GEO-E008")  # Confere tempo registrado.
    _require(type(context.reference.inspection_rows) is tuple and 6 <= len(context.reference.inspection_rows) <= budget.reference, "GEO-E004")  # Confere tamanho antes de percorrer.
    rows = context.reference.generator_rows()  # Revalida spec e estrutura.
    _require(all(context.domain.contains(r) for r in rows), "GEO-E002")  # Exige admissibilidade integral.
    _require(context.transform.spec == context.reference.spec and type(context.reference_z) is tuple and len(rows) == len(context.reference_z), "GEO-E003")  # Confere associação.
    for raw, z in zip(rows, context.reference_z, strict=True):  # Confere relação congelada.
        _require(_row(z), "GEO-E003")  # Exige z finito.
        try:  # Sanitiza erros da transformação.
            expected = context.transform.transform(raw)  # Aplica sem ajuste.
            restored = context.transform.inverse(z)  # Confere inversa.
        except adapter.IntegrationError:  # Evita expor detalhes.
            raise GeoError("GEO-E003") from None  # Sinaliza escala inválida.
        _require(expected == z and all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(raw, restored, strict=True)), "GEO-E003")  # Confere consistência.
    return rows  # Entrega referência inteira.


@_guard("GEO-E001")  # Encapsula falhas do adaptador.
def prepare_geo(view: PartitionView, receipt: PartitionReceipt, schema: dict, representation: dict, *, domain: GeoDomain, budget: GeoBudget) -> tuple[GeoTrainingContext, adapter.ReferenceEvidence]:  # Prepara treino exclusivamente artificial.
    _require(type(domain) is GeoDomain and type(budget) is GeoBudget, "GEO-E001")  # Exige contratos explícitos.
    domain.__post_init__()  # Confere domínio.
    budget.__post_init__()  # Confere teto.
    reference, evidence = adapter.prepare_reference(view, receipt, schema, representation, "R-GEO")  # Valida seleção e recibo.
    rows = reference.generator_rows()  # Mantém ordem e duplicatas.
    _require(6 <= len(rows) <= budget.reference, "GEO-E004")  # Não trunca.
    _require(all(domain.contains(r) for r in rows), "GEO-E002")  # Falha antes de ajuste.
    start = perf_counter()  # Mede ajuste.
    try:  # Separa falhas numéricas.
        transform = adapter.fit_transform(reference)  # Única chamada de ajuste.
        reference_z = tuple(transform.transform(r) for r in rows)  # Prepara z uma vez.
    except adapter.IntegrationError:  # Sanitiza erro de escala.
        raise GeoError("GEO-E003") from None  # Interrompe.
    context = GeoTrainingContext(reference, domain, transform, reference_z, budget, perf_counter()-start)  # Congela contexto.
    _raw(context)  # Audita consistência sem refazer ajuste.
    return context, evidence  # Mantém custódia separada.


def _preflight(config: GeoConfig, m: int, budget: GeoBudget) -> tuple[int, int, int]:  # Calcula orçamento sem evoluir.
    _require(type(config) is GeoConfig and type(budget) is GeoBudget, "GEO-E001")  # Confere contratos.
    config.__post_init__()  # Revalida configuração.
    budget.__post_init__()  # Revalida limites.
    n, g = config.population, config.generations  # Recupera dimensões.
    p = n*(g+1)  # Calcula propostas.
    distances = p*m  # Limite superior de distâncias.
    pairs = g*(comb(n,2)+comb(2*n,2))  # Limite conservador Pareto.
    _require(_integer(m, 6, budget.reference) and config.k <= m and n <= budget.population and g <= budget.generations and p <= budget.proposals and distances <= budget.fitness_distances and pairs <= budget.dominance_pairs, "GEO-E004")  # Rejeita orçamento excedido.
    return p, distances, pairs  # Entrega contadores planejados.


@_guard("GEO-E003")  # Protege aritmética de distâncias.
def _objective(row_z: Vector, reference_z: Rows, k: int) -> tuple[float, float]:  # Calcula suporte e novidade em z.
    _require(_row(row_z) and _integer(k, 1, len(reference_z)), "GEO-E001")  # Exige dimensões e k válidos.
    distances = sorted(dist(row_z, r) for r in reference_z)  # Preserva multiplicidade.
    _require(all(isfinite(d) for d in distances), "GEO-E003")  # Interrompe overflow.
    costs = (mean(distances[:k]), -distances[0])  # Minimiza suporte e negativo da novidade.
    _require(all(isfinite(c) for c in costs), "GEO-E003")  # Confere resultados.
    return costs  # Entrega dois custos.


@dataclass(frozen=True, repr=False)  # Evita repr de genes e genealogia.
class GeoProposal:  # Mantém interface consumida pelo núcleo histórico.
    id: int  # Identidade interna.
    generation: int  # Geração de nascimento.
    genes: Vector  # Genes brutos.
    costs: tuple[float, float] | None  # Ausência em rejeição.
    parents: tuple[int, int] | None = None  # IDs internos dos pais.
    source: int | None = None  # Índice posicional em G0.
    alpha: float | None = None  # Coeficiente do crossover.
    mask: tuple[bool, bool, bool] = (False, False, False)  # Máscara de mutação.
    unchanged: bool = False  # Igualdade com primeiro pai.
    rejection: str | None = None  # Código de rejeição prevista.


@dataclass(frozen=True, repr=False)  # Não imprime população.
class GeoEvolutionResult:  # Guarda trajetória integral.
    config: GeoConfig  # Configuração explícita.
    transform: adapter.ContinuousTransform  # Escala congelada.
    proposals: tuple[GeoProposal, ...]  # Ledger integral.
    generations: tuple[tuple[int, ...], ...]  # Sobreviventes por geração.
    final: tuple[GeoProposal, ...]  # População completa.
    fitness_distances: int  # Distâncias efetivas.
    dominance_pairs_bound: int  # Limite planejado, não contagem observada.
    evolution_seconds: float  # Tempo de evolução.

    @property  # Deriva contador do ledger.
    def evaluated(self) -> int:  # Conta propostas válidas.
        return sum(p.costs is not None for p in self.proposals)  # Inclui G0.

    @property  # Deriva contador do ledger.
    def rejected(self) -> int:  # Conta rejeições.
        return sum(p.rejection is not None for p in self.proposals)  # Não conta sobreviventes reutilizados.


@_guard("GEO-E008")  # Sanitiza inconsistências da evolução.
def evolve_geo(context: GeoTrainingContext, config: GeoConfig) -> GeoEvolutionResult:  # Executa NSGA-II puro.
    rows = _raw(context)  # Verifica contexto.
    p, distance_bound, pairs = _preflight(config, len(rows), context.budget)  # Valida custo antes de gerar.
    start = perf_counter()  # Mede execução.
    rng = Random(config.seed)  # Isola RNG.
    ledger = []  # Acumula todas as propostas.
    population = []  # Inicia G0.
    for i in range(config.population):  # Reamostra com reposição.
        source = rng.randrange(len(rows))  # Seleciona posição.
        item = GeoProposal(i, 0, rows[source], _objective(context.reference_z[source], context.reference_z, config.k), source=source, unchanged=True)  # Preserva cópia exata.
        population.append(item)  # Inclui proposta inicial.
        ledger.append(item)  # Registra origem.
    history = [tuple(q.id for q in population)]  # Guarda G0.
    for generation in range(1, config.generations+1):  # Executa ciclos previstos.
        keys = ranking(population)  # Reutiliza Pareto e crowding.
        children = []  # Retém apenas filhos válidos.
        for _ in range(config.population):  # Não repete rejeições.
            first = tournament(population, keys, rng)  # Seleciona pai.
            second = tournament(population, keys, rng)  # Seleciona segundo pai.
            try:  # Separa falhas numéricas de domínio.
                genes, alpha, mask, unchanged = vary(first.genes, second.genes, context.transform, config, rng)  # Reutiliza operadores históricos com escala T3.2.
            except (adapter.IntegrationError, ArithmeticError, ValueError, TypeError):  # Sanitiza falha numérica.
                raise GeoError("GEO-E003") from None  # Aborta, não conta como rejeição normal.
            _require(_row(genes), "GEO-E003")  # Exige finitude.
            valid = context.domain.contains(genes)  # Valida bruto sem clipping.
            costs = _objective(context.transform.transform(genes), context.reference_z, config.k) if valid else None  # Avalia apenas propostas válidas.
            item = GeoProposal(len(ledger), generation, genes, costs, (first.id, second.id), alpha=alpha, mask=mask, unchanged=unchanged, rejection=None if valid else "GEO-DOMAIN")  # Registra genealogia.
            ledger.append(item)  # Retém rejeições.
            if valid:  # Seleciona somente admissíveis.
                children.append(item)  # Inclui descendente.
        if children:  # Mantém pais se todos os filhos falharem.
            population = survive(population+children, config.population)  # Reutiliza seleção elitista.
        history.append(tuple(q.id for q in population))  # Guarda sobreviventes.
    evaluated = sum(q.costs is not None for q in ledger)  # Deriva contagem efetiva.
    result = GeoEvolutionResult(config, context.transform, tuple(ledger), tuple(history), tuple(population), evaluated*len(rows), pairs, perf_counter()-start)  # Congela evidência.
    _require(len(ledger)==p and result.evaluated+result.rejected==p and result.fitness_distances<=distance_bound and len(history)==config.generations+1, "GEO-E008")  # Confere orçamento e contadores.
    for generation, ids in enumerate(history):  # Audita sobrevivência.
        _require(len(ids)==config.population and len(set(ids))==len(ids) and all(ledger[i].costs is not None and ledger[i].generation<=generation for i in ids), "GEO-E008")  # Exige N válidos e IDs únicos.
    for i, item in enumerate(ledger):  # Audita cada proposta.
        _require(item.id==i and ((item.costs is None)==(item.rejection is not None)), "GEO-E008")  # Confere identidade e rejeição.
        if item.generation==0:  # Confere origem G0.
            _require(item.parents is None and _integer(item.source,0,len(rows)-1) and item.genes==rows[item.source], "GEO-E008")  # Preserva vínculo posicional.
        else:  # Confere descendente.
            _require(item.source is None and item.parents is not None and all(parent in history[item.generation-1] for parent in item.parents), "GEO-E008")  # Exige pais sobreviventes.
    _require(tuple(q.id for q in result.final)==history[-1], "GEO-E008")  # Confere população final.
    return result  # Entrega somente sucesso integral.


@dataclass(frozen=True, repr=False)  # Protege parâmetros ajustados.
class GeoBaseline:  # Vincula método e contexto por identidade.
    context: GeoTrainingContext  # Não é autenticação de origem.
    method: str  # Identifica algoritmo.
    model: object | None  # Modelo paramétrico ou ausência.
    fit_seconds: float  # Tempo do ajuste.


@dataclass(frozen=True, repr=False)  # Protege população gerada.
class GeoSample:  # Registra emissão completa.
    method: str  # Identifica algoritmo.
    population: Rows  # Genes brutos.
    attempts: int  # Tentativas.
    accepted: int  # Aceitas.
    rejected: int  # Rejeitadas.
    sampling_seconds: float  # Tempo de amostragem.


def _check_model(model: GeoBaseline) -> None:  # Confere parâmetros e tipo sem refazer ajuste.
    _require(_number(model.fit_seconds) and model.fit_seconds>=0, "GEO-E005")  # Confere tempo.
    if model.method in _METHODS[:2]:  # Métodos sem modelo.
        _require(model.model is None, "GEO-E005")  # Recusa modelo incompatível.
    elif model.method=="gaussian":  # Valida média e Cholesky.
        obj = model.model  # Recupera parâmetros.
        _require(type(obj) is baselines.Gaussian and _row(obj.center) and type(obj.lower) is tuple and len(obj.lower)==3 and all(_row(r) for r in obj.lower), "GEO-E005")  # Exige estrutura finita.
        _require(all(obj.lower[i][i]>0 and all(obj.lower[i][j]==0 for j in range(i+1,3)) for i in range(3)), "GEO-E005")  # Confere fator triangular.
    elif model.method=="gmm_diagonal":  # Valida mistura.
        obj = model.model  # Recupera parâmetros.
        _require(type(obj) is baselines.Mixture and _row(obj.weights) and all(w>0 for w in obj.weights) and isclose(sum(obj.weights),1,rel_tol=1e-12,abs_tol=1e-12), "GEO-E005")  # Confere pesos.
        _require(type(obj.centers) is tuple and type(obj.variances) is tuple and len(obj.centers)==len(obj.variances)==3 and all(_row(r) for r in obj.centers+obj.variances) and all(v>=.01 for r in obj.variances for v in r), "GEO-E005")  # Confere piso.
        _require(type(obj.log_likelihood) is tuple and len(obj.log_likelihood)==51 and all(_number(v) for v in obj.log_likelihood), "GEO-E005")  # Confere diagnóstico final.
    else:  # Recusa método desconhecido.
        raise GeoError("GEO-E005")  # Não troca método.


@_guard("GEO-E005")  # Encapsula falhas de ajuste.
def fit_geo_baselines(context: GeoTrainingContext) -> tuple[GeoBaseline, ...]:  # Ajusta cada modelo uma vez por chamada autorizada.
    rows = _raw(context)  # Confere referência.
    _require(3*51*len(rows)<=context.budget.gmm_components_rows, "GEO-E004")  # Preflight antes de ambos os ajustes.
    models = [GeoBaseline(context, method, None, 0.0) for method in _METHODS[:2]]  # Métodos empíricos sem ajuste.
    for method, fit in (("gaussian", baselines._fit_gaussian_numeric), ("gmm_diagonal", lambda z: baselines._fit_mixture_numeric(z, check_final=True))):  # Compartilha matemática histórica.
        start = perf_counter()  # Mede ajuste individual.
        model = GeoBaseline(context, method, fit(context.reference_z), perf_counter()-start)  # Ajusta exclusivamente em z.
        _check_model(model)  # Rejeita parâmetros inválidos.
        models.append(model)  # Retém modelo completo.
    return tuple(models)  # Não retorna conjunto parcial.


@_guard("GEO-E006")  # Encapsula falhas de amostragem.
def sample_geo(context: GeoTrainingContext, model: GeoBaseline, *, size: int, seed: int, budget: GeoBudget) -> GeoSample:  # Gera uma população completa.
    rows = _raw(context)  # Verifica contexto.
    limits = _budget(context, budget)  # Confere limite efetivo.
    _require(len(rows)<=limits.reference and _integer(size,2,limits.population) and _integer(seed,0,2**64-1), "GEO-E004")  # Preflight.
    _require(type(model) is GeoBaseline and model.context is context, "GEO-E001")  # Impede troca de contexto.
    _check_model(model)  # Confere parâmetros.
    if model.method not in _METHODS[:2]:  # Modelos paramétricos exigem tentativas suficientes.
        _require(size<=limits.sampling_attempts, "GEO-E004")  # Confere teto.
    start = perf_counter()  # Mede geração.
    rng = Random(seed)  # Isola RNG por chamada.
    if model.method=="empirical":  # Copia linhas brutas.
        population = tuple(rng.choice(rows) for _ in range(size))  # Não transforma cópias.
        attempts = size  # Cada linha é uma tentativa.
    elif model.method=="independent_marginals":  # Copia valores por eixo.
        columns = tuple(zip(*rows))  # Mantém marginais brutas.
        population = tuple(tuple(rng.choice(c) for c in columns) for _ in range(size))  # Não aplica round-trip.
        attempts = size  # Conta tuplas.
    else:  # Sorteia modelos em z.
        accepted = []  # Acumula apenas válidos.
        for attempts in range(1,limits.sampling_attempts+1):  # Limita tentativas.
            z = model.model.draw(rng)  # Gera candidato escalonado.
            _require(_row(z), "GEO-E003")  # Aborta se numérico inválido.
            try:  # Aplica inversa congelada.
                row = context.transform.inverse(z)  # Recupera bruto.
            except adapter.IntegrationError:  # Trata falha numérica.
                raise GeoError("GEO-E003") from None  # Não confunde com domínio.
            if context.domain.contains(row):  # Valida no espaço bruto.
                accepted.append(row)  # Mantém somente válidos.
            if len(accepted)==size:  # Interrompe quando completa.
                break  # Não faz tentativas extras.
        _require(len(accepted)==size, "GEO-E006")  # Sem saída parcial.
        population = tuple(accepted)  # Congela população.
    _require(len(population)==size and all(context.domain.contains(r) for r in population), "GEO-E008")  # Confere invariantes.
    return GeoSample(model.method,population,attempts,size,attempts-size,perf_counter()-start)  # Registra contadores.
