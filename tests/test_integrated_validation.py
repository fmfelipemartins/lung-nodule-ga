"""Validação transversal artificial, nominal e escala pré-especificadas."""  # Sem CSV real.
import csv  # Somente fixture.
import json  # Contratos e agregados.
import platform  # Ambiente.
import random  # RNG global.
import subprocess  # Identifica HEAD no harness, não na fachada.
from copy import deepcopy  # Injeções.
from dataclasses import replace  # Configurações leves.
from itertools import combinations  # Pares de papéis.
from math import inf,nan  # Não finitude.
from random import Random  # RNG local.
from time import perf_counter  # Custo da cadeia.

import pytest  # Testes.
from lung_nodule_ga import integrated_validation as iv, integrated_persistence as ip  # Fronteiras.
from lung_nodule_ga import integration as adapter, geo_integration as geo, typed_integration as typed  # Motores.
from lung_nodule_ga import geo_evaluation as ge, typed_evaluation as te, split as splitting  # Avaliação e seleção.
from lung_nodule_ga.curation import curate_records  # Curadoria fictícia.
from lung_nodule_ga.expansion import expand_records  # Expansão fictícia.
from lung_nodule_ga.loader import load_records  # Ingestão fictícia.
from lung_nodule_ga.provenance import read_schema  # Contrato.
from test_typed_integration import DOCS,FIELDS,law,external,_chain,SEM,MIX  # Reusa lei aprovada intacta.
from test_integrated_persistence import exercise_persistence  # Usa relatório já calculado.

GEO=geo.GeoDomain((6,30,120),(18,90,380))  # Mesmo domínio artificial.
DOMAINS=(GEO,SEM,MIX)  # Ordem.
BUDGETS=tuple(iv.IntegratedBudget(replace(cls(),sampling_attempts=1600),iv.TOTALS) for cls in (geo.GeoBudget,typed.TypedBudget,typed.TypedBudget))  # Limites.
PLANS=tuple(iv.IntegratedPlan(r,iv.METHODS[i],(17,31),16,4,5,.9,1/3 if i==0 else .2,0. if i==1 else .15,BUDGETS[i],iv.FIXTURE,"P0") for i,r in enumerate(iv.RECORTES))  # Nominal.


def _scale_chain(tmp_path,m):  # Mesma lei, origem nova por tamanho.
    schema=read_schema(DOCS/"schema.json")  # Contrato.
    representation=json.loads((DOCS/"representacao_candidata.json").read_text(encoding="utf-8"))  # Representação.
    rng=Random(701)  # Origem independente.
    path=tmp_path/f"fake_scale_{m}.csv"  # Temporário.
    start=perf_counter()  # Mede cadeia.
    with path.open("x",encoding="utf-8",newline="") as stream:  # Exclusivo.
        writer=csv.DictWriter(stream,fieldnames=[*schema["identifiers"],*schema["annotation_fields"]],lineterminator="\n")  # Cabeçalho.
        writer.writeheader()  # Escreve.
        for p in range(1,m+1):  # m pacientes, 2m anotações.
            row=dict(zip(schema["identifiers"],(f"FAKE-T-P{p:03d}","FAKE-T-STUDY","FAKE-T-SERIES","FAKE-T-NODULE"),strict=True))  # Identificadores inventados.
            pair=tuple(law(p,a,rng) for a in (0,1))  # Lei inalterada.
            for field,spec in schema["annotation_fields"].items():  # Campos.
                values=[r[FIELDS.index(field)] for r in pair] if field in FIELDS else [[1,2,3],[1,2,3]] if spec["type"]=="vector3" else [1,1]  # Metadados.
                row[field]=repr(values)  # Listas.
            writer.writerow(row)  # Fictício.
    curated=curate_records(expand_records(load_records(path,schema),schema),schema)  # Fundação.
    split=splitting.split_records(curated,schema,splitting.SplitConfig(712,(2,1,1)))  # Atribuições.
    view,receipt=splitting.prepare_partition(curated,split,schema,"train")  # Só treino.
    _audit_groups(split,m)  # Sem materializar outras partições.
    assert len(view.records)==m  # Oráculo.
    return view,receipt,schema,representation,perf_counter()-start  # Contexto de entrada e tempo.


