"""Testes exclusivamente inventados de T3.3; nunca abrem o CSV de pesquisa."""  # Delimita engenharia.
import csv  # Escreve apenas fixture temporária.
import json  # Lê contratos versionados.
from dataclasses import replace  # Simula adulterações e configurações.
from math import inf, nan  # Exercita erros numéricos.
from pathlib import Path  # Localiza documentação.
from random import Random  # Reproduz lei matemática candidata.

import pytest  # Organiza casos parametrizados.

from lung_nodule_ga import artificial_baselines as legacy, evolution, geo_integration as geo, integration as adapter  # Importa fronteiras auditadas.
from lung_nodule_ga.curation import curate_records  # Prepara fixture inventada.
from lung_nodule_ga.expansion import expand_records  # Expande anotações fictícias.
from lung_nodule_ga.loader import load_records  # Lê somente fixture temporária.
from lung_nodule_ga.provenance import read_schema  # Lê contrato versionado.
from lung_nodule_ga.split import SplitConfig, prepare_partition, split_records  # Segrega grupos fictícios.

DOCS = Path(__file__).resolve().parents[1]/"docs"/"dados"  # Restringe leitura de contratos.
FIELDS = ("Nodule Diameter","Nodule Surface Area","Nodule Volume")  # Fixa ordem independente.
DOMAIN = geo.GeoDomain((6,30,120),(18,90,380))  # Domínio matemático, não clínico.
BUDGET = geo.GeoBudget()  # Usa apenas limites de engenharia.
SMALL = geo.GeoConfig(4,2,17,2,.9,1/3,.15)  # Teste leve.


def law(rng: Random) -> tuple:  # Lei RGEO-ENG-v0.1.
    u,v,w = (rng.uniform(-1,1) for _ in range(3))  # Sorteia três latentes consecutivos.
    return (12+2*u,60+10*u+4*v,250+50*u+15*v+5*w)  # Não representa unidades clínicas.


def _chain(tmp_path, *, name="nominal", metadata=False, external=None):  # Gera cadeia integral fictícia.
    schema = read_schema(DOCS/"schema.json")  # Lê somente contrato.
    representation = json.loads((DOCS/"representacao_candidata.json").read_text(encoding="utf-8"))  # Lê representação candidata.
    rng = Random(701)  # Fixa lei de ajuste.
    records = []  # Acumula registros fictícios.
    for patient in range(1,65):  # Gera um registro por paciente.
        pid = f"FAKE-P{patient:03d}"  # Usa identidade inventada.
        row = dict(zip(schema["identifiers"],(pid,"FAKE-STUDY","FAKE-SERIES","FAKE-NODULE"),strict=True))  # Cria chave composta.
        pair = tuple(law(rng) for _ in range(2))  # Gera duas anotações simultâneas.
        for field,spec in schema["annotation_fields"].items():  # Preenche campos em contrato.
            if field in FIELDS:  # Preserva geometria fictícia.
                values = [r[FIELDS.index(field)] for r in pair]  # Mantém alinhamento.
                if external==pid and field==FIELDS[0]:  # Altera somente paciente externo fictício.
                    values[0] = 17.0  # Mantém domínio artificial.
            elif spec["type"]=="vector3":  # Preenche centroide excluído.
                values = [[9,8,7] if metadata else [1,2,3] for _ in range(2)]  # Altera só metadado.
            elif field=="Nodule Malignancy":  # Mantém suspeita fora dos genes.
                values = [5,5] if metadata else [1,1]  # Usa código inventado válido.
            else:  # Preenche discretos documentais.
                values = [1,2]  # Alterna valores válidos.
            row[field] = repr(values)  # Serializa lista fictícia.
        records.append(row)  # Mantém ordem.
    path = tmp_path/f"{name}.csv"  # Usa caminho temporário explícito.
    with path.open("w",encoding="utf-8",newline="") as stream:  # Não consulta arquivo externo.
        writer = csv.DictWriter(stream,fieldnames=[*schema["identifiers"],*schema["annotation_fields"]],lineterminator="\n")  # Respeita schema.
        writer.writeheader()  # Escreve cabeçalho.
        writer.writerows(records)  # Escreve apenas fixture.
    curated = curate_records(expand_records(load_records(path,schema),schema),schema)  # Executa Fundação artificial.
    split = split_records(curated,schema,SplitConfig(712,(2,1,1)))  # Segrega pacientes.
    view,receipt = prepare_partition(curated,split,schema,"train")  # Emite apenas treino.
    return curated,split,view,receipt,schema,representation  # Mantém harness separado.


