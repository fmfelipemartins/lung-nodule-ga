"""Avaliação artificial de T3.3 e ensaio nominal pré-especificado."""  # Não consulta dados de pesquisa.
import json  # Serializa somente agregados artificiais autorizados.
import platform  # Identifica ambiente de execução.
from dataclasses import replace  # Restringe orçamento em testes.
from math import isfinite, nan  # Verifica valores numéricos.
from random import Random  # Isola sementes.
from statistics import mean  # Confere métricas analíticas.

import pytest  # Organiza casos parametrizados.

from lung_nodule_ga import geo_evaluation as ev, geo_integration as geo, integration as adapter  # Importa fronteiras novas.
from lung_nodule_ga.artificial_fidelity import discrimination_metrics  # Compartilha regra histórica.
from test_geo_integration import BUDGET, DOMAIN, _context, _reject, chain, context, law, models  # Reutiliza apenas harness fictício.


def external(seed,size=16):  # Cria amostra da lei artificial separada.
    rng = Random(seed)  # Isola RNG.
    return tuple(law(rng) for _ in range(size))  # Não materializa partição.


def test_quality_identity():  # TG11; oráculo de cópias e constantes.
    rows = ((12,60,250),(12,60,250),(13,60,251),(13,60,251),(14,60,252),(14,60,252))  # Preserva duplicatas.
    ctx = _context(rows)  # Ajusta escala artificial.
    report = ev.describe_geo(ctx,rows,budget=BUDGET)  # Compara população idêntica.
    assert report["train"]["wasserstein"]==(0.,0.,0.) and report["train"]["energy_v"]==pytest.approx(0,abs=1e-12)  # Identidade de fidelidade.
    assert report["nearest_mean"]==report["nearest_median"]==report["reverse_mean"]==0  # Cobertura perfeita.
    assert report["exact_matches"]==6 and report["exact_match_rate"]==1 and report["unique"]==3 and report["unique_fraction"]==.5  # Confere duplicatas.
    assert report["train"]["spearman"]["1-2"]=={"reference":None,"population":None}  # Constante não implica correlação zero.
    assert report["domain_violations"]==0 and report["quality_distances"]==180  # Confere contagem integral.


def test_quality_external(context,models):  # TG11; referência de comparação não muda novidade.
    population = geo.sample_geo(context,models[0],size=16,seed=8,budget=BUDGET).population  # Cópia empírica.
    plain = ev.describe_geo(context,population,budget=BUDGET)  # Avalia treino.
    extended = ev.describe_geo(context,population,comparison=external(500),budget=BUDGET)  # Avalia externa.
    for key in ("train","nearest_mean","nearest_median","reverse_mean","exact_match_rate","unique","domain_violations"):  # Confere métricas invariantes.
        assert plain[key]==extended[key]  # Não altera referência de novidade.
    assert extended["exact_match_rate"]==1 and extended["nearest_mean"]==0 and extended["comparison"]["reference_size"]==16 and extended["quality_distances"]==8192  # Confere desenho.
    invalid = ((19,60,250),)+population[1:]  # Inclui proposta finita inválida para diagnóstico.
    assert ev.describe_geo(context,invalid,budget=BUDGET)["domain_violations"]==1  # Reporta sem clipping.


def test_quality_preflight(context,monkeypatch):  # TG06/TG07; não calcula energia acima do teto.
    population = external(500)  # Cria população explícita.
    assert ev.describe_geo(context,population,comparison=external(501),budget=replace(BUDGET,quality_distances=8192))["quality_distances"]==8192  # Limite exato.
    def forbidden(*args,**kwargs):  # Detecta trabalho quadrático indevido.
        raise AssertionError("energia antes do preflight")  # Interrompe.
    monkeypatch.setattr(ev,"energy",forbidden)  # Proíbe distância quadrática.
    _reject("GEO-E004",lambda:ev.describe_geo(context,population,comparison=external(501),budget=replace(BUDGET,quality_distances=8191)))  # Falha antes de energia.
    large = _context(((12,60,250),)*8192)  # Referência grande inventada.
    _reject("GEO-E004",lambda:ev.describe_geo(large,population,budget=BUDGET))  # Não trunca.


