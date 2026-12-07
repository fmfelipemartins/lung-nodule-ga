"""Fachada T3.5: orquestração finita exclusivamente artificial."""  # Não autentica a origem.
from collections import Counter  # Conta perfis sem ajuste.
from dataclasses import dataclass, fields  # Configurações congeladas.
from functools import wraps  # Sanitiza fronteiras.
from itertools import combinations  # Pares de métricas.
from math import comb, isfinite, isclose  # Contabilidade e finitude.
from time import perf_counter  # Mede estágios.
import platform  # Registra somente sistema e versão Python.

from . import geo_integration as geo, typed_integration as typed  # Motores preservados.
from . import geo_evaluation as ge, typed_evaluation as te, integration as adapter  # Avaliadores originais.
from .split import PartitionView, PartitionReceipt  # Seleção e recibo, não origem integral.

RECORTES = ("R-GEO", "R-SEM", "R-MIX")  # Ordem de engenharia.
METHODS = (("nsga2","empirical","independent_marginals","gaussian","gmm_diagonal"),("nsga2","empirical","independent_marginals","joint_discrete"),("nsga2","empirical","independent_marginals","conditional_gaussian"))  # Despacho fechado.
FIXTURE = "INTEGRATION-ENG-v0.1"  # Identificação declarativa.
SCHEMA_VERSION = "0.1-candidate"  # Versão explícita dos registros.
FEATURES = (10,153,210)  # Características quadráticas.
B_CASES = ((64,16,1),(256,16,1),(1024,16,1),(2048,16,1),(256,32,1),(256,16,4),(4096,16,0),(8192,16,0),(8193,0,0))  # Agenda fixa.
D_SIZES = (8,16,24,32,64)  # Agenda discriminativa.
# Tetos agregados da minuta: nominal + replays + escala, excluídos unitários e regressão.
TOTALS = (("evolutions",33),("proposals",2016),("fitness_distances",513024),("dominance_pairs_bound",59280),("populations",91),("lines",1552),("attempts",19984),("gmm_components_rows",528768),("quality_reports",41),("quality_distances",4313088),("contingency_terms",227840),("discrimination_reports",48),("knn_distances",67840),("gradient_terms",68608000),("auc_pairs",33920),("preparations",21),("fits",15),("mean_terms",20736),("covariance_terms",61920),("factorizations",3398))  # Sem soma heterogênea.


class IntegratedError(ValueError):  # Exibe apenas código fixo.
    def __init__(self, code):  # Não transporta entrada.
        self.code = code  # Categoria.
        super().__init__(code)  # Mensagem sanitizada.


def require(condition, code="INT-E001"):  # Fronteira comum.
    if not condition:  # Recusa integral.
        raise IntegratedError(code)  # Sem valores.


def guard(code):  # Encapsula erros previsíveis sem encadeamento.
    def decorate(function):  # Preserva assinatura.
        @wraps(function)  # Metadados.
        def call(*args,**kwargs):  # Fronteira.
            try:  # Protege conteúdo.
                return function(*args,**kwargs)  # Executa.
            except IntegratedError:  # Categoria já sanitizada.
                raise  # Preserva.
            except (geo.GeoError,typed.TypedError,adapter.IntegrationError) as error:  # Erros canônicos.
                allowed = {f"{prefix}-E{i:03}" for prefix in ("GEO","TYP","INT") for i in range(1,9)}  # Enumeração.
                raise IntegratedError(error.code if error.code in allowed else code) from None  # Código permitido.
            except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,ArithmeticError,RecursionError,OSError):  # Falhas previsíveis.
                raise IntegratedError(code) from None  # Sem detalhes.
        return call  # Decorador.
    return decorate  # Fábrica.


def integer(value,lo,hi):  # Inteiro estrito.
    return type(value) is int and lo<=value<=hi  # Sem bool.


def number(value):  # Número finito.
    return type(value) in (int,float) and isfinite(value)  # Sem bool.


def index(recorte):  # Identidade declarada.
    require(type(recorte) is str and recorte in RECORTES)  # Enum fechada.
    return RECORTES.index(recorte)  # Índice.


@dataclass(frozen=True)  # Limites explícitos por estudo.
class IntegratedBudget:  # Não amplia limites canônicos.
    per_call: geo.GeoBudget | typed.TypedBudget  # Orçamento nativo.
    aggregate: tuple[tuple[str,int],...]  # Tetos do estudo.
    def __post_init__(self):  # Valida configurações.
        require(type(self.per_call) in (geo.GeoBudget,typed.TypedBudget),"INT-E003")  # Tipo.
        self.per_call.__post_init__()  # Tetos nativos.
        require(type(self.aggregate) is tuple and len(self.aggregate)==len(TOTALS),"INT-E003")  # Inventário.
        for item,(name,maximum) in zip(self.aggregate,TOTALS,strict=True):  # Ordem fechada.
            require(type(item) is tuple and len(item)==2 and item[0]==name and integer(item[1],0,maximum),"INT-E003")  # Limite.


@dataclass(frozen=True)  # Plano nominal congelado.
class IntegratedPlan:  # Sem defaults científicos.
    recorte: str  # Recorte explícito.
    methods: tuple[str,...]  # Ordem.
    seeds: tuple[int,...]  # Seeds base.
    population: int  # N.
    generations: int  # G.
    k: int  # Vizinhos.
    crossover: float  # Operador.
    mutation: float  # Operador.
    sigma: float  # Em z.
    budget: IntegratedBudget  # Limites.
    fixture: str  # Lei declarada.
    scenario: str  # P0.
    def __post_init__(self):  # Agenda nominal fechada.
        i=index(self.recorte)  # Recorte.
        require(self.methods==METHODS[i] and type(self.methods) is tuple and self.seeds==(17,31) and all(type(v) is int for v in self.seeds),"INT-E003")  # Ordem e seeds.
        require(all(type(v) is int for v in (self.population,self.generations,self.k)) and (self.population,self.generations,self.k)==(16,4,5),"INT-E003")  # Agenda nominal.
        require(all(number(v) for v in (self.crossover,self.mutation,self.sigma)) and (self.crossover,self.mutation,self.sigma)==(.9,1/3 if i==0 else .2,0. if i==1 else .15),"INT-E003")  # Configuração congelada.
        require(self.fixture==FIXTURE and self.scenario=="P0" and type(self.budget) is IntegratedBudget,"INT-E003")  # Escopo.
        self.budget.__post_init__()  # Limites.
        require(type(self.budget.per_call) is (geo.GeoBudget if i==0 else typed.TypedBudget) and self.budget.per_call.sampling_attempts==1600,"INT-E003")  # Amostragem nominal.


@dataclass(frozen=True,repr=False)  # Não exibe referências.
class IntegratedContext:  # Vínculo com motor.
    recorte: str  # Identificador.
    native: geo.GeoTrainingContext | typed.TypedTrainingContext  # Contexto único.
    budget: IntegratedBudget  # Teto autorizado.


def _budget(recorte,budget):  # Valida sem inspecionar dados.
    i=index(recorte)  # Despacho.
    require(type(budget) is IntegratedBudget,"INT-E003")  # Explícito.
    budget.__post_init__()  # Estrutura.
    require(type(budget.per_call) is (geo.GeoBudget if i==0 else typed.TypedBudget),"INT-E003")  # Compatibilidade.
    return budget.per_call  # Nativo.