def _prepare(chain, domain=DOMAIN, budget=BUDGET):  # Usa fronteira pública validada.
    return geo.prepare_geo(*chain[2:],domain=domain,budget=budget)  # Não passa origem integral.


@pytest.fixture(scope="module")  # Reutiliza fixture nominal entre testes.
def chain(tmp_path_factory):  # Cria apenas arquivo inventado.
    return _chain(tmp_path_factory.mktemp("rgeo"))  # Não lê CSV real.


@pytest.fixture(scope="module")  # Ajusta contexto nominal uma vez.
def context(chain):  # Prepara treino.
    return _prepare(chain)[0]  # Evidência fica fora do gerador.


def _context(rows,domain=DOMAIN,budget=BUDGET):  # Constrói contexto puramente analítico para unitários.
    reference = adapter.TrainingReference(adapter._SPECS["R-GEO"],rows)  # Não é prova de proveniência.
    transform = adapter.fit_transform(reference)  # Ajusta somente linhas inventadas.
    return geo.GeoTrainingContext(reference,domain,transform,tuple(transform.transform(r) for r in rows),budget,0.)  # Isola primitiva da cadeia nominal.


def _reject(code,call):  # Verifica falha sanitizada.
    with pytest.raises(geo.GeoError) as captured:  # Exige erro fixo.
        call()  # Executa caso negativo.
    assert captured.value.code==code and str(captured.value)==code and captured.value.__cause__ is None  # Confere código e ausência de causa externa.


def test_chain(chain,context):  # TG01; confirma cotas e projeção.
    curated,split,view,receipt,schema,_ = chain  # Recupera evidência inventada.
    assert len(curated.records)==128 and len(view.records)==64 and receipt.patient_count==32  # Confere cardinalidade.
    assert split.manifest.patient_quotas=={"train":32,"validation":16,"holdout":16}  # Confere grupos.
    expected = tuple(tuple(row[f] for f in FIELDS) for row in view.records)  # Oráculo independente.
    assert context.reference.generator_rows()==expected and tuple(g.name for g in context.reference.spec.genes)==FIELDS  # Não trunca nem reordena.
    _,evidence = _prepare(chain)  # Confere vínculo por chamada separada.
    assert len(evidence.localizers)==64 and not evidence.real_data_authorized and not evidence.geometry_units_confirmed and not evidence.semantic_alignment_confirmed  # Não promove flags.
    assert not hasattr(context,"evidence") and not hasattr(context,"localizers")  # Separa custódia.


@pytest.mark.parametrize("partition",["validation","holdout","SECRET"])  # TG01; apenas objetos fictícios.
def test_nontrain(chain,partition):  # Rejeita antes do ajuste.
    _reject("GEO-E001",lambda: geo.prepare_geo(replace(chain[2],partition=partition,records=None),*chain[3:],domain=DOMAIN,budget=BUDGET))  # Não inspeciona registros.


def test_receipt(chain):  # TG01; adulteração.
    _reject("GEO-E001",lambda: geo.prepare_geo(chain[2],replace(chain[3],sample_count=999),*chain[4:],domain=DOMAIN,budget=BUDGET))  # Recusa vínculo.
    _reject("GEO-E001",lambda: geo.prepare_geo(chain[0],*chain[3:],domain=DOMAIN,budget=BUDGET))  # Recusa origem integral.


@pytest.mark.parametrize("lower,upper",[((1,2,3),(1,3,4)),((2,2,3),(1,3,4)),((True,2,3),(4,5,6)),((nan,2,3),(4,5,6)),((1,2),(4,5,6)),((1,2,3),(4,5,inf)),(("1",2,3),(4,5,6))])  # TG02.
def test_bad_domain(lower,upper):  # Rejeita limites inválidos.
    _reject("GEO-E002",lambda:geo.GeoDomain(lower,upper))  # Sem coerção.


