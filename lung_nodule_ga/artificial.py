"""Fixture e avaliação descritiva exclusivamente artificiais de F3."""  # Delimita a demonstração.
from dataclasses import asdict  # Serializa registros imutáveis.
from hashlib import sha256  # Identifica a fixture matemática.
from json import dumps  # Gera JSON estrito em memória.
from math import dist, sqrt  # Calcula distâncias e correlações.
from platform import python_version  # Registra runtime.
from random import Random  # Mantém RNG dos comparadores separado.
from statistics import mean  # Calcula médias descritivas.
from time import perf_counter  # Separa custo das métricas.

from .evolution import Config, Result, Scale, Vector, evolve, in_domain, quantile  # Reutiliza apenas o núcleo artificial.


def fixture() -> tuple[Vector, ...]:  # Constrói A3-v0.1 sem arquivos.
    rows = []  # Acumula pontos inventados.
    for i in range(96):  # Percorre a fórmula determinística.
        t = -2 + 4 * i / 95  # Primeiro atributo.
        u = ((37 * i) % 97) / 96 - .5  # Perturbação determinística.
        v = ((19 * i + 7) % 89) / 88 - .5  # Outra perturbação.
        rows.append((t, .75 * t + .6 * u, -.45 * t + .25 * t * t + .4 * v))  # Constrói dependências artificiais.
    return tuple(rows)  # Entrega referência imutável.


def wasserstein(first: list[float], second: list[float]) -> float:  # Calcula W1 empírica unidimensional.
    if not first or not second:  # Exige distribuições não vazias.
        raise ValueError("F3_METRICA_VAZIA")  # Evita divisão por zero.
    a, b = sorted(first), sorted(second)  # Ordena distribuições.
    support = sorted(set(a + b))  # Particiona a reta pelos valores observados.
    i = j = 0  # Inicializa contadores das CDFs.
    result = 0.0  # Acumula área entre distribuições.
    for left, right in zip(support, support[1:]):  # Integra intervalos consecutivos.
        while i < len(a) and a[i] <= left:  # Atualiza CDF de a.
            i += 1  # Conta valores acumulados.
        while j < len(b) and b[j] <= left:  # Atualiza CDF de b.
            j += 1  # Conta valores acumulados.
        result += (right - left) * abs(i / len(a) - j / len(b))  # Soma área.
    return result  # Entrega distância sem raiz.


def energy(first: tuple[Vector, ...], second: tuple[Vector, ...]) -> float:  # Calcula energia V sem raiz.
    if not first or not second:  # Exige populações não vazias.
        raise ValueError("F3_METRICA_VAZIA")  # Evita divisão por zero.
    cross = mean(dist(x, y) for x in first for y in second)  # Inclui todos os pares cruzados.
    within_a = mean(dist(x, y) for x in first for y in first)  # Inclui diagonais.
    within_b = mean(dist(x, y) for x in second for y in second)  # Inclui diagonais.
    value = 2 * cross - within_a - within_b  # Aplica estatística V.
    if value < -1e-12 * max(1.0, cross, within_a, within_b):  # Distingue erro de arredondamento.
        raise ArithmeticError("F3_ENERGIA")  # Rejeita discrepância substancial.
    return value  # Preserva pequenos negativos para transparência.


def ranks(values: list[float]) -> list[float]:  # Calcula postos médios em empates.
    indices = sorted(range(len(values)), key=values.__getitem__)  # Ordena por valor.
    output = [0.0] * len(values)  # Prepara postos na ordem original.
    start = 0  # Inicia grupo de empates.
    while start < len(indices):  # Percorre grupos ordenados.
        end = start + 1  # Delimita grupo.
        while end < len(indices) and values[indices[end]] == values[indices[start]]:  # Agrupa empates.
            end += 1  # Expande grupo.
        for i in indices[start:end]:  # Atribui posto médio.
            output[i] = (start + 1 + end) / 2  # Usa postos de base um.
        start = end  # Passa ao próximo grupo.
    return output  # Entrega postos.


