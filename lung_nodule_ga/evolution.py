"""Núcleo NSGA-II contínuo, exclusivamente para prototipação artificial."""  # Delimita o escopo.
from dataclasses import dataclass  # Define registros imutáveis.
from math import dist, isfinite, inf, isclose  # Calcula distâncias e valida números.
from numbers import Real  # Reconhece números reais.
from random import Random  # Isola o gerador pseudoaleatório.
from statistics import median  # Calcula o centro robusto.
from time import perf_counter  # Mede custos tecnológicos.

Vector = tuple[float, float, float]  # Define três genes contínuos.
Costs = tuple[float, float]  # Define os dois custos em minimização.


def _real(value: object) -> float:  # Valida números antes de converter.
    if isinstance(value, bool) or not isinstance(value, Real):  # Rejeita coerções implícitas.
        raise ValueError("F3_NUMERO")  # Retorna erro sem conteúdo da entrada.
    try:  # Trata conversões fora da capacidade numérica.
        number = float(value)  # Normaliza a representação.
    except (OverflowError, ValueError) as error:  # Intercepta falhas de conversão.
        raise ValueError("F3_NUMERO") from error  # Sinaliza entrada inválida.
    if not isfinite(number):  # Impede NaN e infinito.
        raise ValueError("F3_FINITUDE")  # Protege a avaliação.
    return number  # Retorna escalar validado.


def vector(row: object) -> Vector:  # Valida uma linha artificial.
    if not isinstance(row, (list, tuple)) or len(row) != 3:  # Exige três componentes.
        raise ValueError("F3_DIMENSAO")  # Rejeita formas incompatíveis.
    return tuple(_real(x) for x in row)  # Copia valores em tupla imutável.


def in_domain(row: Vector) -> bool:  # Testa domínio rígido na escala original.
    return all(isfinite(x) and -4 <= x <= 4 for x in row)  # Não usa limites clínicos.


@dataclass(frozen=True)  # Evita reatribuição da configuração.
class Config:  # Agrupa parâmetros do piloto.
    population: int = 64  # Define tamanho de pais e descendentes.
    generations: int = 30  # Define número de ciclos.
    seed: int = 11  # Define semente local.
    k: int = 5  # Define vizinhança do suporte.
    crossover: float = 0.9  # Define probabilidade de cruzamento.
    mutation: float = 1 / 3  # Define probabilidade por gene.
    sigma: float = 0.15  # Define dispersão no espaço robusto.

    def __post_init__(self) -> None:  # Valida configuração no nascimento.
        for name, lower, upper in (("population", 2, 256), ("generations", 0, 1000), ("seed", 0, 2**64 - 1), ("k", 1, 4096)):  # Limita o orçamento artificial.
            value = getattr(self, name)  # Recupera campo configurado.
            if type(value) is not int or not lower <= value <= upper:  # Exige inteiro estrito.
                raise ValueError("F3_CONFIG")  # Rejeita orçamento inválido.
        if self.population * (self.generations + 1) > 100_000:  # Limita memória e propostas.
            raise ValueError("F3_ORCAMENTO")  # Impede execução desproporcional.
        for value in (self.crossover, self.mutation):  # Confere probabilidades.
            if not 0 <= _real(value) <= 1:  # Exige intervalo fechado.
                raise ValueError("F3_PROBABILIDADE")  # Rejeita parâmetros inválidos.
        if _real(self.sigma) < 0:  # Exige desvio não negativo.
            raise ValueError("F3_SIGMA")  # Protege a mutação.


def quantile(values: list[float], p: float) -> float:  # Implementa quantil linear.
    ordered = sorted(values)  # Ordena uma cópia.
    index = (len(ordered) - 1) * p  # Calcula posição fracionária.
    low = int(index)  # Identifica posição inferior.
    high = min(low + 1, len(ordered) - 1)  # Respeita a fronteira.
    return ordered[low] + (index - low) * (ordered[high] - ordered[low])  # Interpola.


@dataclass(frozen=True)  # Preserva parâmetros ajustados.
class Scale:  # Representa transformação robusta.
    center: Vector  # Medianas da referência.
    width: Vector  # IQRs com fallback.
    zero_iqr: tuple[bool, bool, bool]  # Registra escalas degeneradas.

    def transform(self, row: Vector) -> Vector:  # Transforma uma linha.
        return vector(tuple((x - c) / w for x, c, w in zip(row, self.center, self.width)))  # Aplica parâmetros fixos.

    def inverse(self, row: Vector) -> Vector:  # Recupera escala original.
        return vector(tuple(z * w + c for z, c, w in zip(row, self.center, self.width)))  # Inverte transformação.