@pytest.mark.parametrize("row,valid",[((6,30,120),True),((18,90,380),True),((5.999,40,200),False),((12,90.001,200),False),((True,40,200),False),((nan,40,200),False),((12,inf,200),False),((12,40),False),(("12",40,200),False)])  # TG02.
def test_domain(row,valid):  # Confere limites inclusivos.
    assert DOMAIN.contains(row)==valid  # Não repara.


def test_single_fit(chain,monkeypatch):  # TG03; instrumenta ajuste único.
    original = adapter.fit_transform  # Guarda implementação.
    count = []  # Conta chamadas.
    def wrapped(ref):  # Instrumenta apenas ajuste.
        count.append(1)  # Registra chamada.
        return original(ref)  # Delega.
    def forbidden(*args,**kwargs):  # Bloqueia escala histórica.
        raise AssertionError("ajuste histórico chamado")  # Interrompe teste.
    monkeypatch.setattr(adapter,"fit_transform",wrapped)  # Monitora T3.2.
    monkeypatch.setattr(evolution,"fit_scale",forbidden)  # Proíbe escala histórica.
    ctx,_ = _prepare(chain)  # Ajusta uma vez.
    geo.evolve_geo(ctx,geo.GeoConfig(2,0,17,1,0,0,0))  # Evolução mínima, 2 propostas.
    geo.fit_geo_baselines(ctx)  # Ajusta apenas distribuições.
    assert count==[1]  # Não reajusta a escala.
    _reject("GEO-E002",lambda:_prepare(chain,geo.GeoDomain((0,0,0),(4,4,4))))  # Domínio incompatível antes do fit.
    assert count==[1]  # Confere ausência de ajuste após falha.


def test_degenerate_scale():  # TG03; IQR zero não constante e constante.
    rows = ((10,40,20),)*5+((18,40,28),)  # Fixture analítica de seis linhas.
    ctx = _context(rows,geo.GeoDomain((0,0,0),(50,50,50)))  # Domínio explícito inventado.
    assert ctx.transform.centers==(10.,40.,20.) and ctx.transform.widths==(1.,1.,1.) and ctx.transform.zero_iqr==(True,True,True)  # Confere fallback.
    assert all(ctx.transform.inverse(z)==pytest.approx(r,rel=1e-12,abs=1e-12) for r,z in zip(rows,ctx.reference_z))  # Confere inversa.
    _reject("GEO-E003",lambda:geo.evolve_geo(replace(ctx,reference_z=((0,0,0),)*6),SMALL))  # Recusa contexto divergente.


def test_objective():  # TG04; oráculo analítico.
    rows = ((0,0,0),(1,0,0),(3,0,0))  # Referência de primitiva.
    assert geo._objective((2,0,0),rows,2)==(1.,-1.)  # Confere minimização.
    assert geo._objective((1,0,0),rows,1)==(0.,0.)  # Confere cópia.
    assert geo._objective((1,0,0),rows+((1,0,0),),2)==(0.,0.)  # Preserva multiplicidade.
    assert evolution.fronts([(1.,-1.),(2.,-1.),(0.,0.)])==[[0,2],[1]]  # Reutiliza Pareto.


@pytest.mark.parametrize("generations",[0,2])  # TG05; 4 ou 12 propostas.
def test_ledger(context,generations):  # Confere genealogia.
    cfg = replace(SMALL,generations=generations)  # Define orçamento.
    result = geo.evolve_geo(context,cfg)  # Gera população completa.
    assert len(result.proposals)==4*(generations+1) and len(result.final)==4 and len(result.generations)==generations+1  # Confere dimensões.
    assert result.evaluated+result.rejected==len(result.proposals) and result.fitness_distances==result.evaluated*64  # Confere contadores.
    for p in result.proposals:  # Verifica vínculo de cada proposta.
        if p.generation==0:  # Verifica fonte.
            assert p.genes==context.reference.generator_rows()[p.source] and p.parents is None  # Cópia bruta.
        else:  # Verifica descendente.
            assert all(i in result.generations[p.generation-1] for i in p.parents) and p.source is None  # Pais sobreviventes.
    assert all(context.domain.contains(p.genes) for p in result.final)  # Emissão válida.


