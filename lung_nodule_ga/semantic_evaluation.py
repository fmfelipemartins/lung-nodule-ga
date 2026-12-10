"""Avaliação pós-geração da R-SEM9, sem acesso a arquivos ou ajuste do gerador."""  # Uso artificial na CI.
from collections import Counter  # Frequências e perfis completos.
from itertools import combinations  # Distâncias internas sem pares repetidos.
from math import dist, isfinite, comb  # Distâncias e orçamento.
from statistics import mean  # Agregação de populações completas.
from time import perf_counter  # Tempo de avaliação.

from . import typed_integration as typed, typed_evaluation as ev  # Reutiliza contratos e métricas.
from .artificial_fidelity import discrimination_metrics  # BA e AUC com empates.
from .artificial_niches import _sigmoid  # Sigmoide estável.

STEPS = 400  # Mantém o precedente discriminativo.
MAX_GRADIENT_TERMS = STEPS * 512 * 171  # Limite específico SEM9, sem alterar TypedBudget histórico.


def _require_sem9(context):  # Restringe a nova representação.
    typed._require(type(context) is typed.TypedTrainingContext and context.domain.spec.name == "R-SEM9", "TYP-E001")  # Não promove recortes históricos.


def _frequencies(domain, rows):  # Frequências marginais em ordem canônica.
    result = {}  # Guarda somente agregados.
    for axis, gene in enumerate(domain.spec.genes):  # Inclui malignidade.
        counts = Counter(row[axis] for row in rows)  # Preserva multiplicidade.
        result[gene.name] = {v: counts[v]/len(rows) for v in gene.reference_domain}  # Inclui categorias ausentes.
    return result  # Nenhum perfil individual.


@typed._guard("TYP-E007")  # Não retorna avaliação parcial.
def describe_semantic(context, population, *, comparison=None, budget, _reference_energy=None):  # Complementa as métricas tipadas.
    _require_sem9(context)  # R-SEM9.
    limits = typed._budget(context,budget)  # Limites efetivos.
    rows = typed._raw(context,limits)  # Referência de ajuste congelada.
    domain = context.domain  # Domínio semântico.
    ev._population(population,domain,limits.population)  # Exige população completa.
    if comparison is not None:  # Validação externa explícita.
        ev._population(comparison,domain,limits.reference)  # Mesmo domínio.
    m,n = len(rows),len(population)  # Tamanhos.
    base,_,_ = ev._quality_counts(m,n,len(comparison) if comparison is not None else 0,0,limits,9)  # Custo histórico.
    internal_pairs = comb(n,2)  # Pares não ordenados, incluindo duplicatas.
    typed._require(base+internal_pairs <= limits.quality_distances,"TYP-E004")  # Preflight da métrica adicional.
    start = perf_counter()  # Mede avaliação completa.
    report = ev.describe_typed(context,population,comparison=comparison,budget=budget,_reference_energy=_reference_energy)  # Fidelidade, novidade e cobertura.
    embeddings = tuple(domain.embed(row) for row in population)  # Representação para dispersão.
    report["internal_distance_mean"] = mean(dist(a,b) for a,b in combinations(embeddings,2)) if internal_pairs else None  # Distância média intrapopulacional.
    report["internal_pairs"] = internal_pairs  # Denominador explícito.
    report["quality_distances_total"] = report["quality_distances"]+internal_pairs  # Custo lógico, inclui dispersão.
    if _reference_energy is not None:  # Termo único calculado separadamente.
        report["quality_distances_computed"] = report["quality_distances_total"]-m*m  # Custo efetivamente calculado nesta avaliação.
    report["frequencies"] = {"reference":_frequencies(domain,rows),"population":_frequencies(domain,population),"comparison":_frequencies(domain,comparison) if comparison is not None else None}  # Frequências por gene.
    report["train"]["profile_tv"] = ev._tv(rows,population)  # TV conjunta de nove genes.
    if comparison is not None:  # Comparação independente.
        report["comparison"]["profile_tv"] = ev._tv(comparison,population)  # TV em validação.
    report["evaluation_seconds"] = perf_counter()-start  # Inclui complementos.
    return report  # Domínio válido não equivale a plausibilidade clínica.


def _logistic_balanced(negative,positive,test,*,steps=STEPS):  # Regressão quadrática com massa igual por classe.
    training = tuple((ev._features(row),label,.5/len(group)) for label,group in enumerate((negative,positive)) for row in group)  # Ajuste somente no treino.
    h = len(training[0][0])  # Intercepto, termos lineares e quadráticos.
    weights = [0.0]*h  # Inicialização fixa.
    for _ in range(steps):  # Gradiente batch.
        gradient = [0.0]*h  # Soma ponderada.
        for features,label,weight in training:  # Não usa teste.
            logit = sum(a*b for a,b in zip(weights,features,strict=True))  # Escore linear.
            typed._require(isfinite(logit),"TYP-E007")  # Protege aritmética.
            error = (_sigmoid(logit)-label)*weight  # Residual ponderado por classe.
            for j,value in enumerate(features):  # Gradiente.
                gradient[j] += error*value  # Contribuição.
        weights = [v-.1*(g+(.01*v if j else 0.)) for j,(v,g) in enumerate(zip(weights,gradient,strict=True))]  # L2 sem intercepto.
        typed._require(all(map(isfinite,weights)),"TYP-E007")  # Sem coeficientes inválidos.
    logits = [sum(a*b for a,b in zip(weights,ev._features(row),strict=True)) for row in test]  # Avalia sem novo ajuste.
    typed._require(all(map(isfinite,logits)),"TYP-E007")  # Escores finitos.
    return tuple(weights),list(map(_sigmoid,logits))  # Coeficientes somente internos.


