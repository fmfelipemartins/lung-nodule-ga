"""Métricas tipadas e ensaio TYPED-ENG-v0.1, exclusivamente artificial."""  # Não acessa dados reais.
import json  # Serializa agregados autorizados.
import platform  # Identifica ambiente.
from dataclasses import replace  # Reduz tetos em testes.
from math import sqrt,isfinite,nan  # Oráculos e validações.

import pytest  # Organiza testes.

from lung_nodule_ga import typed_integration as typed,typed_evaluation as ev,integration as adapter,artificial  # Fronteiras novas.
from lung_nodule_ga.artificial_fidelity import discrimination_metrics  # Regra histórica.
from test_typed_integration import SEM,MIX,COMMON,POSITIVE,BUDGET,_ctx,_reject,_prepare,chain,context,models,external  # Harness artificial.


def _project(rows,domain):  # Projeta a mesma lei externa.
    return rows if domain.continuous else tuple(r[3:] for r in rows)  # Não cria nova lei.


def test_identity(context):  # TT13.
    raw=context.reference.inspection_rows  # Referência integral.
    report=ev.describe_typed(context,raw,budget=BUDGET)  # Identidade.
    train=report["train"]  # Qualidade.
    assert train["energy_v"]==pytest.approx(0,abs=1e-12) and train["ordinal_w1"]==(0.,)*6 and train["nominal_tv"]==(0.,0.)  # Fidelidade.
    assert report["nearest_mean"]==report["nearest_median"]==report["reverse_mean"]==0 and report["exact_match_rate"]==1 and report["novel_profile_fraction"]==0  # Cópia.
    assert train["discrete_contingency_tv_mean"]==0 and len(train["spearman"])==(36 if context.domain.continuous else 15)  # Dependências.
    assert len(train["mixed_contingency_tv"])==(24 if context.domain.continuous else 0)  # Contingências.
    if context.domain.continuous:  # Geometria.
        assert train["continuous_w1"]==(0.,)*3 and report["geometric_nearest_mean"]==0  # Identidade.
    else:  # Ausência de contínuos.
        assert train["continuous_w1_mean"] is None and report["geometric_nearest_mean"] is None  # Null.


def test_nontrivial(context):  # TT13; oráculo ordinal independente.
    d=context.domain  # Recorte.
    a=d.lower+(1,)*8  # Referência nível 1.
    b=d.lower+(5,)+(1,)*7  # Nível 5.
    c=d.lower+(3,)+(1,)*7  # Nível 3.
    ctx=_ctx((a,)*3+(b,)*3,d)  # Seis linhas, distribuição 1/2.
    q=ev.describe_typed(ctx,(c,b),budget=BUDGET)  # População completa.
    expected=.25/sqrt(len(a))  # Energia e distâncias analíticas.
    assert q["train"]["ordinal_w1"][0]==pytest.approx(.25,abs=1e-12) and q["train"]["energy_v"]==pytest.approx(expected,abs=1e-12)  # Oráculos.
    assert q["nearest_mean"]==pytest.approx(expected,abs=1e-12) and q["reverse_mean"]==pytest.approx(expected,abs=1e-12) and q["exact_match_rate"]==.5  # Novidade/cobertura.
    assert q["novel_profile_rows"]==q["novel_profiles_distinct"]==1 and q["novel_profile_fraction"]==.5 and q["unique_profiles"]==2  # Combinações.
    assert all(v["reference"] is None and v["population"] is None for v in q["train"]["spearman"].values())  # Constantes.
    nominal=a[:-1]+(6,)  # Categoria distinta.
    ctx2=_ctx((a,)*6,d)  # Referência constante.
    q2=ev.describe_typed(ctx2,(nominal,),budget=BUDGET)  # Disjunto.
    assert q2["train"]["nominal_tv"]==(0.,1.) and q2["nearest_mean"]==pytest.approx(1/sqrt(len(a)),abs=1e-12)  # Sem ordem nominal.