def test_all_rejected(context,monkeypatch):  # TG05; 12 propostas, 8 rejeitadas.
    monkeypatch.setattr(geo,"vary",lambda *a:((19,40,200),None,(True,False,False),False))  # Força violação finita.
    result = geo.evolve_geo(context,SMALL)  # Executa dois ciclos.
    assert result.rejected==8 and result.evaluated==4 and all(ids==result.generations[0] for ids in result.generations)  # Mantém pais.
    assert all(p.costs is None and p.genes[0]==19 for p in result.proposals[4:])  # Não aplica clipping.


def test_no_operators(context):  # TG05; 12 propostas.
    result = geo.evolve_geo(context,replace(SMALL,crossover=0,mutation=0,sigma=0))  # Desativa operadores.
    assert all(p.genes==result.proposals[p.parents[0]].genes and p.unchanged for p in result.proposals[4:])  # Preserva cópias exatas.


@pytest.mark.parametrize("field,value",[("reference",8193),("population",257),("generations",1001),("proposals",100001),("fitness_distances",10000001),("dominance_pairs",20000001),("sampling_attempts",6401),("gmm_components_rows",1253377),("quality_distances",10000001),("knn_distances",1000001),("gradient_terms",2000001),("auc_pairs",1000001),("reference",True)])  # TG06.
def test_budget_caps(field,value):  # Recusa teto ampliado.
    _reject("GEO-E004",lambda:replace(BUDGET,**{field:value}))  # Não executa trabalho.


def test_preflight(context,monkeypatch):  # TG06; fronteiras de operações.
    assert geo._preflight(geo.GeoConfig(2,0,1,1,0,0,0),8192,BUDGET)==(2,16384,0)  # Confere geração ampliada.
    assert geo._preflight(SMALL,64,replace(BUDGET,fitness_distances=768,proposals=12,dominance_pairs=68))==(12,768,68)  # Limites exatos.
    _reject("GEO-E004",lambda:geo._preflight(SMALL,64,replace(BUDGET,fitness_distances=767)))  # Imediatamente acima.
    _reject("GEO-E004",lambda:geo._preflight(SMALL,64,replace(BUDGET,proposals=11)))  # Propostas.
    _reject("GEO-E004",lambda:geo._preflight(SMALL,64,replace(BUDGET,dominance_pairs=67)))  # Pares.
    _reject("GEO-E004",lambda:geo._preflight(replace(SMALL,k=65),64,BUDGET))  # k superior.
    _reject("GEO-E004",lambda:geo._preflight(SMALL,8193,BUDGET))  # Referência excessiva.
    def forbidden(*args,**kwargs):  # Detecta execução indevida.
        raise AssertionError("trabalho antes do preflight")  # Interrompe teste.
    monkeypatch.setattr(geo,"_objective",forbidden)  # Proíbe avaliação.
    _reject("GEO-E004",lambda:geo.evolve_geo(replace(context,budget=replace(BUDGET,fitness_distances=767)),SMALL))  # Falha antes de fitness.
    monkeypatch.setattr(legacy,"_fit_gaussian_numeric",forbidden)  # Proíbe ajuste.
    _reject("GEO-E004",lambda:geo.fit_geo_baselines(replace(context,budget=replace(BUDGET,gmm_components_rows=9791))))  # Falha antes de ajustar.


@pytest.mark.parametrize("m",[4097,8192])  # TG07; 2 propostas por execução.
def test_large_reference(m):  # Não trunca referência.
    rows = ((12,60,250),)*(m-1)+((13,61,251),)  # Mantém valor tardio distintivo.
    ctx = _context(rows)  # Ajusta referência inventada integral.
    result = geo.evolve_geo(ctx,geo.GeoConfig(2,0,1,1,0,0,0))  # G0 leve.
    assert len(ctx.reference_z)==m and ctx.reference_z[-1]!=ctx.reference_z[0] and result.fitness_distances==2*m  # Confere integralidade.


@pytest.fixture(scope="module")  # Ajusta uma vez para ensaios.
def models(context):  # Disponibiliza quatro baselines.
    return geo.fit_geo_baselines(context)  # Ajusta só treino.