def _audit_groups(split,m):  # Oráculo por grupo, sem materialização.
    report=split.report  # Resumo.
    assert report.patient_count==m and report.sample_count==2*m and report.complete_coverage  # Origem.
    assert not any(report.patient_overlap_counts.values()) and not any(report.source_overlap_counts.values()) and not any(report.sample_overlap_counts.values())  # Disjunção.
    assert not report.independent_observations_assumed and not report.access_control_enforced  # Limites.
    assert report.partitions["train"].patient_count==m//2 and report.partitions["train"].sample_count==m  # Cota.
    if m==64:  # Nominal.
        assert tuple(report.partitions[k].patient_count for k in ("train","validation","holdout"))==(32,16,16)  # Cotas.
        assert tuple(report.partitions[k].sample_count for k in ("train","validation","holdout"))==(64,32,32)  # Anotações.
    assert not split.manifest.semantic_alignment_confirmed and not split.manifest.geometry_units_confirmed  # Flags.


@pytest.fixture(scope="module")  # Origem de unitários, separada do estudo.
def chain(tmp_path_factory):  # Reusa harness.
    return _chain(tmp_path_factory.mktemp("integrated_unit"))  # Fictícia.


def prepare(chain,i,budget=None):  # Helper.
    return iv.prepare_integrated(*chain[2:],recorte=iv.RECORTES[i],domain=DOMAINS[i],budget=BUDGETS[i] if budget is None else budget)  # Fachada.


@pytest.fixture(scope="module",params=range(3),ids=["GEO","SEM","MIX"])  # Contextos leves.
def context(chain,request):  # Três recortes.
    return prepare(chain,request.param)[0]  # Não reajusta nos consumidores.


def reject(code,call):  # Oráculo de erro.
    with pytest.raises(iv.IntegratedError) as err:  # Controlado.
        call()  # Operação.
    assert err.value.code==str(err.value)==code and err.value.__cause__ is None  # Sanitização.


def no_time(value):  # Retira somente tempos.
    if type(value) is dict:  # Agregado.
        return {k:no_time(v) for k,v in value.items() if not k.endswith("seconds")}  # Não muda métricas.
    return value  # Demais.


def test_projection(chain):  # TI02/04.
    _audit_groups(chain[1],64)  # Cotas.
    contexts,evidence=zip(*(prepare(chain,i) for i in range(3)),strict=True)  # Três contextos.
    g,s,m=(c.native.reference.inspection_rows for c in contexts)  # Genes.
    assert g==tuple(row[:3] for row in m) and s==tuple(row[3:] for row in m) and len(m)==64  # Projeções.
    assert evidence[0].localizers==evidence[1].localizers==evidence[2].localizers  # Vínculo separado.
    assert all(e.partition=="train" and not e.semantic_alignment_confirmed and not e.geometry_units_confirmed and not e.real_data_authorized and not e.access_control_enforced for e in evidence)  # Limites.
    assert contexts[0].native.transform.centers==contexts[2].native.transform.centers and contexts[0].native.transform.widths==contexts[2].native.transform.widths  # Escala comum.
    assert contexts[1].native.reference_z==s  # Identidade.


def test_unknown(chain,tmp_path):  # TI03; código 5 preservado.
    patient=chain[2].records[0]["Patient ID"]  # Identidade fictícia de treino.
    unknown=_chain(tmp_path,unknown=patient)  # Origem independente.
    g,e=prepare(unknown,0)  # Campo excluído.
    assert len(g.native.reference.inspection_rows)==64 and e.diagnostics  # Diagnóstico preservado.
    for i in (1,2):  # Recortes afetados.
        reject("TYP-E002",lambda:prepare(unknown,i))  # Bloqueio.
    assert any(row["Nodule Internal Structure"]==5 for row in unknown[2].records)  # Sem correção.