def test_xor():  # TT13; marginais idênticas, dependência oposta.
    a=(1,)*8  # Base.
    b=(5,5)+(1,)*6  # Concordante.
    c=(1,5)+(1,)*6  # Discordante.
    d=(5,1)+(1,)*6  # Discordante.
    ctx=_ctx((a,)*3+(b,)*3,SEM)  # Referência.
    report=ev.describe_typed(ctx,(c,d),budget=BUDGET)  # XOR.
    assert report["train"]["ordinal_w1"]==(0.,)*6 and report["train"]["discrete_contingency_tv"]["1-2"]==1  # Dependência distinta.


def test_geometric_independent():  # TT13; vizinho geométrico não é necessariamente misto.
    a=MIX.lower+COMMON  # Referência com mesma geometria.
    b=(12,60,250)+POSITIVE  # Referência com mesmo perfil.
    p=MIX.lower+POSITIVE  # Consulta.
    ctx=_ctx((a,)*3+(b,)*3,MIX)  # Referência.
    q=ev.describe_typed(ctx,(p,),budget=BUDGET)  # Busca independente.
    assert q["geometric_nearest_mean"]==0 and q["nearest_mean"]>0  # Não reutiliza vizinho tipado.
    assert dist_embed(ctx,p,b)<dist_embed(ctx,p,a)  # Vizinho tipado é b.
    assert ev._bin(12,6,18)==1 and ev._bin(11.99,6,18)==0  # Limiar fixo.


def dist_embed(ctx,a,b):  # Oráculo auxiliar de distância.
    from math import dist  # Usa norma.
    return dist(ctx.domain.embed(a),ctx.domain.embed(b))  # Distância.


@pytest.mark.parametrize("delta,allowed",[(5e-14,True),(1e-3,False)])  # TT13.
def test_energy_roundoff(monkeypatch,delta,allowed):  # Regra histórica.
    ctx=_ctx((COMMON,)*6,SEM)  # Fixture constante.
    distances=iter([1.-delta]*12+[1.]*40)  # Cruzados e internos.
    monkeypatch.setattr(artificial,"dist",lambda *args:next(distances))  # Injeção controlada.
    if allowed:  # Pequeno negativo.
        report=ev.describe_typed(ctx,(COMMON,COMMON),budget=BUDGET)  # Avalia.
        assert report["train"]["energy_negative_roundoff"] is True and report["train"]["energy_v"]==pytest.approx(-2*delta,abs=1e-15)  # Sem clipping.
    else:  # Substancial.
        _reject("TYP-E007",lambda:ev.describe_typed(ctx,(COMMON,COMMON),budget=BUDGET))  # Aborta.


def test_quality_external(context,models):  # TT13.
    p=typed.sample_typed(context,models[0],size=16,seed=17,budget=BUDGET).population  # Empírico.
    a=ev.describe_typed(context,p,budget=BUDGET)  # Treino.
    b=ev.describe_typed(context,p,comparison=_project(external(500),context.domain),budget=BUDGET)  # Externa.
    for key in ("train","nearest_mean","nearest_median","reverse_mean","geometric_nearest_mean","exact_match_rate","novel_profile_rows"):  # Invariância.
        assert a[key]==b[key]  # Comparação não muda novidade.
    assert b["quality_distances"]==(9216 if context.domain.continuous else 8192) and b["contingency_terms"]==(5824 if context.domain.continuous else 3136)  # Contabilidade.
    _reject("TYP-E007",lambda:ev.describe_typed(context,(p[0][:-2]+(5,1),),budget=BUDGET))  # Domínio inválido.