@pytest.mark.parametrize("index",[0,1])  # TG08.
def test_empirical(context,models,index):  # Verifica cópias brutas.
    output = geo.sample_geo(context,models[index],size=16,seed=7,budget=BUDGET)  # Gera dezesseis linhas.
    rows = context.reference.generator_rows()  # Recupera referência.
    assert output.attempts==16 and output.accepted==16 and output.rejected==0  # Confere emissão.
    assert all(all(p[j] in {r[j] for r in rows} for j in range(3)) for p in output.population)  # Confere marginais.
    if index==0:  # Empírico copia linhas completas.
        assert all(p in rows for p in output.population)  # Coincidência exata.


def test_parametric_models(context,models):  # TG09–10; parâmetros e emissão.
    gaussian,gmm = models[2].model,models[3].model  # Recupera modelos.
    from statistics import mean  # Calcula momentos independentes.
    z = context.reference_z  # Usa escala congelada.
    assert gaussian.center==pytest.approx(tuple(mean(c) for c in zip(*z)),rel=1e-12,abs=1e-12)  # Confere média.
    for i in range(3):  # Confere covariância via fator.
        for j in range(3):  # Percorre matriz.
            expected = mean((r[i]-gaussian.center[i])*(r[j]-gaussian.center[j]) for r in z)+(.01 if i==j else 0)  # Covariância ML regularizada.
            assert sum(gaussian.lower[i][k]*gaussian.lower[j][k] for k in range(3))==pytest.approx(expected,rel=1e-12,abs=1e-12)  # Confere Cholesky.
    assert len(gmm.log_likelihood)==51 and sum(gmm.weights)==pytest.approx(1,rel=1e-12,abs=1e-12)  # Confere EM.
    assert all(w>0 for w in gmm.weights) and all(v>=.01 for row in gmm.variances for v in row)  # Confere piso.
    for model in models[2:]:  # Testa ambos.
        sample = geo.sample_geo(context,model,size=16,seed=7,budget=BUDGET)  # Emite população.
        assert len(sample.population)==16 and sample.accepted+sample.rejected==sample.attempts and all(DOMAIN.contains(r) for r in sample.population)  # Confere domínio.


def test_sampling_exhaustion(context,models,monkeypatch):  # TG09; não devolve subconjunto.
    monkeypatch.setattr(legacy.Gaussian,"draw",lambda *a:(1000.,1000.,1000.))  # Força proposta externa.
    _reject("GEO-E006",lambda:geo.sample_geo(context,models[2],size=2,seed=7,budget=replace(BUDGET,sampling_attempts=3)))  # Esgota tentativas.
    monkeypatch.setattr(legacy.Gaussian,"draw",lambda *a:(nan,0.,0.))  # Força falha numérica.
    _reject("GEO-E003",lambda:geo.sample_geo(context,models[2],size=2,seed=7,budget=BUDGET))  # Aborta sem retry.


def test_isolation(chain,context,tmp_path,monkeypatch):  # TG13; altera dados fictícios externos e metadados.
    train_ids = {row["Patient ID"] for row in chain[2].records}  # Identifica apenas treino fictício.
    outside = next(f"FAKE-P{i:03d}" for i in range(1,65) if f"FAKE-P{i:03d}" not in train_ids)  # Seleciona paciente externo inventado.
    other,evidence = _prepare(_chain(tmp_path,name="external",metadata=True,external=outside))  # Reemite vínculo válido.
    assert other.reference==context.reference and other.reference_z==context.reference_z and other.transform==context.transform  # Invariância informacional.
    assert evidence.snapshot_sha256!=chain[3].snapshot_sha256  # Vínculo pode mudar.
    def forbidden(*args,**kwargs):  # Impede I/O ou seleção integral.
        raise AssertionError("operação proibida")  # Interrompe.
    monkeypatch.setattr(Path,"open",forbidden)  # Proíbe I/O no motor.
    cfg = geo.GeoConfig(2,1,17,1,.9,1/3,.15)  # Quatro propostas por contexto.
    a,b = geo.evolve_geo(context,cfg),geo.evolve_geo(other,cfg)  # Mesmo RNG.
    assert a.proposals==b.proposals and a.generations==b.generations  # Não usa metadados na geração.


