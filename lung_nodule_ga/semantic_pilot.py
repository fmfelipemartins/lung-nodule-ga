"""Orquestração do piloto R-SEM9; a CLI gera exclusivamente dados artificiais."""  # Nenhum acesso a dados reais pela CI.
import argparse  # Interface artificial explícita.
import csv  # Serializa somente a origem fictícia.
import json  # Resultados agregados.
from collections import Counter  # Conta grupos de pacientes.
from dataclasses import asdict, dataclass  # Configuração explícita.
from hashlib import sha256  # Deriva sementes por finalidade.
from pathlib import Path  # Caminhos da execução artificial.
from random import Random  # Lei artificial reproduzível.
from statistics import median  # Agrega cinco sementes.
from tempfile import TemporaryDirectory  # Custódia descartável da fixture.

from . import integration, typed_integration as typed, semantic_baselines as baselines, semantic_evaluation as evaluation, typed_evaluation as ev  # Motor e avaliação.
from math import comb  # Orçamento de dispersão.
from .curation import curate_records  # Preserva anotações.
from .demo_selection import DemoSelectionConfig, prepare_demo_reference, _patient_order  # Seleção de referência agrupada.
from .expansion import expand_records  # Expansão simultânea.
from .loader import load_records  # Leitura segura.
from .provenance import read_schema  # Schema versionado.
from .split import SplitConfig, split_records, prepare_partition, validate_partition, GROUP_BY  # Segregação agrupada.

METHODS = ("nsga2","empirical","independent_marginals","joint_discrete","categorical_mixture")  # Ordem M01–M05.
DOMAIN = typed.TypedDomain(integration._SPECS["R-SEM9"],(),())  # Nove genes, sem medidas contínuas.
GENES = tuple(g.name for g in DOMAIN.spec.genes)  # Projeção em ordem do CSV.
VERSION = "sem9-pilot-v0.3-candidate"  # Preserva domínio histórico das sementes.
FULL_QUALITY_LIMIT = 25_000_000  # Teto explícito do piloto integral.


@dataclass(frozen=True)  # Parâmetros da execução.
class SemanticPlan:  # Configuração inicial do piloto.
    seeds: tuple[int, ...] = (101,203,307,409,503)  # Sementes principais.
    population: int = 64  # Indivíduos por fluxo.
    generations: int = 20  # Ciclos evolutivos.
    reference_target: int = 512  # Alvo da referência.
    reference_maximum: int = 607  # Teto compatível com seleção existente.
    reference_seed: int = 19  # Ordenação de pacientes de treino.
    k: int = 5  # Suporte empírico.
    crossover: float = .9  # Herança uniforme.
    mutation: float = 1/9  # Por gene.
    split_seed: int = 20261206  # Segregação artificial.
    fixture_seed: int = 701  # Lei artificial.
    mixture_iterations: int = 100  # Teto do EM.
    reference_mode: str = "reduced"  # Seleção histórica ou treinamento integral.

    def __post_init__(self):  # Valida configuração antes da execução.
        typed._require(type(self.reference_mode) is str and self.reference_mode in ("reduced","full"),"SEM-P001")  # Modalidade explícita.
        typed._require(type(self.seeds) is tuple and 1<=len(self.seeds)<=5 and all(typed._integer(s,0,2**64-1) for s in self.seeds) and len(set(self.seeds))==len(self.seeds),"SEM-P001")  # Seeds distintas.
        typed._require(typed._integer(self.population,4,64) and typed._integer(self.generations,0,20) and typed._integer(self.reference_target,6,607) and typed._integer(self.reference_maximum,self.reference_target,607),"SEM-P001")  # Limites operacionais.
        typed._require(all(typed._integer(s,0,2**64-1) for s in (self.reference_seed,self.split_seed,self.fixture_seed)) and typed._integer(self.k,1,self.reference_target),"SEM-P001")  # Vizinhança e seeds.
        typed._require(all(typed._number(p) and 0<=p<=1 for p in (self.crossover,self.mutation)) and typed._integer(self.mixture_iterations,1,100),"SEM-P001")  # Operadores e EM.


