"""Piloto SEM9 em custódia local; nunca executar com CSV real na CI."""  # Protocolo exploratório, sem autorização de divulgação.
import argparse  # CLI local explícita.
from collections import Counter  # Contagens de domínio e de grupos.
from dataclasses import asdict  # Parâmetros versionados.
from datetime import datetime, timezone  # Instante da execução.
from hashlib import sha256  # Integridade da origem e das saídas.
from importlib.metadata import version  # Versões do ambiente.
import json  # Relatórios locais.
from math import comb  # Orçamento de avaliação.
import os  # Bloqueio de CI.
from pathlib import Path  # Custódia local.
import subprocess  # Identidade do checkout.
import sys  # Ambiente Python.

from . import loader, semantic_pilot as pilot, semantic_evaluation as evaluation, typed_integration as typed, typed_evaluation as ev  # Infraestrutura já testada.
from .curation import curate_records  # Preserve-only.
from .expansion import expand_records  # Expansão posicional.
from .pilot_local import _read_source, _contracts  # Leitura privada existente.
from . import pilot_persistence as archive  # Proteção de destinos.
from .split import SplitConfig, prepare_partition, split_records, GROUP_BY  # SG01.
from .integrated_persistence import _ordinary  # Recusa links e reparse points.

ROOT = Path(__file__).resolve().parents[1]  # Checkout, não raiz dos dados.


def _local_only() -> None:  # Verifica o ambiente antes de acessar arquivos de pesquisa.
    typed._require(not any(os.environ.get(k) for k in ("CI","GITHUB_ACTIONS","RUNNER_ENVIRONMENT")),"SEM-L001")  # Bloqueia execução local em CI declarada.


def _destination(output: Path) -> None:  # Exige diretório novo fora do repositório.
    archive._destination(output,output.parent,archive._LOCAL)  # Reutiliza verificações de custódia e nome.
    typed._require(not any((p/".git").exists() for p in (output.parent,*output.parent.parents)),"SEM-L002")  # Não grava em outro checkout.
    typed._require(not output.exists() and not output.is_symlink(),"SEM-L002")  # Nunca sobrescreve.


def _metadata() -> dict:  # Proveniência sem consultar a origem.
    def git(*args):  # Comandos somente leitura.
        return subprocess.run(("git","-C",str(ROOT),*args),check=True,capture_output=True,text=True,timeout=30).stdout.strip()  # Sem exibir caminhos.
    typed._require(not git("status","--porcelain","--untracked-files=no"),"SEM-L003")  # Código versionado sem alterações rastreadas.
    files = sorted((*ROOT.joinpath("lung_nodule_ga").glob("*.py"),ROOT/"docs/dados/schema.json",ROOT/"docs/dados/representacao_candidata.json",ROOT/"pyproject.toml",ROOT/"uv.lock"))  # Inventário do código e contratos.
    return {"commit":git("rev-parse","HEAD"),"python":sys.version.split()[0],"platform":sys.platform,"pandas":version("pandas"),"files":{str(p.relative_to(ROOT).as_posix()):sha256(p.read_bytes()).hexdigest() for p in files}}  # Impressões locais.


def _domain_counts(records) -> dict:  # Inspeção de admissibilidade, sem imputer.
    invalid = {g.name:Counter() for g in pilot.DOMAIN.spec.genes}  # Ocorrências por gene.
    affected = 0  # Anotações com pelo menos uma violação.
    for row in records:  # Não altera registros.
        bad = False  # Estado da anotação.
        for gene in pilot.DOMAIN.spec.genes:  # Somente semântica.
            value = row[gene.name]  # Valor original interpretado.
            if type(value) is not int or value not in gene.reference_domain:  # Contrato estrito.
                invalid[gene.name][str(value)] += 1  # Código e frequência, somente no relatório privado.
                bad = True  # Uma ou mais exceções.
        affected += int(bad)  # Não conta uma anotação duas vezes.
    return {"annotations":len(records),"invalid_annotations":affected,"invalid_codes_by_gene":{k:dict(v) for k,v in invalid.items() if v}}  # Sem identificadores.