def test_forged(context,models):  # TG14; proteção de fronteira.
    _reject("GEO-E001",lambda:geo.sample_geo(replace(context),models[0],size=2,seed=1,budget=BUDGET))  # Rejeita modelo de outro contexto.
    _reject("GEO-E005",lambda:geo.sample_geo(context,replace(models[2],model=legacy.Gaussian((nan,0,0),models[2].model.lower)),size=2,seed=1,budget=BUDGET))  # Rejeita parâmetro forjado.
    result = geo.evolve_geo(context,geo.GeoConfig(2,0,1,1,0,0,0))  # Duas propostas.
    for obj in (context,models[2],result,*result.proposals):  # Verifica repr padrão.
        assert "FAKE" not in repr(obj) and "genes=" not in repr(obj) and "inspection_rows=" not in repr(obj) and "centers=" not in repr(obj)  # Não expõe conteúdo.


@pytest.mark.parametrize("field,value",[("population",True),("population",1),("generations",True),("generations",-1),("seed",-1),("seed",2**64),("seed",True),("k",0),("k",4097),("k",True),("crossover",nan),("crossover",1.1),("mutation",-.01),("mutation",True),("sigma",inf),("sigma",-1)])  # AT02/TG06.
def test_invalid_config(field,value):  # Recusa parâmetros fora do contrato antes de execução.
    code = "GEO-E001" if field in ("crossover","mutation","sigma") else "GEO-E004"  # Distingue validação de operadores e inteiros.
    _reject(code,lambda:replace(SMALL,**{field:value}))  # Não inicia geração.


def test_bad_spec_schema(chain,context):  # AT02/TG01; verifica fronteiras próprias.
    _reject("GEO-E001",lambda:geo.prepare_geo(chain[2],chain[3],{},chain[5],domain=DOMAIN,budget=BUDGET))  # Schema inválido.
    _reject("GEO-E001",lambda:geo.prepare_geo(chain[2],chain[3],chain[4],{},domain=DOMAIN,budget=BUDGET))  # Representação inválida.
    wrong = adapter.TrainingReference(adapter._SPECS["R-SEM"],context.reference.inspection_rows)  # Forja recorte incompatível.
    _reject("GEO-E001",lambda:geo.fit_geo_baselines(replace(context,reference=wrong)))  # Recusa antes de ajuste.
    _reject("GEO-E004",lambda:geo.fit_geo_baselines(replace(context,budget=replace(BUDGET,reference=63))))  # Não trunca referência.


def test_scale_overflow(chain,context,monkeypatch):  # AT02/TG03; números puramente analíticos.
    ref = adapter.TrainingReference(adapter._SPECS["R-GEO"],((-1e308,60,250),)*3+((1e308,60,250),)*3)  # IQR impossível em float.
    monkeypatch.setattr(adapter,"prepare_reference",lambda *a:(ref,None))  # Isola a fronteira numérica, não a proveniência.
    wide = geo.GeoDomain((-1.1e308,30,120),(1.1e308,90,380))  # Domínio finito explícito.
    _reject("GEO-E003",lambda:_prepare(chain,wide))  # Rejeita overflow no ajuste.
    bad = replace(context.transform,widths=(0.,1.,1.))  # Forja parâmetro incompatível.
    _reject("GEO-E003",lambda:geo.fit_geo_baselines(replace(context,transform=bad)))  # Não refaz ajuste.
    _reject("GEO-E003",lambda:geo._objective((1e308,0,0),((-1e308,0,0),),1))  # Distância não finita.


def test_budget_boundaries(context,models,monkeypatch):  # AT02/TG06; sem executar máximos.
    exact = replace(BUDGET,reference=6,population=2,generations=0,proposals=2,fitness_distances=12,dominance_pairs=0)  # Teto reduzido verificável.
    assert geo._preflight(geo.GeoConfig(2,0,0,6,0,0,0),6,exact)==(2,12,0)  # Fronteiras simultâneas.
    _reject("GEO-E004",lambda:geo._preflight(geo.GeoConfig(2,1,0,6,0,0,0),6,exact))  # Gerações excedidas.
    _reject("GEO-E004",lambda:geo._preflight(geo.GeoConfig(3,0,0,6,0,0,0),6,exact))  # População excedida.
    _reject("GEO-E004",lambda:geo._preflight(geo.GeoConfig(2,0,0,1,0,0,0),5,BUDGET))  # Referência abaixo do mínimo.
    def forbidden(*args,**kwargs):  # Impede sorteio após erro.
        raise AssertionError("sorteio antes de preflight")  # Falha se alcançado.
    monkeypatch.setattr(legacy.Gaussian,"draw",forbidden)  # Espiona trabalho paramétrico.
    for size,seed,budget in ((True,7,BUDGET),(1,7,BUDGET),(2,True,BUDGET),(2,7,replace(BUDGET,sampling_attempts=1))):  # Violações isoladas.
        _reject("GEO-E004",lambda:geo.sample_geo(context,models[2],size=size,seed=seed,budget=budget))  # Falha antes de sortear.