def _view_preflight(view,receipt,recorte,domain,budget):  # Antes da projeção.
    b=_budget(recorte,budget)  # Confere limites.
    require(type(view) is PartitionView and view.partition=="train" and type(view.records) is list,"INT-E002")  # Só treino.
    require(6<=len(view.records)<=b.reference,"INT-E003")  # Cardinalidade real.
    require(type(receipt) is PartitionReceipt and receipt.partition=="train","INT-E002")  # Recibo.
    require(type(domain) is (geo.GeoDomain if recorte=="R-GEO" else typed.TypedDomain),"INT-E002")  # Domínio.
    domain.__post_init__()  # Valida.
    require(recorte=="R-GEO" or domain.spec.name==recorte,"INT-E002")  # Sem troca.
    return b  # Orçamento nativo.


@guard("INT-E002")  # Fronteira.
def prepare_integrated(view,receipt,schema,representation,*,recorte,domain,budget):  # Projeta somente treino.
    b=_view_preflight(view,receipt,recorte,domain,budget)  # Recusa precoce.
    if recorte=="R-GEO":  # Contínuo.
        native,evidence=geo.prepare_geo(view,receipt,schema,representation,domain=domain,budget=b)  # Ajuste único.
    else:  # Tipado.
        native,evidence=typed.prepare_typed(view,receipt,schema,representation,recorte=recorte,domain=domain,budget=b)  # Ajuste único.
    return IntegratedContext(recorte,native,budget),evidence  # Evidência separada.


def _context(context,budget):  # Revalida vínculo e cardinalidade antes de trabalho.
    require(type(context) is IntegratedContext,"INT-E001")  # Tipo.
    b=_budget(context.recorte,budget)  # Teto efetivo.
    original=_budget(context.recorte,context.budget)  # Teto autorizado.
    require(type(context.native) is (geo.GeoTrainingContext if context.recorte=="R-GEO" else typed.TypedTrainingContext),"INT-E002")  # Tipo.
    n=context.native  # Contexto.
    require(n.budget==original and type(n.reference) is adapter.TrainingReference and n.reference.spec.name==context.recorte,"INT-E002")  # Vínculo.
    require(all(getattr(b,f.name)<=getattr(original,f.name) for f in fields(b)) and all(v<=w for (_,v),(_,w) in zip(budget.aggregate,context.budget.aggregate,strict=True)),"INT-E003")  # Não amplia.
    require(type(n.reference.inspection_rows) is tuple and 6<=len(n.reference.inspection_rows)<=b.reference,"INT-E003")  # Antes de _raw.
    return n,b,len(n.reference.inspection_rows)  # Sem ajuste.


def evolution_counts(m,N,G,b):  # Preflight analítico.
    require(integer(N,2,b.population) and integer(G,0,b.generations),"INT-E003")  # Parâmetros.
    p=N*(G+1)  # Propostas.
    d=G*(comb(N,2)+comb(2*N,2))  # Pareto.
    require(p<=b.proposals and p*m<=b.fitness_distances and d<=b.dominance_pairs,"INT-E003")  # Tetos.
    return p,p*m,d  # Previsão.


def _quality_prediction(recorte,m,N,r):  # Previsão inclusive para recusas.
    q=m*m+N*N+3*m*N+(r*r+N*N+r*N if r else 0)+(m*N if recorte=="R-MIX" else 0)  # Energia e buscas.
    c=(0 if recorte=="R-GEO" else 28 if recorte=="R-SEM" else 52)*(m+N+(r+N if r else 0))  # Contingência.
    return q,c  # Sem trabalho quadrático.


def quality_counts(recorte,m,N,r,b):  # Preflight sem distância.
    require(integer(N,1,b.population) and integer(r,0,b.reference),"INT-E003")  # Tamanhos.
    q,c=_quality_prediction(recorte,m,N,r)  # Previsão.
    require(q<=b.quality_distances and (not c or c<=b.contingency_terms),"INT-E003")  # Limite.
    return q,c  # Contadores.


def discrimination_counts(recorte,n,r,b):  # Duas classes por papel.
    require(integer(n,3,b.population) and integer(r,1,b.population),"INT-E003")  # k=5.
    a,t=2*n,2*r  # Totais.
    grad=400*a*FEATURES[index(recorte)]  # Gradiente.
    require(a*t<=b.knn_distances and grad<=b.gradient_terms and r*r<=b.auc_pairs,"INT-E003")  # Não executa parcialmente.
    return a*t,grad,r*r  # Previsão.


@guard("INT-E004")  # Ajuste.
def fit_integrated(context,*,budget):  # Não refaz escala.
    n,b,m=_context(context,budget)  # Limite efetivo.
    if context.recorte=="R-GEO":  # GMM.
        require(153*m<=b.gmm_components_rows,"INT-E003")  # Antes de ajuste.
        models=geo.fit_geo_baselines(n)  # Legado.
    else:  # Tipado.
        c=3 if context.recorte=="R-MIX" else 0  # Offset.
        groups=Counter(row[c:] for row in n.reference.generator_rows())  # Contagem sem ajuste.
        q=len(groups)  # Perfis.
        frequent=[v for v in groups.values() if v>=5]  # Frequentes.
        mean,cov,factors=(6*m,9*(m+sum(frequent)),1+len(frequent)) if c else (0,0,0)  # Previsão.
        require(q<=b.profiles and mean<=b.mean_terms and cov<=b.covariance_terms and factors<=b.factorizations,"INT-E003")  # Teto efetivo.
        models=typed.fit_typed_baselines(n)  # Legado.
    require(tuple(model.method for model in models)==METHODS[index(context.recorte)][1:] and all(model.context is n for model in models),"INT-E004")  # Completo.
    return models  # Modelos vinculados.


@guard("INT-E004")  # Geração.
def generate_integrated(context,method,*,config,model,budget):  # Despacho fechado.
    n,b,m=_context(context,budget)  # Preflight.
    i=index(context.recorte)  # Índice.
    require(type(method) is str and method in METHODS[i],"INT-E001")  # Método.
    require(type(config) is (geo.GeoConfig if i==0 else typed.TypedConfig),"INT-E003")  # Configuração.
    config.__post_init__()  # Valida.
    require(config.k<=m and (i!=1 or config.sigma==0),"INT-E003")  # Domínio.
    require(config.population<=b.population,"INT-E003")  # Cardinalidade.
    if method=="nsga2":  # Motor.
        require(model is None,"INT-E002")  # Sem baseline.
        p,_,bound=evolution_counts(m,config.population,config.generations,b)  # Previsão.
        result=(geo.evolve_geo if i==0 else typed.evolve_typed)(n,config)  # Evolui.
        population=tuple(v.genes for v in result.final)  # Completa.
        require(len(result.proposals)==p and result.evaluated+result.rejected==p and result.fitness_distances==m*result.evaluated and result.dominance_pairs_bound==bound,"INT-E004")  # Contabilidade.
    else:  # Modelo ajustado.
        require(type(model) is (geo.GeoBaseline if i==0 else typed.TypedBaseline) and model.context is n and model.method==method,"INT-E002")  # Vínculo.
        require(config.population<=b.sampling_attempts,"INT-E003")  # Teto.
        result=(geo.sample_geo if i==0 else typed.sample_typed)(n,model,size=config.population,seed=config.seed,budget=b)  # Amostra.
        population=result.population  # Completa.
        require(result.accepted==config.population and result.attempts==result.accepted+result.rejected and result.attempts<=b.sampling_attempts,"INT-E004")  # Contagem.
    require(len(population)==config.population and all(n.domain.contains(row) for row in population),"INT-E004")  # Sem clipping.
    return population,result  # Não avalia.