def budget_for_plan(plan):  # Escolhe o orçamento sem modificar os padrões históricos.
    plan.__post_init__()  # Revalida modalidade.
    return typed.TypedBudget(quality_distances=FULL_QUALITY_LIMIT) if plan.reference_mode=="full" else typed.TypedBudget()  # Apenas qualidade muda.


def select_reference(train,train_receipt,schema,plan):  # Mesma seleção no preflight e no executor.
    plan.__post_init__()  # Valida modalidade.
    typed._require(train.partition=="train" and train_receipt.partition=="train","SEM-P002")  # Somente treino.
    if plan.reference_mode=="full":  # Usa recibo e visão nativos.
        validate_partition(train,train_receipt,schema)  # Confere vínculo sem selecionar linhas.
        return train,train_receipt  # Preserva ordem e multiplicidade.
    reference,receipt,_ = prepare_demo_reference(train,train_receipt,schema,DemoSelectionConfig(plan.reference_seed,plan.reference_target,plan.reference_maximum))  # Caminho histórico.
    return reference,receipt  # Sem modificar a origem.


def derive_seed(seed: int, purpose: str, method: str = "") -> int:  # Fluxos aleatórios separados.
    payload = json.dumps([VERSION,seed,purpose,method],separators=(",",":"),ensure_ascii=True).encode("ascii")  # Domínio inequívoco.
    return int.from_bytes(sha256(payload).digest()[:8],"big")  # Seed de 64 bits.


def _project(records):  # Projeta apenas os nove genes.
    rows = tuple(tuple(row[name] for name in GENES) for row in records)  # Mantém ordem e multiplicidade.
    typed._require(bool(rows) and all(DOMAIN.contains(row) for row in rows),"SEM-P002")  # Não corrige categorias.
    return rows  # Nenhum identificador no genótipo.


def _allocate_roles(records,seed,target,limit):  # Prefixos completos, sem reutilização de paciente.
    counts = Counter(row[GROUP_BY] for row in records)  # Grupos elegíveis.
    order = iter(sorted(counts,key=lambda p:_patient_order(p,seed)))  # Ordenação sem consultar atributos.
    groups, populations = [], []  # Quatro papéis.
    for _ in range(4):  # V1–V4.
        chosen,total = set(),0  # Novo conjunto.
        while total<target:  # Primeiro prefixo que alcança o alvo.
            patient = next(order,None)  # Sem saltar grupos.
            typed._require(patient is not None,"SEM-P003")  # Recusa conjunto insuficiente.
            chosen.add(patient)  # Preserva grupo inteiro.
            total += counts[patient]  # Contagem real.
            typed._require(total<=limit,"SEM-P003")  # Não trunca.
        groups.append(chosen)  # Identidade interna.
        populations.append(_project([r for r in records if r[GROUP_BY] in chosen]))  # Ordem original.
    typed._require(len(set().union(*groups))==sum(map(len,groups)),"SEM-P003")  # Disjunção entre papéis.
    return tuple(populations),tuple(map(len,groups))  # Somente cardinalidade de pacientes fora da função.


def _positive(rows):  # Controle tecnológico deliberadamente deslocado, não gerador.
    high = tuple(g.reference_domain[-1] for g in DOMAIN.spec.genes)  # Extremo documental válido.
    return tuple(high for _ in rows)  # Preserva tamanho, não afirma plausibilidade clínica.


def _generate(context,model,method,seed,plan,budget):  # Uma geração independente por fluxo.
    if method=="nsga2":  # Braço evolutivo.
        config = typed.TypedConfig(plan.population,plan.generations,seed,plan.k,plan.crossover,plan.mutation,0.)  # Sem mutação gaussiana.
        result = typed.evolve_typed(context,config)  # Evolução completa.
        population = tuple(q.genes for q in result.final)  # Sobreviventes.
        evidence = evaluation.summarize_evolution(context,result)  # Histórico agregado.
        return population,evidence  # Sem ledger exportado.
    sample = baselines.sample_semantic(context,model,size=plan.population,seed=seed,budget=budget)  # Baseline comum.
    return sample.population,{"attempts":sample.attempts,"accepted":sample.accepted,"rejected":sample.rejected}  # Apenas contadores.