def test_gmm_exact_budget():  # AT01/TG06/TG09; 6*3*51=918.
    ctx = _context(((12,60,250),)*6,budget=replace(BUDGET,gmm_components_rows=918))  # Referência constante.
    models = geo.fit_geo_baselines(ctx)  # Ajusta no limite.
    assert models[2].model.center==(0.,0.,0.)  # Média de constante.
    assert models[2].model.lower==((.1,0.,0.),(0.,.1,0.),(0.,0.,.1))  # Ridge de covariância zero.
    assert models[3].model.weights==pytest.approx((1/3,)*3,rel=1e-12,abs=1e-12)  # Mistura degenerada regularizada.
    assert all(row==(.01,.01,.01) for row in models[3].model.variances)  # Piso explícito.
    _reject("GEO-E004",lambda:geo.fit_geo_baselines(replace(ctx,budget=replace(ctx.budget,gmm_components_rows=917))))  # Um abaixo do necessário.


@pytest.mark.parametrize("step",[0,50])  # AT01/TG10; falha intermediária ou final.
def test_gmm_insufficient_mass(monkeypatch,step):  # Força massa nula controladamente no E-step.
    ctx = _context(((12,60,250),)*6)  # Referência constante, sem dados reais.
    original = legacy.exp  # Preserva exponencial fora da injeção.
    calls = 0  # Conta avaliações de componente.
    def collapse(value):  # Instrumenta apenas exp usada no EM.
        nonlocal calls  # Atualiza contador local.
        index = calls  # Identifica componente e etapa.
        calls += 1  # Conta chamada.
        return 0. if index//18==step and index%3==2 else original(value)  # Anula um componente na etapa fixada.
    monkeypatch.setattr(legacy,"exp",collapse)  # Não modifica algoritmo histórico.
    _reject("GEO-E005",lambda:geo.fit_geo_baselines(ctx))  # Exige erro fixo sem saída parcial.
    assert calls==18*(step+1)  # Distingue falha precoce e diagnóstico final.


def test_gmm_nonfinite(monkeypatch):  # AT01/TG10; não finitude no ajuste.
    ctx = _context(((12,60,250),)*6)  # Fixture analítica constante.
    monkeypatch.setattr(legacy,"exp",lambda value:nan)  # Injeta aritmética inválida no EM.
    _reject("GEO-E005",lambda:geo.fit_geo_baselines(ctx))  # Nenhum modelo inválido é retornado.


def test_gmm_terciles(monkeypatch):  # AT01/TG10; verifica inicialização lexicográfica inclusive empates.
    from math import log,exp  # Oráculo independente de log-densidade.
    from statistics import mean  # Calcula momentos dos grupos.
    rows = ((12,65,260),(12,55,245),(13,63,255),(12,55,240),(13,50,230),(12,60,250))  # Empates de primeira e segunda coordenadas.
    ctx = _context(rows)  # Escala única.
    z = ctx.reference_z  # Entrada efetiva.
    ordered = sorted(z)  # Ordem lexicográfica especificada.
    groups = (ordered[:2],ordered[2:4],ordered[4:])  # Tercis iguais de seis.
    scores = []  # Oráculo da primeira observação em cada componente.
    for group in groups:  # Calcula parâmetros iniciais.
        center = tuple(mean(c) for c in zip(*group))  # Média de cada tercil.
        var = tuple(max(.01,mean((r[j]-center[j])**2 for r in group)) for j in range(3))  # Variância diagonal com piso.
        scores.append(log(1/3)-.5*sum(log(v)+(x-c)**2/v for x,c,v in zip(z[0],center,var)))  # Log-densidade.
    first = []  # Retém três argumentos da primeira normalização.
    def capture(value):  # Espiona argumentos sem alterar matemática.
        if len(first)<3:  # Limita diagnóstico.
            first.append(value)  # Retém apenas escores analíticos.
        return exp(value)  # Preserva cálculo.
    monkeypatch.setattr(legacy,"exp",capture)  # Captura inicialização.
    model = geo.fit_geo_baselines(ctx)[3].model  # Executa EM previsto.
    assert first==pytest.approx([v-max(scores) for v in scores],rel=1e-12,abs=1e-12)  # Confere tercis e desempates.
    reversed_model = geo.fit_geo_baselines(_context(tuple(reversed(rows))))[3].model  # Permuta somente ordem de entrada.
    assert reversed_model.weights==pytest.approx(model.weights,rel=1e-12,abs=1e-12)  # Mesma solução nesta fixture.
    for a,b in zip(reversed_model.centers,model.centers,strict=True):  # Confere centros.
        assert a==pytest.approx(b,rel=1e-12,abs=1e-12)  # Não exige igualdade bit a bit.


