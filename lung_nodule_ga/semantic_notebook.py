"""Executa o demonstrativo SEM9 a partir do relatório artificial, sem regenerar dados."""  # Uso na CI.
import argparse  # CLI.
import json  # Leitura do relatório.
import math  # Validação numérica.
import os  # Ambiente explícito do kernel.
from hashlib import sha256  # Vínculo com o relatório.
from pathlib import Path  # Arquivos locais.

from .semantic_pilot import METHODS, VERSION  # Contrato, sem execução experimental.


def validate_report(report: dict) -> None:  # Entrada pública artificial permanece restrita.
    _validate_structure(report,"artificial")  # Não admite relatórios reais na CI.


def _validate_structure(report: dict,kind: str) -> None:  # Validação estrutural compartilhada, sem leitura de arquivos.
    if report.get("protocol") != VERSION or report.get("representation") != "R-SEM9" or report.get("source",{}).get("kind") != kind or report.get("holdout_used") is not False:  # Escopo.
        raise ValueError("SEM-N001")  # Não aceita outra origem declarada.
    seeds = report["plan"]["seeds"]  # Sementes.
    population = report["plan"]["population"]  # Tamanho esperado.
    conditions = report["conditions"]  # Condições.
    expected = {(s,m) for s in seeds for m in METHODS}  # Agenda.
    if len(seeds)!=len(set(seeds)) or len(conditions)!=len(expected) or {(c["seed"],c["method"]) for c in conditions}!=expected:  # Sem omissões ou duplicatas.
        raise ValueError("SEM-N002")  # Agenda incompleta.
    if report["flow_count"]!=2*len(expected) or report["final_individual_count"]!=2*len(expected)*population or report["evolution_count"]!=2*len(seeds):  # Contagens.
        raise ValueError("SEM-N002")  # Contabilidade.
    if len(report["controls"])!=2*len(seeds) or {(c["seed"],c["control"]) for c in report["controls"]}!={(s,k) for s in seeds for k in ("negative","positive")}:  # Controles.
        raise ValueError("SEM-N002")  # Não oculta falhas.
    if len(report["mixture_fits"])!=len(seeds) or {f["seed"] for f in report["mixture_fits"]}!=set(seeds) or set(report["medians"])!=set(METHODS):  # Ajustes e síntese.
        raise ValueError("SEM-N002")  # Cobertura dos métodos.
    if any(c["quality"]["population_size"]!=population or c["quality"]["domain_violations"]!=0 for c in conditions):  # Saída integral.
        raise ValueError("SEM-N002")  # Inconsistência.
    if len({c[key] for c in conditions for key in ("fit_seed","test_seed")})!=2*len(expected):  # Sementes efetivas distintas.
        raise ValueError("SEM-N002")  # Fluxos.
    def finite(value):  # Rejeita números não finitos em qualquer nível.
        if isinstance(value,dict):  # Mapeamentos.
            return all(finite(v) for v in value.values())  # Examina valores.
        if isinstance(value,(list,tuple)):  # Sequências.
            return all(finite(v) for v in value)  # Examina itens.
        return not isinstance(value,float) or math.isfinite(value)  # Escalares.
    if not finite(report):  # JSON numericamente válido.
        raise ValueError("SEM-N003")  # Sem NaN ou infinito.


def execute(report_path: Path, output: Path, *, commit: str = "não informado") -> None:  # Executa uma cópia do notebook.
    import nbformat  # Dependência existente.
    from nbclient import NotebookClient  # Execução controlada.
    from statistics import median  # Confere medianas de discriminação.
    raw = report_path.read_bytes()  # Relatório já produzido.
    report = json.loads(raw)  # Decodifica.
    validate_report(report)  # Falha antes de iniciar kernel.
    for method in METHODS:  # Confronta síntese e condições.
        rows = [c for c in report["conditions"] if c["method"]==method]  # Todas as sementes.
        for classifier in ("knn","logistic"):  # Dois avaliadores.
            for metric in ("balanced_accuracy","roc_auc"):  # BA e AUC.
                if not math.isclose(median(c["discrimination"][classifier][metric] for c in rows),report["medians"][method][classifier+"_"+metric],abs_tol=1e-12):  # Reconciliação.
                    raise ValueError("SEM-N002")  # Não corrige relatório.
    root = Path(__file__).resolve().parents[1]  # Raiz do checkout.
    source = root/"notebooks"/"Lung_Nodule_GA_Demo_SEM9_Artificial.ipynb"  # Fonte versionada.
    notebook = nbformat.read(source,as_version=4)  # Lê células.
    nbformat.validate(notebook)  # Estrutura válida.
    if any(cell.cell_type=="code" and (cell.outputs or cell.execution_count is not None) for cell in notebook.cells):  # Fonte sem saídas.
        raise ValueError("SEM-N004")  # Não publica saídas na fonte.
    env = dict(os.environ,LUNG_NODULE_GA_SEM9_REPORT=str(report_path.resolve()),LUNG_NODULE_GA_SEM9_REPORT_SHA256=sha256(raw).hexdigest(),LUNG_NODULE_GA_SEM9_COMMIT=commit,MPLBACKEND="Agg")  # Ambiente do kernel.
    executed = NotebookClient(notebook,timeout=120,kernel_name="python3",allow_errors=False,resources={"metadata":{"path":str(root)}}).execute(env=env)  # Somente leitura do relatório.
    code_cells = tuple(c for c in executed.cells if c.cell_type=="code")  # Células executáveis.
    count = len(code_cells)  # Contagem.
    figures = sum("image/png" in o.get("data",{}) for c in code_cells for o in c.outputs)  # Figuras incorporadas.
    expected_figures = sum(c.source.count("plt.show()") for c in code_cells)  # Um painel por chamada explícita.
    if figures != expected_figures or any(c.execution_count is None or any(o.output_type=="error" for o in c.outputs) for c in code_cells):  # Confere execução integral.
        raise ValueError("SEM-N005")  # Não grava renderização incompleta.
    with output.open("x",encoding="utf-8") as stream:  # Nunca sobrescreve.
        nbformat.write(executed,stream)  # Cópia renderizada validada.
    controls = {kind:{k:{"passed":sum(c["diagnostic_pass"][k] for c in report["controls"] if c["control"]==kind),"total":sum(c["control"]==kind for c in report["controls"])} for k in ("knn","logistic")} for kind in ("negative","positive")}  # Diagnósticos reais.
    print(json.dumps({"notebook_cells":len(executed.cells),"executed_code_cells":count,"figures":figures,"report_sha256":sha256(raw).hexdigest(),"controls":controls,"mixture_converged":sum(f["converged"] for f in report["mixture_fits"]),"mixture_fits":len(report["mixture_fits"])},allow_nan=False))  # Evidência agregada.


def main() -> None:  # CLI.
    parser = argparse.ArgumentParser(description="Renderiza notebook artificial R-SEM9")  # Escopo.
    parser.add_argument("--report",type=Path,required=True)  # Entrada agregada.
    parser.add_argument("--output",type=Path,required=True)  # Saída nova.
    parser.add_argument("--commit",default="não informado")  # Proveniência informativa.
    args = parser.parse_args()  # Argumentos.
    execute(args.report,args.output,commit=args.commit)  # Executa.


if __name__=="__main__":  # Entrada.
    main()  # Sem regeneração.