def _prepare(raw: bytes,schema: dict,representation: dict,plan: pilot.SemanticPlan,budget: typed.TypedBudget):  # Núcleo também testável em fixture artificial.
    plan.__post_init__()  # Valida configuração.
    budget.__post_init__()  # Tetos.
    limits = loader.IngestionLimits()  # Leitura limitada.
    loader._validate_contract(schema)  # Mesmo contrato da ingestão nativa.
    ingestion = loader._parse_records(loader._decode_text(raw,limits),schema,limits)  # Interpreta os mesmos bytes verificados.
    curated = curate_records(expand_records(ingestion,schema),schema)  # Preserva todas as anotações.
    config = SplitConfig(plan.split_seed,(70,15,15))  # Mesmo SG01 histórico.
    split = split_records(curated,schema,config)  # Atribuição por paciente.
    overlap = sum(split.report.patient_overlap_counts.values())  # Auditoria estrutural.
    typed._require(overlap==0 and split.report.complete_coverage,"SEM-L004")  # Nenhuma sobreposição.
    train,train_receipt = prepare_partition(curated,split,schema,"train")  # Somente treino.
    validation,validation_receipt = prepare_partition(curated,split,schema,"validation")  # Somente validação.
    reference,receipt = pilot.select_reference(train,train_receipt,schema,plan)  # Mesma modalidade do executor.
    checks = {"train":_domain_counts(train.records),"reference":_domain_counts(reference.records),"validation":_domain_counts(validation.records)}  # Inspeção mecânica dos conjuntos admitidos.
    audit = {"state":"BLOCKED","plan":asdict(plan),"budget":asdict(budget),"source_records":ingestion.report.record_count,"annotations":len(curated.records),"patients":split.report.patient_count,"csv_sha256":sha256(raw).hexdigest(),"split_strategy":config.strategy,"split_weights":config.partition_weights,"manifest_sha256":train_receipt.manifest_sha256,"reference_sha256":receipt.partition_sha256,"validation_sha256":validation_receipt.partition_sha256,"train_patients":train_receipt.patient_count,"reference_patients":receipt.patient_count,"validation_patients":validation_receipt.patient_count,"domain_checks":checks,"patient_overlap":overlap,"holdout_materialized_for_evaluation":False,"curation":"preserve-only","semantic_alignment_confirmed":False,"warnings_ingestion":ingestion.report.warning_counts,"role_sizes":[],"blocking_reason":None}  # Evidências locais.
    inputs = (train,train_receipt,validation,validation_receipt,schema,representation)  # Não devolve holdout.
    if checks["reference"]["invalid_annotations"] or checks["validation"]["invalid_annotations"]:  # Não escolhe referência alternativa em função dos genes.
        audit["blocking_reason"] = "SEM-L-DOMAIN"  # Exceções devem ser deliberadas, não reparadas automaticamente.
        return audit,None  # Sem ajustar geradores.
    context,_ = typed.prepare_typed(reference,receipt,schema,representation,recorte="R-SEM9",domain=pilot.DOMAIN,budget=budget)  # Valida projeção e transformação fixa.
    m,n = receipt.sample_count,plan.population  # Tamanhos efetivos.
    typed._preflight(typed.TypedConfig(n,plan.generations,plan.seeds[0],plan.k,plan.crossover,plan.mutation,0.),m,budget,0)  # Orçamento evolutivo.
    max_group = max(Counter(r[GROUP_BY] for r in validation.records).values())  # Teto analítico de prefixo.
    role_limit = min(budget.population,n-1+max_group)  # Não trunca pacientes.
    for seed in plan.seeds:  # Todos os papéis antes de gerar.
        groups,counts = pilot._allocate_roles(validation.records,pilot.derive_seed(seed,"roles"),n,role_limit)  # Mesma regra do executor.
        sizes = tuple(map(len,groups))  # Cardinalidades efetivas.
        a,b,c,d = sizes  # V1–V4.
        base,_,_ = ev._quality_counts(m,n,b,0,budget,9)  # Custo de fidelidade contra R e V2.
        typed._require(base+comb(n,2)<=budget.quality_distances,"SEM-L005")  # Dispersão adicional.
        for fit_size,test_size,auc in ((a+n,c+n,c*n),(a+b,c+d,c*d)):  # Comparação e controles.
            typed._require(fit_size*test_size<=budget.knn_distances and evaluation.STEPS*fit_size*171<=evaluation.MAX_GRADIENT_TERMS and auc<=budget.auc_pairs,"SEM-L005")  # Teto real de cada avaliador.
        audit["role_sizes"].append({"seed":seed,"annotations":sizes,"patients":counts})  # Apenas totais.
    audit["role_ceiling"] = role_limit  # Preserva regra de grupos completos.
    audit["state"] = "READY"  # Pré-verificação concluída.
    return audit,inputs  # Sem realizar evolução ou ajustar M05.


def _write_json(directory: Path,name: str,value: dict) -> str:  # Persistência exclusiva.
    data = json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False).encode("utf-8")  # Sem NaN.
    archive._write(directory,name,data)  # Sem sobrescrever.
    return sha256(data).hexdigest()  # Integridade dos bytes escritos.


