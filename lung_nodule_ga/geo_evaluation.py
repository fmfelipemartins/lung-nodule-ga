"""Avaliação contínua externa de R-GEO; somente engenharia artificial."""  # Não autoriza uso clínico.
from math import dist, isfinite  # Valida distâncias e aritmética.
from statistics import mean, median  # Resume populações completas.
from time import perf_counter  # Registra custo de avaliação.

from .artificial import energy, spearman, wasserstein  # Compartilha métricas históricas.
from .artificial_fidelity import discrimination_metrics  # Mantém regras BA/AUC.
from .artificial_niches import _sigmoid  # Reutiliza sigmoide estável.
from .evolution import quantile  # Reutiliza quantis tipo 7.
from .geo_integration import GeoBudget, GeoTrainingContext, Rows, _budget, _guard, _raw, _require, _row  # Reutiliza fronteiras e contratos.


def _population(rows: Rows, limit: int) -> None:  # Confere população explícita.
    _require(type(rows) is tuple and 1 <= len(rows) <= limit, "GEO-E007")  # Rejeita forma ou tamanho incompatível.
    _require(all(_row(row) for row in rows), "GEO-E007")  # Não converte tipos.


def _distance(a, b) -> float:  # Confere finitude da distância.
    value = dist(a, b)  # Calcula distância euclidiana.
    _require(isfinite(value), "GEO-E007")  # Rejeita overflow.
    return value  # Entrega escalar finito.


def _quality(reference: Rows, population: Rows, reference_z: Rows, population_z: Rows) -> dict:  # Compara populações completas.
    marginal = tuple(wasserstein(list(a), list(b)) for a, b in zip(zip(*reference_z), zip(*population_z), strict=True))  # W1 por eixo.
    joint = energy(reference_z, population_z)  # Energia V histórica com diagonais.
    _require(all(isfinite(x) for x in (*marginal, joint)), "GEO-E007")  # Rejeita falha numérica.
    associations = {}  # Mantém pares de correlação.
    for i, j in ((0,1),(0,2),(1,2)):  # Compara três dependências.
        correlations = (spearman([r[i] for r in reference],[r[j] for r in reference]), spearman([p[i] for p in population],[p[j] for p in population]))  # Mantém indefinição de constantes.
        _require(all(x is None or isfinite(x) for x in correlations), "GEO-E007")  # Confere finitude quando definida.
        associations[f"{i+1}-{j+1}"] = {"reference":correlations[0],"population":correlations[1]}  # Identifica população comparada.
    return {"reference_size":len(reference),"wasserstein":marginal,"wasserstein_mean":mean(marginal),"energy_v":joint,"energy_negative_roundoff":joint<0,"spearman":associations}  # Reporta comparação integral.


@_guard("GEO-E007")  # Sanitiza falhas de avaliação.
def describe_geo(context: GeoTrainingContext, population: Rows, *, comparison: Rows | None = None, budget: GeoBudget) -> dict:  # Avalia treino e comparação externa opcional.
    raw = _raw(context)  # Confere contexto sem refazer ajuste.
    limits = _budget(context,budget)  # Confere orçamento efetivo.
    _population(population,limits.population)  # Confere população.
    m,n = len(raw),len(population)  # Recupera denominadores.
    _require(m<=limits.reference, "GEO-E004")  # Confere referência inteira.
    if comparison is not None:  # Valida referência externa explícita.
        _population(comparison,limits.reference)  # Não recebe objeto de partição.
    r = len(comparison) if comparison is not None else 0  # Define comparação adicional.
    count = m*m+n*n+3*m*n+(r*r+n*n+r*n if comparison is not None else 0)  # Energia(s) mais novidade/cobertura.
    _require(count<=limits.quality_distances, "GEO-E004")  # Preflight antes de distâncias quadráticas.
    start = perf_counter()  # Mede trabalho de avaliação.
    pz = tuple(context.transform.transform(row) for row in population)  # Aplica escala congelada.
    rz = context.reference_z  # Reutiliza treino escalonado.
    train = _quality(raw,population,rz,pz)  # Compara com treino.
    external = None if comparison is None else _quality(comparison,population,tuple(context.transform.transform(row) for row in comparison),pz)  # Compara referência externa separadamente.
    nearest = tuple(min(_distance(p,r) for r in rz) for p in pz)  # Novidade sempre relativa ao treino.
    reverse = mean(min(_distance(r,p) for p in pz) for r in rz)  # Cobertura reversa.
    raw_set = set(raw)  # Identifica cópia numérica exata.
    unique = len(set(population))  # Conta genótipos distintos.
    copies = sum(p in raw_set for p in population)  # Conta coincidências.
    quantiles = tuple(tuple(quantile(list(col),q) for q in (.25,.5,.75)) for col in zip(*pz))  # Resume dispersão em z.
    _require(all(isfinite(x) for col in quantiles for x in col) and isfinite(reverse), "GEO-E007")  # Confere resultados.
    return {"population_size":n,"train":train,"comparison":external,"nearest_mean":mean(nearest),"nearest_median":median(nearest),"reverse_mean":reverse,"exact_matches":copies,"exact_match_rate":copies/n,"unique":unique,"unique_fraction":unique/n,"population_quantiles_z":quantiles,"domain_violations":sum(not context.domain.contains(p) for p in population),"quality_distances":count,"evaluation_seconds":perf_counter()-start}  # Reporta qualidade completa sem genótipos.


