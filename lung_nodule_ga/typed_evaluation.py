"""Avaliação externa T3.4 em espaço tipado, somente fixtures artificiais."""  # Não realimenta evolução.
from collections import Counter  # Conta categorias e contingências observadas.
from dataclasses import dataclass  # Vincula o termo interno ao contexto imutável.
from itertools import combinations  # Enumera pares de genes.
from math import dist,isfinite,sqrt  # Calcula distâncias.
from statistics import mean,median  # Resume populações.
from time import perf_counter  # Mede avaliação.

from .artificial import energy,spearman,wasserstein  # Reutiliza métricas históricas.
from .artificial_fidelity import discrimination_metrics  # Preserva BA/AUC.
from .artificial_niches import _sigmoid  # Sigmoide estável.
from .evolution import quantile  # Quantis tipo 7.
from .typed_integration import Rows,TypedTrainingContext,TypedBudget,_raw,_budget,_guard,_require,_integer  # Fronteiras tipadas.


def _population(rows,domain,limit):  # Exige população admissível completa.
    _require(type(rows) is tuple and 1<=len(rows)<=limit and all(domain.contains(r) for r in rows),"TYP-E007")  # Não calcula métricas parciais.


def _tv(a,b):  # Distância de variação total.
    left,right = Counter(a),Counter(b)  # Conta apenas valores observados.
    na,nb = left.total(),right.total()  # Denominadores.
    _require(na>0 and nb>0,"TYP-E007")  # Não aceita vazio.
    return .5*sum(abs(left[k]/na-right[k]/nb) for k in sorted(left.keys()|right.keys()))  # União determinística.


def _normalized(row,domain):  # Normaliza contínuos para métricas específicas.
    return tuple((row[i]-a)/(b-a) for i,(a,b) in enumerate(zip(domain.lower,domain.upper,strict=True)))  # Sem fit.


def _bin(value,lo,hi):  # Limiar fixado pelo domínio.
    return int(value>=lo+(hi-lo)/2)  # Inclui igualdade na classe superior.


@dataclass(frozen=True,repr=False)  # Evidência interna, sem persistência das linhas.
class _ReferenceEnergy:  # Termo constante vinculado ao contexto efetivo.
    context: TypedTrainingContext  # Identidade do contexto imutável.
    within: float  # Média dos pares ordenados, diagonais incluídas.
    seconds: float  # Custo único medido.


@_guard("TYP-E007")  # Protege o cálculo do termo constante.
def _prepare_reference_energy(context,budget):  # Calcula uma vez, sem cache global.
    limits = _budget(context,budget)  # Orçamento efetivo.
    rows = _raw(context,limits)  # Revalida antes de percorrer.
    _require(len(rows)**2<=limits.quality_distances,"TYP-E004")  # Não excede teto.
    start = perf_counter()  # Mede apenas o termo constante.
    within = mean(dist(x,y) for x in context.embeddings for y in context.embeddings)  # Mesma ordem e multiplicidade da energia histórica.
    return _ReferenceEnergy(context,within,perf_counter()-start)  # Mantém apenas em memória.


def _energy_within(rz,pz,within):  # Mesma estatística V, com termo interno já calculado.
    cross = mean(dist(x,y) for x in rz for y in pz)  # Todos os pares cruzados.
    within_b = mean(dist(x,y) for x in pz for y in pz)  # Inclui diagonais.
    value = 2*cross-within-within_b  # Mesma ordem aritmética histórica.
    if value < -1e-12*max(1.0,cross,within,within_b):  # Mesmo tratamento de arredondamento.
        raise ArithmeticError("F3_ENERGIA")  # Recusa discrepância substancial.
    return value  # Preserva pequenos negativos.