def run_local(csv_path: Path,output: Path,*,execute: bool=False,reference_mode: str="reduced") -> dict:  # Entrada explícita, fora da CI.
    _local_only()  # Antes de qualquer leitura de pesquisa.
    _destination(output)  # Antes de criar arquivos.
    metadata = _metadata()  # Checkout efetivo.
    schema,representation = _contracts()  # Contratos do checkout.
    expected = schema["historical_reference"]["sha256"]  # Fixa a origem histórica conhecida.
    raw = _read_source(csv_path,expected,loader.IngestionLimits())  # Lê uma vez e confere hash.
    plan = pilot.SemanticPlan(reference_mode=reference_mode)  # Modalidade explícita, sem alterar as sementes.
    budget = pilot.budget_for_plan(plan)  # Sem ajuste adaptativo.
    output.mkdir(exist_ok=False)  # Reserva execução única.
    _ordinary(output,directory=True)  # Confere destino regular.
    started = {"state":"STARTED","mode":"execute" if execute else "preflight","utc":datetime.now(timezone.utc).isoformat(),"metadata":metadata,"representation":"R-SEM9","source_kind":"real-local-protected"}  # Registro inicial.
    _write_json(output,"started.json",started)  # Preserva início.
    try:  # Falhas não removem evidência.
        audit,inputs = _prepare(raw,schema,representation,plan,budget)  # Preflight completo.
        preflight_hash = _write_json(output,"preflight.json",audit)  # Registra inclusive bloqueios.
        terminal = {"state":audit["state"],"preflight_sha256":preflight_hash,"executed":False,"blocking_reason":audit["blocking_reason"]}  # Sem resultados ainda.
        if execute and inputs is not None:  # Execução somente com pré-verificação aprovada.
            report = pilot.run_semantic_pilot(*inputs,plan=plan,budget=budget)  # Mesmo executor validado artificialmente.
            report["source"] = {"kind":"real-local-protected","patients":audit["patients"],"source_records":audit["source_records"],"annotations":audit["annotations"],"split_weights":audit["split_weights"],"csv_sha256":audit["csv_sha256"]}  # Rotulagem inequívoca.
            report["provenance"] = {"commit":metadata["commit"],"preflight_sha256":preflight_hash,"manifest_sha256":audit["manifest_sha256"],"reference_sha256":audit["reference_sha256"]}  # Vincula origem e execução.
            report_hash = _write_json(output,"report.json",report)  # Agregados protegidos.
            terminal.update(state="COMPLETED",executed=True,report_sha256=report_hash,flow_count=report["flow_count"],final_individual_count=report["final_individual_count"],conditions=len(report["conditions"]),controls=len(report["controls"]))  # Contabilidade sem divulgar métricas.
        _write_json(output,"terminal.json",terminal)  # Estado final local.
        return terminal  # Resumo operacional.
    except Exception as error:  # Preserva falha sem expor linhas nem caminhos.
        code = error.code if isinstance(error,typed.TypedError) else type(error).__name__  # Código interno ou classe.
        _write_json(output,"failed.json",{"state":"FAILED","code":code})  # Sem apagar artefatos já produzidos.
        raise typed.TypedError("SEM-L006") from None  # Não propaga conteúdo de pesquisa.


def main() -> None:  # CLI sem transmissão de dados.
    parser = argparse.ArgumentParser(description="Pré-verificação/piloto R-SEM9 exclusivamente local")  # Escopo.
    parser.add_argument("--csv",type=Path,required=True)  # Origem explícita, caminho absoluto.
    parser.add_argument("--output",type=Path,required=True)  # Diretório novo pilot-real-* fora do checkout.
    parser.add_argument("--execute",action="store_true")  # Default apenas preflight.
    parser.add_argument("--reference-mode",choices=("reduced","full"),default="reduced")  # Integral por opção explícita.
    args = parser.parse_args()  # Argumentos.
    try:  # Não imprime dados clínicos em erros.
        result = run_local(args.csv,args.output,execute=args.execute,reference_mode=args.reference_mode)  # Execução local.
        print(json.dumps(result,allow_nan=False))  # Estado, hashes e contagens, sem métricas.
        if result["state"]=="BLOCKED":  # Bloqueio de domínio.
            raise SystemExit(2)  # Inspeção privada necessária.
    except (ValueError,OSError,subprocess.SubprocessError) as error:  # Mensagem sanitizada.
        print("SEM9 local: "+(error.code if isinstance(error,typed.TypedError) else type(error).__name__),file=sys.stderr)  # Não inclui entrada.
        raise SystemExit(1) from None  # Falha explícita.


if __name__=="__main__":  # Entrada.
    main()  # Não executa por import.