def test_analytic_discrimination():  # TG12; oráculos de BA/AUC.
    perfect = discrimination_metrics([0,0,0],[1,1,1])  # Separação perfeita.
    assert perfect=={"balanced_accuracy":1.,"roc_auc":1.,"specificity":1.,"sensitivity":1.}  # Confere definição.
    tied = discrimination_metrics([.5,.5],[.5,.5])  # Empate.
    assert tied=={"balanced_accuracy":.5,"roc_auc":.5,"specificity":0.,"sensitivity":1.}  # Limiar positivo.
    training = (((-1,0,0),0),((1,0,0),0),((0,1,0),1))  # Três equidistantes.
    assert ev._knn(training,((0,0,0),),k=1)==pytest.approx([1/3])  # Fraciona fronteira.


def test_logistic_step():  # TG12; atualização calculável manualmente.
    training = (((0.,0.,0.),0),((2.,0.,0.),1))  # Inicialização zero.
    weights,scores = ev._logistic(training,((0.,0.,0.),),steps=1)  # Uma atualização analítica.
    assert weights==pytest.approx((0.,.015,0.,0.,.03,0.,0.,0.,0.,0.),rel=1e-12,abs=1e-12)  # Gradiente conhecido.
    assert scores==[.5]  # Intercepto zero.
    other,_ = ev._logistic(training,((5.,0.,0.),),steps=1)  # Muda exclusivamente teste.
    assert weights==other  # Não ajusta parâmetros pelo teste.


def test_discrimination_budget(context,monkeypatch):  # TG06; tetos individuais.
    inputs = tuple(external(s) for s in (100,101,102,103))  # Quatro conjuntos separados.
    exact = replace(BUDGET,knn_distances=1024,gradient_terms=128000,auc_pairs=256)  # Limites exatos.
    result = ev.evaluate_geo(context,*inputs,budget=exact)  # Executa somente orçamento nominal.
    assert (result["knn_distances"],result["gradient_terms"],result["auc_pairs_per_evaluator"])==(1024,128000,256)  # Confere contadores.
    def forbidden(*args,**kwargs):  # Detecta ajuste indevido.
        raise AssertionError("avaliação antes do preflight")  # Interrompe.
    monkeypatch.setattr(ev,"_knn",forbidden)  # Bloqueia trabalho oneroso.
    for field,value in (("knn_distances",1023),("gradient_terms",127999),("auc_pairs",255)):  # Excede cada teto em um.
        _reject("GEO-E004",lambda:ev.evaluate_geo(context,*inputs,budget=replace(exact,**{field:value})))  # Não inicia avaliação.


def test_discrimination_roles(context):  # TG12/TG14; entrada e controles explícitos.
    rt,gt,re,ge = (external(s) for s in (200,201,202,203))  # Conjuntos distintos.
    _reject("GEO-E007",lambda:ev.evaluate_geo(context,rt,gt,rt,ge,budget=BUDGET))  # Recusa mesmo objeto em treino/teste.
    invalid = ((nan,60,250),)+ge[1:]  # Entrada numérica inválida.
    _reject("GEO-E007",lambda:ev.evaluate_geo(context,rt,gt,re,invalid,budget=BUDGET))  # Recusa NaN.
    shifted = tuple((row[0]+100,row[1],row[2]) for row in ge)  # Controle exterior inventado.
    _reject("GEO-E007",lambda:ev.evaluate_geo(context,rt,gt,re,shifted,budget=BUDGET))  # Exige papel de controle.
    out = ev.evaluate_geo(context,rt,gt,re,shifted,budget=BUDGET,control="positive")  # Permite diagnóstico explícito.
    assert out["control"]=="positive"  # Não trata como população plausível.


