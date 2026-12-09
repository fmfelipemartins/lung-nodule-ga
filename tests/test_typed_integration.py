"""Testes artificiais de T3.4 e fixture pré-especificada, sem CSV real."""  # Delimita escopo.
import csv  # Escreve apenas origem fictícia.
import json  # Lê contratos.
import random  # Confere isolamento RNG.
from copy import deepcopy  # Altera apenas cópia da seleção.
from dataclasses import replace  # Exercita fronteiras.
from math import dist,inf,nan,sqrt  # Oráculos analíticos.
from pathlib import Path  # Restringe I/O.
from random import Random  # RNG local.
from statistics import mean  # Oráculos de momentos.

import pytest  # Organiza testes.

from lung_nodule_ga import integration as adapter, typed_integration as typed, artificial_baselines as numeric, evolution  # Interfaces canônicas.
from lung_nodule_ga.curation import curate_records  # Curadoria fictícia.
from lung_nodule_ga.expansion import expand_records  # Expansão fictícia.
from lung_nodule_ga.loader import load_records  # Ingestão fictícia.
from lung_nodule_ga.provenance import read_schema  # Contrato versionado.
from lung_nodule_ga.split import SplitConfig,prepare_partition,split_records  # Segregação fictícia.

DOCS = Path(__file__).resolve().parents[1]/"docs"/"dados"  # Apenas contratos.
SEM = typed.TypedDomain(adapter._SPECS["R-SEM"],(),())  # Domínio discreto.
MIX = typed.TypedDomain(adapter._SPECS["R-MIX"],(6,30,120),(18,90,380))  # Domínio inventado.
BUDGET = typed.TypedBudget()  # Tetos.
COMMON = (1,2,3,4,5,1,1,1)  # Perfil comum.
POSITIVE = (5,5,5,5,5,5,4,6)  # Perfil de controle.
FIELDS = tuple(g.name for g in adapter._SPECS["R-MIX"].genes)  # Ordem canônica.