def test_raw_baseline_rng(context,models,monkeypatch):  # AT02/TG08; cópia e RNG isolado.
    import random  # Examina RNG global sem alterá-lo.
    state = random.getstate()  # Captura estado inicial.
    calls = []  # Conta inversas da validação de contexto.
    original = adapter.ContinuousTransform.inverse  # Guarda inversa existente.
    def inverse(self,row):  # Instrumenta todas as inversas.
        calls.append(1)  # Conta apenas chamadas.
        return original(self,row)  # Preserva aritmética.
    monkeypatch.setattr(adapter.ContinuousTransform,"inverse",inverse)  # Espiona round-trip.
    rows = context.reference.generator_rows()  # Obtém entrada bruta.
    for model in models[:2]:  # Verifica métodos sem modelo.
        calls.clear()  # Zera contador local.
        a = geo.sample_geo(context,model,size=16,seed=123,budget=BUDGET)  # Gera saída.
        rng = Random(123)  # Oráculo de RNG privado.
        expected = tuple(rng.choice(rows) for _ in range(16)) if model.method=="empirical" else tuple(tuple(rng.choice(c) for c in zip(*rows)) for _ in range(16))  # Reproduz escolhas brutas.
        assert a.population==expected and len(calls)==len(rows)  # Só inversas de validação, nenhuma na emissão.
        assert random.getstate()==state  # RNG global intacto.


def test_post_prepare_isolation(chain,monkeypatch,capsys):  # AT02/TG13–14; origem alterada após preparo.
    from copy import deepcopy  # Isola fixture compartilhada.
    view = deepcopy(chain[2])  # Cria seleção fictícia independente.
    ctx,evidence = geo.prepare_geo(view,*chain[3:],domain=DOMAIN,budget=BUDGET)  # Prepara fronteira.
    before = ctx.reference.generator_rows()  # Guarda genes imutáveis.
    view.records[0][FIELDS[0]] = 17.  # Altera somente origem fictícia.
    assert ctx.reference.generator_rows()==before and not evidence.real_data_authorized  # Preserva contexto e flags.
    def forbidden(*args,**kwargs):  # Proíbe acesso à origem e I/O.
        raise AssertionError("acesso indevido")  # Interrompe teste.
    monkeypatch.setattr(adapter,"prepare_reference",forbidden)  # Bloqueia reprojeção.
    monkeypatch.setattr(adapter,"validate_partition",forbidden)  # Bloqueia seleção integral.
    monkeypatch.setattr(adapter,"fit_transform",forbidden)  # Bloqueia novo ajuste.
    monkeypatch.setattr(Path,"open",forbidden)  # Bloqueia I/O de Path.
    monkeypatch.setattr("builtins.open",forbidden)  # Bloqueia I/O direto.
    model = geo.GeoBaseline(ctx,"empirical",None,0.)  # Modelo sem ajuste.
    sample = geo.sample_geo(ctx,model,size=2,seed=17,budget=BUDGET)  # Consome apenas contexto.
    assert all(row in before for row in sample.population)  # Não usa origem alterada.
    _reject("GEO-E001",lambda:geo.sample_geo(ctx,replace(model,context=object()),size=2,seed=17,budget=BUDGET))  # Falha sanitizada.
    captured = capsys.readouterr()  # Inspeciona saída de sucesso e erro.
    assert captured.out==captured.err==""  # Nenhum conteúdo na saída padrão.