def fit_scale(reference: tuple[Vector, ...]) -> Scale:  # Ajusta apenas a referência artificial.
    columns = list(zip(*reference))  # Separa os atributos.
    center = vector(tuple(median(col) for col in columns))  # Calcula medianas.
    widths = tuple(quantile(list(col), .75) - quantile(list(col), .25) for col in columns)  # Calcula IQRs.
    zeros = tuple(w == 0 for w in widths)  # Detecta degeneração.
    return Scale(center, vector(tuple(w or 1.0 for w in widths)), zeros)  # Aplica fallback declarado.


def objective(row: Vector, reference_z: tuple[Vector, ...], scale: Scale, k: int) -> Costs:  # Avalia custos individuais.
    if not in_domain(row) or type(k) is not int or not 1 <= k <= len(reference_z):  # Valida domínio e vizinhança.
        raise ValueError("F3_OBJETIVO")  # Rejeita avaliação incompatível.
    row_z = scale.transform(row)  # Transforma uma vez por candidato.
    distances = sorted(dist(row_z, r) for r in reference_z)  # Ordena distâncias robustas.
    costs = (sum(distances[:k]) / k, -distances[0])  # Calcula suporte e novidade.
    if not all(isfinite(c) for c in costs):  # Impede objetivos inválidos.
        raise ArithmeticError("F3_CUSTO")  # Interrompe a execução.
    return costs  # Retorna custos fixos.


def _costs(cost: object) -> Costs:  # Valida custo bidimensional.
    if not isinstance(cost, (tuple, list)) or len(cost) != 2:  # Exige dois objetivos.
        raise ValueError("F3_CUSTOS_DIMENSAO")  # Rejeita formato inválido.
    return (_real(cost[0]), _real(cost[1]))  # Valida finitude.


def dominates(a: Costs, b: Costs) -> bool:  # Define dominância estrita.
    a, b = _costs(a), _costs(b)  # Confere argumentos.
    return a[0] <= b[0] and a[1] <= b[1] and (a[0] < b[0] or a[1] < b[1])  # Minimiza ambos.


def fronts(costs: list[Costs]) -> list[list[int]]:  # Ordena por dominância.
    values = [_costs(c) for c in costs]  # Valida uma vez por indivíduo.
    wins = [[] for _ in values]  # Registra os dominados.
    counts = [0] * len(values)  # Conta dominadores.
    for i, (a, b) in enumerate(values):  # Percorre pares sem duplicação.
        for j in range(i + 1, len(values)):  # Compara apenas índices posteriores.
            c, d = values[j]  # Recupera os outros custos.
            if a <= c and b <= d and (a < c or b < d):  # Identifica dominância de i.
                wins[i].append(j)  # Registra j como dominado.
                counts[j] += 1  # Incrementa dominadores de j.
            elif c <= a and d <= b and (c < a or d < b):  # Identifica dominância de j.
                wins[j].append(i)  # Registra i como dominado.
                counts[i] += 1  # Incrementa dominadores de i.
    current = [i for i, n in enumerate(counts) if n == 0]  # Localiza a primeira frente.
    result = []  # Acumula frentes.
    while current:  # Processa cada nível de dominância.
        result.append(current)  # Preserva ordenação estável.
        following = []  # Prepara o próximo nível.
        for i in current:  # Remove os dominadores da frente.
            for j in wins[i]:  # Atualiza seus dominados.
                counts[j] -= 1  # Remove uma relação ativa.
                if counts[j] == 0:  # Detecta novo não dominado.
                    following.append(j)  # Adiciona à próxima frente.
        current = sorted(following)  # Ordena deterministicamente.
    return result  # Entrega todas as frentes.