def test_nominal_study(context,models,monkeypatch,capsys):  # TG15; quatro evoluções + replay de 80 propostas.
    def forbidden(*args,**kwargs):  # Proíbe reajuste depois do contexto.
        raise AssertionError("escala reajustada")  # Interrompe.
    monkeypatch.setattr(adapter,"fit_transform",forbidden)  # Mantém ajuste único.
    reports,discriminations,ledger,samples = [],[],[],[]  # Retém resultados completos em memória.
    evidence = []  # Retém somente agregados explicitamente selecionados.
    methods = ("nsga2","empirical","independent_marginals","gaussian","gmm_diagonal")  # Ordem pré-especificada.
    def population_summary(result):  # Extrai apenas contadores e tempos, sem genes ou parâmetros.
        if isinstance(result,geo.GeoEvolutionResult):  # Distingue evolução de amostragem.
            return {"proposals":len(result.proposals),"evaluated":result.evaluated,"rejected":result.rejected,"fitness_distances":result.fitness_distances,"dominance_pairs_bound":result.dominance_pairs_bound,"seconds":result.evolution_seconds}  # Sem genealogia bruta.
        return {"attempts":result.attempts,"accepted":result.accepted,"rejected":result.rejected,"seconds":result.sampling_seconds}  # Sem população bruta.
    sampling = replace(BUDGET,sampling_attempts=1600)  # Orçamento por população paramétrica.
    def population(seed,j):  # Gera método e papel explícitos.
        if j==0:  # Executa NSGA-II puro.
            result = geo.evolve_geo(context,geo.GeoConfig(16,4,seed,5,.9,1/3,.15))  # 80 propostas por evolução.
            ledger.append(result)  # Guarda evidência integral.
            return tuple(p.genes for p in result.final)  # População final completa.
        result = geo.sample_geo(context,models[j-1],size=16,seed=seed,budget=sampling)  # Baseline com RNG próprio.
        samples.append(result)  # Guarda contadores.
        return result.population  # Retorna integral.
    for s in (17,31):  # Seeds pré-especificadas.
        rt,re = external(300000+s),external(400000+s)  # Referências externas.
        for j in range(5):  # Cinco métodos na ordem acordada.
            ge,gt = population(100000+100*s+j,j),population(200000+100*s+j,j)  # Papéis distintos.
            assert len(ge)==len(gt)==16 and all(DOMAIN.contains(r) for r in ge+gt)  # Emissão estrutural.
            reports.append(ev.describe_geo(context,ge,comparison=re,budget=BUDGET))  # Qualidade completa.
            discriminations.append(ev.evaluate_geo(context,rt,gt,re,ge,budget=BUDGET))  # Não realimenta fitness.
            results = ledger[-2:] if j==0 else samples[-2:]  # Recupera os dois papéis sem nova execução.
            q = reports[-1]  # Recupera relatório de qualidade.
            d = discriminations[-1]  # Recupera discriminação.
            quality = {key:q[key] for key in ("population_size","train","comparison","nearest_mean","nearest_median","reverse_mean","exact_matches","exact_match_rate","unique","unique_fraction","population_quantiles_z","domain_violations","quality_distances","evaluation_seconds")}  # Lista positiva de agregados.
            evidence.append({"seed":s,"method":methods[j],"test_generation":population_summary(results[0]),"train_generation":population_summary(results[1]),"quality":quality,"discrimination":d})  # Preserva condição completa.
        nt,ne = external(500000+s),external(600000+s)  # Controle negativo.
        discriminations.append(ev.evaluate_geo(context,rt,nt,re,ne,budget=BUDGET,control="negative"))  # Mesma lei.
        evidence.append({"seed":s,"method":"negative_control","discrimination":discriminations[-1]})  # Registra controle sem amostras.
        offset = 8*context.transform.widths[0]  # Deslocamento candidato em bruto.
        pt = tuple((r[0]+offset,r[1],r[2]) for r in nt)  # Controle positivo de treino.
        pe = tuple((r[0]+offset,r[1],r[2]) for r in ne)  # Controle positivo de teste.
        discriminations.append(ev.evaluate_geo(context,rt,pt,re,pe,budget=BUDGET,control="positive"))  # Diagnóstico explícito.
        evidence.append({"seed":s,"method":"positive_control","discrimination":discriminations[-1]})  # Registra controle sem amostras.
    assert len(ledger)==4 and sum(len(x.proposals) for x in ledger)==320 and sum(x.fitness_distances for x in ledger)<=20480  # Orçamento evolutivo nominal.
    assert len(samples)==16 and sum(x.accepted for x in samples)==256 and all(x.accepted+x.rejected==x.attempts for x in samples)  # Contadores completos.
    parametric = [x for x in samples if x.method in ("gaussian","gmm_diagonal")]  # Seleciona modelos apenas para auditoria de custo.
    assert len(parametric)==8 and sum(x.attempts for x in parametric)<=12800  # Orçamento paramétrico.
    assert len(reports)==10 and sum(r["quality_distances"] for r in reports)==81920 and all(r["population_size"]==16 and r["domain_violations"]==0 for r in reports)  # Qualidade de todos os métodos.
    assert len(discriminations)==14 and sum(r["knn_distances"] for r in discriminations)==14336 and sum(r["gradient_terms"] for r in discriminations)==1792000 and 2*sum(r["auc_pairs_per_evaluator"] for r in discriminations)==7168  # Contabilidade de avaliação.
    for report in discriminations:  # Verifica ambos avaliadores sem meta de desempenho.
        for method in ("knn","logistic"):  # Mantém todos os resultados.
            assert all(isfinite(x) and 0<=x<=1 for x in report[method].values())  # Métricas definidas.
    repeated = geo.evolve_geo(context,ledger[0].config)  # Replay explícito: +80 propostas.
    assert repeated.proposals==ledger[0].proposals and repeated.generations==ledger[0].generations and repeated.final==ledger[0].final and repeated.fitness_distances==ledger[0].fitness_distances  # Exclui tempos.
    assert len(evidence)==14 and len({(x["seed"],x["method"]) for x in evidence})==14  # Cada condição registrada uma vez.
    metadata = {"fixture":"RGEO-ENG-v0.1","platform":platform.system(),"python":platform.python_version(),"reference_size":len(context.reference_z),"fit_seconds":context.fit_seconds,"baseline_fit_seconds":{m.method:m.fit_seconds for m in models},"gmm_log_likelihood":models[3].model.log_likelihood,"nominal_evolutions":len(ledger),"nominal_proposals":sum(len(x.proposals) for x in ledger),"nominal_fitness_distances":sum(x.fitness_distances for x in ledger),"parametric_attempts":sum(x.attempts for x in parametric),"replay":population_summary(repeated)}  # Somente agregados e identificação do ambiente.
    # Serialização estrita antes de emitir, para não apresentar sucesso parcial se houver valor não finito.
    lines = [json.dumps({"kind":"metadata",**metadata},sort_keys=True,allow_nan=False)]  # Exige JSON válido.
    lines.extend(json.dumps({"kind":"condition",**record},sort_keys=True,allow_nan=False) for record in evidence)  # Serializa as 14 condições.
    assert all("FAKE-P" not in line and '"genes"' not in line and '"localizers"' not in line and '"inspection_rows"' not in line for line in lines)  # Não expõe conteúdo de origem.
    with capsys.disabled():  # Disponibiliza evidência sanitizada no log de CI sem arquivos novos.
        for line in lines:  # Uma linha por condição ou metadado.
            print("RGEO_ENG_V01 "+line)  # Emite diagnóstico de engenharia, não resultado científico.