def _knn(training, test: Rows, k: int = 5) -> list[float]:  # Calcula votos fracionários em z.
    _require(type(k) is int and 1<=k<=len(training), "GEO-E007")  # Confere vizinhança.
    scores = []  # Acumula escores.
    for row in test:  # Percorre teste completo.
        distances = sorted((_distance(row,r),label) for r,label in training)  # Ordena distâncias com rótulos.
        cutoff = distances[k-1][0]  # Localiza fronteira.
        closer = [label for d,label in distances if d<cutoff]  # Inclui vizinhos estritos.
        tied = [label for d,label in distances if d==cutoff]  # Fraciona empates.
        scores.append((sum(closer)+(k-len(closer))*mean(tied))/k)  # Calcula escore positivo.
    return scores  # Não ajusta ao teste.


def _features(row) -> tuple:  # Constrói dez termos quadráticos.
    x,y,z = row  # Recupera três coordenadas.
    values = (1.,x,y,z,x*x,y*y,z*z,x*y,x*z,y*z)  # Preserva ordem histórica.
    _require(all(isfinite(v) for v in values), "GEO-E007")  # Rejeita overflow.
    return values  # Entrega termos finitos.


def _logistic(training, test: Rows, *, steps: int = 400) -> tuple:  # Ajusta logística apenas no treino.
    rows = tuple((_features(row),label) for row,label in training)  # Prepara features de treino.
    weights = [0.0]*10  # Inicializa intercepto e coeficientes.
    for _ in range(steps):  # Orçamento fixo de gradiente.
        gradient = [0.0]*10  # Acumula gradiente batch.
        for x,label in rows:  # Percorre somente treino.
            linear = sum(a*b for a,b in zip(weights,x,strict=True))  # Calcula predição.
            _require(isfinite(linear), "GEO-E007")  # Rejeita overflow.
            error = _sigmoid(linear)-label  # Calcula resíduo.
            for j in range(10):  # Acumula todas as contribuições.
                gradient[j] += error*x[j]  # Soma contribuição.
        weights = [v-.03*(g/len(rows)+(.01*v if j else 0)) for j,(v,g) in enumerate(zip(weights,gradient,strict=True))]  # L2 sem intercepto.
        _require(all(isfinite(v) for v in weights), "GEO-E007")  # Confere parâmetros.
    scores = []  # Prediz sem reajuste.
    for row in test:  # Percorre somente avaliação.
        linear = sum(a*b for a,b in zip(weights,_features(row),strict=True))  # Calcula logit.
        _require(isfinite(linear), "GEO-E007")  # Confere finitude.
        scores.append(_sigmoid(linear))  # Produz escore.
    return tuple(weights),scores  # Permite teste analítico interno.


@_guard("GEO-E007")  # Sanitiza falhas de avaliação discriminativa.
def evaluate_geo(context: GeoTrainingContext, reference_train: Rows, generated_train: Rows, reference_test: Rows, generated_test: Rows, *, budget: GeoBudget, control: str | None = None) -> dict:  # Avalia dois discriminadores fora do fitness.
    raw = _raw(context)  # Confere referência sem novo ajuste.
    limits = _budget(context,budget)  # Recupera limites efetivos.
    _require(len(raw)<=limits.reference and (control is None or type(control) is str and control in ("negative","positive")), "GEO-E007")  # Exige papel explícito.
    for rows in (reference_train,generated_train,reference_test,generated_test):  # Valida quatro entradas explícitas.
        _population(rows,limits.population)  # Rejeita formas inválidas.
    _require(len(reference_train)==len(generated_train) and len(reference_test)==len(generated_test), "GEO-E007")  # Exige classes balanceadas.
    _require(reference_train is not reference_test and generated_train is not generated_test, "GEO-E007")  # Recusa reutilização do mesmo objeto entre papéis.
    _require(all(context.domain.contains(row) for rows in (reference_train,reference_test) for row in rows), "GEO-E007")  # Confere referência artificial.
    if control!="positive":  # Só positivo explícito admite deslocamento externo.
        _require(all(context.domain.contains(row) for rows in (generated_train,generated_test) for row in rows), "GEO-E007")  # Confere emissões.
    a,b = len(reference_train)+len(generated_train),len(reference_test)+len(generated_test)  # Define tamanhos totais.
    pairs = len(reference_test)*len(generated_test)  # Define pares por AUC.
    _require(a>=5 and a*b<=limits.knn_distances and 400*a*10<=limits.gradient_terms and pairs<=limits.auc_pairs, "GEO-E004")  # Preflight antes de ajuste.
    start = perf_counter()  # Mede avaliação.
    training = tuple((context.transform.transform(row),label) for label,rows in enumerate((reference_train,generated_train)) for row in rows)  # Rotula treino 0/1.
    test = tuple(context.transform.transform(row) for row in reference_test+generated_test)  # Transforma avaliação com mesmos parâmetros.
    knn = _knn(training,test)  # Prediz teste completo.
    _,logistic = _logistic(training,test)  # Ajusta logística apenas no treino.
    n0 = len(reference_test)  # Localiza separação entre classes.
    return {"control":control,"train_size":a,"test_size":b,"knn":discrimination_metrics(knn[:n0],knn[n0:]),"logistic":discrimination_metrics(logistic[:n0],logistic[n0:]),"knn_distances":a*b,"gradient_terms":400*a*10,"auc_pairs_per_evaluator":pairs,"evaluation_seconds":perf_counter()-start}  # Mantém métricas fora da evolução.