@typed._guard("TYP-E007")  # Erro sem dados individuais.
def discriminate_semantic(context,reference_train,generated_train,reference_test,generated_test,*,budget,control=None,gradient_limit=MAX_GRADIENT_TERMS):  # Avaliação externa ao fitness.
    _require_sem9(context)  # R-SEM9.
    limits = typed._budget(context,budget)  # Limites históricos não modificados.
    typed._raw(context,limits)  # Confere referência congelada.
    typed._require(control is None or type(control) is str and control in ("negative","positive"),"TYP-E007")  # Rótulo do controle.
    groups = (reference_train,generated_train,reference_test,generated_test)  # Papéis distintos.
    for rows in groups:  # Valida conjuntos inteiros.
        ev._population(rows,context.domain,limits.population)  # Permite tamanhos diferentes, sem truncar pacientes.
    typed._require(len({id(group) for group in groups})==4,"TYP-E007")  # Recusa alias, não prova disjunção por paciente.
    a,b = len(reference_train)+len(generated_train),len(reference_test)+len(generated_test)  # Tamanhos efetivos.
    d = context.domain.dimension  # Embedding de 17 dimensões.
    h = 1+d+d*(d+1)//2  # 171 características.
    knn,grad,pairs = a*b,STEPS*a*h,len(reference_test)*len(generated_test)  # Custo de cada avaliador.
    typed._require(typed._integer(gradient_limit,1,MAX_GRADIENT_TERMS) and a>=5 and knn<=limits.knn_distances and grad<=gradient_limit and pairs<=limits.auc_pairs,"TYP-E004")  # Limite específico antes de ajustar.
    start = perf_counter()  # Cronômetro.
    rt,gt,re,ge = tuple(tuple(context.domain.embed(row) for row in group) for group in groups)  # Embedding fixo.
    training = tuple((row,label) for label,group in enumerate((rt,gt)) for row in group)  # kNN com frequência empírica das classes.
    test = re+ge  # Ordem de avaliação.
    knn_scores = ev._knn(training,test)  # Voto fracionário, k=5.
    _,logistic_scores = _logistic_balanced(rt,gt,test)  # Classe balanceada no ajuste logístico.
    n0 = len(re)  # Fronteira de classes.
    return {"control":control,"train_size":a,"test_size":b,"role_sizes":tuple(map(len,groups)),"features":h,"knn":discrimination_metrics(knn_scores[:n0],knn_scores[n0:]),"logistic":discrimination_metrics(logistic_scores[:n0],logistic_scores[n0:]),"knn_distances":knn,"gradient_terms":grad,"auc_pairs_per_evaluator":pairs,"evaluation_seconds":perf_counter()-start}  # Agregados.


@typed._guard("TYP-E007")  # Sem linhas individuais no relatório.
def summarize_evolution(context,result):  # Trajetórias e genealogia da evolução já executada.
    _require_sem9(context)  # R-SEM9.
    refs = typed._raw(context)  # Valida referência.
    typed._require(type(result) is typed.TypedEvolutionResult and result.transform==context.transform,"TYP-E007")  # Resultado tipado.
    proposals = result.proposals  # Ledger em memória.
    founders = []  # Índices de observações fundadoras por proposta.
    for i,q in enumerate(proposals):  # Ordem topológica.
        typed._require(q.id==i and context.domain.contains(q.genes) and q.costs is not None and len(q.mask)==9,"TYP-E007")  # Somente evolução discreta válida.
        if q.generation==0:  # Reamostragem inicial.
            typed._require(typed._integer(q.source,0,len(refs)-1) and q.genes==refs[q.source],"TYP-E007")  # Confere origem.
            founders.append(frozenset((q.source,)))  # Índice de referência, não identificador clínico.
        else:  # Proposta descendente.
            typed._require(type(q.parents) is tuple and len(q.parents)==2 and all(typed._integer(p,0,i-1) for p in q.parents) and len(q.donors)==9,"TYP-E007")  # Pais anteriores.
            founders.append(founders[q.parents[0]]|founders[q.parents[1]])  # Genealogia por ambos os pais, não transmissão alélica efetiva.
    history = []  # Uma linha agregada por geração.
    typed._require(len(result.generations)==result.config.generations+1,"TYP-E007")  # Todas as gerações.
    for g,ids in enumerate(result.generations):  # Sobreviventes.
        typed._require(len(ids)==len(set(ids))==result.config.population and all(typed._integer(i,0,len(proposals)-1) and proposals[i].generation<=g for i in ids),"TYP-E007")  # População completa.
        pop = tuple(proposals[i] for i in ids)  # Propostas sobreviventes.
        history.append({"generation":g,"support_mean":mean(q.costs[0] for q in pop),"novelty_mean":mean(-q.costs[1] for q in pop),"unique_fraction":len({q.genes for q in pop})/len(pop),"distinct_founder_sources":len(set().union(*(founders[q.id] for q in pop)))})  # Métricas e genealogia.
    typed._require(tuple(q.id for q in result.final)==result.generations[-1],"TYP-E007")  # G final consistente.
    children = tuple(q for q in proposals if q.generation>0)  # Descendentes propostos.
    return {"history":tuple(history),"proposals":len(proposals),"evaluated":result.evaluated,"rejected":result.rejected,"mutated_loci":tuple(sum(q.mask[i] for q in children) for i in range(9)),"unchanged_children":sum(q.unchanged for q in children)}  # Agregados, sem nova evolução.