def _quality(domain,reference,population,rz,pz,*,_within=None):  # Compara conjuntos completos.
    n = domain.continuous  # Número de contínuos.
    c = tuple(wasserstein([r[i] for r in reference],[r[i] for r in population])/(domain.upper[i]-domain.lower[i]) for i in range(n))  # W1 contínua normalizada.
    ordinal_axes = tuple(i for i,g in enumerate(domain.spec.genes) if g.nature=="ordinal")  # Deriva posições ordinais.
    nominal_axes = tuple(i for i,g in enumerate(domain.spec.genes) if g.nature=="nominal")  # Deriva posições nominais.
    discrete_axes = tuple(i for i,g in enumerate(domain.spec.genes) if g.nature!="continuous")  # Mantém ordem canônica.
    o = tuple(wasserstein([r[i] for r in reference],[r[i] for r in population])/4 for i in ordinal_axes)  # W1 ordinal.
    nominal = tuple(_tv([r[i] for r in reference],[r[i] for r in population]) for i in nominal_axes)  # TV nominal.
    joint = energy(rz,pz) if _within is None else _energy_within(rz,pz,_within)  # Energia V tipada, sem aproximação.
    correlations = {}  # Dependências não nominais.
    for i,j in combinations((*range(n),*ordinal_axes),2):  # Pares contínuos e ordinais.
        correlations[f"{i+1}-{j+1}"] = {"reference":spearman([r[i] for r in reference],[r[j] for r in reference]),"population":spearman([r[i] for r in population],[r[j] for r in population])}  # Preserva null.
    contingency = {}  # Dependências discretas.
    for i,j in combinations(discrete_axes,2):  # Todos os pares discretos.
        contingency[f"{i+1}-{j+1}"] = _tv([(r[i],r[j]) for r in reference],[(r[i],r[j]) for r in population])  # TV conjunta.
    mixed = {}  # Pares contínuo-discreto.
    for i in range(n):  # Contínuos.
        for j in discrete_axes:  # Discretos.
            mixed[f"{i+1}-{j+1}"] = _tv([(_bin(r[i],domain.lower[i],domain.upper[i]),r[j]) for r in reference],[(_bin(r[i],domain.lower[i],domain.upper[i]),r[j]) for r in population])  # Bins fixos.
    _require(all(isfinite(x) for x in (*c,*o,*nominal,joint,*contingency.values(),*mixed.values())) and all(v is None or isfinite(v) for pair in correlations.values() for v in pair.values()),"TYP-E007")  # Valida resultados.
    return {"reference_size":len(reference),"continuous_w1":c,"continuous_w1_mean":mean(c) if c else None,"ordinal_w1":o,"ordinal_w1_mean":mean(o),"nominal_tv":nominal,"nominal_tv_mean":mean(nominal),"energy_v":joint,"energy_negative_roundoff":joint<0,"spearman":correlations,"discrete_contingency_tv":contingency,"discrete_contingency_tv_mean":mean(contingency.values()),"mixed_contingency_tv":mixed,"mixed_contingency_tv_mean":mean(mixed.values()) if mixed else None}  # Sem linhas brutas.


