"""Comparação F6 exclusivamente artificial, sem alteração dos protocolos históricos."""  # Delimita escopo.
from math import dist  # Mede distâncias.
from random import Random  # Isola sorteios.
from statistics import mean, median  # Resume populações.
from time import perf_counter  # Mede custo por método.
from .artificial import fixture, describe  # Reutiliza métricas A3.
from .artificial_niches import populations, fit_niches, coverage, evaluate_logistic, _sigmoid  # Reutiliza quatro variantes e avaliadores.
from .artificial_fidelity import sample_reference, evaluate, discrimination_metrics  # Reutiliza controles.
from .artificial_mixed import mixed_fixture, evolve_mixed, describe_mixed, embed, valid  # Reutiliza M5.
from .artificial_baselines import fit_gaussian, fit_mixture, fit_conditional, sample  # Importa baselines novos.
from .evolution import fit_scale, Config, in_domain  # Reutiliza configuração.
from .artificial_study import SEEDS  # Preserva sementes.

PROTOCOL="F6-COMPARE-v0.1"  # Identifica estudo.
A3_ARMS=("empirical","independent_marginals","nsga2","nsga2_no_mutation","nsga2_energy_swap","nsga2_niche","gaussian","gmm_diagonal")  # Define comparação contínua.
M5_ARMS=("empirical","independent","mixed_nsga2","mixed_no_discrete_mutation","conditional")  # Define comparação mista.
CONTROLS=("negative_control","positive_control")  # Define controles discriminativos.


def mixed_reference(seed: int) -> tuple:  # Gera referência aleatória análoga à M5.
    return tuple((x,y,z,min(5,max(1,1+int((x+2)*1.25))),"A" if y<-.45 else "C" if z>.8 else "B") for x,y,z in sample_reference(seed))  # Usa a mesma regra discreta.


def mixed_features(row: tuple) -> tuple:  # Codifica termos quadráticos sem ordem nominal.
    z=embed(row)  # Usa embedding definido em F5.
    return (1.,)+z+tuple(z[i]*z[j] for i in range(len(z)) for j in range(i,len(z)))  # Inclui quadrados e interações.


def mixed_evaluate(rt: tuple,gt: tuple,re: tuple,ge: tuple, *, steps: int=400) -> dict:  # Ajusta dois avaliadores externos.
    train=[(embed(r),label) for label,rows in enumerate((rt,gt)) for r in rows]  # Codifica treino kNN.
    knn=[]  # Acumula escores.
    for r in re+ge:  # Percorre teste completo.
        z=embed(r)  # Codifica observação.
        ds=sorted((dist(z,p),label) for p,label in train)  # Ordena vizinhos.
        cut=ds[4][0]  # Identifica fronteira.
        closer=[y for d,y in ds if d<cut]  # Seleciona estritos.
        ties=[y for d,y in ds if d==cut]  # Seleciona empatados.
        knn.append((sum(closer)+(5-len(closer))*mean(ties))/5)  # Fraciona empates.
    rows=[(mixed_features(r),label) for label,points in enumerate((rt,gt)) for r in points]  # Codifica treino logístico.
    w=[0.]*len(rows[0][0])  # Inicializa coeficientes.
    if type(steps) is not int or not 1<=steps<=4000:  # Limita orçamento do diagnóstico.
        raise ValueError("F7_LOGISTIC_STEPS")  # Recusa configuração inválida.
    for _ in range(steps):  # Executa orçamento fixo.
        grad=[0.]*len(w)  # Inicializa gradiente.
        for x,label in rows:  # Percorre treino.
            e=_sigmoid(sum(a*b for a,b in zip(w,x)))-label  # Calcula resíduo.
            for j,v in enumerate(x):  # Percorre atributos.
                grad[j]+=e*v  # Acumula gradiente.
        w=[v-.1*(g/len(rows)+(.01*v if j else 0)) for j,(v,g) in enumerate(zip(w,grad))]  # Atualiza com L2.
    logistic=[_sigmoid(sum(a*b for a,b in zip(w,mixed_features(r)))) for r in re+ge]  # Prediz teste sem reajuste.
    return {"knn":discrimination_metrics(knn[:len(re)],knn[len(re):]),"logistic":discrimination_metrics(logistic[:len(re)],logistic[len(re):])}  # Calcula BA/AUC.


def _draw(model,seed,validator):  # Mede amostragem estatística.
    start=perf_counter()  # Inicia medição.
    rows,attempts=sample(model,seed,validator)  # Gera população.
    return rows,{"proposals":attempts,"rejected":attempts-64,"seconds":perf_counter()-start}  # Registra custo.


def _continuous(seed,reference,scale,gaussian,gmm):  # Gera todos os braços A3.
    start=perf_counter()  # Mede bloco histórico.
    rows,cost=populations(seed,reference,scale)  # Reutiliza protocolo anterior.
    cost["historical_block_seconds"]=perf_counter()-start  # Inclui comparadores e ajuste local.
    rows["gaussian"],cost["gaussian"]=_draw(gaussian,seed,in_domain)  # Gera normal.
    rows["gmm_diagonal"],cost["gmm_diagonal"]=_draw(gmm,seed,in_domain)  # Gera mistura.
    return rows,cost  # Retorna todos os braços.