def _medians(conditions):  # Síntese sem selecionar sementes favoráveis.
    result = {}  # Um bloco por método.
    for method in METHODS:  # Ordem fixa.
        rows = [r for r in conditions if r["method"]==method]  # Todas as sementes.
        result[method] = {key:median(r["quality"][key] for r in rows) for key in ("nearest_mean","nearest_median","reverse_mean","internal_distance_mean","unique_fraction","novel_profile_fraction","exact_match_rate")}  # Qualidade.
        result[method]["energy_reference"] = median(r["quality"]["train"]["energy_v"] for r in rows)  # Fidelidade R.
        result[method]["energy_validation"] = median(r["quality"]["comparison"]["energy_v"] for r in rows)  # Fidelidade V2.
        result[method]["profile_tv_validation"] = median(r["quality"]["comparison"]["profile_tv"] for r in rows)  # Perfis completos.
        for classifier in ("knn","logistic"):  # Dois avaliadores.
            for metric in ("balanced_accuracy","roc_auc"):  # Métricas operacionais.
                result[method][classifier+"_"+metric] = median(r["discrimination"][classifier][metric] for r in rows)  # Mediana das sementes.
    return result  # Não constitui ranking clínico.


@typed._guard("SEM-P004")  # Erro controlado sem linhas individuais.
def run_semantic_pilot(train,train_receipt,validation,validation_receipt,schema,representation,*,plan=SemanticPlan(),budget=typed.TypedBudget()):  # Consome somente treino e validação já preparados.
    typed._require(type(plan) is SemanticPlan,"SEM-P001")  # Plano explícito.
    plan.__post_init__()  # Revalida.
    typed._require(train.partition=="train" and validation.partition=="validation","SEM-P002")  # Reserva final nunca recebida.
    validate_partition(train,train_receipt,schema)  # Recibos nativos.
    validate_partition(validation,validation_receipt,schema)  # Recibos nativos.
    typed._require((train.snapshot_sha256,train.schema_sha256,train.manifest_sha256)==(validation.snapshot_sha256,validation.schema_sha256,validation.manifest_sha256),"SEM-P002")  # Mesma origem.
    typed._require(not ({r[GROUP_BY] for r in train.records}&{r[GROUP_BY] for r in validation.records}),"SEM-P002")  # Disjunção por paciente.
    reference,receipt = select_reference(train,train_receipt,schema,plan)  # Uma referência comum aos cinco métodos.
    context,_ = typed.prepare_typed(reference,receipt,schema,representation,recorte="R-SEM9",domain=DOMAIN,budget=budget)  # Ajuste somente R.
    _project(validation.records)  # Valida integralmente o recorte externo antes de gerar.
    allocations = {s:_allocate_roles(validation.records,derive_seed(s,"roles"),plan.population,budget.population) for s in plan.seeds}  # Todos os papéis antes da geração.
    reference_energy = None  # Comportamento histórico reduzido.
    if plan.reference_mode=="full":  # Verifica a agenda integral antes do cálculo quadrático.
        m,n = receipt.sample_count,plan.population  # Denominadores efetivos.
        typed._preflight(typed.TypedConfig(n,plan.generations,plan.seeds[0],plan.k,plan.crossover,plan.mutation,0.),m,budget,0)  # Fitness inalterado.
        for (v1,v2,v3,v4),_ in allocations.values():  # Todos os papéis já alocados.
            a,b,c,d = map(len,(v1,v2,v3,v4))  # Cardinalidades.
            base,_,_ = ev._quality_counts(m,n,b,0,budget,9)  # Custo lógico.
            typed._require(base+comb(n,2)<=budget.quality_distances,"TYP-E004")  # Inclui dispersão.
            for fit_size,test_size,auc in ((a+n,c+n,c*n),(a+b,c+d,c*d)):  # Métodos e controles.
                typed._require(fit_size*test_size<=budget.knn_distances and evaluation.STEPS*fit_size*171<=evaluation.MAX_GRADIENT_TERMS and auc<=budget.auc_pairs,"TYP-E004")  # Discriminação.
        reference_energy = ev._prepare_reference_energy(context,budget)  # Uma vez por execução, sem alterar a métrica.
    conditions,controls,fits = [],[],[]  # Relatórios completos.
    for seed in plan.seeds:  # Uma condição por método e seed.
        (v1,v2,v3,v4),patients = allocations[seed]  # Papéis separados.
        models = baselines.fit_semantic_baselines(context,seed=derive_seed(seed,"fit","categorical_mixture"),max_iterations=plan.mixture_iterations)  # Ajuste compartilhado por finalidade.
        mixture = models[-1]  # Evidência de EM.
        fits.append({"seed":seed,"fit_seed":mixture.fit_seed,"iterations":mixture.iterations,"converged":mixture.converged,"objective_history":mixture.objective_history})  # Sem parâmetros individuais.
        for method,model in zip(METHODS,(None,*models),strict=True):  # Cinco braços.
            fit_seed,test_seed = (derive_seed(seed,purpose,method) for purpose in ("discriminator_fit","discriminator_test"))  # Fluxos separados.
            fit,fit_info = _generate(context,model,method,fit_seed,plan,budget)  # Geração para treino discriminativo.
            test,test_info = _generate(context,model,method,test_seed,plan,budget)  # Geração para teste.
            quality = evaluation.describe_semantic(context,test,comparison=v2,budget=budget,_reference_energy=reference_energy)  # População integral.
            discrimination = evaluation.discriminate_semantic(context,v1,fit,v3,test,budget=budget)  # Ajuste e teste disjuntos.
            conditions.append({"seed":seed,"method":method,"fit_seed":fit_seed,"test_seed":test_seed,"generation_fit":fit_info,"generation_test":test_info,"quality":quality,"discrimination":discrimination})  # Somente agregados.
        for control,positive_fit,positive_test in (("negative",v2,v4),("positive",_positive(v2),_positive(v4))):  # Controles externos.
            metrics = evaluation.discriminate_semantic(context,v1,positive_fit,v3,positive_test,budget=budget,control=control)  # Não retroalimenta geração.
            lower,upper = (.35,.65) if control=="negative" else (.75,1.)  # Faixas diagnósticas candidatas.
            checks = {c:all(lower<=metrics[c][m]<=upper for m in ("balanced_accuracy","roc_auc")) for c in ("knn","logistic")}  # Sem gate de superioridade.
            controls.append({"seed":seed,"control":control,"role_patients":patients,"metrics":metrics,"diagnostic_pass":checks})  # Preserva resultados negativos.
    expected = len(plan.seeds)*len(METHODS)  # Cardinalidade.
    typed._require(len(conditions)==expected and len(controls)==2*len(plan.seeds),"SEM-P004")  # Sem saída parcial.
    report = {"protocol":VERSION,"representation":"R-SEM9","plan":asdict(plan),"reference_size":receipt.sample_count,"reference_patients":receipt.patient_count,"validation_size":validation_receipt.sample_count,"validation_patients":validation_receipt.patient_count,"conditions":conditions,"controls":controls,"mixture_fits":fits,"medians":_medians(conditions),"flow_count":2*expected,"final_individual_count":2*expected*plan.population,"evolution_count":2*len(plan.seeds),"holdout_used":False}  # Relatório agregado.
    if reference_energy is not None:  # Separa custo único e avaliações subsequentes.
        report["reference_energy_work"] = {"distances":receipt.sample_count**2,"seconds":reference_energy.seconds}  # Nenhum perfil ou termo privado exportado.
    return report  # Completo.


