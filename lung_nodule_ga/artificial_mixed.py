"""Primeiro motor de atributos mistos exclusivamente artificiais."""  # Delimita escopo.
from collections import Counter  # Conta categorias e contingências.
from dataclasses import dataclass, replace  # Registra genealogia e ablação.
from math import dist, sqrt, isfinite  # Calcula distância em embedding.
from random import Random  # Isola fluxo aleatório.
from statistics import mean, median  # Resume métricas.
from time import perf_counter  # Mede custo.
from .evolution import Config, ranking, tournament, survive, vector, in_domain  # Reutiliza seleção Pareto.
from .artificial import fixture, wasserstein  # Reutiliza referência inventada.
from .artificial_study import SEEDS  # Preserva sementes.

Mixed = tuple[float, float, float, int, str]  # Define genótipo heterogêneo.
CATEGORIES = ("A", "B", "C")  # Define domínio nominal inventado.
ARMS = ("empirical", "independent", "mixed_nsga2", "mixed_no_discrete_mutation")  # Declara condições.
PROTOCOL = "M5-TYPED-v0.1"  # Identifica piloto.


def valid(row: object) -> bool:  # Valida tipos e domínios sem coerção nominal.
    if not isinstance(row, tuple) or len(row) != 5:  # Exige estrutura imutável.
        return False  # Recusa forma incorreta.
    try:  # Confere três genes contínuos.
        continuous = vector(row[:3])  # Reutiliza validação finita.
    except ValueError:  # Captura tipo inválido.
        return False  # Recusa linha.
    return in_domain(continuous) and type(row[3]) is int and 1 <= row[3] <= 5 and type(row[4]) is str and row[4] in CATEGORIES  # Confere domínio discreto.


def mixed_fixture() -> tuple[Mixed, ...]:  # Constrói referência independente de dados reais.
    return tuple((x,y,z,min(5, max(1,1+int((x+2)*1.25))),"A" if y < -.45 else "C" if z > .8 else "B") for x,y,z in fixture())  # Impõe dependências artificiais conhecidas.


def embed(row: Mixed) -> tuple:  # Mapeia genes a espaço euclidiano ponderado.
    if not valid(row):  # Confere domínio.
        raise ValueError("M5_DOMAIN")  # Não codifica entradas inválidas.
    factor = sqrt(5)  # Atribui peso igual por gene.
    return tuple(x/(8*factor) for x in row[:3])+((row[3]-1)/(4*factor),)+tuple(float(row[4]==c)/sqrt(10) for c in CATEGORIES)  # Usa one-hot nominal sem ordem.


def mixed_distance(a: Mixed,b: Mixed) -> float:  # Calcula distância mista.
    return dist(embed(a),embed(b))  # Mede norma euclidiana.


def vary_mixed(a: Mixed,b: Mixed,config: Config,rng: Random,discrete_mutation: bool=True) -> tuple:  # Aplica operadores por tipo.
    alpha = rng.random() if rng.random()<config.crossover else None  # Sorteia crossover.
    donors = (rng.randrange(2),rng.randrange(2)) if alpha is not None else (0,0)  # Sorteia progenitor por gene discreto.
    raw = list(a if alpha is None else tuple(alpha*x+(1-alpha)*y for x,y in zip(a[:3],b[:3]))+((a,b)[donors[0]][3],(a,b)[donors[1]][4]))  # Combina genes por tipo.
    mask = tuple(rng.random()<config.mutation and (i<3 or discrete_mutation) for i in range(5))  # Sorteia mutação por gene.
    for i in range(3):  # Muta contínuos em unidades artificiais.
        if mask[i]:  # Confere máscara.
            raw[i] += rng.gauss(0,config.sigma)  # Aplica perturbação.
    if mask[3]:  # Muta ordinal.
        raw[3] = rng.choice([n for n in (raw[3]-1,raw[3]+1) if 1<=n<=5])  # Passo válido sem clipping.
    if mask[4]:  # Muta nominal.
        raw[4] = rng.choice([c for c in CATEGORIES if c!=raw[4]])  # Troca categoria sem aritmética.
    return tuple(raw),alpha,donors,mask  # Retém operação e genótipo.


@dataclass(frozen=True)  # Preserva registro de cada proposta.
class MixedProposal:  # Compatível estruturalmente com ranking integrado.
    id: int  # Identifica proposta.
    generation: int  # Registra nascimento.
    genes: Mixed  # Armazena valores brutos.
    costs: tuple[float,float] | None  # Custos ou rejeição.
    parents: tuple[int,int] | None = None  # Registra progenitores.
    source: int | None = None  # Identifica referência artificial inicial.
    alpha: float | None = None  # Coeficiente de crossover.
    donors: tuple[int,int] = (0,0)  # Herança discreta.
    mask: tuple[bool,...] = (False,)*5  # Máscara de mutação.
    rejection: str | None = None  # Código de rejeição.