def crowding(costs: list[Costs], front: list[int], ids: list[int]) -> dict[int, float]:  # Calcula diversidade de uma frente.
    values = [_costs(c) for c in costs]  # Valida os custos.
    if len(ids) != len(values) or len(set(ids)) != len(ids) or len(set(front)) != len(front) or any(not 0 <= i < len(values) for i in front):  # Confere índices e IDs.
        raise ValueError("F3_FRENTE")  # Rejeita estrutura inconsistente.
    distances = {i: 0.0 for i in front}  # Inicializa contribuições.
    if len(front) <= 2:  # Preserva frentes pequenas.
        return {i: inf for i in front}  # Marca fronteiras.
    for axis in range(2):  # Percorre os objetivos.
        ordered = sorted(front, key=lambda i: (values[i][axis], ids[i]))  # Ordena com desempate estável.
        width = values[ordered[-1]][axis] - values[ordered[0]][axis]  # Calcula amplitude.
        if width == 0:  # Ignora objetivo constante.
            continue  # Evita extremos artificiais.
        if not isfinite(width):  # Rejeita overflow.
            raise ArithmeticError("F3_CROWDING")  # Interrompe avaliação inválida.
        distances[ordered[0]] = distances[ordered[-1]] = inf  # Marca extremos reais.
        for position in range(1, len(ordered) - 1):  # Percorre membros internos.
            previous, following = ordered[position - 1], ordered[position + 1]  # Obtém vizinhos.
            distances[ordered[position]] += (values[following][axis] - values[previous][axis]) / width  # Soma distância normalizada.
    return distances  # Retorna sentinelas internas e distâncias.


@dataclass(frozen=True)  # Preserva eventos de genealogia.
class Proposal:  # Representa uma proposta, válida ou rejeitada.
    id: int  # Identificador artificial único.
    generation: int  # Geração de nascimento.
    genes: Vector  # Genes brutos.
    costs: Costs | None  # Ausência indica rejeição.
    parents: tuple[int, int] | None = None  # Identifica progenitores.
    source: int | None = None  # Linha artificial de G0.
    alpha: float | None = None  # Coeficiente do crossover.
    mask: tuple[bool, bool, bool] = (False, False, False)  # Máscara de mutação.
    unchanged: bool = False  # Registra cópia bruta.
    rejection: str | None = None  # Código de rejeição.


def ranking(population: list[Proposal]) -> dict[int, tuple[int, float, int]]:  # Calcula chaves de seleção.
    if any(p.costs is None for p in population):  # Exclui propostas rejeitadas.
        raise ValueError("F3_POPULACAO")  # Impede pais inválidos.
    costs = [p.costs for p in population]  # Extrai custos avaliados.
    ids = [p.id for p in population]  # Extrai identidade estável.
    keys = {}  # Acumula rank e crowding.
    for rank, front in enumerate(fronts(costs)):  # Percorre frentes não dominadas.
        distances = crowding(costs, front, ids)  # Calcula diversidade.
        for i in front:  # Gera chave por índice.
            keys[i] = (rank, -distances[i], ids[i])  # Menor chave é preferida.
    return keys  # Entrega critérios de seleção.


def tournament(population: list[Proposal], keys: dict[int, tuple[int, float, int]], rng: Random) -> Proposal:  # Seleciona um progenitor.
    a, b = rng.sample(range(len(population)), 2)  # Sorteia índices distintos.
    return population[min((a, b), key=keys.__getitem__)]  # Desempata por rank, crowding e ID.


def vary(first: Vector, second: Vector, scale: Scale, config: Config, rng: Random) -> tuple[Vector, float | None, tuple[bool, bool, bool], bool]:  # Gera um filho.
    left, right = scale.transform(first), scale.transform(second)  # Transforma pais sem mutação.
    alpha = rng.random() if rng.random() < config.crossover else None  # Sorteia crossover.
    mixed = left if alpha is None else tuple(alpha * a + (1 - alpha) * b for a, b in zip(left, right))  # Combina genes.
    mask = tuple(rng.random() < config.mutation for _ in range(3))  # Sorteia máscara.
    mutated = tuple(z + rng.gauss(0, config.sigma) if selected else z for z, selected in zip(mixed, mask))  # Aplica ruído.
    unchanged = mutated == left  # Detecta reprodução sem alteração numérica em z.
    child = first if unchanged else scale.inverse(vector(mutated))  # Evita roundtrip de cópias.
    return child, alpha, mask, child == first  # Registra operadores e igualdade.


def survive(population: list[Proposal], size: int) -> list[Proposal]:  # Seleciona pais e filhos válidos.
    if type(size) is not int or not 1 <= size <= len(population):  # Confere tamanho.
        raise ValueError("F3_SOBREVIVENCIA")  # Rejeita tamanho impossível.
    keys = ranking(population)  # Calcula ranking do conjunto.
    return [population[i] for i in sorted(keys, key=keys.__getitem__)[:size]]  # Aplica sobrevivência elitista.