def _mixed(seed,reference,conditional):  # Gera todos os braços M5.
    rng=Random(seed)  # Preserva sorteios históricos.
    start=perf_counter()  # Mede reamostragem.
    rows={"empirical":tuple(rng.choice(reference) for _ in range(64))}  # Gera controle empírico.
    cost={"empirical":{"proposals":64,"rejected":0,"seconds":perf_counter()-start}}  # Registra custo.
    start=perf_counter()  # Mede marginais.
    cols=tuple(zip(*reference))  # Separa genes.
    rows["independent"]=tuple(tuple(rng.choice(c) for c in cols) for _ in range(64))  # Gera controle independente.
    cost["independent"]={"proposals":64,"rejected":0,"seconds":perf_counter()-start}  # Registra custo.
    for arm,flag in (("mixed_nsga2",True),("mixed_no_discrete_mutation",False)):  # Executa braços evolutivos.
        result=evolve_mixed(Config(seed=seed,mutation=.2),discrete_mutation=flag)  # Preserva configuração.
        rows[arm]=result["final"]  # Retém população completa.
        cost[arm]={"proposals":len(result["ledger"]),"rejected":result["rejected"],"seconds":result["seconds"]}  # Registra orçamento.
    rows["conditional"],cost["conditional"]=_draw(conditional,seed,valid)  # Gera baseline mista.
    return rows,cost  # Retorna todos os braços.


def study(*, seeds: tuple[int,...]=SEEDS) -> dict:  # Preserva protocolo padrão e permite robustez artificial.
    if not isinstance(seeds,tuple) or not 1<=len(seeds)<=10 or any(type(s) is not int or not 0<=s<1000 for s in seeds) or len(set(seeds))!=len(seeds):  # Limita blocos e separa offsets.
        raise ValueError("F7_SEEDS")  # Recusa sementes inválidas.
    a,m=fixture(),mixed_fixture()  # Cria referências inventadas.
    scale=fit_scale(a)  # Ajusta escala A3.
    az=tuple(scale.transform(r) for r in a)  # Escalona referência.
    centers=fit_niches(az)  # Fixa partição.
    mz=tuple(map(embed,m))  # Codifica referência mista.
    fit_seconds={}  # Registra custos de ajuste.
    start=perf_counter()  # Mede ajuste normal.
    gaussian=fit_gaussian(a)  # Ajusta normal.
    fit_seconds["gaussian"]=perf_counter()-start  # Registra ajuste.
    start=perf_counter()  # Mede mistura.
    gmm=fit_mixture(a)  # Ajusta EM.
    fit_seconds["gmm_diagonal"]=perf_counter()-start  # Registra ajuste.
    start=perf_counter()  # Mede condicional.
    conditional=fit_conditional(m)  # Ajusta baseline mista.
    fit_seconds["conditional"]=perf_counter()-start  # Registra ajuste.
    rows,costs=[],[]  # Acumula evidências.
    for seed in seeds:  # Percorre blocos pareados.
        at,ac=_continuous(seed,a,scale,gaussian,gmm)  # Gera teste A3.
        ar,arc=_continuous(seed+1000,a,scale,gaussian,gmm)  # Gera treino A3.
        mt,mc=_mixed(seed,m,conditional)  # Gera teste M5.
        mr,mrc=_mixed(seed+1000,m,conditional)  # Gera treino M5.
        costs.append({"seed":seed,"A3":{"train":arc,"test":ac},"M5":{"train":mrc,"test":mc}})  # Retém custos separados.
        for space,arms,tr,te,ref_sampler in (("A3",A3_ARMS,ar,at,sample_reference),("M5",M5_ARMS,mr,mt,mixed_reference)):  # Separa representações.
            rt,re=ref_sampler(seed+2000),ref_sampler(seed+3000)  # Gera referência externa.
            nt,ne=ref_sampler(seed+4000),ref_sampler(seed+5000)  # Gera controle nulo.
            shift=4 if space=="A3" else 2  # Desloca primeiro gene; M5 permanece no domínio.
            pt,pe=tuple((r[0]+shift,)+r[1:] for r in nt),tuple((r[0]+shift,)+r[1:] for r in ne)  # Gera controle positivo.
            for arm in arms+CONTROLS:  # Inclui todos os braços.
                gt,ge=(tr[arm],te[arm]) if arm in arms else (nt,ne) if arm==CONTROLS[0] else (pt,pe)  # Recupera populações.
                row={"space":space,"seed":seed,"arm":arm}  # Identifica condição.
                if space=="A3":  # Aplica avaliadores contínuos.
                    row.update(knn=evaluate(rt,gt,re,ge,scale),logistic=evaluate_logistic(rt,gt,re,ge,scale))  # Avalia teste externo.
                    if arm in arms:  # Calcula métricas de geradores.
                        q=describe(a,ge,scale)  # Avalia fixture.
                        row.update(energy_v=q["energy_v"],energy_independent=describe(re,ge,scale)["energy_v"],novelty=median(q["nearest"]),w1=mean(q["wasserstein"]),exact_match=q["exact_match_rate"],violations=q["domain_violations"],**coverage(az,tuple(scale.transform(p) for p in ge),centers))  # Retém indicadores.
                else:  # Aplica avaliadores mistos.
                    row.update(mixed_evaluate(rt,gt,re,ge))  # Avalia teste externo.
                    if arm in arms:  # Calcula métricas de geradores.
                        q=describe_mixed(m,ge)  # Avalia fixture.
                        pz=tuple(map(embed,ge))  # Codifica população.
                        row.update(q,energy_independent=describe_mixed(re,ge)["energy_v"],novelty=q["novelty_mixed_median"],reverse_nearest_mean=mean(min(dist(r,p) for p in pz) for r in mz),exact_match=q["exact_match_rate"],violations=q["domain_violations"])  # Retém indicadores.
                rows.append(row)  # Retém condição completa.
    return {"protocol":PROTOCOL,"rows":rows,"costs":costs,"fit_seconds":fit_seconds,"gmm_weights":gmm.weights,"gmm_log_likelihood":gmm.log_likelihood,"conditional_pairs":conditional.pairs,"conditional_rare":conditional.rare}  # Entrega relatório.