def _fixture(path,schema,patients,seed):  # Lei inventada, independente de qualquer CSV real.
    rng = Random(seed)  # RNG privado.
    with path.open("x",encoding="utf-8",newline="") as stream:  # Arquivo novo temporário.
        writer = csv.DictWriter(stream,fieldnames=[*schema["identifiers"],*schema["annotation_fields"]],lineterminator="\n")  # Cabeçalho canônico.
        writer.writeheader()  # Escreve cabeçalho.
        for p in range(patients):  # Pacientes fictícios.
            regime = rng.choices((1,3,4),weights=(4,3,2),k=1)[0]  # Dependência latente.
            rows = []  # Quatro anotações correlacionadas.
            for _ in range(4):  # Uma amostra por anotação.
                values = []  # Nove categorias.
                for i,gene in enumerate(DOMAIN.spec.genes):  # Lei por tipo.
                    if i==1:  # Estrutura interna.
                        value = rng.choices((1,2,3),weights=(6,2,1) if regime==1 else (2,5,2),k=1)[0]  # Categoria 4 reservada ao controle extremo.
                    elif i==2:  # Calcificação.
                        value = rng.choices((1,2,3,4,5,6),weights=(1,1,2,1,2,7) if regime>=3 else (3,3,3,1,1,2),k=1)[0]  # Dependência artificial.
                    else:  # Ordinal.
                        value = max(1,min(5,regime+rng.choice((-1,0,0,0,1))))  # Lei ordinal inventada.
                    values.append(value)  # Gene.
                rows.append(tuple(values))  # Anotação.
            record = dict(zip(schema["identifiers"],(f"FAKE-SEM9-{p:04d}","FAKE-STUDY","FAKE-SERIES","1"),strict=True))  # Identificadores inventados.
            for field in schema["annotation_fields"]:  # Campos legados exigidos pelo leitor, sem uso gerativo.
                values = [row[GENES.index(field)] for row in rows] if field in GENES else [[1,2,3]]*4 if field=="Nodule Centroid" else [10.]*4  # Valores geométricos fictícios constantes.
                record[field] = repr(values)  # Listas alinhadas.
            writer.writerow(record)  # Um registro por paciente fictício.