def spearman(first: list[float], second: list[float]) -> float | None:  # Calcula correlação de postos.
    if len(first) != len(second) or not first:  # Confere comprimentos.
        raise ValueError("F3_METRICA_FORMA")  # Rejeita pares incompatíveis.
    a, b = ranks(first), ranks(second)  # Converte em postos.
    ma, mb = mean(a), mean(b)  # Calcula centros.
    va = sum((x - ma) ** 2 for x in a)  # Calcula dispersão de a.
    vb = sum((y - mb) ** 2 for y in b)  # Calcula dispersão de b.
    if va == 0 or vb == 0:  # Detecta coluna constante.
        return None  # Indica indefinição, não zero.
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / sqrt(va * vb)  # Aplica Pearson aos postos.


def describe(reference: tuple[Vector, ...], population: tuple[Vector, ...], scale: Scale) -> dict:  # Avalia população completa fora do fitness.
    rz = tuple(scale.transform(r) for r in reference)  # Usa escala ajustada uma vez.
    pz = tuple(scale.transform(p) for p in population)  # Transforma população.
    marginal = [wasserstein(list(a), list(b)) for a, b in zip(zip(*rz), zip(*pz))]  # Calcula W1 em z.
    nearest = [min(dist(p, r) for r in rz) for p in pz]  # Calcula novidade geométrica.
    reference_set = set(reference)  # Indexa igualdade numérica bruta.
    pairs = ((0, 1), (0, 2), (1, 2))  # Declara pares analisados.
    correlations = {}  # Armazena associações por população.
    for i, j in pairs:  # Percorre três pares.
        correlations[f"{i+1}-{j+1}"] = {"reference": spearman([r[i] for r in reference], [r[j] for r in reference]), "population": spearman([p[i] for p in population], [p[j] for p in population])}  # Compara postos.
    e = energy(rz, pz)  # Calcula fidelidade conjunta.
    return {"scale": "z_median_iqr", "population_size": len(population), "wasserstein": marginal, "energy_v": e, "energy_negative_roundoff": e < 0, "spearman": correlations, "population_quantiles_z": [[quantile(list(col), q) for q in (.25, .5, .75)] for col in zip(*pz)], "nearest": nearest, "exact_match_rate": sum(p in reference_set for p in population) / len(population), "domain_violations": sum(not in_domain(p) for p in population)}  # Retém métricas descritivas.


def comparators(reference: tuple[Vector, ...], size: int, seed: int) -> dict[str, tuple[Vector, ...]]:  # Gera comparadores artificiais de mesmo tamanho.
    rng = Random(seed)  # Isola RNG do motor.
    empirical = tuple(rng.choice(reference) for _ in range(size))  # Reamostra linhas completas.
    columns = tuple(zip(*reference))  # Separa marginais.
    independent = tuple(tuple(rng.choice(col) for col in columns) for _ in range(size))  # Reamostra genes independentemente.
    return {"empirical": empirical, "independent_marginals": independent}  # Retorna populações completas.


def report(result: Result, reference: tuple[Vector, ...]) -> dict:  # Constrói evidência artificial serializável.
    start = perf_counter()  # Mede avaliação externa.
    final = tuple(p.genes for p in result.final)  # Seleciona todos os sobreviventes.
    metrics = describe(reference, final, result.scale)  # Avalia população final.
    controls = comparators(reference, result.config.population, result.config.seed)  # Produz controles separados.
    control_metrics = {name: describe(reference, rows, result.scale) for name, rows in controls.items()}  # Avalia controles.
    return {"status": "ARTIFICIAL_COMPLETED", "fixture": "A3-v0.1", "fixture_sha256": sha256(dumps(reference, allow_nan=False, separators=(",", ":")).encode("utf-8")).hexdigest(), "python": python_version(), "rng": "random.Random/MT19937", "config": asdict(result.config), "scale": asdict(result.scale), "proposals": [asdict(p) for p in result.proposals], "survival": result.generations, "final_ids": [p.id for p in result.final], "evaluated": result.evaluated, "rejected": result.rejected, "metrics": metrics, "comparators": controls, "comparator_metrics": control_metrics, "fit_seconds": result.fit_seconds, "evolution_seconds": result.evolution_seconds, "metrics_seconds": perf_counter() - start}  # Registra ledger e custos separados.


def run(config: Config = Config()) -> dict:  # Executa fixture interna sem entrada de arquivo.
    reference = fixture()  # Constrói apenas a referência inventada.
    return report(evolve(reference, config), reference)  # Gera evidência em memória.


def strict_json(report_data: dict) -> str:  # Serializa sem persistência automática.
    return dumps(report_data, allow_nan=False, ensure_ascii=False, sort_keys=True)  # Rejeita valores JSON não padrão.