@guard("INT-E005")  # Qualidade.
def describe_integrated(context,population,*,comparison,budget):  # Avaliação externa.
    n,b,m=_context(context,budget)  # Limite antes de _raw.
    require(type(population) is tuple and (comparison is None or type(comparison) is tuple and bool(comparison)),"INT-E005")  # Formas.
    q,c=quality_counts(context.recorte,m,len(population),len(comparison) if comparison is not None else 0,b)  # Custo.
    require(all(n.domain.contains(row) for rows in (population,comparison or ()) for row in rows),"INT-E005")  # Domínio.
    result=(ge.describe_geo if context.recorte=="R-GEO" else te.describe_typed)(n,population,comparison=comparison,budget=b)  # Métrica nativa.
    require(result["quality_distances"]==q and result.get("contingency_terms",0)==c and result["domain_violations"]==0,"INT-E004")  # Contadores.
    return result  # Agregados.


@guard("INT-E005")  # Discriminação.
def evaluate_integrated(context,reference_train,generated_train,reference_test,generated_test,*,control,budget):  # Quatro papéis.
    n,b,_=_context(context,budget)  # Recusa antes de inspeção.
    roles=(reference_train,generated_train,reference_test,generated_test)  # Objetos.
    require(all(type(rows) is tuple for rows in roles) and len({id(rows) for rows in roles})==4,"INT-E005")  # Seis pares.
    require(len(roles[0])==len(roles[1]) and len(roles[2])==len(roles[3]) and (control is None or type(control) is str and control in ("positive","negative")),"INT-E005")  # Balanceamento.
    k,g,p=discrimination_counts(context.recorte,len(roles[0]),len(roles[2]),b)  # Preflight.
    for j,rows in enumerate(roles):  # Valida papéis.
        if context.recorte=="R-GEO" and control=="positive" and j in (1,3):  # Exceção histórica explícita.
            require(all(geo._row(row) for row in rows),"INT-E005")  # Finitude.
        else:  # Demais papéis.
            require(all(n.domain.contains(row) for row in rows),"INT-E005")  # Domínio.
    result=(ge.evaluate_geo if context.recorte=="R-GEO" else te.evaluate_typed)(n,*roles,budget=b,control=control)  # Sem feedback.
    require((result["knn_distances"],result["gradient_terms"],result["auc_pairs_per_evaluator"])==(k,g,p),"INT-E004")  # Coerência.
    return result  # Apenas agregados.


def config_for(recorte,N,G,seed):  # Parâmetros aprovados de engenharia.
    i=index(recorte)  # Recorte.
    return (geo.GeoConfig if i==0 else typed.TypedConfig)(N,G,seed,5,.9,1/3 if i==0 else .2,0. if i==1 else .15)  # Não transfere ao real.


def project(recorte,rows):  # Projeta lei externa comum.
    i=index(recorte)  # Recorte.
    return tuple(tuple(r[:3] if i==0 else r[3:] if i==1 else r) for r in rows)  # Contêiner novo.


def generation_summary(result):  # Allowlist explícita.
    if type(result) in (geo.GeoEvolutionResult,typed.TypedEvolutionResult):  # Evolução.
        return {"proposals":len(result.proposals),"evaluated":result.evaluated,"rejected":result.rejected,"fitness_distances":result.fitness_distances,"dominance_pairs_bound":result.dominance_pairs_bound,"seconds":result.evolution_seconds}  # Não ledger.
    require(type(result) in (geo.GeoSample,typed.TypedSample),"INT-E008")  # Tipo.
    out={"attempts":result.attempts,"accepted":result.accepted,"rejected":result.rejected,"seconds":result.sampling_seconds}  # Amostragem.
    if type(result) is typed.TypedSample:  # Fallback tipado.
        out.update(fallback_attempted=result.fallback_attempted,fallback_accepted=result.fallback_accepted)  # Contadores.
    return out  # Sem genes.


def fit_summary(context,models):  # Diagnósticos de ajuste.
    out={"fit_seconds":context.native.fit_seconds,"baseline_fit_seconds":{x.method:x.fit_seconds for x in models}}  # Tempos.
    if context.recorte=="R-GEO":  # GMM.
        out["gmm_components_rows"]=153*len(context.native.reference.inspection_rows)  # Trabalho previsto.
    else:  # Tipado.
        model=models[-1]  # Modelo conjunto.
        out.update(profiles=len(model.profiles),rare_profiles=sum(model.rare) if context.recorte=="R-MIX" else sum(w<6 for w in model.weights),weight_sum=sum(model.weights),mean_terms=model.mean_terms,covariance_terms=model.covariance_terms,factorizations=model.factorizations)  # Agregados.
    return out  # Sem parâmetros.


def check_study_budget(budget,planned):  # Preflight agregado.
    require(type(budget) is IntegratedBudget and type(planned) is dict and set(planned)==dict(TOTALS).keys(),"INT-E003")  # Agenda fechada.
    budget.__post_init__()  # Valida.
    require(all(integer(planned[k],0,v) for k,v in budget.aggregate),"INT-E003")  # Cada recurso.


def _positive(context,rows):  # Controle histórico.
    if context.recorte=="R-GEO":  # Deslocamento em bruto.
        width=context.native.transform.widths[0]  # Largura congelada.
        return tuple((r[0]+8*width,)+r[1:] for r in rows)  # Pode exceder domínio.
    return tuple(r[:3]+(5,5,5,5,5,5,4,6) if context.recorte=="R-MIX" else (5,5,5,5,5,5,4,6) for r in rows)  # Perfil válido.