def run_artificial(*,plan=SemanticPlan(),patients=512):  # Único ingresso usado pela CI.
    typed._require(typed._integer(patients,40,512),"SEM-P001")  # Fixture limitada.
    docs = Path(__file__).resolve().parents[1]/"docs"/"dados"  # Apenas contratos versionados.
    schema = read_schema(docs/"schema.json")  # Schema.
    representation = json.loads((docs/"representacao_candidata.json").read_text(encoding="utf-8"))  # Contrato histórico.
    with TemporaryDirectory(prefix="sem9-artificial-") as directory:  # Sem dados persistentes.
        source = Path(directory)/"fixture.csv"  # Origem inventada.
        _fixture(source,schema,patients,plan.fixture_seed)  # Gera localmente.
        curated = curate_records(expand_records(load_records(source,schema),schema),schema)  # Cadeia nativa.
        split = split_records(curated,schema,SplitConfig(plan.split_seed,(70,15,15)))  # Grupos 70:15:15.
        train,train_receipt = prepare_partition(curated,split,schema,"train")  # Somente treino.
        validation,validation_receipt = prepare_partition(curated,split,schema,"validation")  # Somente validação.
        report = run_semantic_pilot(train,train_receipt,validation,validation_receipt,schema,representation,plan=plan,budget=budget_for_plan(plan))  # Reserva não entregue.
    report["source"] = {"kind":"artificial","patients":patients,"source_records":patients,"annotations":patients*4,"split_weights":(70,15,15)}  # Proveniência da fixture.
    return report  # Agregados artificiais.