def test_partition_preflight(chain,monkeypatch):  # TI08/09.
    def forbidden(*args,**kwargs):  # Sem projeção.
        raise AssertionError("preparo indevido")  # Espião.
    monkeypatch.setattr(geo,"prepare_geo",forbidden)  # GEO.
    monkeypatch.setattr(typed,"prepare_typed",forbidden)  # Tipado.
    for i,r in enumerate(iv.RECORTES):  # Recortes.
        for label in ("validation","holdout","unknown"):  # Sentinelas, sem materialização.
            reject("INT-E002",lambda:iv.prepare_integrated(replace(chain[2],partition=label),*chain[3:],recorte=r,domain=DOMAINS[i],budget=BUDGETS[i]))  # Antes do motor.
        oversized=replace(chain[2],records=[None]*8193)  # Posições inertes.
        reject("INT-E003",lambda:iv.prepare_integrated(oversized,None,None,None,recorte=r,domain=DOMAINS[i],budget=BUDGETS[i]))  # Recusa cedo.


def test_dispatch_and_equivalence(context,monkeypatch):  # TI05/06/09, reserva unitária.
    i=iv.index(context.recorte)  # Despacho.
    native=context.native  # Contexto.
    module=geo if i==0 else typed  # Motor.
    evaluator=ge if i==0 else te  # Avaliação.
    budget=replace(context.budget,per_call=replace(context.budget.per_call,sampling_attempts=128))  # Teto leve.
    state=random.getstate()  # RNG global.
    def forbidden(*args,**kwargs):  # Não reajusta escala nem materializa origem.
        raise AssertionError("acesso indevido")  # Falha.
    monkeypatch.setattr(adapter,"fit_transform",forbidden)  # Escala.
    monkeypatch.setattr(splitting,"prepare_partition",forbidden)  # Seleção.
    monkeypatch.setattr(splitting,"select_partition",forbidden)  # Seleção integral.
    monkeypatch.setattr("builtins.open",forbidden)  # I/O instrumentado.
    fit=module.fit_geo_baselines if i==0 else module.fit_typed_baselines  # Direto.
    models=iv.fit_integrated(context,budget=budget)  # Fachada.
    direct=fit(native)  # Ajuste comparativo, contabilizado.
    assert tuple(x.method for x in models)==tuple(x.method for x in direct)==iv.METHODS[i][1:]  # Todos.
    cfg=iv.config_for(context.recorte,4,1,17)  # N4/G1.
    pop,result=iv.generate_integrated(context,"nsga2",config=cfg,model=None,budget=budget)  # Fachada.
    old=(geo.evolve_geo if i==0 else typed.evolve_typed)(native,cfg)  # Direto.
    assert (result.proposals,result.generations,result.final,result.fitness_distances)==(old.proposals,old.generations,old.final,old.fitness_distances)  # Matemática e genealogia.
    assert pop==tuple(x.genes for x in old.final)  # Ordem.
    for model,other in zip(models,direct,strict=True):  # Todos os baselines.
        output,res=iv.generate_integrated(context,model.method,config=cfg,model=model,budget=budget)  # Fachada.
        canonical=(geo.sample_geo if i==0 else typed.sample_typed)(native,other,size=4,seed=17,budget=budget.per_call)  # Direto.
        assert output==canonical.population and no_time(iv.generation_summary(res))==no_time(iv.generation_summary(canonical))  # Sem mudança.
    reject("INT-E001",lambda:iv.generate_integrated(context,"other",config=cfg,model=None,budget=budget))  # Enum.
    reject("INT-E002",lambda:iv.generate_integrated(context,"empirical",config=cfg,model=replace(models[0],context=replace(native)),budget=budget))  # Vínculo.
    for name in (("evolve_geo","sample_geo","fit_geo_baselines") if i==0 else ("evolve_typed","sample_typed","fit_typed_baselines")):  # Avaliação não realimenta.
        monkeypatch.setattr(module,name,forbidden)  # Bloqueia gerador e ajuste.
    r=iv.project(context.recorte,external(101,4))  # Externa.
    quality=iv.describe_integrated(context,pop,comparison=r,budget=budget)  # Fachada.
    oldq=(ge.describe_geo if i==0 else te.describe_typed)(native,pop,comparison=r,budget=budget.per_call)  # Direto.
    assert no_time(quality)==no_time(oldq)  # Identidade.
    roles=tuple(iv.project(context.recorte,external(seed,4)) for seed in (100,101,102,103))  # Papéis.
    d=iv.evaluate_integrated(context,*roles,control=None,budget=budget)  # Fachada.
    oldd=(ge.evaluate_geo if i==0 else te.evaluate_typed)(native,*roles,control=None,budget=budget.per_call)  # Direto.
    assert no_time(d)==no_time(oldd) and random.getstate()==state  # RNG.
    assert "FAKE" not in repr(context) and "genes=" not in repr(result)  # Proteção.