@guard("INT-E004")  # Ensaio nominal finito.
def run_integrated(view,receipt,schema,representation,*,plans,domains,external):  # Entradas explícitas, sem callback.
    require(type(plans) is tuple and len(plans)==3 and type(domains) is tuple and len(domains)==3,"INT-E003")  # Agenda fechada.
    require(type(external) is dict and set(external)=={base+s for base in (300000,400000,500000,600000) for s in (17,31)},"INT-E005")  # Fluxos externos.
    require(len({id(v) for v in external.values()})==8 and all(type(v) is tuple and len(v)==16 for v in external.values()),"INT-E005")  # Objetos.
    for i,(plan,domain) in enumerate(zip(plans,domains,strict=True)):  # Todos antes de ajuste.
        require(type(plan) is IntegratedPlan and plan.recorte==RECORTES[i],"INT-E003")  # Ordem.
        plan.__post_init__()  # Revalida.
        b=_view_preflight(view,receipt,plan.recorte,domain,plan.budget)  # Preflight.
        require(len(view.records)==64,"INT-E003")  # Nominal.
        check_study_budget(plan.budget,dict(TOTALS))  # Teto global aprovado, incluindo escala.
        evolution_counts(64,16,4,b)  # Custo.
        quality_counts(plan.recorte,64,16,16,b)  # Custo.
        discrimination_counts(plan.recorte,16,16,b)  # Custo.
        require(all(domain.contains(row) for rows in external.values() for row in project(plan.recorte,rows)),"INT-E005")  # Lei admissível.
        require(b.gmm_components_rows>=9792 if i==0 else b.profiles>=64 and (i==1 or b.mean_terms>=384 and b.covariance_terms>=1152 and b.factorizations>=65),"INT-E003")  # Teto conservador.
    evidence=[]  # Agregados.
    contexts=[]  # Contextos em memória.
    for plan,domain in zip(plans,domains,strict=True):  # Valida substantivamente toda a agenda antes de motores.
        context,_=prepare_integrated(view,receipt,schema,representation,recorte=plan.recorte,domain=domain,budget=plan.budget)  # Prepara uma única vez.
        contexts.append(context)  # Reutiliza sem refit.
    for i,plan in enumerate(plans):  # Execução apenas após todos os preparos válidos.
        recorte=plan.recorte  # Identidade.
        budget=plan.budget  # Limites.
        context=contexts[i]  # Contexto validado.
        models=fit_integrated(context,budget=budget)  # Uma vez.
        records=[]  # Condições.
        first=None  # Replay.
        for s in plan.seeds:  # Seeds.
            rt,re=(project(recorte,external[offset+s]) for offset in (300000,400000))  # Referências.
            for j,method in enumerate(plan.methods):  # Métodos.
                offset=(100000 if i==0 else 1000000+10000*(i-1))  # Teste.
                seed=offset+100*s+j  # Derivação.
                cfg=config_for(recorte,16,4,seed)  # Configuração.
                model=None if j==0 else models[j-1]  # Modelo.
                pe,te_result=generate_integrated(context,method,config=cfg,model=model,budget=budget)  # Teste primeiro.
                pt,tr_result=generate_integrated(context,method,config=config_for(recorte,16,4,seed+(100000 if i==0 else 1000000)),model=model,budget=budget)  # Treino.
                if first is None:  # Primeira evolução.
                    first=te_result  # Guarda integral.
                q=describe_integrated(context,pe,comparison=re,budget=budget)  # Qualidade.
                d=evaluate_integrated(context,rt,pt,re,pe,control=None,budget=budget)  # Discriminação.
                records.append({"kind":"condition","recorte":recorte,"seed":s,"method":method,"test_generation":generation_summary(te_result),"train_generation":generation_summary(tr_result),"quality":q,"discrimination":d})  # Agregados.
            nt,ne=(project(recorte,external[offset+s]) for offset in (500000,600000))  # Controles.
            for control,a,b in (("negative",nt,ne),("positive",_positive(context,nt),_positive(context,ne))):  # Papéis.
                d=evaluate_integrated(context,rt,a,re,b,control=control,budget=budget)  # Sem gerador.
                records.append({"kind":"control","recorte":recorte,"seed":s,"method":control+"_control","discrimination":d})  # Agregados.
        _,replay=generate_integrated(context,"nsga2",config=first.config,model=None,budget=budget)  # Replay.
        require((replay.proposals,replay.generations,replay.final,replay.fitness_distances,replay.dominance_pairs_bound)==(first.proposals,first.generations,first.final,first.fitness_distances,first.dominance_pairs_bound),"INT-E008")  # Igualdade integral.
        evidence.append({"kind":"metadata","recorte":recorte,"fixture":FIXTURE,"scenario":"P0","reference_size":64,"dimension":(3,16,19)[i],"population":16,"generations":4,"seeds":[17,31],"k":5,"crossover":plan.crossover,"mutation":plan.mutation,"sigma":plan.sigma,"platform":platform.system(),"python":platform.python_version(),"fit":fit_summary(context,models),"replay":generation_summary(replay)})  # Metadados.
        evidence.extend(records)  # Completo.
    for row in evidence:  # Versão em cada registro, sem alterar a cardinalidade.
        row["schema_version"]=SCHEMA_VERSION  # Identidade de esquema.
    require(len(evidence)==41,"INT-E008")  # Cardinalidade.
    return evidence,tuple(contexts)  # Sem persistência.


def _expect_refusal(call):  # Somente para operações previstas, chamada interna.
    try:  # Recusa controlada.
        call()  # Não captura falha inesperada.
    except IntegratedError as error:  # Código.
        require(error.code=="INT-E003","INT-E004")  # Somente orçamento.
        return "INT-E003"  # Evidência.
    raise IntegratedError("INT-E004")  # Não aceitou recusa.