def test_quality_preflight(context,monkeypatch):  # TT09.
    d=context.domain  # Recorte.
    p=_project(external(500),d)  # População.
    r=_project(external(501),d)  # Externa.
    q=9216 if d.continuous else 8192  # Contador.
    c=5824 if d.continuous else 3136  # Contingências.
    exact=replace(BUDGET,quality_distances=q,contingency_terms=c)  # Limites.
    assert ev.describe_typed(context,p,comparison=r,budget=exact)["quality_distances"]==q  # Limite exato.
    def forbidden(*args,**kwargs):  # Detecta cálculo indevido.
        raise AssertionError("energia antes de preflight")  # Interrompe.
    monkeypatch.setattr(ev,"energy",forbidden)  # Espiona.
    for name,value in (("quality_distances",q-1),("contingency_terms",c-1)):  # Um abaixo.
        _reject("TYP-E004",lambda:ev.describe_typed(context,p,comparison=r,budget=replace(exact,**{name:value})))  # Recusa.
    large=_ctx((d.lower+COMMON,)*8192,d)  # Referência grande.
    _reject("TYP-E004",lambda:ev.describe_typed(large,p,budget=BUDGET))  # Não trunca.


def test_analytic_discrimination(context):  # TT14.
    assert discrimination_metrics([0,0],[1,1])=={"balanced_accuracy":1.,"roc_auc":1.,"specificity":1.,"sensitivity":1.}  # Separação.
    assert discrimination_metrics([.5,.5],[.5,.5])=={"balanced_accuracy":.5,"roc_auc":.5,"specificity":0.,"sensitivity":1.}  # Empate.
    assert ev._knn((((-1.,0.),0),((1.,0.),0),((0.,1.),1)),((0.,0.),),k=1)==pytest.approx([1/3])  # Empate fracionário.
    d=context.domain.dimension  # Dimensão.
    row=tuple(float(i) for i in range(d))  # Oráculo de features.
    assert len(ev._features(row))==(210 if d==19 else 153) and ev._features((2.,3.))==(1.,2.,3.,4.,6.,9.)  # Ordem.
    weights,scores=ev._logistic((((0.,),0),((1.,),1)),((0.,),),steps=1)  # Um passo.
    assert weights==pytest.approx((0.,.025,.025),abs=1e-12) and scores==[.5]  # Gradiente analítico.
    other,_=ev._logistic((((0.,),0),((1.,),1)),((5.,),),steps=1)  # Teste alterado.
    assert weights==other  # Sem ajuste no teste.
    _,scores=ev._logistic((((-1.,),0),((1.,),1)),((-1.,),(1.,)))  # Separável.
    assert scores[0]<.5<scores[1] and discrimination_metrics(scores[:1],scores[1:])["roc_auc"]==1  # Oráculo.


def test_discrimination_budget(context,monkeypatch,capsys):  # TT09/14/15.
    d=context.domain  # Recorte.
    inputs=tuple(_project(external(s,4),d) for s in (100,101,102,103))  # Conjuntos separados pequenos.
    grad=400*8*(210 if d.continuous else 153)  # Oráculo.
    exact=replace(BUDGET,knn_distances=64,gradient_terms=grad,auc_pairs=16)  # Limites.
    def nofit(*args,**kwargs):  # Proíbe ajuste da transformação.
        raise AssertionError("reajuste indevido")  # Interrompe.
    monkeypatch.setattr(adapter,"fit_transform",nofit)  # Bloqueia.
    result=ev.evaluate_typed(context,*inputs,budget=exact)  # Avaliação.
    assert (result["knn_distances"],result["gradient_terms"],result["auc_pairs_per_evaluator"])==(64,grad,16)  # Contagem.
    monkeypatch.setattr(ev,"_logistic",nofit)  # Bloqueia avaliação onerosa.
    for name,value in (("knn_distances",63),("gradient_terms",grad-1),("auc_pairs",15)):  # Um abaixo.
        _reject("TYP-E004",lambda:ev.evaluate_typed(context,*inputs,budget=replace(exact,**{name:value})))  # Preflight.
    _reject("TYP-E007",lambda:ev.evaluate_typed(context,*inputs,budget=BUDGET,control="secret"))  # Papel inválido.
    rt,gt,re,ge=inputs  # Papéis.
    _reject("TYP-E007",lambda:ev.evaluate_typed(context,rt,gt,rt,ge,budget=BUDGET))  # Reuso de objeto.
    _reject("TYP-E007",lambda:ev.evaluate_typed(context,rt,gt[:-1],re,ge,budget=BUDGET))  # Desequilíbrio.
    bad=(ge[0][:-2]+(5,1),)+ge[1:]  # Código desconhecido.
    _reject("TYP-E007",lambda:ev.evaluate_typed(context,rt,gt,re,bad,budget=BUDGET,control="positive"))  # Controle não contorna domínio.
    assert capsys.readouterr()==("","")  # Sem exposição.