def evolve_mixed(config: Config, *, discrete_mutation: bool=True) -> dict:  # Executa exclusivamente a fixture interna.
    if type(discrete_mutation) is not bool:  # Valida ablação.
        raise ValueError("M5_ABLATION")  # Recusa coerção implícita.
    ref = mixed_fixture()  # Constrói referência inventada.
    rz = tuple(embed(r) for r in ref)  # Pré-calcula representação.
    if config.k>len(ref):  # Confere vizinhança.
        raise ValueError("M5_K")  # Recusa k incompatível.
    def cost(row: Mixed) -> tuple:  # Calcula objetivos individuais.
        z = embed(row)  # Escalona uma vez.
        distances = sorted(dist(z,r) for r in rz)  # Ordena distâncias.
        return sum(distances[:config.k])/config.k,-distances[0]  # Preserva suporte e novidade.
    start = perf_counter()  # Mede evolução.
    rng = Random(config.seed)  # Usa RNG privado.
    ledger,population = [],[]  # Inicializa registros.
    for i in range(config.population):  # Reamostra linhas completas.
        source = rng.randrange(len(ref))  # Seleciona origem.
        p = MixedProposal(i,0,ref[source],cost(ref[source]),source=source)  # Avalia G0.
        ledger.append(p)  # Registra nascimento.
        population.append(p)  # Inclui pais.
    history = [tuple(p.id for p in population)]  # Registra G0.
    for generation in range(1,config.generations+1):  # Executa gerações.
        keys = ranking(population)  # Ordena pais por Pareto.
        children = []  # Acumula válidos.
        for _ in range(config.population):  # Propõe exatamente N descendentes.
            a,b = tournament(population,keys,rng),tournament(population,keys,rng)  # Seleciona pais.
            genes,alpha,donors,mask = vary_mixed(a.genes,b.genes,config,rng,discrete_mutation)  # Aplica variação.
            good = valid(genes)  # Confere domínio.
            p = MixedProposal(len(ledger),generation,genes,cost(genes) if good else None,(a.id,b.id),alpha=alpha,donors=donors,mask=mask,rejection=None if good else "M5_DOMAIN")  # Registra proposta.
            ledger.append(p)  # Preserva inclusive inválidos.
            if good:  # Aceita somente válidos.
                children.append(p)  # Inclui candidatos.
        if children:  # Preserva pais se todos rejeitados.
            population = survive(population+children,config.population)  # Reutiliza NSGA-II.
        history.append(tuple(p.id for p in population))  # Registra sobreviventes.
    return {"final":tuple(p.genes for p in population),"ledger":tuple(ledger),"history":tuple(history),"seconds":perf_counter()-start,"evaluated":sum(p.costs is not None for p in ledger),"rejected":sum(p.rejection is not None for p in ledger)}  # Retém execução completa em memória.


def tv(a: list,b: list) -> float:  # Mede discrepância categórica empírica.
    ca,cb = Counter(a),Counter(b)  # Conta frequências.
    return .5*sum(abs(ca[k]/len(a)-cb[k]/len(b)) for k in sorted(ca.keys()|cb.keys()))  # Calcula variação total.


def describe_mixed(reference: tuple,population: tuple) -> dict:  # Avalia população integral.
    rz,pz = tuple(map(embed,reference)),tuple(map(embed,population))  # Transforma ambas.
    cross = mean(dist(a,b) for a in rz for b in pz)  # Calcula distância cruzada.
    within = mean(dist(a,b) for a in rz for b in rz)+mean(dist(a,b) for a in pz for b in pz)  # Calcula termos internos.
    cols_r,cols_p = tuple(zip(*reference)),tuple(zip(*population))  # Separa genes.
    return {"energy_v":2*cross-within,"continuous_w1_mean":mean(wasserstein(list(cols_r[i]),list(cols_p[i]))/8 for i in range(3)),"ordinal_w1":wasserstein(list(cols_r[3]),list(cols_p[3]))/4,"nominal_tv":tv(list(cols_r[4]),list(cols_p[4])),"ordinal_nominal_tv":tv([(r[3],r[4]) for r in reference],[(p[3],p[4]) for p in population]),"continuous_nominal_tv":tv([(int(r[0]>=0),r[4]) for r in reference],[(int(p[0]>=0),p[4]) for p in population]),"novelty_mixed_median":median(min(dist(p,r) for r in rz) for p in pz),"novelty_continuous_median":median(min(dist(p[:3],r[:3])/8 for r in reference) for p in population),"exact_match_rate":sum(p in set(reference) for p in population)/len(population),"unique_fraction":len(set(population))/len(population),"domain_violations":sum(not valid(p) for p in population)}  # Mantém dimensões distintas.


def study() -> dict:  # Executa protocolo fixo.
    ref = mixed_fixture()  # Gera referência.
    rows,diagnostics = [],[]  # Acumula evidências.
    for seed in SEEDS:  # Percorre blocos pareados.
        rng = Random(seed)  # Cria fluxo para controles.
        empirical = tuple(rng.choice(ref) for _ in range(64))  # Reamostra linhas.
        cols = tuple(zip(*ref))  # Separa marginais.
        independent = tuple(tuple(rng.choice(c) for c in cols) for _ in range(64))  # Reamostra genes por tipo.
        config = Config(seed=seed,mutation=.2)  # Define chance por gene misto.
        original = evolve_mixed(config)  # Executa motor tipado.
        ablation = evolve_mixed(config,discrete_mutation=False)  # Desativa apenas mutação discreta.
        if original["ledger"][:64]!=ablation["ledger"][:64]:  # Confere G0.
            raise ArithmeticError("M5_G0")  # Impede pareamento incorreto.
        for arm,pop in zip(ARMS,(empirical,independent,original["final"],ablation["final"])):  # Avalia todos os braços.
            rows.append({"seed":seed,"arm":arm,**describe_mixed(ref,pop)})  # Retém métricas.
        diagnostics.append({"seed":seed,**{name:{k:r[k] for k in ("seconds","evaluated","rejected")} for name,r in zip(ARMS[2:],(original,ablation))}})  # Registra orçamento.
    return {"protocol":PROTOCOL,"rows":rows,"diagnostics":diagnostics}  # Entrega resumo completo.