@guard("INT-E004")  # Benchmark esparso.
def run_scale(chains,*,domains,budgets,external,oversized):  # Entradas artificiais explícitas do harness.
    sizes=(64,256,1024,2048,4096,8192)  # Cadeias únicas.
    require(type(chains) is dict and set(chains)==set(sizes) and type(domains) is tuple and len(domains)==3 and type(budgets) is tuple and len(budgets)==3,"INT-E003")  # Agenda.
    require(type(external) is dict and set(external)=={8000000+100*n+t for n in D_SIZES for t in range(4)}|{7000700,7000800},"INT-E005")  # Fluxos.
    require(len({id(x) for x in external.values()})==22,"INT-E005")  # Contêineres.
    require(type(oversized) is PartitionView and oversized.partition=="train" and type(oversized.records) is list and len(oversized.records)==8193,"INT-E003")  # Sentinela.
    for i,recorte in enumerate(RECORTES):  # Valida agenda inteira antes de preparo.
        budget,domain=budgets[i],domains[i]  # Config.
        b=_budget(recorte,budget)  # Limites.
        check_study_budget(budget,dict(TOTALS))  # Agregado.
        for m in sizes:  # Seleções.
            view,receipt,schema,representation,elapsed=chains[m]  # Seleção já construída pelo harness.
            _view_preflight(view,receipt,recorte,domain,budget)  # Tipo e tamanho.
            require(len(view.records)==m and number(elapsed) and elapsed>=0,"INT-E003")  # Cardinalidade.
        for j,(m,N,G) in enumerate(B_CASES[:6]):  # Execuções previstas.
            evolution_counts(m,N,G,b)  # Evolução.
            require(N<=b.sampling_attempts,"INT-E003")  # Empírico.
            if j!=3:  # B04 omitido.
                quality_counts(recorte,m,N,0,b)  # Qualidade.
        for m in (4096,8192):  # Recusas previstas.
            _expect_refusal(lambda:quality_counts(recorte,m,16,0,b))  # Sem cálculo quadrático.
        require(b.gmm_components_rows>=153*2048 if i==0 else b.profiles>=2048 and (i==1 or b.mean_terms>=6*2048 and b.covariance_terms>=18*2048 and b.factorizations>=2049),"INT-E003")  # Ajuste máximo do desenho.
        for n in D_SIZES:  # Avaliação.
            accepted=i==0 or i==1 and n<=24 or i==2 and n<=16  # Agenda.
            if accepted:  # Admissível.
                discrimination_counts(recorte,n,n,b)  # Custo.
            else:  # Recusa.
                _expect_refusal(lambda:discrimination_counts(recorte,n,n,b))  # Oráculo.
            require(all(type(external[8000000+100*n+t]) is tuple and len(external[8000000+100*n+t])==n for t in range(4)),"INT-E005")  # Cardinalidade.
        require(all(domain.contains(row) for rows in external.values() for row in project(recorte,rows)),"INT-E005")  # Domínios.
        require(all(len(external[key])==16 for key in (7000700,7000800)),"INT-E005")  # População inventada.
    prepared={}  # Preparos únicos e tempos, sem motores gerativos.
    for i,recorte in enumerate(RECORTES):  # Valida toda a agenda substantivamente.
        for m in sizes:  # Uma preparação por cardinalidade e recorte.
            view,receipt,schema,representation,elapsed=chains[m]  # Seleção do harness.
            start=perf_counter()  # Mede apenas o preparo correspondente.
            context,_=prepare_integrated(view,receipt,schema,representation,recorte=recorte,domain=domains[i],budget=budgets[i])  # Valida seleção, recibo e domínio.
            prepared[recorte,m]=(context,perf_counter()-start)  # Reuso sem refit.
    evidence=[]  # Não emite parcial.
    for i,recorte in enumerate(RECORTES):  # Execução após validação de todos os contextos.
        budget,domain=budgets[i],domains[i]  # Config.
        contexts,models={},{}  # Reuso B02.
        records=[]  # Agregados.
        for b,(m,N,G) in enumerate(B_CASES,1):  # Matriz.
            row={"kind":"reference","recorte":recorte,"block":"B","id":f"B{b:02}","reference_size":m,"population":N if b<9 else None,"generations":G if b<=6 else None,"planned_proposals":N*(G+1) if b<=6 else None,"planned_fitness_distances":N*(G+1)*m if b<=6 else None,"planned_dominance_pairs":G*(comb(N,2)+comb(2*N,2)) if b<=6 else None,"planned_quality_distances":_quality_prediction(recorte,m,N,0)[0] if b in (1,2,3,5,6,7,8) else None,"planned_contingency_terms":_quality_prediction(recorte,m,N,0)[1] if b in (1,2,3,5,6,7,8) else None,"chain_seconds":None,"prepare_seconds":None,"fit":None,"generation":None,"empirical":None,"quality":None,"prepare_status":"not_planned","fit_status":"not_planned","generation_status":"not_planned","quality_status":"not_planned","code":None}  # Ausências legítimas.
            if b==9:  # Recusa cedo sem inspecionar recibo.
                row["code"]=_expect_refusal(lambda:prepare_integrated(oversized,None,None,None,recorte=recorte,domain=domain,budget=budget))  # Sentinela.
                row["prepare_status"]="expected_refusal"  # Não executa.
            else:  # Cadeia já construída.
                if m not in contexts:  # Uma preparação por tamanho.
                    elapsed=chains[m][4]  # Tempo de construção da cadeia.
                    context,prepare_seconds=prepared[recorte,m]  # Contexto já validado.
                    row.update(chain_seconds=elapsed,prepare_seconds=prepare_seconds,prepare_status="executed")  # Estágios.
                    contexts[m]=context  # Reuso.
                    if b<=6:  # Não ajusta B07/B08.
                        models[m]=fit_integrated(context,budget=budget)  # Ajuste.
                        row.update(fit=fit_summary(context,models[m]),fit_status="executed")  # Diagnóstico.
                context=contexts[m]  # Reuso.
                if b<=6:  # Geração prevista.
                    seed=7000000+10000*i+100*b  # Agenda.
                    pop,result=generate_integrated(context,"nsga2",config=config_for(recorte,N,G,seed),model=None,budget=budget)  # Evolução.
                    _,sample=generate_integrated(context,"empirical",config=config_for(recorte,N,G,seed+1),model=models[m][0],budget=budget)  # Baseline.
                    row.update(generation=generation_summary(result),empirical=generation_summary(sample),generation_status="executed")  # Agregados.
                    if b!=4:  # Qualidade prevista.
                        row.update(quality=describe_integrated(context,pop,comparison=None,budget=budget),quality_status="executed")  # Avaliação completa.
                else:  # Recusa por custo.
                    pop=project(recorte,external[7000000+100*b])  # População inventada, sem geração.
                    row.update(code=_expect_refusal(lambda:describe_integrated(context,pop,comparison=None,budget=budget)),quality_status="expected_refusal")  # Recusa.
            records.append(row)  # Registra.
        for n in D_SIZES:  # Escala de avaliadores.
            roles=tuple(project(recorte,external[8000000+100*n+t]) for t in range(4))  # Objetos distintos.
            row={"kind":"discrimination_scale","recorte":recorte,"block":"D","id":f"D{n:02}","class_size":n,"planned_knn":4*n*n,"planned_gradient":800*n*FEATURES[i],"planned_auc":n*n,"status":"executed","code":None,"discrimination":None}  # Previsão.
            if i==0 or i==1 and n<=24 or i==2 and n<=16:  # Agenda.
                row["discrimination"]=evaluate_integrated(contexts[64],*roles,control="negative",budget=budget)  # Ambos.
            else:  # Recusa.
                row.update(status="expected_refusal",code=_expect_refusal(lambda:evaluate_integrated(contexts[64],*roles,control="negative",budget=budget)))  # Sem parcial.
            records.append(row)  # Evidência.
        evidence.append({"kind":"scale_metadata","recorte":recorte,"fixture":FIXTURE,"reference_sizes":list(sizes),"class_sizes":list(D_SIZES),"platform":platform.system(),"python":platform.python_version(),"limits":{f.name:getattr(budget.per_call,f.name) for f in fields(budget.per_call)},"aggregate":dict(budget.aggregate)})  # Inventário.
        evidence.extend(records)  # 15 por recorte.
    for row in evidence:  # Versão em cada registro.
        row["schema_version"]=SCHEMA_VERSION  # Identidade de esquema.
    require(len(evidence)==45,"INT-E008")  # Agenda completa.
    return evidence  # Não imprime.


def keys(obj,names):  # Esquema positivo.
    require(type(obj) is dict and set(obj)==set(names.split()),"INT-E008")  # Campos fechados.


def finite(value,lo=None,hi=None):  # Escalar estrito.
    require(number(value) and (lo is None or value>=lo) and (hi is None or value<=hi),"INT-E008")  # Finitude/faixa.


def count(value,lo,hi):  # Contador.
    require(integer(value,lo,hi),"INT-E008")  # Inteiro.


def same(a,b):  # Tolerância aprovada.
    require(isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),"INT-E008")  # Oráculo.


def vector(value,size,lo=None,hi=None):  # Dimensão.
    require(type(value) in (tuple,list) and len(value)==size,"INT-E008")  # Forma.
    for x in value:  # Valores.
        finite(x,lo,hi)  # Faixa.


def pairs(start,end):  # Chaves de pares.
    return {f"{i+1}-{j+1}" for i,j in combinations(range(start,end),2)}  # Ordem documental.


def _average(values,reported,lo=0,hi=None):  # Média ou null.
    if values:  # Família presente.
        finite(reported,lo,hi)  # Faixa.
        same(sum(values)/len(values),reported)  # Coerência.
    else:  # Ausência.
        require(reported is None,"INT-E008")  # Null.


def _quality_part(q,recorte,m):  # Campos de fidelidade.
    i=index(recorte)  # Recorte.
    common="reference_size energy_v energy_negative_roundoff spearman"  # Compartilhados.
    keys(q,common+(" wasserstein wasserstein_mean" if i==0 else " continuous_w1 continuous_w1_mean ordinal_w1 ordinal_w1_mean nominal_tv nominal_tv_mean discrete_contingency_tv discrete_contingency_tv_mean mixed_contingency_tv mixed_contingency_tv_mean"))  # Esquema.
    count(q["reference_size"],m,m)  # Denominador.
    finite(q["energy_v"],-1e-12,None if i==0 else 2+1e-12)  # Energia V.
    require(type(q["energy_negative_roundoff"]) is bool and q["energy_negative_roundoff"]==(q["energy_v"]<0),"INT-E008")  # Flag.
    n=3 if i==2 else 0  # Offset.
    for name,dim in (("wasserstein",3),) if i==0 else (("continuous_w1",n),("ordinal_w1",6),("nominal_tv",2)):  # Marginais.
        vector(q[name],dim,0,None if i==0 else 1+1e-12)  # Faixas.
        _average(q[name],q[name+"_mean"],0,None if i==0 else 1+1e-12)  # Média.
    expected=pairs(0,3 if i==0 else n+6)  # Spearman.
    require(type(q["spearman"]) is dict and set(q["spearman"])==expected,"INT-E008")  # Chaves.
    for pair in q["spearman"].values():  # Dois lados.
        keys(pair,"reference population")  # Campos.
        for value in pair.values():  # Correlação.
            if value is not None:  # Constante é null.
                finite(value,-1-1e-12,1+1e-12)  # Faixa.
    if i:  # Contingências.
        for name,expected in (("discrete_contingency_tv",pairs(n,n+8)),("mixed_contingency_tv",{f"{a+1}-{b+1}" for a in range(n) for b in range(n,n+8)})):  # Pares.
            require(type(q[name]) is dict and set(q[name])==expected,"INT-E008")  # Chaves.
            values=tuple(q[name].values())  # Agregados.
            vector(values,len(expected),0,1+1e-12)  # Faixa.
            _average(values,q[name+"_mean"],0,1+1e-12)  # Média.