def _generation_summary(result):  # Lista positiva de agregados.
    if isinstance(result,typed.TypedEvolutionResult):  # Evolução.
        return {"proposals":len(result.proposals),"evaluated":result.evaluated,"rejected":result.rejected,"fitness_distances":result.fitness_distances,"dominance_pairs_bound":result.dominance_pairs_bound,"seconds":result.evolution_seconds}  # Sem ledger.
    return {"attempts":result.attempts,"accepted":result.accepted,"rejected":result.rejected,"fallback_attempted":result.fallback_attempted,"fallback_accepted":result.fallback_accepted,"seconds":result.sampling_seconds}  # Sem genes.


def test_nominal_study(chain,monkeypatch,capsys):  # TT16; 8 evoluções + 2 replays, 800 propostas.
    contexts=tuple(_prepare(chain,d)[0] for d in (SEM,MIX))  # Um contexto por recorte.
    fitted=tuple(typed.fit_typed_baselines(ctx) for ctx in contexts)  # Um ajuste por recorte.
    def forbidden(*args,**kwargs):  # Proíbe reajuste.
        raise AssertionError("fit indevido")  # Interrompe.
    monkeypatch.setattr(adapter,"fit_transform",forbidden)  # Sem reajuste nominal.
    evidence=[]  # Acumula 26 registros.
    sampling=replace(BUDGET,sampling_attempts=1600)  # Teto condicional.
    for h,(ctx,baselines) in enumerate(zip(contexts,fitted,strict=True)):  # Recortes em ordem.
        d=ctx.domain  # Domínio.
        method_names=("nsga2",)+tuple(x.method for x in baselines)  # Métodos.
        ledger,samples,reports,discriminations,records=[],[],[],[],[]  # Contadores.
        def generate(seed,j):  # Gera papel independente.
            if j==0:  # NSGA-II.
                result=typed.evolve_typed(ctx,typed.TypedConfig(16,4,seed,5,.9,.2,.15 if h else 0.))  # 80 propostas.
                ledger.append(result)  # Retém ledger em memória.
                return tuple(q.genes for q in result.final),result  # População completa.
            result=typed.sample_typed(ctx,baselines[j-1],size=16,seed=seed,budget=sampling)  # Baseline.
            samples.append(result)  # Contagem.
            return result.population,result  # População.
        for s in (17,31):  # Seeds base.
            rt,re=(_project(external(offset+s),d) for offset in (300000,400000))  # Referências externas.
            for j,method in enumerate(method_names):  # Quatro métodos.
                ge,te=generate(1000000+10000*h+100*s+j,j)  # Teste primeiro.
                gt,tr=generate(2000000+10000*h+100*s+j,j)  # Treino depois.
                assert len(ge)==len(gt)==16 and all(d.contains(r) for r in ge+gt)  # Domínio.
                quality=ev.describe_typed(ctx,ge,comparison=re,budget=BUDGET)  # Qualidade integral.
                discr=ev.evaluate_typed(ctx,rt,gt,re,ge,budget=BUDGET)  # Discriminação.
                reports.append(quality)  # Contabilidade.
                discriminations.append(discr)  # Contabilidade.
                records.append({"kind":"condition","recorte":d.spec.name,"seed":s,"method":method,"test_generation":_generation_summary(te),"train_generation":_generation_summary(tr),"quality":quality,"discrimination":discr})  # Agregados.
            nt,ne=external(500000+s),external(600000+s)  # Controles externos.
            pt,pe=tuple(r[:3]+POSITIVE for r in nt),tuple(r[:3]+POSITIVE for r in ne)  # Intervenção discreta.
            for control,a,b in (("negative",nt,ne),("positive",pt,pe)):  # Dois controles.
                discr=ev.evaluate_typed(ctx,rt,_project(a,d),re,_project(b,d),budget=BUDGET,control=control)  # Mesmo domínio.
                discriminations.append(discr)  # Contabilidade.
                records.append({"kind":"control","recorte":d.spec.name,"seed":s,"method":control+"_control","discrimination":discr})  # Sem linhas.
        assert len(ledger)==4 and sum(len(r.proposals) for r in ledger)==320 and sum(r.fitness_distances for r in ledger)<=20480 and sum(r.dominance_pairs_bound for r in ledger)==9856  # Evolução.
        assert len(samples)==12 and sum(r.accepted for r in samples)==192 and all(r.attempts==r.accepted+r.rejected for r in samples)  # Baselines completos.
        assert sum(r.attempts for r in samples)<=(6528 if h else 192)  # Tentativas.
        assert len(reports)==8 and sum(r["typed_distances"] for r in reports)==65536 and sum(r["geometric_distances"] for r in reports)==(8192 if h else 0) and sum(r["contingency_terms"] for r in reports)==(46592 if h else 25088) and all(r["domain_violations"]==0 for r in reports)  # Qualidade.
        assert len(discriminations)==12 and sum(r["knn_distances"] for r in discriminations)==12288 and sum(r["gradient_terms"] for r in discriminations)==(32256000 if h else 23500800) and 2*sum(r["auc_pairs_per_evaluator"] for r in discriminations)==6144  # Avaliação.
        for r in discriminations:  # Sem meta de desempenho.
            assert all(isfinite(v) and 0<=v<=1 for method in ("knn","logistic") for v in r[method].values())  # Métricas definidas.
        replay=typed.evolve_typed(ctx,ledger[0].config)  # 80 propostas adicionais.
        assert replay.proposals==ledger[0].proposals and replay.generations==ledger[0].generations and replay.final==ledger[0].final and replay.fitness_distances==ledger[0].fitness_distances  # Replay na plataforma.
        model=baselines[-1]  # Modelo específico.
        assert len(model.profiles)==33 and sum(model.weights)==97 and (model.mean_terms,model.covariance_terms,model.factorizations)==((384,864,2) if h else (0,0,0))  # Oráculos.
        evidence.append({"kind":"metadata","recorte":d.spec.name,"fixture":"TYPED-ENG-v0.1","platform":platform.system(),"python":platform.python_version(),"reference_size":len(ctx.embeddings),"dimension":d.dimension,"population":16,"generations":4,"seeds":[17,31],"k":5,"crossover":.9,"mutation":.2,"sigma":.15 if h else 0.,"fit_seconds":ctx.fit_seconds,"baseline_fit_seconds":{m.method:m.fit_seconds for m in baselines},"profiles":len(model.profiles),"rare_profiles":sum(model.rare) if h else sum(w<6 for w in model.weights),"weight_sum":sum(model.weights),"mean_terms":model.mean_terms,"covariance_terms":model.covariance_terms,"factorizations":model.factorizations,"nominal_evolutions":len(ledger),"nominal_proposals":sum(len(r.proposals) for r in ledger),"nominal_fitness_distances":sum(r.fitness_distances for r in ledger),"nominal_baseline_attempts":sum(r.attempts for r in samples),"replay":_generation_summary(replay)})  # Agregados de ajuste.
        evidence.extend(records)  # Condições.
    assert len(evidence)==26 and len({(r["recorte"],r.get("seed"),r.get("method")) for r in evidence})==26  # Chaves únicas.
    lines=[json.dumps(r,sort_keys=True,allow_nan=False) for r in evidence]  # JSON estrito antes da emissão.
    assert all("FAKE-T-P" not in line and '"genes"' not in line and '"localizers"' not in line and '"inspection_rows"' not in line and '"parents"' not in line for line in lines)  # Nenhum dado individual.
    with capsys.disabled():  # Disponibiliza evidência no log.
        for line in lines:  # Uma linha por registro.
            print("TYPED_ENG_V01 "+line)  # Agregado artificial.