def write_artificial_report(report,destination):  # Persistência limitada à CLI artificial.
    typed._require(report.get("source",{}).get("kind")=="artificial","SEM-P005")  # Não aceita relatório sem rótulo artificial.
    destination.mkdir(parents=True,exist_ok=False)  # Nunca sobrescreve.
    with (destination/"report.json").open("x",encoding="utf-8") as stream:  # Saída nova.
        json.dump(report,stream,ensure_ascii=False,indent=2,allow_nan=False)  # JSON finito.
    import matplotlib  # Dependência já instalada no grupo notebook.
    matplotlib.use("Agg")  # Renderização sem tela.
    import matplotlib.pyplot as plt  # Importa depois do backend.
    labels = [f"M{i+1:02d}" for i in range(5)]  # Identificadores de métodos.
    fig,axes = plt.subplots(2,2,figsize=(10,7),layout="constrained")  # Quatro métricas discriminativas.
    for ax,key in zip(axes.flat,("knn_balanced_accuracy","knn_roc_auc","logistic_balanced_accuracy","logistic_roc_auc"),strict=True):  # Mesma escala.
        ax.bar(labels,[report["medians"][m][key] for m in METHODS])  # Medianas reais do piloto artificial.
        ax.axhline(.5,linestyle="--",color="gray")  # Referência ao acaso.
        ax.set(ylim=(0,1),title=key)  # Eixo completo.
    fig.suptitle("R-SEM9 — piloto artificial: discriminação")  # Distingue dados fictícios.
    fig.savefig(destination/"discrimination.png",dpi=150)  # Exporta.
    plt.close(fig)  # Libera memória.
    fig,axes = plt.subplots(2,2,figsize=(10,7),layout="constrained")  # Comparação de qualidade.
    for ax,key in zip(axes.flat,("energy_validation","nearest_mean","reverse_mean","internal_distance_mean"),strict=True):  # Métricas em escala própria.
        ax.bar(labels,[report["medians"][m][key] for m in METHODS])  # Agregados.
        ax.set_title(key)  # Sem interpretação de superioridade.
    fig.suptitle("R-SEM9 — piloto artificial: qualidade")  # Título.
    fig.savefig(destination/"quality.png",dpi=150)  # Exporta.
    plt.close(fig)  # Libera memória.
    fig,axes = plt.subplots(1,2,figsize=(10,4),layout="constrained")  # Trajetórias das cinco sementes.
    for condition in report["conditions"]:  # Todas as condições.
        if condition["method"]!="nsga2":  # Só há evolução em M01.
            continue  # Ignora baselines.
        history = condition["generation_test"]["history"]  # Fluxo de teste completo.
        for ax,key in zip(axes,("support_mean","novelty_mean"),strict=True):  # Objetivos.
            ax.plot([h["generation"] for h in history],[h[key] for h in history],label=str(condition["seed"]))  # Uma linha por seed.
            ax.set(xlabel="Geração",title=key)  # Rotula.
    for ax in axes:  # Legenda.
        ax.legend()  # Sementes.
    fig.suptitle("R-SEM9 — piloto artificial: dinâmica evolutiva")  # Título.
    fig.savefig(destination/"evolution.png",dpi=150)  # Exporta.
    plt.close(fig)  # Libera memória.


def main():  # CLI exclusivamente artificial.
    parser = argparse.ArgumentParser(description="Piloto artificial R-SEM9, sem entrada de dados reais")  # Declara escopo.
    parser.add_argument("--output",type=Path,required=True)  # Apenas destino.
    args = parser.parse_args()  # Argumentos.
    report = run_artificial()  # Configuração nominal fixa.
    write_artificial_report(report,args.output)  # Artefatos artificiais.
    print(json.dumps({"protocol":report["protocol"],"flow_count":report["flow_count"],"final_individual_count":report["final_individual_count"],"conditions":len(report["conditions"]),"controls":len(report["controls"]),"medians":report["medians"]},allow_nan=False))  # Log agregado.


if __name__=="__main__":  # Execução como módulo.
    main()  # Sem acesso a CSV real.