def validate_quality(q,recorte,m,N,r):  # Relatório completo.
    i=index(recorte)  # Recorte.
    keys(q,"population_size train comparison nearest_mean nearest_median reverse_mean exact_matches exact_match_rate unique unique_fraction domain_violations quality_distances evaluation_seconds"+(" population_quantiles_z" if i==0 else " geometric_nearest_mean geometric_nearest_median novel_profile_rows novel_profile_fraction novel_profiles_distinct unique_profiles unique_profile_fraction continuous_quantiles typed_distances geometric_distances contingency_terms"))  # Campos fechados.
    count(q["population_size"],N,N)  # Denominador.
    _quality_part(q["train"],recorte,m)  # Referência.
    if r:  # Comparação.
        _quality_part(q["comparison"],recorte,r)  # Externa.
    else:  # Ausência.
        require(q["comparison"] is None,"INT-E008")  # Null.
    for name in ("nearest_mean","nearest_median","reverse_mean"):  # Distâncias.
        finite(q[name],0,None if i==0 else 1+1e-12)  # Faixa.
    for name,rate,lo in (("exact_matches","exact_match_rate",0),("unique","unique_fraction",1)):  # Contagem e proporção.
        count(q[name],lo,N)  # Denominador.
        finite(q[rate],0,1)  # Faixa.
        same(q[name]/N,q[rate])  # Coerência.
    if i:  # Novidade de perfil.
        for name,rate,lo in (("novel_profile_rows","novel_profile_fraction",0),("unique_profiles","unique_profile_fraction",1)):  # Contagens.
            count(q[name],lo,N)  # Denominador.
            finite(q[rate],0,1)  # Faixa.
            same(q[name]/N,q[rate])  # Coerência.
        lower=max(int(q["novel_profile_rows"]>0),q["unique_profiles"]-(N-q["novel_profile_rows"]))  # Perfis inéditos necessários para explicar a diversidade.
        count(q["novel_profiles_distinct"],lower,min(q["novel_profile_rows"],q["unique_profiles"]))  # Subconjunto com limite inferior.
        require(q["novel_profile_rows"]<=N-q["exact_matches"],"INT-E008")  # Perfil inédito não pode coincidir integralmente com treino.
        require(q["unique_profiles"]<=q["unique"],"INT-E008")  # Diversidade.
        if i==1:  # SEM.
            require(q["novel_profile_rows"]+q["exact_matches"]==N and q["unique_profiles"]==q["unique"] and q["geometric_nearest_mean"] is None and q["geometric_nearest_median"] is None,"INT-E008")  # Ausência e relações.
        else:  # MIX.
            finite(q["geometric_nearest_mean"],0,1+1e-12)  # Faixa.
            finite(q["geometric_nearest_median"],0,1+1e-12)  # Faixa.
    quantiles=q["population_quantiles_z" if i==0 else "continuous_quantiles"]  # Quantis.
    if i==1:  # SEM.
        require(quantiles is None,"INT-E008")  # Null.
    else:  # GEO/MIX.
        require(type(quantiles) in (tuple,list) and len(quantiles)==3,"INT-E008")  # Dimensão.
        for col in quantiles:  # Q1/Q2/Q3.
            vector(col,3,0 if i==2 else None,1 if i==2 else None)  # Faixa.
            require(col[0]<=col[1]<=col[2],"INT-E008")  # Ordem.
    b=geo.GeoBudget() if i==0 else typed.TypedBudget()  # Teto histórico.
    total,c=quality_counts(recorte,m,N,r,b)  # Fórmulas.
    count(q["quality_distances"],total,total)  # Total.
    if i:  # Contadores tipados.
        geom=m*N if i==2 else 0  # Geometria.
        count(q["geometric_distances"],geom,geom)  # Distâncias.
        count(q["typed_distances"],total-geom,total-geom)  # Tipadas.
        count(q["contingency_terms"],c,c)  # Contingências.
    count(q["domain_violations"],0,0)  # Domínio.
    finite(q["evaluation_seconds"],0)  # Tempo.


def validate_discrimination(d,recorte,n,r,control):  # Esquema por avaliador.
    i=index(recorte)  # Recorte.
    keys(d,"control train_size test_size knn logistic knn_distances gradient_terms auc_pairs_per_evaluator evaluation_seconds"+(" features" if i else ""))  # Campos.
    require(d["control"]==control,"INT-E008")  # Papel.
    expected={"train_size":2*n,"test_size":2*r,"knn_distances":4*n*r,"gradient_terms":800*n*FEATURES[i],"auc_pairs_per_evaluator":r*r}  # Contagens.
    if i:  # Tipado.
        expected["features"]=FEATURES[i]  # Dimensão.
    for name,value in expected.items():  # Contadores.
        count(d[name],value,value)  # Inteiros.
    for name in ("knn","logistic"):  # Dois avaliadores.
        q=d[name]  # Métricas.
        keys(q,"balanced_accuracy roc_auc specificity sensitivity")  # Campos.
        vector(tuple(q.values()),4,0,1)  # Faixas.
        same(q["balanced_accuracy"],(q["specificity"]+q["sensitivity"])/2)  # BA.
        for name2 in ("specificity","sensitivity"):  # Denominadores.
            same(q[name2]*r,round(q[name2]*r))  # Classe.
        same(q["roc_auc"]*2*r*r,round(q["roc_auc"]*2*r*r))  # Meio crédito.
    finite(d["evaluation_seconds"],0)  # Tempo.


def validate_generation(g,recorte,method,m,N,G):  # Contadores por emissão.
    i=index(recorte)  # Recorte.
    if method=="nsga2":  # Ledger.
        keys(g,"proposals evaluated rejected fitness_distances dominance_pairs_bound seconds")  # Campos.
        p=N*(G+1)  # Total.
        count(g["proposals"],p,p)  # Contagem.
        count(g["evaluated"],N,p)  # G0.
        count(g["rejected"],p-g["evaluated"],p-g["evaluated"])  # Rejeições.
        count(g["fitness_distances"],m*g["evaluated"],m*g["evaluated"])  # Efetivo.
        d=G*(comb(N,2)+comb(2*N,2))  # Teto.
        count(g["dominance_pairs_bound"],d,d)  # Pareto.
    else:  # Baseline.
        keys(g,"attempts accepted rejected seconds"+(" fallback_attempted fallback_accepted" if i else ""))  # Campos.
        count(g["accepted"],N,N)  # Completa.
        count(g["attempts"],N,1600 if method in ("gaussian","gmm_diagonal","conditional_gaussian") else N)  # Teto.
        count(g["rejected"],g["attempts"]-N,g["attempts"]-N)  # Contador.
        if i:  # Fallback.
            count(g["fallback_attempted"],0,g["attempts"] if method=="conditional_gaussian" else 0)  # Tentativas.
            count(g["fallback_accepted"],0,min(N,g["fallback_attempted"]))  # Aceitas.
            require(g["fallback_attempted"]-g["fallback_accepted"]<=g["rejected"],"INT-E008")  # Relação.
    finite(g["seconds"],0)  # Tempo.