def _quality_counts(m,n,r,continuous,budget,discrete=8):  # Preflight antes de operações quadráticas.
    typed = m*m+n*n+3*m*n+(r*r+n*n+r*n if r else 0)  # Energia, ida e volta.
    geometric = m*n if continuous else 0  # Busca geométrica independente.
    terms = (discrete*(discrete-1)//2+continuous*discrete)*(m+n+(r+n if r else 0))  # Deriva custo de contingências.
    _require(typed+geometric<=budget.quality_distances and terms<=budget.contingency_terms,"TYP-E004")  # Recusa antes de avaliar.
    return typed,geometric,terms  # Contadores.


@_guard("TYP-E007")  # Protege avaliação.
def describe_typed(context: TypedTrainingContext,population: Rows,*,comparison: Rows | None=None,budget: TypedBudget,_reference_energy=None) -> dict:  # Qualidade externa ao fitness.
    _require(type(budget) is TypedBudget,"TYP-E004")  # Exige orçamento explícito.
    limits = _budget(context,budget)  # Confere limite efetivo.
    raw = _raw(context,limits)  # Valida sem novo fit nem referência excessiva.
    domain = context.domain  # Domínio.
    _require(len(raw)<=limits.reference,"TYP-E004")  # Não reduz referência.
    _population(population,domain,limits.population)  # Valida população.
    if comparison is not None:  # Valida comparação explícita.
        _population(comparison,domain,limits.reference)  # Mesmo domínio.
    m,n = len(raw),len(population)  # Denominadores.
    typed,geometric,terms = _quality_counts(m,n,len(comparison) if comparison is not None else 0,domain.continuous,limits,len(domain.spec.genes)-domain.continuous)  # Preflight.
    start = perf_counter()  # Mede avaliação.
    rz,pz = context.embeddings,tuple(domain.embed(row) for row in population)  # Embedding fixo.
    if _reference_energy is not None:  # Cache privado da execução corrente.
        _require(type(_reference_energy) is _ReferenceEnergy and _reference_energy.context is context and isfinite(_reference_energy.within) and _reference_energy.within>=0,"TYP-E007")  # Não reutiliza contexto distinto.
    train = _quality(domain,raw,population,rz,pz,_within=None if _reference_energy is None else _reference_energy.within)  # Comparação de ajuste.
    external = _quality(domain,comparison,population,tuple(domain.embed(r) for r in comparison),pz) if comparison is not None else None  # Comparação externa.
    nearest = tuple(min(dist(p,r) for r in rz) for p in pz)  # Novidade tipada.
    reverse = mean(min(dist(r,p) for p in pz) for r in rz)  # Cobertura reversa.
    nc = domain.continuous  # Offset discreto.
    geo = ()  # SEM não possui geometria.
    quantiles = None  # Ausente em SEM.
    if nc:  # Busca contínua independente.
        rc,pc = tuple(_normalized(r,domain) for r in raw),tuple(_normalized(p,domain) for p in population)  # Normaliza sem ajuste.
        geo = tuple(min(dist(p,r)/sqrt(3) for r in rc) for p in pc)  # RMS contínua.
        quantiles = tuple(tuple(quantile(list(col),q) for q in (.25,.5,.75)) for col in zip(*pc))  # Quantis normalizados.
    profiles = {r[nc:] for r in raw}  # Suporte discreto observado.
    new = tuple(p[nc:] for p in population if p[nc:] not in profiles)  # Perfis inéditos.
    unique_profiles = len({p[nc:] for p in population})  # Diversidade discreta.
    raw_set = set(raw)  # Coincidências de linha.
    copies,unique = sum(p in raw_set for p in population),len(set(population))  # Contadores.
    _require(all(isfinite(v) for v in (*nearest,reverse,*geo)),"TYP-E007")  # Finitude.
    return {"population_size":n,"train":train,"comparison":external,"nearest_mean":mean(nearest),"nearest_median":median(nearest),"reverse_mean":reverse,"geometric_nearest_mean":mean(geo) if geo else None,"geometric_nearest_median":median(geo) if geo else None,"exact_matches":copies,"exact_match_rate":copies/n,"unique":unique,"unique_fraction":unique/n,"novel_profile_rows":len(new),"novel_profile_fraction":len(new)/n,"novel_profiles_distinct":len(set(new)),"unique_profiles":unique_profiles,"unique_profile_fraction":unique_profiles/n,"continuous_quantiles":quantiles,"domain_violations":0,"typed_distances":typed,"geometric_distances":geometric,"quality_distances":typed+geometric,"contingency_terms":terms,"evaluation_seconds":perf_counter()-start}  # Agregados somente.


def _knn(training,test,k=5):  # Voto fracionário na fronteira.
    _require(_integer(k,1,len(training)),"TYP-E007")  # Vizinhança.
    scores = []  # Escores.
    for row in test:  # Teste completo.
        ds = sorted((dist(row,r),label) for r,label in training)  # Distâncias.
        _require(all(isfinite(v) for v,_ in ds),"TYP-E007")  # Finitude.
        cut = ds[k-1][0]  # Fronteira.
        closer = [y for d,y in ds if d<cut]  # Vizinhos estritos.
        ties = [y for d,y in ds if d==cut]  # Empates.
        scores.append((sum(closer)+(k-len(closer))*mean(ties))/k)  # Fraciona votos.
    return scores  # Sem ajuste pelo teste.


def _features(row):  # Intercepto, lineares, quadrados e produtos i<=j.
    values = (1.,)+row+tuple(row[i]*row[j] for i in range(len(row)) for j in range(i,len(row)))  # Ordem lexicográfica.
    _require(all(isfinite(x) for x in values),"TYP-E007")  # Finitude.
    return values  # Features fixas.


def _logistic(training,test,*,steps=400):  # Gradiente batch somente no treino.
    rows = tuple((_features(row),label) for row,label in training)  # Features.
    h = len(rows[0][0])  # Dimensão.
    weights = [0.]*h  # Inicialização.
    for _ in range(steps):  # Orçamento fixo.
        gradient = [0.]*h  # Acumula.
        for x,label in rows:  # Treino.
            linear = sum(a*b for a,b in zip(weights,x,strict=True))  # Logit.
            _require(isfinite(linear),"TYP-E007")  # Finitude.
            error = _sigmoid(linear)-label  # Resíduo.
            for j,v in enumerate(x):  # Contribuições.
                gradient[j] += error*v  # Acumula.
        weights = [v-.1*(g/len(rows)+(.01*v if j else 0)) for j,(v,g) in enumerate(zip(weights,gradient,strict=True))]  # L2 sem intercepto.
        _require(all(isfinite(v) for v in weights),"TYP-E007")  # Finitude.
    scores = []  # Predições.
    for row in test:  # Teste não ajusta.
        linear = sum(a*b for a,b in zip(weights,_features(row),strict=True))  # Logit.
        _require(isfinite(linear),"TYP-E007")  # Finitude.
        scores.append(_sigmoid(linear))  # Escore.
    return tuple(weights),scores  # Pesos somente para oráculos internos.


def _discrimination_counts(a,b,n0,n1,d,limits):  # Preflight discriminativo.
    h = 1+d+d*(d+1)//2  # Dimensão quadrática.
    knn,grad,pairs = a*b,400*a*h,n0*n1  # Custos.
    _require(a>=5 and knn<=limits.knn_distances and grad<=limits.gradient_terms and pairs<=limits.auc_pairs,"TYP-E004")  # Limites.
    return h,knn,grad,pairs  # Contabilidade.


@_guard("TYP-E007")  # Protege fronteira.
def evaluate_typed(context: TypedTrainingContext,reference_train: Rows,generated_train: Rows,reference_test: Rows,generated_test: Rows,*,budget: TypedBudget,control: str | None=None) -> dict:  # Dois avaliadores externos.
    _require(type(budget) is TypedBudget,"TYP-E004")  # Exige orçamento explícito.
    limits = _budget(context,budget)  # Limites.
    raw = _raw(context,limits)  # Revalida escala sob teto efetivo.
    _require(len(raw)<=limits.reference,"TYP-E004")  # Não trunca.
    _require(control is None or type(control) is str and control in ("negative","positive"),"TYP-E007")  # Papel explícito.
    for rows in (reference_train,generated_train,reference_test,generated_test):  # Todos os conjuntos.
        _population(rows,context.domain,limits.population)  # Controles também válidos.
    _require(len(reference_train)==len(generated_train) and len(reference_test)==len(generated_test),"TYP-E007")  # Balanceamento por papel.
    _require(len({id(reference_train),id(generated_train),id(reference_test),id(generated_test)})==4,"TYP-E007")  # Recusa toda reutilização de objeto, não coincidências de valores.
    a,b = len(reference_train)+len(generated_train),len(reference_test)+len(generated_test)  # Tamanhos.
    h,knn_count,grad,pairs = _discrimination_counts(a,b,len(reference_test),len(generated_test),context.domain.dimension,limits)  # Preflight.
    start = perf_counter()  # Mede.
    training = tuple((context.domain.embed(r),label) for label,rows in enumerate((reference_train,generated_train)) for r in rows)  # Rótulos 0/1.
    test = tuple(context.domain.embed(r) for r in reference_test+generated_test)  # Teste congelado.
    knn = _knn(training,test)  # k=5.
    _,logistic = _logistic(training,test)  # 400 passos.
    n0 = len(reference_test)  # Divide escores.
    return {"control":control,"train_size":a,"test_size":b,"features":h,"knn":discrimination_metrics(knn[:n0],knn[n0:]),"logistic":discrimination_metrics(logistic[:n0],logistic[n0:]),"knn_distances":knn_count,"gradient_terms":grad,"auc_pairs_per_evaluator":pairs,"evaluation_seconds":perf_counter()-start}  # Somente agregados.