def test_quality_nontrivial():  # AT03/TG11; oráculo de distâncias e energia V.
    ctx = _context(((12,60,250),)*3+((14,60,250),)*3)  # Escala: centro 13, IQR 2.
    report = ev.describe_geo(ctx,((13,60,250),(14,60,250)),budget=BUDGET)  # População em z: 0 e .5 no primeiro eixo.
    assert report["train"]["wasserstein"]==pytest.approx((.25,0.,0.))  # W1 por eixo.
    assert report["train"]["energy_v"]==pytest.approx(.25,rel=1e-12,abs=1e-12)  # 2*.5-.5-.25.
    assert report["nearest_mean"]==report["nearest_median"]==report["reverse_mean"]==.25  # Distâncias analíticas.
    assert report["exact_matches"]==1 and report["exact_match_rate"]==.5 and report["unique"]==2  # Coincidências exatas.


@pytest.mark.parametrize("delta,allowed",[(5e-14,True),(1e-3,False)])  # AT03/TG11; arredondamento e discrepância substancial.
def test_energy_roundoff(monkeypatch,delta,allowed):  # Exercita a regra histórica sem alterar a métrica.
    from lung_nodule_ga import artificial  # Acessa somente primitiva de energia.
    ctx = _context(((12,60,250),)*6)  # Referência analítica.
    distances = iter([1.-delta]*12+[1.]*40)  # 6*2 cruzadas e 36+4 internas.
    monkeypatch.setattr(artificial,"dist",lambda *args:next(distances))  # Injeta termos, não altera fórmula.
    if allowed:  # Pequeno negativo deve ser preservado.
        report = ev.describe_geo(ctx,((12,60,250),(12,60,250)),budget=BUDGET)  # Avalia população inventada.
        assert report["train"]["energy_v"]<0 and report["train"]["energy_negative_roundoff"] is True  # Sem clipping.
        assert report["train"]["energy_v"]==pytest.approx(-2*delta,abs=1e-15)  # Magnitude esperada.
    else:  # Discrepância substancial deve abortar.
        _reject("GEO-E007",lambda:ev.describe_geo(ctx,((12,60,250),(12,60,250)),budget=BUDGET))  # Sem saída parcial.