def validate_fit(f,recorte,m):  # Esquema de ajuste.
    i=index(recorte)  # Recorte.
    keys(f,"fit_seconds baseline_fit_seconds"+(" gmm_components_rows" if i==0 else " profiles rare_profiles weight_sum mean_terms covariance_terms factorizations"))  # Campos.
    finite(f["fit_seconds"],0)  # Tempo.
    keys(f["baseline_fit_seconds"]," ".join(METHODS[i][1:]))  # Métodos.
    for seconds in f["baseline_fit_seconds"].values():  # Tempos.
        finite(seconds,0)  # Finitude.
    if i==0:  # GMM.
        count(f["gmm_components_rows"],153*m,153*m)  # Teto.
    else:  # Perfis.
        count(f["profiles"],1,m)  # Suporte.
        count(f["rare_profiles"],0,f["profiles"])  # Raros.
        count(f["weight_sum"],m+f["profiles"],m+f["profiles"])  # Peso.
        count(f["mean_terms"],6*m if i==2 else 0,6*m if i==2 else 0)  # Médias.
        count(f["covariance_terms"],9*m if i==2 else 0,18*m if i==2 else 0)  # Covariância.
        count(f["factorizations"],1+f["profiles"]-f["rare_profiles"] if i==2 else 0,1+f["profiles"]-f["rare_profiles"] if i==2 else 0)  # Fatores.
        if m==64:  # Oráculo nominal/benchmark B01.
            require(f["profiles"]==33 and f["rare_profiles"]==32 and f["weight_sum"]==97 and (f["mean_terms"],f["covariance_terms"],f["factorizations"])==((384,864,2) if i==2 else (0,0,0)),"INT-E008")  # Oráculo.


@guard("INT-E008")  # Evidência fechada.
def validate_nominal(records):  # Valida todas as chaves.
    require(type(records) is list and len(records)==41,"INT-E008")  # Cardinalidade.
    seen=set()  # Chaves.
    for r in records:  # Registros.
        require(type(r) is dict and r.get("schema_version")==SCHEMA_VERSION,"INT-E008")  # Versão explícita.
        i=index(r["recorte"])  # Recorte.
        recorte=r["recorte"]  # Nome.
        kind=r["kind"]  # Tipo.
        if kind=="metadata":  # Configuração.
            keys(r,"schema_version kind recorte fixture scenario reference_size dimension population generations seeds k crossover mutation sigma platform python fit replay")  # Campos.
            require(r["fixture"]==FIXTURE and r["scenario"]=="P0" and r["seeds"]==[17,31] and all(type(s) is int for s in r["seeds"]),"INT-E008")  # Agenda.
            for k,v in (("reference_size",64),("dimension",(3,16,19)[i]),("population",16),("generations",4),("k",5)):  # Inteiros.
                count(r[k],v,v)  # Exato.
            for k,v in (("crossover",.9),("mutation",1/3 if i==0 else .2),("sigma",0. if i==1 else .15)):  # Parâmetros.
                finite(r[k])  # Tipo.
                require(r[k]==v,"INT-E008")  # Valor.
            require(type(r["platform"]) is str and r["platform"] in ("Linux","Windows","Darwin") and type(r["python"]) is str and len(r["python"].split("."))==3 and all(p.isascii() and p.isdecimal() for p in r["python"].split(".")),"INT-E008")  # Ambiente declarado.
            validate_fit(r["fit"],recorte,64)  # Ajuste.
            validate_generation(r["replay"],recorte,"nsga2",64,16,4)  # Replay.
            key=(recorte,None,None)  # Metadado.
        else:  # Condição ou controle.
            require(type(r["seed"]) is int and r["seed"] in (17,31),"INT-E008")  # Seed.
            method=r["method"]  # Método.
            key=(recorte,r["seed"],method)  # Chave.
            if kind=="condition":  # Braço.
                keys(r,"schema_version kind recorte seed method test_generation train_generation quality discrimination")  # Campos.
                require(method in METHODS[i],"INT-E008")  # Método.
                for name in ("test_generation","train_generation"):  # Papéis.
                    validate_generation(r[name],recorte,method,64,16,4)  # Contadores.
                validate_quality(r["quality"],recorte,64,16,16)  # Qualidade.
                validate_discrimination(r["discrimination"],recorte,16,16,None)  # Avaliação.
            else:  # Controle.
                keys(r,"schema_version kind recorte seed method discrimination")  # Campos.
                require(kind=="control" and method in ("negative_control","positive_control"),"INT-E008")  # Tipo.
                validate_discrimination(r["discrimination"],recorte,16,16,method.removesuffix("_control"))  # Papel.
        require(key not in seen,"INT-E008")  # Sem duplicatas.
        seen.add(key)  # Registra.
    expected={(r,None,None) for r in RECORTES}|{(r,s,m) for i,r in enumerate(RECORTES) for s in (17,31) for m in METHODS[i]+("negative_control","positive_control")}  # Todas.
    require(seen==expected,"INT-E008")  # Cobertura.
    for recorte in RECORTES:  # Replay reconciliado com primeira condição.
        meta=next(r for r in records if r["recorte"]==recorte and r["kind"]=="metadata")  # Metadado.
        first=next(r for r in records if r["recorte"]==recorte and r.get("seed")==17 and r.get("method")=="nsga2")  # Primeira evolução.
        require({k:v for k,v in meta["replay"].items() if k!="seconds"}=={k:v for k,v in first["test_generation"].items() if k!="seconds"},"INT-E008")  # Contadores.