@pytest.mark.parametrize("pair",tuple(combinations(range(4),2)))  # TI07: 18 casos.
def test_aliases(context,pair,monkeypatch):  # Todos os seis pares.
    roles=[iv.project(context.recorte,external(seed,4)) for seed in (100,101,102,103)]  # Objetos.
    roles[pair[1]]=roles[pair[0]]  # Alias.
    def forbidden(*args,**kwargs):  # Não avalia.
        raise AssertionError("alias avaliado")  # Falha.
    monkeypatch.setattr(ge,"evaluate_geo",forbidden)  # GEO.
    monkeypatch.setattr(te,"evaluate_typed",forbidden)  # Tipado.
    reject("INT-E005",lambda:iv.evaluate_integrated(context,*roles,control=None,budget=context.budget))  # Recusa.


def test_equal_values(context):  # TI07.
    rows=iv.project(context.recorte,external(100,4))  # Lei.
    roles=tuple(tuple(r for r in rows) for _ in range(4))  # Objetos distintos, valores iguais.
    d=iv.evaluate_integrated(context,*roles,control=None,budget=context.budget)  # Avalia.
    assert all(d[k]["balanced_accuracy"]==d[k]["roc_auc"]==.5 for k in ("knn","logistic"))  # Oráculo.


@pytest.mark.parametrize("bad",[nan,inf,-inf])  # TI07.
def test_nonfinite(context,bad,monkeypatch):  # Todas as fronteiras.
    roles=[iv.project(context.recorte,external(seed,4)) for seed in (100,101,102,103)]  # Papéis.
    def forbidden(*args,**kwargs):  # Não avalia.
        raise AssertionError("entrada inválida avaliada")  # Falha.
    monkeypatch.setattr(ge,"evaluate_geo",forbidden)  # GEO.
    monkeypatch.setattr(te,"evaluate_typed",forbidden)  # Tipado.
    for p in range(4):  # Cada papel.
        args=roles.copy()  # Cópia.
        args[p]=((bad,)+args[p][0][1:],)+args[p][1:]  # Injeta.
        reject("INT-E005",lambda:iv.evaluate_integrated(context,*args,control=None,budget=context.budget))  # Recusa.
    reject("INT-E005",lambda:iv.evaluate_integrated(context,roles[0],roles[1][:-1],roles[2],roles[3],control=None,budget=context.budget))  # Desequilíbrio.


def test_control_domain(context,monkeypatch):  # TI07.
    roles=[iv.project(context.recorte,external(seed,4)) for seed in (100,101,102,103)]  # Papéis.
    if context.recorte=="R-GEO":  # Exceção positiva.
        for p in (1,3):  # Classe gerada.
            roles[p]=tuple((100.,)+row[1:] for row in roles[p])  # Fora.
        d=iv.evaluate_integrated(context,*roles,control="positive",budget=context.budget)  # Permitido explicitamente.
        assert d["control"]=="positive"  # Papel.
        reject("INT-E005",lambda:iv.evaluate_integrated(context,*roles,control=None,budget=context.budget))  # Sem exceção.
        roles[0]=tuple((100.,)+row[1:] for row in roles[0])  # Referência inválida.
    else:  # Tipado.
        roles[1]=tuple(row[:-2]+(5,1) for row in roles[1])  # Código desconhecido.
    reject("INT-E005",lambda:iv.evaluate_integrated(context,*roles,control="positive",budget=context.budget))  # Não contorna.