@dataclass(frozen=True)  # Preserva a saída do piloto.
class Result:  # Armazena toda a trajetória.
    config: Config  # Parâmetros utilizados.
    scale: Scale  # Transformação congelada.
    proposals: tuple[Proposal, ...]  # Ledger integral.
    generations: tuple[tuple[int, ...], ...]  # IDs sobreviventes de cada geração.
    final: tuple[Proposal, ...]  # População final completa.
    fit_seconds: float  # Tempo de ajuste.
    evolution_seconds: float  # Tempo de evolução.

    @property  # Deriva contadores do ledger.
    def evaluated(self) -> int:  # Conta avaliações realizadas.
        return sum(p.costs is not None for p in self.proposals)  # Não conta rejeições.

    @property  # Deriva contadores do ledger.
    def rejected(self) -> int:  # Conta propostas descartadas.
        return sum(p.rejection is not None for p in self.proposals)  # Não conta pais reutilizados.


def evolve(reference: list[Vector] | tuple[Vector, ...], config: Config = Config(), *, survivor=None) -> Result:  # Executa somente referência artificial em memória.
    if not isinstance(reference, (list, tuple)) or not 5 <= len(reference) <= 4096:  # Limita e valida forma.
        raise ValueError("F3_REFERENCIA")  # Exige matriz artificial não vazia.
    if not isinstance(config, Config):  # Confere configuração.
        raise ValueError("F3_CONFIG")  # Rejeita objeto incompatível.
    rows = tuple(vector(r) for r in reference)  # Valida e copia a matriz.
    if config.k > len(rows) or not all(in_domain(r) for r in rows):  # Confere domínio.
        raise ValueError("F3_REFERENCIA")  # Rejeita referências inválidas.
    start = perf_counter()  # Inicia custo de ajuste.
    scale = fit_scale(rows)  # Ajusta parâmetros fixos.
    reference_z = tuple(scale.transform(r) for r in rows)  # Transforma referência.
    for raw, scaled in zip(rows, reference_z):  # Confere reversibilidade da referência.
        if not all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(raw, scale.inverse(scaled))):  # Usa tolerância explícita.
            raise ArithmeticError("F3_ROUNDTRIP")  # Interrompe transformação incompatível.
    fit_seconds = perf_counter() - start  # Registra tempo separado.
    start = perf_counter()  # Inicia custo evolutivo.
    rng = Random(config.seed)  # Cria RNG privado.
    ledger = []  # Registra todas as propostas.
    population = []  # Cria população inicial.
    for i in range(config.population):  # Reamostra com reposição.
        source = rng.randrange(len(rows))  # Sorteia linha artificial.
        genes = rows[source]  # Preserva valores brutos.
        proposal = Proposal(i, 0, genes, objective(genes, reference_z, scale, config.k), source=source, unchanged=True)  # Avalia uma vez.
        ledger.append(proposal)  # Registra origem.
        population.append(proposal)  # Inclui G0.
    history = [tuple(p.id for p in population)]  # Registra sobreviventes iniciais.
    for generation in range(1, config.generations + 1):  # Executa ciclos autorizados.
        keys = ranking(population)  # Recalcula torneios.
        children = []  # Acumula filhos válidos.
        for _ in range(config.population):  # Propõe exatamente N filhos.
            first, second = tournament(population, keys, rng), tournament(population, keys, rng)  # Sorteia pais.
            genes, alpha, mask, unchanged = vary(first.genes, second.genes, scale, config, rng)  # Aplica operadores.
            valid = in_domain(genes)  # Valida domínio bruto.
            costs = objective(genes, reference_z, scale, config.k) if valid else None  # Avalia somente válidos.
            proposal = Proposal(len(ledger), generation, genes, costs, (first.id, second.id), alpha=alpha, mask=mask, unchanged=unchanged, rejection=None if valid else "F3_DOMINIO")  # Registra genealogia.
            ledger.append(proposal)  # Registra inclusive rejeições.
            if valid:  # Exclui inválidos da seleção.
                children.append(proposal)  # Adiciona filho avaliado.
        if children:  # Preserva pais quando todos rejeitados.
            pool = population + children  # Reúne candidatos válidos.
            population = survive(pool, config.population) if survivor is None else survivor(pool, config.population, scale, reference_z)  # Seleciona sobreviventes conforme intervenção.
            allowed = {p.id: p for p in pool}  # Indexa candidatos válidos.
            if len(population) != config.population or len({p.id for p in population}) != config.population or any(allowed.get(p.id) != p for p in population):  # Confere sobrevivência.
                raise ValueError("F3_SELECAO_INVALIDA")  # Rejeita substituição inconsistente.
        history.append(tuple(p.id for p in population))  # Registra sobrevivência.
    return Result(config, scale, tuple(ledger), tuple(history), tuple(population), fit_seconds, perf_counter() - start)  # Retorna evidência completa.