@guard("INT-E008")  # Benchmark.
def validate_scale(records):  # Esquema e agenda fechados.
    require(type(records) is list and len(records)==45,"INT-E008")  # Total.
    seen=set()  # Chaves.
    for r in records:  # Registros.
        require(type(r) is dict and r.get("schema_version")==SCHEMA_VERSION,"INT-E008")  # Versão explícita.
        recorte=r["recorte"]  # Recorte.
        i=index(recorte)  # Índice.
        kind=r["kind"]  # Tipo.
        if kind=="scale_metadata":  # Metadados.
            keys(r,"schema_version kind recorte fixture reference_sizes class_sizes platform python limits aggregate")  # Campos.
            require(r["fixture"]==FIXTURE and r["reference_sizes"]==[64,256,1024,2048,4096,8192] and r["class_sizes"]==list(D_SIZES),"INT-E008")  # Agenda.
            require(type(r["platform"]) is str and r["platform"] in ("Linux","Windows","Darwin") and type(r["python"]) is str and len(r["python"].split("."))==3 and all(p.isascii() and p.isdecimal() for p in r["python"].split(".")),"INT-E008")  # Ambiente declarado.
            cls=geo.GeoBudget if i==0 else typed.TypedBudget  # Orçamento.
            require(type(r["limits"]) is dict and set(r["limits"])=={f.name for f in fields(cls)},"INT-E008")  # Campos.
            require(type(r["aggregate"]) is dict and r["aggregate"]==dict(TOTALS) and all(type(v) is int for v in r["aggregate"].values()),"INT-E008")  # Teto.
            cls(**r["limits"])  # Valida.
            key=(recorte,"M",None)  # Chave.
        elif kind=="reference":  # Escala.
            keys(r,"schema_version kind recorte block id reference_size population generations planned_proposals planned_fitness_distances planned_dominance_pairs planned_quality_distances planned_contingency_terms chain_seconds prepare_seconds fit generation empirical quality prepare_status fit_status generation_status quality_status code")  # Campos.
            require(r["block"]=="B" and r["id"] in tuple(f"B{b:02}" for b in range(1,10)),"INT-E008")  # ID.
            b=int(r["id"][1:])  # Índice.
            m,N,G=B_CASES[b-1]  # Agenda.
            count(r["reference_size"],m,m)  # Cardinalidade.
            if b<9:  # População definida.
                count(r["population"],N,N)  # População.
            else:  # Preparo recusado.
                require(r["population"] is None,"INT-E008")  # Ausência.
            predictions={"planned_proposals":N*(G+1) if b<=6 else None,"planned_fitness_distances":N*(G+1)*m if b<=6 else None,"planned_dominance_pairs":G*(comb(N,2)+comb(2*N,2)) if b<=6 else None,"planned_quality_distances":_quality_prediction(recorte,m,N,0)[0] if b in (1,2,3,5,6,7,8) else None,"planned_contingency_terms":_quality_prediction(recorte,m,N,0)[1] if b in (1,2,3,5,6,7,8) else None}  # Oráculos.
            for k,v in predictions.items():  # Valores planejados.
                require(r[k] is None if v is None else integer(r[k],v,v),"INT-E008")  # Null ou inteiro exato.
            require(r["generations"]==(G if b<=6 else None) and (b>6 or type(r["generations"]) is int),"INT-E008")  # G.
            prep=b in (1,2,3,4,7,8)  # Preparo.
            fit=b in (1,2,3,4)  # Ajuste.
            quality=b in (1,2,3,5,6)  # Avaliação.
            require(r["prepare_status"]==("executed" if prep else "expected_refusal" if b==9 else "not_planned") and r["fit_status"]==("executed" if fit else "not_planned") and r["generation_status"]==("executed" if b<=6 else "not_planned") and r["quality_status"]==("executed" if quality else "expected_refusal" if b in (7,8) else "not_planned"),"INT-E008")  # Status.
            require(r["code"]==("INT-E003" if b>=7 else None),"INT-E008")  # Recusa.
            for k in ("chain_seconds","prepare_seconds"):  # Tempos.
                if prep:  # Medido.
                    finite(r[k],0)  # Finitude.
                else:  # Ausente.
                    require(r[k] is None,"INT-E008")  # Null.
            if fit:  # Ajuste.
                validate_fit(r["fit"],recorte,m)  # Agregados.
            else:  # Ausente.
                require(r["fit"] is None,"INT-E008")  # Null.
            if b<=6:  # Geração.
                validate_generation(r["generation"],recorte,"nsga2",m,N,G)  # Evolução.
                validate_generation(r["empirical"],recorte,"empirical",m,N,G)  # Baseline.
            else:  # Ausente.
                require(r["generation"] is None and r["empirical"] is None,"INT-E008")  # Null.
            if quality:  # Relatório.
                validate_quality(r["quality"],recorte,m,N,0)  # Métricas.
            else:  # Ausente.
                require(r["quality"] is None,"INT-E008")  # Null.
            key=(recorte,"B",r["id"])  # Chave.
        else:  # Discriminação.
            keys(r,"schema_version kind recorte block id class_size planned_knn planned_gradient planned_auc status code discrimination")  # Campos.
            n=r["class_size"]  # Tamanho.
            require(kind=="discrimination_scale" and r["block"]=="D" and type(n) is int and n in D_SIZES and r["id"]==f"D{n:02}","INT-E008")  # Agenda.
            for k,v in (("planned_knn",4*n*n),("planned_gradient",800*n*FEATURES[i]),("planned_auc",n*n)):  # Previsões.
                count(r[k],v,v)  # Exato.
            accepted=i==0 or i==1 and n<=24 or i==2 and n<=16  # Agenda.
            require(r["status"]==("executed" if accepted else "expected_refusal") and r["code"]==(None if accepted else "INT-E003"),"INT-E008")  # Estado.
            if accepted:  # Ambos.
                validate_discrimination(r["discrimination"],recorte,n,n,"negative")  # Contadores.
            else:  # Sem parcial.
                require(r["discrimination"] is None,"INT-E008")  # Null.
            key=(recorte,"D",r["id"])  # Chave.
        require(key not in seen,"INT-E008")  # Sem duplicatas.
        seen.add(key)  # Registra.
    expected={(r,"M",None) for r in RECORTES}|{(r,"B",f"B{b:02}") for r in RECORTES for b in range(1,10)}|{(r,"D",f"D{n:02}") for r in RECORTES for n in D_SIZES}  # Agenda.
    require(seen==expected,"INT-E008")  # Completo.


def resource_summary(nominal,scale):  # Reconcilia contadores efetivos com agenda.
    validate_nominal(nominal)  # Esquema.
    validate_scale(scale)  # Esquema.
    totals={k:0 for k,_ in TOTALS}  # Acumulador.
    def generation(g,N):  # Uma emissão.
        totals["populations"]+=1  # População.
        totals["lines"]+=N  # Linhas.
        if "proposals" in g:  # Evolução.
            totals["evolutions"]+=1  # Evolução.
            for k in ("proposals","fitness_distances","dominance_pairs_bound"):  # Custos.
                totals[k]+=g[k]  # Soma.
        else:  # Baseline.
            totals["attempts"]+=g["attempts"]  # Tentativas.
    def quality(q):  # Relatório.
        totals["quality_reports"]+=1  # Conta.
        totals["quality_distances"]+=q["quality_distances"]  # Distâncias.
        totals["contingency_terms"]+=q.get("contingency_terms",0)  # Contingências.
    def discrimination(d):  # Avaliação.
        totals["discrimination_reports"]+=1  # Conta.
        totals["knn_distances"]+=d["knn_distances"]  # kNN.
        totals["gradient_terms"]+=d["gradient_terms"]  # Gradiente.
        totals["auc_pairs"]+=2*d["auc_pairs_per_evaluator"]  # Dois.
    def fit(f):  # Ajuste.
        totals["fits"]+=1  # Conta.
        for k in ("gmm_components_rows","mean_terms","covariance_terms","factorizations"):  # Custos.
            totals[k]+=f.get(k,0)  # Soma.
    for r in nominal:  # Ensaio.
        if r["kind"]=="metadata":  # Ajuste e replay.
            totals["preparations"]+=1  # Contexto.
            fit(r["fit"])  # Ajuste.
            generation(r["replay"],16)  # Replay.
        else:  # Braço/controle.
            discrimination(r["discrimination"])  # Avaliação.
            if r["kind"]=="condition":  # Dois papéis.
                generation(r["test_generation"],16)  # Teste.
                generation(r["train_generation"],16)  # Treino.
                quality(r["quality"])  # Relatório.
    for r in scale:  # Benchmark.
        if r["kind"]=="reference":  # Escala.
            totals["preparations"]+=int(r["prepare_status"]=="executed")  # Preparos.
            if r["fit"] is not None:  # Ajuste.
                fit(r["fit"])  # Conta.
            if r["generation"] is not None:  # Emissões.
                generation(r["generation"],r["population"])  # Evolução.
                generation(r["empirical"],r["population"])  # Baseline.
            if r["quality"] is not None:  # Avaliação.
                quality(r["quality"])  # Conta.
        elif r["kind"]=="discrimination_scale" and r["discrimination"] is not None:  # Avaliação.
            discrimination(r["discrimination"])  # Conta.
    require(all(totals[k]<=v for k,v in TOTALS),"INT-E008")  # Tetos.
    for k in ("evolutions","proposals","dominance_pairs_bound","populations","lines","gmm_components_rows","quality_reports","quality_distances","contingency_terms","discrimination_reports","knn_distances","gradient_terms","auc_pairs","preparations","fits"):  # Contagens fixas.
        require(totals[k]==dict(TOTALS)[k],"INT-E008")  # Exato.
    return totals  # Contagem observada ou teto conforme campo.