def test_effective_budget(context,monkeypatch):  # TI08.
    rows=iv.project(context.recorte,external(100,4))  # População.
    roles=tuple(iv.project(context.recorte,external(seed,4)) for seed in (100,101,102,103))  # Papéis.
    def forbidden(*args,**kwargs):  # Não inspeciona.
        raise AssertionError("trabalho antes de recusa")  # Falha.
    monkeypatch.setattr(adapter.TrainingReference,"generator_rows",forbidden)  # Inspeção.
    smaller=replace(context.budget,per_call=replace(context.budget.per_call,reference=63))  # Teto insuficiente.
    for budget in (None,smaller):  # Recusa.
        reject("INT-E003",lambda:iv.fit_integrated(context,budget=budget))  # Fit.
        reject("INT-E003",lambda:iv.generate_integrated(context,"nsga2",config=iv.config_for(context.recorte,4,1,17),model=None,budget=budget))  # Evolução.
        reject("INT-E003",lambda:iv.describe_integrated(context,rows,comparison=None,budget=budget))  # Qualidade.
        reject("INT-E003",lambda:iv.evaluate_integrated(context,*roles,control=None,budget=budget))  # Avaliação.
    low=replace(context.budget,per_call=replace(context.budget.per_call,quality_distances=1,gradient_terms=1,fitness_distances=1))  # Limites de operações.
    reject("INT-E003",lambda:iv.describe_integrated(context,rows,comparison=None,budget=low))  # Preflight.
    reject("INT-E003",lambda:iv.evaluate_integrated(context,*roles,control=None,budget=low))  # Preflight.
    reject("INT-E003",lambda:iv.generate_integrated(context,"nsga2",config=iv.config_for(context.recorte,4,1,17),model=None,budget=low))  # Preflight.


def test_study_budget(chain,monkeypatch):  # TI08; agenda total antes de qualquer preparo.
    low=replace(BUDGETS[0],aggregate=tuple((k,v-1 if k=="proposals" else v) for k,v in iv.TOTALS))  # Um abaixo.
    plans=(replace(PLANS[0],budget=low),)+PLANS[1:]  # Candidato.
    def forbidden(*args,**kwargs):  # Não prepara.
        raise AssertionError("agenda excedente executada")  # Falha.
    monkeypatch.setattr(iv,"prepare_integrated",forbidden)  # Espião.
    ext={base+s:external(base+s) for base in (300000,400000,500000,600000) for s in (17,31)}  # Entradas.
    reject("INT-E003",lambda:iv.run_integrated(*chain[2:],plans=plans,domains=DOMAINS,external=ext))  # Recusa.


def test_scale_oracles():  # TI11/12; contagem sem trabalho.
    for i,r in enumerate(iv.RECORTES):  # Recortes.
        b=BUDGETS[i].per_call  # Limites.
        assert iv.quality_counts(r,64,16,16,b)[0]==(9216 if i==2 else 8192)  # Nominal.
        for m in (4096,8192):  # Recusa.
            reject("INT-E003",lambda:iv.quality_counts(r,m,16,0,b))  # Sem distâncias.
        if i:  # Fronteira logística.
            n=24 if i==1 else 17  # Maior admissível.
            assert iv.discrimination_counts(r,n,n,b)[1]==800*n*iv.FEATURES[i]  # Admissível.
            reject("INT-E003",lambda:iv.discrimination_counts(r,n+1,n+1,b))  # Um acima.
        else:  # GEO.
            assert iv.discrimination_counts(r,250,250,b)[1]==2000000  # Teto.
            reject("INT-E003",lambda:iv.discrimination_counts(r,251,251,b))  # Um acima.
    assert sum(2*iv.quality_counts("R-GEO",m,N,0,BUDGETS[0].per_call)[0]+iv.quality_counts("R-MIX",m,N,0,BUDGETS[2].per_call)[0] for j,(m,N,G) in enumerate(iv.B_CASES[:6]) if j!=3)==4091904  # Total.