def law(p,a,rng):  # Lei artificial aprovada.
    n = p-1  # Índice fictício.
    s = COMMON if a==0 else (2+n%4,1+n%5,1+(n//5)%5,1+(n//25)%5,1+(n+2)%5,1+(2*n+2)%5,1+n%4,1+n%6)  # Perfis raros.
    u,v,w = (rng.uniform(-1,1) for _ in range(3))  # Latentes.
    s1,c1 = s[0],s[6]  # Dependências inventadas.
    return (12+.5*(s1-3)+1.5*u,60+4*(s1-3)+6*u+3*v+(c1-2.5),250+20*(s1-3)+30*u+10*v+5*w+5*(c1-2.5))+s  # Geometria e perfil.


def external(seed,size=16):  # Referência externa da mesma lei.
    rng = Random(seed)  # RNG privado.
    return tuple(law(1+rng.randrange(64),rng.randrange(2),rng) for _ in range(size))  # Não materializa partição.


def _chain(tmp_path,*,name="typed",unknown=None,metadata=False,external_patient=None,semantic9=False):  # Constrói origem inventada.
    schema = read_schema(DOCS/"schema.json")  # Contrato.
    representation = json.loads((DOCS/"representacao_candidata.json").read_text(encoding="utf-8"))  # Representação.
    rng = Random(701)  # Lei.
    records = []  # Registros fictícios.
    for p in range(1,65):  # 64 pacientes.
        pid = f"FAKE-T-P{p:03d}"  # Identificador fictício.
        row = dict(zip(schema["identifiers"],(pid,"FAKE-T-STUDY","FAKE-T-SERIES","FAKE-T-NODULE"),strict=True))  # Chave.
        pair = tuple(law(p,a,rng) for a in range(4 if semantic9 else 2))  # Duas ou quatro anotações fictícias.
        for field,spec in schema["annotation_fields"].items():  # Campos de origem.
            if field in FIELDS:  # Genes.
                values = [r[FIELDS.index(field)] for r in pair]  # Ordem simultânea.
                if unknown==pid and field=="Nodule Internal Structure":  # Exceção preservada.
                    values[0] = 5  # Código desconhecido.
                if external_patient==pid and field==FIELDS[0]:  # Perturba somente origem externa fictícia.
                    values[0] = 17.  # Dentro do domínio.
            elif spec["type"]=="vector3":  # Centroide excluído.
                values = [[9,8,7] if metadata else [1,2,3] for _ in pair]  # Fictício.
            else:  # Suspeita radiológica, fora dos recortes históricos.
                values = [1+(p+a)%5 for a in range(len(pair))] if semantic9 else [5,5] if metadata else [1,1]  # Níveis artificiais.
            row[field] = repr(values)  # Serializa listas.
        records.append(row)  # Ordem.
    path = tmp_path/f"{name}.csv"  # Arquivo temporário.
    with path.open("w",encoding="utf-8",newline="") as stream:  # Somente fixture.
        writer = csv.DictWriter(stream,fieldnames=[*schema["identifiers"],*schema["annotation_fields"]],lineterminator="\n")  # Cabeçalho.
        writer.writeheader()  # Escreve.
        writer.writerows(records)  # Origem inventada.
    curated = curate_records(expand_records(load_records(path,schema),schema),schema)  # Fundação artificial.
    split = split_records(curated,schema,SplitConfig(712,(2,1,1)))  # Quotas agrupadas.
    view,receipt = prepare_partition(curated,split,schema,"train")  # Somente treino.
    return curated,split,view,receipt,schema,representation  # Harness separado.


def _prepare(chain,domain,budget=BUDGET):  # Prepara recorte declarado.
    return typed.prepare_typed(*chain[2:],recorte=domain.spec.name,domain=domain,budget=budget)  # Fronteira pública.


@pytest.fixture(scope="module")  # Reutiliza somente fixture inventada.
def chain(tmp_path_factory):  # Cadeia.
    return _chain(tmp_path_factory.mktemp("typed"))  # Temporário.


@pytest.fixture(scope="module",params=[SEM,MIX],ids=["SEM","MIX"])  # Dois recortes.
def context(chain,request):  # Ajusta uma vez por recorte.
    return _prepare(chain,request.param)[0]  # Mantém evidência separada.


@pytest.fixture(scope="module")  # Ajusta baselines por contexto.
def models(context):  # Três métodos.
    return typed.fit_typed_baselines(context)  # Sem ajuste externo.


def _ctx(rows,domain,budget=BUDGET):  # Contexto analítico interno, não API de origem.
    reference = adapter.TrainingReference(domain.spec,rows)  # Tuplas inventadas.
    scale = adapter.fit_transform(reference)  # Ajusta uma vez.
    return typed.TypedTrainingContext(reference,domain,scale,tuple(scale.transform(r) for r in rows),tuple(domain.embed(r) for r in rows),budget,0.)  # Contexto.


def _config(context,n=4,g=2,seed=17,cross=.9,mutation=.2):  # Configuração leve.
    return typed.TypedConfig(n,g,seed,2,cross,mutation,.15 if context.domain.continuous else 0.)  # Sigma explícito.


def _reject(code,call):  # Oráculo de erro fixo.
    with pytest.raises(typed.TypedError) as e:  # Exige falha.
        call()  # Executa.
    assert e.value.code==str(e.value)==code and e.value.__cause__ is None  # Sanitização.


def test_chain(chain,context):  # TT01.
    curated,split,view,receipt,schema,_ = chain  # Evidência fictícia.
    assert len(curated.records)==128 and len(view.records)==64 and receipt.patient_count==32  # Cardinalidade.
    assert split.manifest.patient_quotas=={"train":32,"validation":16,"holdout":16}  # Quotas.
    expected = tuple(tuple(r[g.name] for g in context.domain.spec.genes) for r in view.records)  # Oráculo por nome.
    assert context.reference.generator_rows()==expected  # Ordem e multiplicidade.
    assert tuple(g.name for g in SEM.spec.genes)==FIELDS[3:]  # Projeção posicional.
    _,evidence = _prepare(chain,context.domain)  # Evidência separada.
    assert len(evidence.localizers)==64 and not evidence.real_data_authorized and not evidence.semantic_alignment_confirmed and not hasattr(context,"evidence")  # Sem autorização real.
    groups = typed._groups(context,expected)  # Oráculo de suporte.
    assert len(groups)==33 and len(groups[COMMON])==32 and sorted(map(len,groups.values()))==[1]*32+[32]  # Frequentes e raros.


@pytest.mark.parametrize("partition",["validation","holdout","SECRET"])  # TT01.
def test_nontrain(chain,partition):  # Recusa antes de inspecionar registros.
    _reject("TYP-E001",lambda:typed.prepare_typed(replace(chain[2],partition=partition,records=None),*chain[3:],recorte="R-SEM",domain=SEM,budget=BUDGET))  # Sem materialização.


def test_invalid_reference(chain):  # TT01.
    view,receipt,schema,rep = chain[2:]  # Entradas.
    for args in ((view,replace(receipt,sample_count=999),schema,rep),(view,receipt,{},rep),(view,receipt,schema,{}),(chain[0],receipt,schema,rep)):  # Estruturas adulteradas.
        _reject("TYP-E001",lambda:typed.prepare_typed(*args,recorte="R-SEM",domain=SEM,budget=BUDGET))  # Rejeita.
    _reject("TYP-E001",lambda:typed.prepare_typed(*chain[2:],recorte="R-GEO",domain=SEM,budget=BUDGET))  # GEO fora.


def test_code5(chain,tmp_path,monkeypatch):  # TT02.
    pid = chain[2].records[0]["Patient ID"]  # Somente paciente inventado.
    changed = _chain(tmp_path,name="unknown",unknown=pid)  # Reemite recibo.
    def forbidden(*args,**kwargs):  # Detecta ajuste prematuro.
        raise AssertionError("fit indevido")  # Falha.
    monkeypatch.setattr(adapter,"fit_transform",forbidden)  # Bloqueia ajuste.
    for domain in (SEM,MIX):  # Ambos recortes.
        ref,evidence = adapter.prepare_reference(*changed[2:],domain.spec.name)  # Inspeção preservada.
        assert len(ref.inspection_rows)==64 and any(r[-2]==5 for r in ref.inspection_rows) and evidence.projected_domain_exceptions  # Código preservado.
        _reject("TYP-E002",lambda:_prepare(changed,domain))  # Bloqueio integral.


@pytest.mark.parametrize("lo,hi",[((6,30,120),(6,90,380)),((18,30,120),(6,90,380)),((-1e308,30,120),(1e308,90,380)),((True,30,120),(18,90,380)),((6,nan,120),(18,90,380)),((6,30),(18,90,380))])  # TT02.
def test_bad_domain(lo,hi):  # Limites inválidos.
    _reject("TYP-E002",lambda:typed.TypedDomain(MIX.spec,lo,hi))  # Recusa.


@pytest.mark.parametrize("axis,value",[(0,True),(0,nan),(0,inf),(0,5.9),(3,0),(3,6),(3,1.),(3,"1"),(3,True),(9,5),(10,7)])  # TT02.
def test_invalid_row(axis,value):  # Tipos e domínios.
    row = (12,60,250)+COMMON  # Linha inventada.
    bad = row[:axis]+(value,)+row[axis+1:]  # Adultera.
    assert not MIX.contains(bad) and not MIX.contains(row[:-1])  # Sem coerção.


def test_embedding(context):  # TT03.
    d = context.domain  # Domínio.
    p = len(d.spec.genes)  # Genes.
    low = d.lower+(1,)*8  # Extremos.
    high = d.upper+(5,)*6+(4,6)  # Extremos opostos.
    a,b = d.embed(low),d.embed(high)  # Embeddings.
    assert len(a)==d.dimension and dist(a,a)==0 and dist(a,b)==pytest.approx(1,abs=1e-12) and dist(a,b)==dist(b,a)  # Oráculos.
    ordinal = d.lower+(4,)+(1,)*7  # Mudança ordinal.
    nominal2 = low[:-2]+(2,1)  # Mudança nominal.
    nominal4 = low[:-2]+(4,1)  # Outro código.
    assert dist(a,d.embed(ordinal))==pytest.approx(.75/sqrt(p),abs=1e-12)  # Ordinal.
    assert dist(a,d.embed(nominal2))==pytest.approx(1/sqrt(p),abs=1e-12) and dist(a,d.embed(nominal2))==dist(a,d.embed(nominal4))  # Nominal sem ordem.
    assert dist(d.embed(nominal2),d.embed(nominal4))==pytest.approx(dist(a,d.embed(nominal4)),abs=1e-12)  # Permutação nominal.
    assert dist(a,b)<=dist(a,d.embed(ordinal))+dist(d.embed(ordinal),b)+1e-12  # Triangular.
    if d.continuous:  # Um eixo contínuo.
        assert dist(a,d.embed((d.upper[0],)+low[1:]))==pytest.approx(1/sqrt(p),abs=1e-12)  # Peso por gene.


def test_single_fit(chain,monkeypatch):  # TT04.
    calls=[]  # Conta ajustes.
    original=adapter.fit_transform  # Guarda função.
    def tracked(ref):  # Instrumenta.
        calls.append(ref.spec.name)  # Registra.
        return original(ref)  # Delega.
    monkeypatch.setattr(adapter,"fit_transform",tracked)  # Monitora.
    for d in (SEM,MIX):  # Ambos.
        ctx,_ = _prepare(chain,d)  # Um fit.
        typed.evolve_typed(ctx,_config(ctx,n=2,g=0))  # Duas propostas.
        typed.fit_typed_baselines(ctx)  # Ajuste estatístico, não escala.
        assert ctx.transform.positions==tuple(range(d.continuous))  # Identidade SEM.
    assert calls==["R-SEM","R-MIX"]  # Proprietário único.


def test_scale_degenerate():  # TT04.
    ctx = _ctx(((12,60,250)+COMMON,)*5+((14,60,252)+COMMON,),MIX)  # IQR zero com eixo não constante.
    assert ctx.transform.zero_iqr==(True,True,True) and ctx.transform.widths==(1.,1.,1.)  # Fallback.
    assert all(ctx.transform.inverse(z)==r for z,r in zip(ctx.reference_z,ctx.reference.inspection_rows))  # Round-trip.
    _reject("TYP-E003",lambda:typed.fit_typed_baselines(replace(ctx,transform=replace(ctx.transform,widths=(0.,1.,1.)))))  # Forja escala.
    _reject("TYP-E003",lambda:typed.fit_typed_baselines(replace(ctx,embeddings=(ctx.embeddings[0],)*6)))  # Forja relação.


def test_operators(context):  # TT05.
    d=context.domain  # Recorte.
    a=d.lower+(1,)*8  # Pai extremo.
    b=d.upper+(5,)*6+(4,6)  # Segundo.
    class Fixed:  # RNG controlado.
        def __init__(self):  # Inicializa.
            self.gaussian=0  # Conta consumo.
        def random(self):  # Alfa .25 e Bernoulli ativo.
            return .25  # Determinístico.
        def randrange(self,n):  # Escolhe segundo.
            return 1  # Doador.
        def choice(self,values):  # Último vizinho.
            return values[-1]  # Oráculo.
        def gauss(self,mu,sigma):  # Perturbação controlada.
            self.gaussian+=1  # Conta.
            return 0.  # Sigma efetivo zero.
    rng=Fixed()  # Espião.
    row,alpha,donors,mask,_=typed._vary(a,b,context,_config(context,cross=1,mutation=1),rng)  # Crossover e mutação.
    assert donors==(1,)*8 and mask==(True,)*len(a) and row[-8:]==(4,)*6+(3,5)  # Ordinais 5→4 e nominais distintos.
    assert alpha==(.25 if d.continuous else None) and rng.gaussian==d.continuous  # SEM não consome gauss.
    if d.continuous:  # Verifica combinação.
        assert row[:3]==pytest.approx(tuple(.75*x+.25*y for x,y in zip(a[:3],b[:3])),abs=1e-12)  # Afinidade da escala.
    row,alpha,donors,mask,unchanged=typed._vary(a,b,context,_config(context,cross=0,mutation=0),Fixed())  # No-op.
    assert row==a and unchanged and alpha is None and donors==(0,)*8 and not any(mask)  # Cópia exata.
    row,_,_,_,_=typed._vary(a,b,context,_config(context,cross=0,mutation=1),Fixed())  # Muta extremos inferiores.
    assert row[-8:]==(2,)*6+(4,6)  # Vizinho e categoria documental.


def test_objective(context):  # TT06.
    d=context.domain  # Espaço.
    raw=d.lower+(1,)*8  # Base.
    ref=tuple(d.embed(raw[:d.continuous]+(i,)+raw[d.continuous+1:]) for i in (1,2,3))  # Distâncias 0,t,2t.
    t=.25/sqrt(len(raw))  # Oráculo.
    assert typed._objective(ref[0],ref,2)==pytest.approx((t/2,0),abs=1e-12)  # Suporte.
    assert typed._objective(ref[0],(ref[0],)+ref,2)==(0.,0.)  # Multiplicidade.
    assert evolution.fronts([(1.,-1.),(2.,-1.),(0.,0.)])==[[0,2],[1]]  # Núcleo.


@pytest.mark.parametrize("g",[0,2])  # TT07/08.
def test_ledger(context,g):  # Evolução e replay: 4 ou 12 propostas duas vezes.
    state=random.getstate()  # Estado global.
    cfg=_config(context,g=g)  # Configuração.
    a,b=typed.evolve_typed(context,cfg),typed.evolve_typed(context,cfg)  # Replay.
    assert a.proposals==b.proposals and a.generations==b.generations and a.final==b.final and a.fitness_distances==b.fitness_distances  # Igualdade.
    assert len(a.proposals)==4*(g+1) and len(a.final)==4 and len(a.generations)==g+1 and a.evaluated+a.rejected==len(a.proposals)  # Contagem.
    assert all(context.domain.contains(q.genes) for q in a.final) and random.getstate()==state  # Validade.
    for q in a.proposals:  # Genealogia.
        if q.generation==0:  # Fonte.
            assert q.genes==context.reference.inspection_rows[q.source] and q.parents is None  # Bruto.
        else:  # Filhos.
            assert len(q.donors)==8 and all(x in a.generations[q.generation-1] for x in q.parents)  # Pais sobreviventes.


def test_all_rejected(chain,monkeypatch):  # TT08.
    ctx,_=_prepare(chain,MIX)  # Contexto.
    monkeypatch.setattr(typed,"_vary",lambda *a:((19,60,250)+COMMON,None,(0,)*8,(True,)*11,False))  # Força rejeição.
    result=typed.evolve_typed(ctx,_config(ctx))  # 12 propostas.
    assert result.rejected==8 and result.evaluated==4 and all(ids==result.generations[0] for ids in result.generations) and all(p.costs is None for p in result.proposals[4:])  # Sem retry.
    monkeypatch.setattr(typed,"_vary",lambda *a:((inf,60,250)+COMMON,None,(0,)*8,(True,)*11,False))  # Erro numérico.
    _reject("TYP-E003",lambda:typed.evolve_typed(ctx,_config(ctx,n=2,g=1)))  # Aborta.


@pytest.mark.parametrize("field",tuple(typed._LIMITS))  # TT09.
def test_budget_caps(field):  # Cada teto.
    _reject("TYP-E004",lambda:replace(BUDGET,**{field:typed._LIMITS[field][1]+1}))  # Acima.
    _reject("TYP-E004",lambda:replace(BUDGET,**{field:True}))  # Bool.


def test_preflight(context,models,monkeypatch):  # TT09.
    cfg=_config(context)  # 12 propostas.
    b=replace(BUDGET,reference=64,population=4,generations=2,proposals=12,fitness_distances=768,dominance_pairs=68)  # Limites exatos.
    assert typed._preflight(cfg,64,b,context.domain.continuous)==(12,768,68)  # Oráculo.
    for name,value in (("reference",63),("population",3),("generations",1),("proposals",11),("fitness_distances",767),("dominance_pairs",67)):  # Limites independentes.
        _reject("TYP-E004",lambda:typed._preflight(cfg,64,replace(b,**{name:value}),context.domain.continuous))  # Recusa.
    _reject("TYP-E004",lambda:typed._preflight(replace(cfg,k=65),64,b,context.domain.continuous))  # k.
    def forbidden(*args,**kwargs):  # Bloqueia trabalho.
        raise AssertionError("trabalho antes de preflight")  # Falha.
    monkeypatch.setattr(typed,"_objective",forbidden)  # Fitness.
    _reject("TYP-E004",lambda:typed.evolve_typed(replace(context,budget=replace(BUDGET,proposals=11)),cfg))  # Antes do custo.
    monkeypatch.setattr(numeric,"_fit_gaussian_numeric",forbidden)  # Ajuste.
    _reject("TYP-E004",lambda:typed.fit_typed_baselines(replace(context,budget=replace(BUDGET,profiles=32))))  # Antes de ajuste.
    if context.domain.continuous:  # Tetos MIX.
        for name,value in (("mean_terms",383),("covariance_terms",863),("factorizations",1)):  # Um abaixo.
            _reject("TYP-E004",lambda:typed.fit_typed_baselines(replace(context,budget=replace(BUDGET,**{name:value}))))  # Recusa.
        _reject("TYP-E004",lambda:typed.sample_typed(context,models[2],size=2,seed=1,budget=replace(BUDGET,sampling_attempts=1)))  # Teto de sorteio.


@pytest.mark.parametrize("m",[4097,8192])  # TT09.
@pytest.mark.parametrize("domain",[SEM,MIX],ids=["SEM","MIX"])  # Referências grandes leves.
def test_large(m,domain):  # Duas propostas.
    base=domain.lower+COMMON  # Bruto.
    last=base[:-1]+(6,)  # Linha tardia.
    ctx=_ctx((base,)*(m-1)+(last,),domain)  # Não trunca.
    result=typed.evolve_typed(ctx,_config(ctx,n=2,g=0))  # G0.
    assert len(ctx.embeddings)==m and ctx.embeddings[-1]!=ctx.embeddings[0] and result.fitness_distances==2*m  # Referência integral.


def test_empirical(context,models,monkeypatch):  # TT10.
    state=random.getstate()  # RNG.
    rows=context.reference.inspection_rows  # Brutos.
    calls=[]  # Conta inversas de revalidação.
    original=adapter.ContinuousTransform.inverse  # Guarda.
    def inverse(self,row):  # Espia.
        calls.append(1)  # Conta.
        return original(self,row)  # Delega.
    monkeypatch.setattr(adapter.ContinuousTransform,"inverse",inverse)  # Instrumenta.
    for i,model in enumerate(models[:2]):  # Dois métodos.
        calls.clear()  # Zera.
        output=typed.sample_typed(context,model,size=16,seed=7,budget=BUDGET)  # Amostra.
        rng=Random(7)  # Oráculo.
        expected=tuple(rng.choice(rows) for _ in range(16)) if i==0 else tuple(tuple(rng.choice(c) for c in zip(*rows)) for _ in range(16))  # Sorteios brutos.
        assert output.population==expected and output.attempts==16 and output.rejected==0 and len(calls)==len(rows) and random.getstate()==state  # Sem inversa na emissão.
    _reject("TYP-E001",lambda:typed.sample_typed(replace(context),models[0],size=2,seed=1,budget=BUDGET))  # Vínculo.


def test_joint(chain):  # TT11.
    ctx,_=_prepare(chain,SEM)  # Recorte.
    model=typed.fit_typed_baselines(ctx)[2]  # Terceiro.
    assert len(model.profiles)==33 and sum(model.weights)==97 and model.weights[model.profiles.index(COMMON)]==33 and sorted(model.weights)==[2]*32+[33]  # Oráculo.
    sample=typed.sample_typed(ctx,model,size=16,seed=7,budget=BUDGET)  # Sorteia.
    rng=Random(7)  # Oráculo RNG.
    assert sample.population==tuple(rng.choices(model.profiles,weights=model.weights,k=1)[0] for _ in range(16)) and sample.attempts==16  # Suporte observado.
    _reject("TYP-E005",lambda:typed.sample_typed(ctx,replace(model,weights=(1,)*33),size=2,seed=1,budget=BUDGET))  # Pesos forjados.


def test_conditional(chain,monkeypatch):  # TT12.
    ctx,_=_prepare(chain,MIX)  # Contexto.
    model=typed.fit_typed_baselines(ctx)[2]  # Ajusta.
    assert (model.mean_terms,model.covariance_terms,model.factorizations)==(384,864,2) and sum(model.rare)==32  # Contadores.
    groups=typed._groups(ctx,ctx.reference.inspection_rows)  # Suporte.
    for profile,obj,rare in zip(model.profiles,model.models,model.rare):  # Parâmetros.
        local=groups[profile]  # Grupo.
        rows=tuple(r[:3] for r in ctx.reference_z) if rare else local  # Fonte da covariância.
        center=tuple(mean(c) for c in zip(*rows))  # Média da covariância.
        assert obj.center==pytest.approx(tuple(mean(c) for c in zip(*local)),abs=1e-12)  # Média local.
        for i in range(3):  # Covariância.
            for j in range(3):  # Reconstrói Cholesky.
                expected=mean((r[i]-center[i])*(r[j]-center[j]) for r in rows)+(.01 if i==j else 0)  # ML+ridge.
                assert sum(obj.lower[i][k]*obj.lower[j][k] for k in range(3))==pytest.approx(expected,abs=1e-12,rel=1e-12)  # Fator.
    sample=typed.sample_typed(ctx,model,size=16,seed=7,budget=BUDGET)  # Emissão.
    assert sample.fallback_accepted==sum(r[3:]!=COMMON for r in sample.population) and sample.fallback_attempted>=sample.fallback_accepted  # Contagem.
    monkeypatch.setattr(numeric.Gaussian,"draw",lambda *a:(1000.,1000.,1000.))  # Fora do domínio.
    _reject("TYP-E006",lambda:typed.sample_typed(ctx,model,size=2,seed=7,budget=replace(BUDGET,sampling_attempts=3)))  # Esgotamento.
    monkeypatch.setattr(numeric.Gaussian,"draw",lambda *a:(nan,0.,0.))  # Não finito.
    _reject("TYP-E003",lambda:typed.sample_typed(ctx,model,size=2,seed=7,budget=BUDGET))  # Aborta.
    bad=replace(model,models=(numeric.Gaussian((nan,0,0),model.models[0].lower),)+model.models[1:])  # Forja.
    _reject("TYP-E005",lambda:typed.sample_typed(ctx,bad,size=2,seed=7,budget=BUDGET))  # Recusa.


def test_group_thresholds():  # TT12; grupos 1,4,5.
    rows=((12,60,250)+COMMON,)*5+((13,61,251)+COMMON[:-1]+(2,),)*4+((14,62,252)+COMMON[:-1]+(3,),)  # Três perfis.
    ctx=_ctx(rows,MIX)  # Ajuste.
    model=typed.fit_typed_baselines(ctx)[2]  # Condicional.
    assert model.rare==(False,True,True) and model.factorizations==2 and model.models[1].lower==model.models[2].lower  # Fallback.
    assert model.models[0].lower==((.1,0.,0.),(0.,.1,0.),(0.,0.,.1))  # Constante regularizada.


def test_isolation(chain,context,tmp_path,monkeypatch,capsys):  # TT15.
    train_ids={r["Patient ID"] for r in chain[2].records}  # IDs inventados.
    outside=next(f"FAKE-T-P{p:03d}" for p in range(1,65) if f"FAKE-T-P{p:03d}" not in train_ids)  # Externo fictício.
    other,_=_prepare(_chain(tmp_path,name=context.domain.spec.name,metadata=True,external_patient=outside),context.domain)  # Reemite.
    assert other.reference==context.reference and other.embeddings==context.embeddings and other.transform==context.transform  # Invariância.
    view=deepcopy(chain[2])  # Origem independente.
    prepared,_=typed.prepare_typed(view,*chain[3:],recorte=context.domain.spec.name,domain=context.domain,budget=BUDGET)  # Prepara.
    view.records[0][FIELDS[3]]=5  # Muta origem depois do preparo.
    assert prepared.reference==context.reference  # Tuplas isoladas.
    assert prepared.transform==context.transform and prepared.embeddings==context.embeddings and prepared.reference_z==context.reference_z  # Escala e embedding preservados.
    def forbidden(*args,**kwargs):  # Proíbe I/O e ajuste.
        raise AssertionError("operação indevida")  # Interrompe.
    for name in ("prepare_reference","fit_transform","validate_partition"):  # Fronteiras.
        monkeypatch.setattr(adapter,name,forbidden)  # Bloqueia.
    monkeypatch.setattr(Path,"open",forbidden)  # I/O.
    monkeypatch.setattr("builtins.open",forbidden)  # I/O direto.
    cfg=_config(context,n=2,g=1)  # Quatro propostas por contexto.
    a,b,c=(typed.evolve_typed(ctx,cfg) for ctx in (context,other,prepared))  # Três evoluções, incluindo origem mutada.
    assert a.proposals==b.proposals==c.proposals and a.generations==b.generations==c.generations and a.final==b.final==c.final  # Invariância efetiva.
    assert "genes=" not in repr(a) and "inspection_rows=" not in repr(context)  # Protege representação.
    from lung_nodule_ga import typed_evaluation as ev, split as partitioning  # Consumidores e seleção.
    monkeypatch.setattr(partitioning,"prepare_partition",forbidden)  # Proíbe materializar seleção.
    expected,observed=typed.fit_typed_baselines(context),typed.fit_typed_baselines(prepared)  # Ajuste estatístico permitido, não escala.
    for m1,m2 in zip(expected,observed,strict=True):  # Três baselines, dois contextos.
        p1=typed.sample_typed(context,m1,size=4,seed=19,budget=BUDGET)  # Emissão de controle.
        p2=typed.sample_typed(prepared,m2,size=4,seed=19,budget=BUDGET)  # Emissão após mutação.
        assert p1.population==p2.population and p1.attempts==p2.attempts and p1.fallback_accepted==p2.fallback_accepted  # Igualdade sem tempos.
    q1=ev.describe_typed(context,p1.population,budget=BUDGET)  # Qualidade de controle.
    q2=ev.describe_typed(prepared,p2.population,budget=BUDGET)  # Qualidade isolada.
    assert {k:v for k,v in q1.items() if k!="evaluation_seconds"}=={k:v for k,v in q2.items() if k!="evaluation_seconds"}  # Agregados.
    inputs=tuple(tuple(r if context.domain.continuous else r[3:] for r in external(seed,4)) for seed in (100,101,102,103))  # Quatro objetos artificiais.
    d1=ev.evaluate_typed(context,*inputs,budget=BUDGET)  # Controle discriminativo.
    d2=ev.evaluate_typed(prepared,*inputs,budget=BUDGET)  # Após mutação.
    assert {k:v for k,v in d1.items() if k!="evaluation_seconds"}=={k:v for k,v in d2.items() if k!="evaluation_seconds"}  # Sem feedback.
    for obj in (prepared,prepared.reference,prepared.transform,a,*a.proposals,*observed,p2):  # Reprs sensíveis.
        assert all(token not in repr(obj) for token in ("genes=","inspection_rows=","population=","profiles=","centers=","FAKE-T-P"))  # Sem dados individuais.
    assert capsys.readouterr()==("","")  # Sem exposição.


@pytest.mark.parametrize("field,value",[("population",True),("population",1),("population",257),("generations",-1),("generations",1001),("seed",True),("seed",-1),("seed",2**64),("k",0),("k",4097),("crossover",nan),("crossover",1.1),("mutation",True),("mutation",-.01),("sigma",inf),("sigma",-1)])  # TT09.
def test_config_invalid(field,value):  # Recusa configurações inválidas.
    _reject("TYP-E004",lambda:replace(typed.TypedConfig(4,2,17,2,.9,.2,0.),**{field:value}))  # Sem evolução.


def test_budget_minima():  # TT09; todos os mínimos.
    for field,(lower,upper) in typed._LIMITS.items():  # Percorre tetos.
        assert getattr(replace(BUDGET,**{field:lower}),field)==lower  # Limite permitido.
        _reject("TYP-E004",lambda:replace(BUDGET,**{field:lower-1}))  # Abaixo.


def test_fit_budget_exact(context):  # TT09; custos previstos por recorte.
    expected=(384,864,2) if context.domain.continuous else (0,0,0)  # Oráculos.
    b=replace(BUDGET,profiles=33,mean_terms=expected[0],covariance_terms=expected[1],factorizations=expected[2])  # Limites exatos.
    groups=typed._groups(context,context.reference.inspection_rows)  # Contagem.
    assert typed._fit_counts(context,groups,b)==expected  # Preflight.
    _reject("TYP-E004",lambda:typed._budget(replace(context,budget=b),BUDGET))  # Não ampliar teto.
    _reject("TYP-E004",lambda:typed._preflight(typed.TypedConfig(2,0,0,1,0,0,0),5,b,context.domain.continuous))  # Referência mínima.
    if not context.domain.continuous:  # SEM.
        _reject("TYP-E004",lambda:typed._preflight(typed.TypedConfig(2,0,0,1,0,0,.15),64,b,0))  # Sigma deve ser zero.


def test_scale_overflow(chain,monkeypatch):  # TT04; escala não representável, sem dados reais.
    ref=adapter.TrainingReference(MIX.spec,((-1e308,60,250)+COMMON,)*3+((1e308,60,250)+COMMON,)*3)  # IQR infinito.
    monkeypatch.setattr(adapter,"prepare_reference",lambda *args:(ref,None))  # Isola teste numérico.
    # O domínio da especificação recusa amplitude não finita antes de ajuste; testar transformação diretamente.
    with pytest.raises(adapter.IntegrationError) as err:  # Contrato herdado.
        adapter.fit_transform(ref)  # IQR impossível.
    assert err.value.code=="INT-E006"  # Falha numérica.
    _reject("TYP-E002",lambda:_prepare(chain,MIX))  # Domínio bloqueia referência antes de fit.


class _ScriptedRng:  # RNG mínimo para oráculos de operadores.
    def __init__(self,draws,*,last=False,gaussian=0.):  # Sequência declarada.
        self.draws=iter(draws)  # Bernoullis.
        self.last=last  # Escolhe um extremo da lista.
        self.gaussian=gaussian  # Perturbação injetada.
        self.normal_calls=[]  # Registra sigma.
    def random(self):  # Bernoulli.
        return next(self.draws)  # Ordem exata.
    def choice(self,values):  # Vizinho ou categoria.
        return values[-1] if self.last else values[0]  # Oráculo.
    def gauss(self,mu,sigma):  # Perturbação.
        self.normal_calls.append((mu,sigma))  # Registra chamada.
        return self.gaussian  # Valor controlado.


@pytest.mark.parametrize("last",[False,True])  # AT01; dois vizinhos interiores.
def test_interior_and_unobserved(last):  # Referência discreta constante.
    parent=(3,)*6+(2,3)  # Categoria observada única.
    ctx=_ctx((parent,)*6,SEM)  # Domínio documental completo.
    rng=_ScriptedRng([.9]+[0.]*8,last=last)  # Inativo, todas mutações.
    result,alpha,donors,mask,_=typed._vary(parent,parent,ctx,_config(ctx,cross=0,mutation=1),rng)  # Operadores.
    assert result==((4,)*6+(4,6) if last else (2,)*6+(1,1))  # Dois vizinhos e categorias ausentes.
    assert alpha is None and donors==(0,)*8 and all(mask) and not rng.normal_calls  # SEM não sorteia Gaussianas.
    assert ctx.domain.contains(result) and result not in ctx.reference.inspection_rows  # Admissibilidade.


def test_partial_copy_and_sigma_zero():  # AT01; precisão das cópias brutas.
    a=(12.,61,251)+COMMON  # Tipos mistos deliberados.
    b=(14.,65,260)+COMMON  # Escala não degenerada.
    ctx=_ctx((a,)*3+(b,)*3,MIX)  # Referência de seis linhas.
    cfg=replace(_config(ctx,cross=0,mutation=.5),sigma=0.)  # Sigma real zero.
    rng=_ScriptedRng([.9,0.]+[.9]*10)  # Apenas eixo 1.
    row,_,_,mask,unchanged=typed._vary(a,b,ctx,cfg,rng)  # Muta zero.
    assert row==a and unchanged and mask==(True,)+(False,)*10 and rng.normal_calls==[(0,0.)]  # No-op numérico.
    rng=_ScriptedRng([.9,0.]+[.9]*10,gaussian=.25)  # Um eixo muda.
    row,_,_,mask,unchanged=typed._vary(a,b,ctx,replace(cfg,sigma=.15),rng)  # Inverte só quando necessário.
    assert row[0]==pytest.approx(12.5,abs=1e-12) and not unchanged  # IQR=2.
    assert row[1:]==a[1:] and tuple(type(x) for x in row[1:])==tuple(type(x) for x in a[1:])  # Cópias brutas exatas.
    rng=_ScriptedRng([.9,0.]+[.9]*10,gaussian=1000.)  # Fora do domínio finito.
    row,*_=typed._vary(a,b,ctx,cfg,rng)  # Sem clipping.
    assert row[0]>MIX.upper[0] and not MIX.contains(row) and row[1:]==a[1:]  # Candidato rejeitável.
    for value in (inf,1e308):  # Não finitude direta e overflow na inversa.
        rng=_ScriptedRng([.9,0.]+[.9]*10,gaussian=value)  # Injeção.
        _reject("TYP-E003",lambda:typed._vary(a,b,ctx,cfg,rng))  # Aborta, não rejeição ordinária.


@pytest.mark.parametrize("field,value",[("widths",(1e-320,1.,1.)),("centers",(nan,60.,250.)),("positions",(0,1,1)),("zero_iqr",(1,False,False))])  # AT01.
def test_transform_forged(field,value):  # Valida parâmetros e aplicação.
    ctx=_ctx(((12,60,250)+COMMON,)*3+((14,65,260)+COMMON,)*3,MIX)  # Contexto válido.
    bad=replace(ctx,transform=replace(ctx.transform,**{field:value}))  # Forja escala.
    _reject("TYP-E003",lambda:typed.evolve_typed(bad,_config(ctx,n=2,g=0)))  # Antes do fitness.


@pytest.mark.parametrize("field,value,code",[("reference",None,"TYP-E001"),("domain",None,"TYP-E001"),("budget",None,"TYP-E001"),("reference_z",(),"TYP-E003"),("embeddings",(),"TYP-E003"),("fit_seconds",nan,"TYP-E008")])  # AT04.
def test_context_forged(context,field,value,code):  # Contextos malformados.
    bad=replace(context,**{field:value})  # Sem fit.
    _reject(code,lambda:typed.fit_typed_baselines(bad))  # Fronteira de consumo.


@pytest.mark.parametrize("domain",[SEM,MIX],ids=["SEM","MIX"])  # AT04; teto de referência.
def test_8193_rejected(chain,domain,monkeypatch):  # Antes de trabalho de inspeção ou ajuste.
    ctx=_ctx((domain.lower+COMMON,)*6,domain)  # Contexto mínimo.
    ref=adapter.TrainingReference(domain.spec,(domain.lower+COMMON,)*8193)  # Não ajusta referência grande.
    bad=replace(ctx,reference=ref)  # Contexto forjado.
    def forbidden(*args,**kwargs):  # Detecta trabalho após recusa.
        raise AssertionError("inspeção ou fit antes do preflight")  # Falha.
    monkeypatch.setattr(adapter.TrainingReference,"generator_rows",forbidden)  # Bloqueia inspeção.
    monkeypatch.setattr(adapter,"fit_transform",forbidden)  # Bloqueia escala.
    monkeypatch.setattr(adapter,"prepare_reference",lambda *args:(ref,None))  # Isola projeção.
    _reject("TYP-E004",lambda:typed.evolve_typed(bad,_config(ctx,n=2,g=0)))  # Consumo.
    _reject("TYP-E004",lambda:_prepare(chain,domain))  # Preparo.


@pytest.mark.parametrize("method_index",[0,1,2])  # AT02/04; modelos e orçamento.
def test_model_negative(context,models,method_index,monkeypatch):  # Todos os métodos.
    model=models[method_index]  # Modelo canônico.
    call=lambda model,budget=BUDGET:typed.sample_typed(context,model,size=2,seed=17,budget=budget)  # Fronteira.
    _reject("TYP-E001",lambda:call(None))  # Objeto nulo.
    _reject("TYP-E005",lambda:call(replace(model,method=None)))  # Rótulo malformado.
    if method_index==2:  # Suporte observado.
        invalid=model.profiles[0][:-2]+(5,1)  # Categoria fora.
        _reject("TYP-E005",lambda:call(replace(model,profiles=(invalid,)+model.profiles[1:])))  # Suporte forjado.
        _reject("TYP-E005",lambda:call(replace(model,weights=(0,)+model.weights[1:])))  # Peso zero.
        _reject("TYP-E005",lambda:call(replace(model,weights=(True,)+model.weights[1:])))  # Tipo não inteiro.
        _reject("TYP-E004",lambda:call(model,replace(BUDGET,profiles=32)))  # Perfil abaixo de q.
    _reject("TYP-E004",lambda:call(model,None))  # Orçamento explícito.
    def forbidden(*args,**kwargs):  # Detecta inspeção antes do limite efetivo.
        raise AssertionError("referência excessiva inspecionada")  # Falha.
    monkeypatch.setattr(adapter.TrainingReference,"generator_rows",forbidden)  # Bloqueia.
    _reject("TYP-E004",lambda:call(model,replace(BUDGET,reference=63)))  # Limite efetivo.


def test_conditional_retry_exact(chain,monkeypatch):  # AT02/04; novo sorteio e teto exato.
    ctx,_=_prepare(chain,MIX)  # Referência artificial.
    model=typed.fit_typed_baselines(ctx)[2]  # Ajuste único.
    common=model.profiles.index(COMMON)  # Índice frequente.
    rare=next(i for i,v in enumerate(model.rare) if v)  # Índice raro.
    events=[]  # Ordem das chamadas.
    class Controlled:  # RNG injetado.
        def __init__(self,seed):  # Inicializa sequência.
            self.indices=iter((rare,common,rare))  # Rejeitado, aceito, aceito.
        def choices(self,values,weights,k):  # Sorteia perfil.
            assert tuple(values)==tuple(range(33)) and weights==model.weights and k==1  # Suporte exato.
            i=next(self.indices)  # Próximo.
            events.append(("profile",i))  # Registra.
            return [i]  # Resultado.
    def draw(obj,rng):  # Geometria controlada.
        i=events[-1][1]  # Perfil recém sorteado.
        assert obj is model.models[i]  # Modelo correspondente.
        events.append(("draw",i))  # Ordem.
        return (1000.,1000.,1000.) if len(events)==2 else (0.,0.,0.)  # Primeira fora, demais mediana.
    monkeypatch.setattr(typed,"Random",Controlled)  # Sem alterar fixture.
    monkeypatch.setattr(numeric.Gaussian,"draw",draw)  # Injeção numérica.
    result=typed.sample_typed(ctx,model,size=2,seed=17,budget=replace(BUDGET,sampling_attempts=3,profiles=33))  # Limite exato.
    assert (result.attempts,result.accepted,result.rejected,result.fallback_attempted,result.fallback_accepted)==(3,2,1,2,1)  # Contadores.
    assert tuple(r[3:] for r in result.population)==(model.profiles[common],model.profiles[rare])  # Novo perfil após rejeição.
    assert events==[("profile",rare),("draw",rare),("profile",common),("draw",common),("profile",rare),("draw",rare)]  # Ordem.
    events.clear()  # Repete com teto insuficiente.
    _reject("TYP-E006",lambda:typed.sample_typed(ctx,model,size=2,seed=17,budget=replace(BUDGET,sampling_attempts=2)))  # Sem resultado parcial.
    assert len(events)==4  # Exatamente duas tentativas.


SEM9 = typed.TypedDomain(adapter._SPECS["R-SEM9"],(),())  # Novo domínio discreto.
SEM9_FIELDS = tuple("Nodule "+name for name in ("Subtlety","Internal Structure","Calcification","Sphericity","Margin","Lobulation","Spiculation","Texture","Malignancy"))  # Oráculo independente.


@pytest.fixture(scope="module")  # Cadeia artificial exclusiva da v0.3.
def chain_sem9(tmp_path_factory):  # Quatro anotações por origem fictícia.
    return _chain(tmp_path_factory.mktemp("sem9"),semantic9=True)  # Usa ingestão, expansão, curadoria e segregação.


def test_sem9_projection(chain_sem9):  # Confere unidade de análise e ordem canônica.
    curated,split,view,receipt,_,_ = chain_sem9  # Evidência artificial.
    assert len(curated.records)==256 and len(view.records)==128 and receipt.patient_count==32  # Quatro por registro.
    assert len(adapter._SPECS["R-SEM"].genes)==8 and len(adapter._SPECS["R-MIX"].genes)==11  # Não altera históricos.
    assert tuple(g.name for g in SEM9.spec.genes)==SEM9_FIELDS  # Nove genes na ordem do CSV.
    assert sum(g.nature=="ordinal" for g in SEM9.spec.genes)==7 and sum(g.nature=="nominal" for g in SEM9.spec.genes)==2  # Tipos.
    context,evidence = _prepare(chain_sem9,SEM9)  # Projeta somente treino.
    expected = tuple(tuple(row[name] for name in SEM9_FIELDS) for row in view.records)  # Oráculo por nome.
    assert context.reference.generator_rows()==context.reference_z==expected  # Sem escala contínua.
    assert evidence.localizers==tuple((row["source_record_number"],row["annotation_index"]) for row in view.records)  # Vínculo separado.
    for source in {r["source_record_number"] for r in view.records}:  # Confere cada origem.
        group = [r for r in view.records if r["source_record_number"]==source]  # Anotações do mesmo registro.
        assert sorted(r["annotation_index"] for r in group)==[0,1,2,3]  # Sem consenso ou perda.
        assert len({r["Nodule Malignancy"] for r in group})==4  # Valores diferentes preservados.
    assert not evidence.semantic_alignment_confirmed and not evidence.real_data_authorized  # Pareamento posicional não confirma semântica.


def test_sem9_embedding():  # Oráculos de distância e validade.
    low = (1,)*9  # Perfil artificial válido.
    high = (5,4,6,5,5,5,5,5,5)  # Extremos válidos.
    assert SEM9.dimension==17 and len(SEM9.embed(low))==17  # Sete ordinais e dez indicadores.
    assert dist(SEM9.embed(low),SEM9.embed(high))==pytest.approx(1)  # Peso máximo igual por gene.
    assert dist(SEM9.embed(low),SEM9.embed(low[:-1]+(2,)))==pytest.approx(1/12)  # Passo ordinal.
    for category in (2,3,4):  # Não há ordem nominal.
        assert dist(SEM9.embed(low),SEM9.embed((1,category)+low[2:]))==pytest.approx(1/3)  # Mesma diferença por categoria.
    for row in (low[:-1],(1,5)+low[2:],low[:-1]+(6,),low[:-1]+(True,),low[:-1]+(1.,)):  # Formas e valores inválidos.
        assert not SEM9.contains(row)  # Sem coerção.


def test_sem9_invalid_reference(chain_sem9,tmp_path):  # Código desconhecido não vira categoria gerativa.
    pid = chain_sem9[2].records[0]["Patient ID"]  # Identificador inventado.
    changed = _chain(tmp_path,name="sem9_invalid",unknown=pid,semantic9=True)  # Introduz somente código inválido artificial.
    ref,evidence = adapter.prepare_reference(*changed[2:],"R-SEM9")  # Inspeção sem apagar linhas.
    assert len(ref.inspection_rows)==128 and evidence.projected_domain_exceptions  # Preserva ocorrência.
    assert not ref.ready_for_artificial_use  # Bloqueia emissão.
    _reject("TYP-E002",lambda:_prepare(changed,SEM9))  # Falha explícita.


def test_sem9_engine_smoke(chain_sem9):  # Teste mínimo de compatibilidade do motor, não piloto.
    ctx,_ = _prepare(chain_sem9,SEM9)  # Contexto artificial.
    config = typed.TypedConfig(4,2,17,5,.9,1/9,0.)  # Pequeno orçamento fixo.
    first = typed.evolve_typed(ctx,config)  # Executa duas gerações.
    second = typed.evolve_typed(ctx,config)  # Replay.
    assert first.proposals==second.proposals and first.generations==second.generations  # Determinismo no mesmo ambiente.
    assert len(first.proposals)==12 and first.evaluated==12 and first.rejected==0  # Propostas válidas.
    assert len(first.final)==4 and len(first.generations)==3  # População completa.
    assert all(SEM9.contains(q.genes) and len(q.mask)==9 for q in first.proposals)  # Nove genes.
    assert all(len(q.donors)==9 for q in first.proposals if q.generation)  # Genealogia discreta.


def test_sem9_quality_shape(chain_sem9):  # Evita omissão de genes na avaliação tipada existente.
    from lung_nodule_ga import typed_evaluation as evaluation  # Reutiliza avaliação externa.
    ctx,_ = _prepare(chain_sem9,SEM9)  # Contexto artificial.
    rows = ctx.reference.generator_rows()  # Referência completa fictícia.
    result = evaluation.describe_typed(ctx,rows,budget=BUDGET)["train"]  # Identidade como oráculo.
    assert len(result["ordinal_w1"])==7 and len(result["nominal_tv"])==2  # Todos os genes.
    assert len(result["spearman"])==21 and len(result["discrete_contingency_tv"])==36  # Todos os pares relevantes.
    assert result["ordinal_w1_mean"]==result["nominal_tv_mean"]==result["discrete_contingency_tv_mean"]==0  # Identidade.


def test_sem9_uniform_crossover(chain_sem9):  # Verifica herança em todos os nove eixos.
    ctx,_ = _prepare(chain_sem9,SEM9)  # Contexto exclusivamente artificial.
    first = (1,1,1,1,1,1,1,1,1)  # Limites inferiores.
    second = (5,4,6,5,5,5,5,5,5)  # Limites superiores.
    for choices in ((0,1,0,1,0,1,0,1,0),(1,0,1,0,1,0,1,0,1)):  # Testa ambas as origens em cada eixo.
        class Controlled:  # RNG com doadores conhecidos.
            def __init__(self):  # Inicializa sequência.
                self.donors = iter(choices)  # Um sorteio por eixo.
            def random(self):  # Bernoulli do crossover e máscaras.
                return .5  # Ativa crossover se p=1, não muta se p=0.
            def randrange(self,n):  # Doador uniforme controlado.
                assert n==2  # Apenas dois progenitores.
                return next(self.donors)  # Recupera escolha.
        cfg = typed.TypedConfig(4,2,101,5,1.,0.,0.)  # Crossover puro.
        row,alpha,donors,mask,unchanged = typed._vary(first,second,ctx,cfg,Controlled())  # Executa operador.
        assert row==tuple((first,second)[d][i] for i,d in enumerate(choices))  # Oráculo por eixo.
        assert donors==choices and alpha is None and not any(mask) and not unchanged  # Sem aritmética.
        assert SEM9.contains(row)  # Emissão válida.
    cfg = typed.TypedConfig(4,2,101,5,0.,0.,0.)  # Desativa ambos os operadores.
    assert typed._vary(first,second,ctx,cfg,Random(101))==(first,None,(0,)*9,(False,)*9,True)  # Cópia exata.


def test_sem9_mutation_all_levels(chain_sem9):  # Exercita todos os níveis documentais.
    ctx,_ = _prepare(chain_sem9,SEM9)  # Contexto fictício.
    nominal = {1:tuple(range(1,5)),2:tuple(range(1,7))}  # Domínios independentes do código.
    cfg = typed.TypedConfig(4,2,101,5,0.,1/9,0.)  # Isola mutação de um eixo.
    for axis in range(9):  # Percorre todos os genes, inclusive malignidade.
        levels = nominal.get(axis,(1,2,3,4,5))  # Domínio do eixo.
        for level in levels:  # Testa extremos e interior.
            first = (1,)*axis+(level,)+(1,)*(8-axis)  # Linha inicial válida.
            expected = tuple(v for v in levels if v!=level and (axis in nominal or abs(v-level)==1))  # Oráculo de destinos.
            for target in expected:  # Todos os destinos admissíveis.
                class Controlled:  # RNG determinístico por eixo.
                    def __init__(self):  # Prepara Bernoulli e nove máscaras.
                        self.draws = iter((.5,)+tuple(0. if i==axis else .5 for i in range(9)))  # Sem crossover, uma mutação.
                    def random(self):  # Sorteio controlado.
                        return next(self.draws)  # Consome máscara.
                    def choice(self,options):  # Verifica conjunto de opções.
                        assert options==expected  # Sem destino inválido ou repetido.
                        return target  # Escolhe destino testado.
                row,alpha,donors,mask,unchanged = typed._vary(first,first,ctx,cfg,Controlled())  # Aplica mutação.
                assert row==first[:axis]+(target,)+first[axis+1:]  # Só altera eixo selecionado.
                assert alpha is None and donors==(0,)*9 and mask==tuple(i==axis for i in range(9))  # Registro fiel.
                assert SEM9.contains(row) and not unchanged  # Mudança válida.


def _sem9_distance_oracle(a,b):  # Dissimilaridade diretamente nos nove genes, sem embedding.
    return sqrt(sum(float(x!=y) if i in (1,2) else ((x-y)/4)**2 for i,(x,y) in enumerate(zip(a,b,strict=True)))/9)  # RMS ponderada.


def test_sem9_fitness_oracle():  # Verifica escala, ordenação e multiplicidade do suporte.
    first = (1,)*9  # Perfil artificial.
    ordinal = first[:-1]+(2,)  # Distância ordinal de um nível.
    nominal = (1,4)+first[2:]  # Distância nominal de uma categoria.
    refs = (first,first,ordinal,nominal,(5,4,6,5,5,5,5,5,5))  # Cinco observações com repetição.
    for candidate in (first,ordinal,nominal,(1,2,1,1,1,1,1,1,3)):  # Casos observados e inéditos.
        distances = sorted(_sem9_distance_oracle(candidate,r) for r in refs)  # Oráculo em genes brutos.
        actual = typed._objective(SEM9.embed(candidate),tuple(SEM9.embed(r) for r in refs),5)  # Custos do motor.
        assert actual==pytest.approx((mean(distances),-distances[0]),abs=1e-12)  # Suporte mínimo e novidade máxima.
    assert typed._objective(SEM9.embed(first),tuple(SEM9.embed(r) for r in refs),2)==(0.,0.)  # Duplicatas mantidas.


def test_sem9_full_evolution(chain_sem9):  # Valida orçamento 64×20 antes do piloto comparativo.
    ctx,_ = _prepare(chain_sem9,SEM9)  # Referência de 128 anotações inventadas.
    refs = ctx.reference.generator_rows()  # Referência fixa.
    cfg = typed.TypedConfig(64,20,101,5,.9,1/9,0.)  # Configuração candidata da v0.3.
    state = random.getstate()  # RNG global antes da execução.
    first = typed.evolve_typed(ctx,cfg)  # Evolução G0–G20.
    replay = typed.evolve_typed(ctx,cfg)  # Replay no mesmo ambiente.
    assert (first.proposals,first.generations,first.final)==(replay.proposals,replay.generations,replay.final)  # Determinismo sem tempos.
    assert len(first.proposals)==1344 and first.evaluated==1344 and first.rejected==0  # N*(G+1) propostas.
    assert len(first.generations)==21 and all(len(set(ids))==64 for ids in first.generations)  # Populações completas.
    assert first.fitness_distances==1344*len(refs) and len(first.final)==64  # Contabilidade.
    assert random.getstate()==state  # Isolamento do fluxo aleatório.
    for proposal in first.proposals:  # Confere todos os descendentes e seus custos.
        assert SEM9.contains(proposal.genes) and len(proposal.mask)==9  # Domínio e dimensionalidade.
        ds = sorted(_sem9_distance_oracle(proposal.genes,r) for r in refs)  # Oráculo independente de embedding.
        assert proposal.costs==pytest.approx((mean(ds[:5]),-ds[0]),abs=1e-12)  # Fitness efetivo.
        if not proposal.generation:  # População inicial.
            assert proposal.genes==refs[proposal.source] and proposal.costs[1]==0.  # Reamostragem completa.
            continue  # Sem progenitores.
        assert len(proposal.donors)==9 and proposal.alpha is None  # Herança discreta.
        assert all(p in first.generations[proposal.generation-1] for p in proposal.parents)  # Progenitores sobreviventes.
        for axis,(donor,mutated,value) in enumerate(zip(proposal.donors,proposal.mask,proposal.genes,strict=True)):  # Reconstrói herança.
            inherited = first.proposals[proposal.parents[donor]].genes[axis]  # Valor antes da mutação.
            if not mutated:  # Sem alteração.
                assert value==inherited  # Herança exata.
            elif axis in (1,2):  # Nominal.
                assert value!=inherited  # Outra categoria.
            else:  # Ordinal.
                assert abs(value-inherited)==1  # Passo adjacente.
    assert tuple(q.id for q in first.final)==first.generations[-1]  # Saída G20.