def test_logistic_separable():  # AT03/TG12; oráculo analítico, não limiar de geradores.
    training = (((-1.,0.,0.),0),)*3+(((1.,0.,0.),1),)*3  # Classes separáveis simétricas.
    weights,scores = ev._logistic(training,((-1.,0.,0.),(1.,0.,0.)))  # 400 passos fixos.
    assert weights[1]>0 and scores[0]<.5<scores[1]  # Orientação correta.
    assert discrimination_metrics(scores[:1],scores[1:])["balanced_accuracy"]==1.  # Classificação perfeita.
    assert discrimination_metrics(scores[:1],scores[1:])["roc_auc"]==1.  # Ordenação perfeita.


def test_evaluation_protection(context,monkeypatch,capsys):  # AT02/TG03/TG14; sem ajuste ou saída.
    def forbidden(*args,**kwargs):  # Interrompe qualquer reajuste.
        raise AssertionError("ajuste proibido")  # Não divulga entrada.
    monkeypatch.setattr(adapter,"fit_transform",forbidden)  # Proíbe reajuste em toda avaliação.
    inputs = tuple(external(s) for s in (100,101,102,103))  # Quatro conjuntos artificiais.
    ev.describe_geo(context,inputs[0],budget=BUDGET)  # Exercita qualidade.
    ev.evaluate_geo(context,*inputs,budget=BUDGET)  # Exercita discriminação.
    _reject("GEO-E007",lambda:ev.describe_geo(context,((nan,60,250),),budget=BUDGET))  # Falha sanitizada.
    captured = capsys.readouterr()  # Captura ambos os canais.
    assert captured.out==captured.err==""  # Sem exposição na API.