def test_origin_isolation(chain):  # TI04/09; cópia independente.
    copied=deepcopy(chain[2])  # Seleção fictícia.
    c,_=iv.prepare_integrated(copied,*chain[3:],recorte="R-MIX",domain=MIX,budget=BUDGETS[2])  # Prepara.
    old=c.native.reference.inspection_rows  # Imutável.
    copied.records[0]["Nodule Diameter"]=17.  # Muda origem depois.
    assert c.native.reference.inspection_rows==old and c.native.reference.inspection_rows[0][0]!=17.  # Invariante.
    cfg=iv.config_for("R-MIX",4,0,17)  # Leve.
    p1,r1=iv.generate_integrated(c,"nsga2",config=cfg,model=None,budget=c.budget)  # Após mutação.
    original,_=prepare(chain,2)  # Referência original.
    p2,r2=iv.generate_integrated(original,"nsga2",config=cfg,model=None,budget=original.budget)  # Controle.
    assert p1==p2 and r1.proposals==r2.proposals  # Isolamento.


def _assert_evidence_rejections(nominal,scale):  # TI18.
    condition=next(i for i,r in enumerate(nominal) if r["kind"]=="condition")  # Braço GEO.
    for path,value in ((("unexpected",),1),(("quality","population_size"),True),(("quality","train","wasserstein"),[0.,0.]),(("quality","train","spearman","extra"),{}),(("quality","exact_match_rate"),2.),(("test_generation","fitness_distances"),1),(("discrimination","knn","roc_auc"),nan)):  # Adulterações.
        records=deepcopy(nominal)  # Agregados.
        obj=records[condition]  # Registro.
        for key in path[:-1]:  # Desce.
            obj=obj[key]  # Caminho.
        obj[path[-1]]=value  # Injeta.
        reject("INT-E008",lambda:iv.validate_nominal(records))  # Recusa.
    records=deepcopy(nominal)  # Ausente.
    del records[condition]["quality"]["train"]["wasserstein"]  # Remove.
    reject("INT-E008",lambda:iv.validate_nominal(records))  # Recusa.
    reject("INT-E008",lambda:iv.validate_nominal(nominal[:-1]+[nominal[-2]]))  # Duplicata.
    records=deepcopy(scale)  # Recusa adulterada.
    row=next(r for r in records if r["kind"]=="reference" and r["id"]=="B07")  # Prevista.
    row["quality_status"]="executed"  # Não ocorreu.
    reject("INT-E008",lambda:iv.validate_scale(records))  # Recusa.
    reject("INT-E008",lambda:iv.validate_scale(scale[:-1]+[scale[-2]]))  # Duplicata.


def _full_integrated_study(tmp_path,monkeypatch,capsys):  # TI10/11/12/16/17/18; uma passagem.
    chain=_chain(tmp_path,name="nominal")  # Origem nominal aprovada.
    _audit_groups(chain[1],64)  # Cotas.
    ext={base+s:external(base+s) for base in (300000,400000,500000,600000) for s in (17,31)}  # Lei externa.
    original_fit=adapter.fit_transform  # Espião de ajuste.
    fits=[]  # Contagem.
    def fit(reference):  # Instrumenta sem alterar aritmética.
        fits.append(reference.spec.name)  # Recorte.
        return original_fit(reference)  # Legado.
    monkeypatch.setattr(adapter,"fit_transform",fit)  # Um por contexto.
    nominal,contexts=iv.run_integrated(*chain[2:],plans=PLANS,domains=DOMAINS,external=ext)  # 12 evoluções + 3 replays.
    assert fits==list(iv.RECORTES)  # Ajustes únicos.
    assert len(contexts)==3  # Contextos.
    iv.validate_nominal(nominal)  # Esquema.
    scale_chains={m:_scale_chain(tmp_path,m) for m in (64,256,1024,2048,4096,8192)}  # Uma cadeia por tamanho.
    scale_external={8000000+100*n+t:external(8000000+100*n+t,n) for n in iv.D_SIZES for t in range(4)}  # Papéis.
    scale_external.update({7000700:external(7000700),7000800:external(7000800)})  # Populações de recusa inventadas.
    oversized=replace(chain[2],records=[None]*8193)  # Sentinela.
    scale=iv.run_scale(scale_chains,domains=DOMAINS,budgets=BUDGETS,external=scale_external,oversized=oversized)  # 18 evoluções.
    assert fits==list(iv.RECORTES)+[r for r in iv.RECORTES for _ in range(6)]  # 21 ajustes.
    iv.validate_scale(scale)  # Agenda.
    _assert_evidence_rejections(nominal,scale)  # Esquemas adversos.
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=DOCS.parents[1],text=True).strip()  # Identidade declarada, sem dados.
    environment={"platform":platform.system(),"python":platform.python_version(),"pytest":pytest.__version__}  # Diagnósticos.
    report=ip.build_report(nominal,scale,source_commit=commit,environment=environment)  # Sem I/O.
    assert report["resources"]["observed"]["evolutions"]==33 and report["resources"]["observed"]["proposals"]==2016  # Contadores.
    exercise_persistence(report,tmp_path,commit,monkeypatch)  # Uma persistência do estudo e cópias adversariais.
    lines=[("INTEGRATION_ENG_V01 ",r) for r in nominal]+[("INTEGRATION_SCALE_V01 ",r) for r in scale]  # 86 registros.
    encoded=[marker+json.dumps(r,sort_keys=True,allow_nan=False) for marker,r in lines]  # Serializa antes de emitir.
    assert len(encoded)==86 and all("FAKE-T-P" not in line and '"genes"' not in line and '"localizers"' not in line and '"parents"' not in line and '"permutations"' not in line for line in encoded)  # Sanitizado.
    with capsys.disabled():  # Evidência explícita.
        for line in encoded:  # Após validação/persistência.
            print(line)  # Somente agregados.


def test_full_integrated_study(tmp_path,monkeypatch,capsys):  # Uma passagem, sem retry.
    try:  # Falha explícita.
        _full_integrated_study(tmp_path,monkeypatch,capsys)  # Agenda.
    except Exception:  # Nenhum sucesso parcial.
        with capsys.disabled():  # Marcador sanitizado de falha.
            print('INTEGRATION_FAILURE_V01 {"code":"INT-E004","status":"failed"}')  # Sem valores.
        raise  # Preserva falha pytest.


def test_duplicates_and_types(context):  # TI03; multiplicidade e tipos na fachada.
    row=context.native.reference.inspection_rows[0]  # Inventado.
    population=(row,)*4  # Cópias permitidas.
    q=iv.describe_integrated(context,population,comparison=None,budget=context.budget)  # Integral.
    assert q["population_size"]==4 and q["exact_matches"]==4 and q["unique"]==1  # Não deduplica.
    bad=((True,)+row[1:],)*4  # Bool não é gene.
    reject("INT-E005",lambda:iv.describe_integrated(context,bad,comparison=None,budget=context.budget))  # Tipo.
    if context.recorte!="R-GEO":  # Nominais opacos.
        from math import dist  # Norma no embedding.
        a=row[:-1]+(1,)  # Categoria.
        b=row[:-1]+(2,)  # Distinta.
        c=row[:-1]+(6,)  # Distinta, sem magnitude.
        assert dist(context.native.domain.embed(a),context.native.domain.embed(b))==pytest.approx(dist(context.native.domain.embed(a),context.native.domain.embed(c)))  # Nominal.


def test_metadata_invariance(chain,tmp_path):  # TI04/09; excluídos não alteram genes.
    altered=_chain(tmp_path,name="metadata",metadata=True)  # Origem fictícia.
    for i in range(3):  # Recortes.
        original,_=prepare(chain,i)  # Contexto.
        changed,_=prepare(altered,i)  # Contexto.
        assert original.native.reference==changed.native.reference and original.native.transform==changed.native.transform  # Metadados fora de ajuste.
