"""Renderiza resultados R-SEM9 reais exclusivamente na custódia local."""  # Não autoriza divulgação ou nova geração.
import argparse  # Interface local.
from hashlib import sha256  # Integridade do relatório.
import json  # Decodifica evidências.
import math  # Confere medianas.
import os  # Ambiente explícito do kernel.
from pathlib import Path  # Custódia.
from statistics import median  # Reconciliador.
import sys  # Mensagens operacionais.
from . import pilot_persistence as archive  # Leitura regular, limitada e sem links.
from . import semantic_local as local  # Proteções de ambiente e checkout.
from .semantic_notebook import _validate_structure  # Contrato estrutural comum.
from .semantic_pilot import METHODS  # Ordem canônica.

FILENAME = "Lung_Nodule_GA_Demo_SEM9_Real_Executed.ipynb"  # Somente na pasta privada da execução.


def _require(condition: bool) -> None:  # Erro sem conteúdo de pesquisa.
    if not condition:  # Inconsistência.
        raise ValueError("SEM-LN001")  # Não corrige ou regenera.


def _validate_completed(report,preflight,terminal,started,report_hash,preflight_hash):  # Vincula o relatório concluído às evidências.
    _validate_structure(report,"real-local-protected")  # Aceita exclusivamente o escopo explícito.
    _require(terminal["state"]=="COMPLETED" and terminal["executed"] is True and terminal["blocking_reason"] is None)  # Piloto concluído.
    _require(preflight["state"]=="READY" and preflight["blocking_reason"] is None and preflight["patient_overlap"]==0 and preflight["holdout_materialized_for_evaluation"] is False)  # Preflight válido.
    _require(started["mode"]=="execute" and started["source_kind"]=="real-local-protected" and started["representation"]=="R-SEM9")  # Origem declarada.
    _require(terminal["report_sha256"]==report_hash and terminal["preflight_sha256"]==preflight_hash)  # Evidências persistidas.
    provenance = report["provenance"]  # Vínculos do executor original.
    _require(provenance["commit"]==started["metadata"]["commit"] and provenance["preflight_sha256"]==preflight_hash and provenance["manifest_sha256"]==preflight["manifest_sha256"] and provenance["reference_sha256"]==preflight["reference_sha256"])  # Identidade.
    _require(report["source"]["csv_sha256"]==preflight["csv_sha256"] and report["plan"]==preflight["plan"] and report["reference_patients"]==preflight["reference_patients"] and report["validation_patients"]==preflight["validation_patients"])  # Contrato.
    _require(report["reference_size"]==preflight["domain_checks"]["reference"]["annotations"] and report["validation_size"]==preflight["domain_checks"]["validation"]["annotations"])  # Cardinalidades.
    mode = report["plan"].get("reference_mode","reduced")  # Relatórios históricos continuam legíveis.
    _require(mode in ("reduced","full"))  # Modalidade conhecida.
    if mode=="full":  # Confere a referência integral declarada.
        _require(report["reference_size"]==preflight["domain_checks"]["train"]["annotations"] and report["reference_patients"]==preflight["train_patients"])  # Mesmos totais do treino.
    _require(all(report["source"][k]==preflight[k] for k in ("patients","source_records","annotations","split_weights")))  # Origem agregada.
    _require(all(terminal[k]==report[k] for k in ("flow_count","final_individual_count")) and terminal["conditions"]==len(report["conditions"]) and terminal["controls"]==len(report["controls"]))  # Contabilidade.
    for method in METHODS:  # Todos os métodos.
        rows = [c for c in report["conditions"] if c["method"]==method]  # Todas as sementes.
        for classifier in ("knn","logistic"):  # Dois avaliadores.
            for metric in ("balanced_accuracy","roc_auc"):  # BA e AUC.
                _require(math.isclose(median(c["discrimination"][classifier][metric] for c in rows),report["medians"][method][classifier+"_"+metric],abs_tol=1e-12))  # Reconciliado, sem ajuste.


def read_completed(directory: Path,expected_sha256: str):  # Fronteira de leitura local.
    local._local_only()  # Antes de abrir qualquer arquivo.
    archive._destination(directory,directory.parent,archive._LOCAL)  # Raiz privada fora do checkout.
    local._ordinary(directory,directory=True)  # Recusa links e reparse.
    _require(directory.resolve(strict=True)==directory and not any((p/".git").exists() for p in (directory,*directory.parents)))  # Não permite outro checkout.
    _require(not (directory/"failed.json").exists())  # Não admite execução falha.
    raw = archive._read(directory,"report.json")  # Relatório protegido.
    preflight_raw = archive._read(directory,"preflight.json")  # Evidência de preparo.
    digest = sha256(raw).hexdigest()  # Hash dos bytes efetivos.
    _require(digest==expected_sha256)  # Pin explícito informado pelo pesquisador.
    report,preflight = json.loads(raw),json.loads(preflight_raw)  # Decodifica.
    terminal = json.loads(archive._read(directory,"terminal.json"))  # Conclusão original.
    started = json.loads(archive._read(directory,"started.json"))  # Proveniência original.
    _validate_completed(report,preflight,terminal,started,digest,sha256(preflight_raw).hexdigest())  # Valida o vínculo.
    return report,preflight,digest  # Sem CSV nem holdout.


def _real_template(notebook,reference_mode="reduced"):  # Reutiliza a fonte artificial sem publicar resultados reais.
    _require(reference_mode in ("reduced","full"))  # Modalidade explícita.
    changes = {  # Texto específico da origem, não resultados.
        "piloto exclusivamente artificial. Este notebook consulta um relatório já produzido pelo executor, sem executar novamente o gerador. Nenhuma observação clínica é utilizada.":"piloto exploratório com metadados reais, em custódia local. Este notebook lê exclusivamente o relatório concluído, sem regenerar populações. Saídas protegidas; não publicar sem revisão e autorização.",
        "a origem artificial permite verificar a expansão sem comprovar o pareamento semântico do CSV real.":"a expansão posicional não comprova o pareamento semântico entre listas do CSV real.",
        "Origem artificial →":"CSV real em custódia →",
        "Selecione o kernel da venv Python 3.11.18. O relatório deve ser previamente gerado pelo módulo `lung_nodule_ga.semantic_pilot`, que aceita apenas destino de saída e gera sua própria fixture. Configure a variável `LUNG_NODULE_GA_SEM9_REPORT` com o caminho de `report.json`. O GitHub Actions executa automaticamente o notebook após o piloto. Uma ausência ou inconsistência do relatório interrompe a execução: nenhuma métrica é inventada ou recalculada mediante nova geração.":"O executor local lê o relatório já concluído de semantic_local e confere seus hashes, preflight e terminal. A execução deste demonstrativo é exclusivamente local. Para reexecutá-lo, use semantic_local_notebook com o diretório e o SHA-256 do relatório original. Nenhuma célula regenera dados.",
        "A fixture contém um registro lógico por paciente fictício, com quatro anotações alinhadas. Os valores geométricos exigidos pelo leitor legado são constantes artificiais e não participam da geração.":"O CSV reúne registros lógicos com cardinalidades variáveis de anotações. A curadoria preserve-only mantém todas as anotações; atributos geométricos e identificadores não participam do cromossomo.",
        "Origem artificial":"Origem real",
        " | artificial":" | real — uso local",
        "medianas artificiais":"medianas do piloto real",
        "O controle positivo artificial é deliberadamente fácil e não comprova sensibilidade a toda discrepância.":"O controle positivo usa um perfil extremo artificial documental. Seu poder deve ser avaliado pelos resultados efetivos; não comprova sensibilidade a toda discrepância.",
        "Os custos exibidos são contagens registradas, não medições de desempenho em dados reais.":"Os custos exibidos são contagens registradas nesta execução real; não constituem benchmark de tempo entre plataformas.",
        "e as limitações da fixture.":"e as limitações da fonte, dos avaliadores e da hipótese de alinhamento posicional.",
        "Os resultados artificiais não substituem a avaliação com dados reais, nem confirmam plausibilidade clínica, alinhamento semântico ou anonimização.":"Os resultados do piloto real são exploratórios, não confirmam plausibilidade clínica, alinhamento semântico ou anonimização e não utilizam o holdout final.",
        "referência contextual, não fonte da fixture.":"referência contextual da base derivada.",
        "from lung_nodule_ga.semantic_notebook import validate_report  # Validação do relatório artificial.\npath = Path(os.environ[\"LUNG_NODULE_GA_SEM9_REPORT\"])  # Caminho explícito.\nraw = path.read_bytes()  # Lê a evidência persistida uma vez.\nreport = json.loads(raw)  # Decodifica JSON.\nvalidate_report(report)  # Confere completude e escopo artificial.\ndigest = sha256(raw).hexdigest()  # Vincula a entrada deste notebook.\nassert digest == os.environ.get(\"LUNG_NODULE_GA_SEM9_REPORT_SHA256\", digest)  # Confere hash esperado, se fornecido.":"from lung_nodule_ga.semantic_local_notebook import read_completed  # Fronteira privada.\nreport, preflight, digest = read_completed(Path(os.environ[\"LUNG_NODULE_GA_SEM9_LOCAL_RUN\"]), os.environ[\"LUNG_NODULE_GA_SEM9_REPORT_SHA256\"])  # Lê somente execução concluída e verificada.",
        "print(\"Commit executado:\", os.environ.get(\"LUNG_NODULE_GA_SEM9_COMMIT\", \"não informado\"))  # Proveniência quando executado na CI.":"print(\"Commit da geração:\", report[\"provenance\"][\"commit\"])  # Não confunde código de visualização com motor executado.",
    }  # Substituições precisas.
    for old,new in changes.items():  # Exige correspondência do template versionado.
        _require(any(old in c.source for c in notebook.cells))  # Evita título ou texto silenciosamente desatualizado.
        for cell in notebook.cells:  # Somente fonte.
            cell.source = cell.source.replace(old,new)  # Não usa resultados externos.
    _require(all(not c.outputs and c.execution_count is None for c in notebook.cells if c.cell_type=="code"))  # Fonte sem saídas.
    if reference_mode=="full":  # Somente ajustes textuais e rótulo do custo.
        labels = {  # Preserva células, figuras e tabelas.
            "O relatório conserva as cardinalidades efetivas da referência R e da validação.":"A referência R utiliza integralmente a partição de treinamento. O relatório conserva as cardinalidades efetivas da referência R e da validação.",  # Escopo de R.
            '"Distâncias de qualidade":':'"Distâncias de qualidade (custo lógico)":',  # Não confunde custo lógico com execução.
            "Os custos exibidos são contagens registradas nesta execução real; não constituem benchmark de tempo entre plataformas.":"Os custos de qualidade exibidos são contagens lógicas; o termo interno constante de R é calculado uma única vez e contabilizado separadamente no relatório. As contagens não constituem benchmark de tempo entre plataformas.",  # Explicita reutilização.
        }  # Não acrescenta comparação A × B.
        for old,new in labels.items():  # Substituições precisas.
            _require(sum(c.source.count(old) for c in notebook.cells)==1)  # Detecta deriva do template.
            for cell in notebook.cells:  # Mesma estrutura.
                cell.source = cell.source.replace(old,new)  # Atualiza somente texto ou rótulo.
    return notebook  # Mesmas seis partes e nove figuras.


def render(directory: Path,expected_sha256: str) -> dict:  # Não executa evolução.
    report,_,digest = read_completed(directory,expected_sha256)  # Valida antes de criar notebook.
    output = directory/FILENAME  # Único destino fixo.
    _require(not output.exists() and not output.is_symlink())  # Nunca sobrescreve.
    import nbformat  # Dependência instalada.
    from nbclient import NotebookClient  # Kernel local.
    source = local.ROOT/"notebooks"/"Lung_Nodule_GA_Demo_SEM9_Artificial.ipynb"  # Fonte sem resultados.
    notebook = _real_template(nbformat.read(source,as_version=4),report["plan"].get("reference_mode","reduced"))  # Adaptação local.
    nbformat.validate(notebook)  # Valida a estrutura antes de iniciar o kernel.
    env = dict(os.environ,LUNG_NODULE_GA_SEM9_LOCAL_RUN=str(directory),LUNG_NODULE_GA_SEM9_REPORT_SHA256=digest,MPLBACKEND="Agg")  # Pin obrigatório no kernel.
    executed = NotebookClient(notebook,timeout=120,kernel_name="python3",allow_errors=False,resources={"metadata":{"path":str(local.ROOT)}}).execute(env=env)  # Somente leitura.
    code_cells = [c for c in executed.cells if c.cell_type=="code"]  # Todas as células.
    figures = sum("image/png" in o.get("data",{}) for c in code_cells for o in c.outputs)  # Figuras reais.
    _require(figures==sum(c.source.count("plt.show()") for c in code_cells)==9 and all(c.execution_count is not None and all(o.output_type!="error" for o in c.outputs) for c in code_cells))  # Sem saída incompleta.
    data = nbformat.writes(executed).encode("utf-8")  # Notebook privado.
    _require(len(data)<=archive.LIMIT)  # Teto.
    archive._write(directory,FILENAME,data)  # Exclusivo, fora do Git.
    return {"state":"COMPLETED","notebook_cells":len(executed.cells),"executed_code_cells":len(code_cells),"figures":figures,"report_sha256":digest,"notebook_sha256":sha256(data).hexdigest(),"source_commit":report["provenance"]["commit"]}  # Apenas estado operacional.


def main() -> None:  # CLI local.
    parser = argparse.ArgumentParser(description="Renderiza notebook SEM9 real em custódia local")  # Sem upload.
    parser.add_argument("--run",type=Path,required=True)  # Pasta do piloto concluído.
    parser.add_argument("--report-sha256",required=True)  # Pin informado no terminal original.
    args = parser.parse_args()  # Argumentos.
    try:  # Sanitiza erros inclusive do kernel.
        print(json.dumps(render(args.run,args.report_sha256),allow_nan=False))  # Apenas evidência operacional.
    except Exception as error:  # Não imprime células, caminhos ou métricas privadas em falhas.
        print("SEM9 notebook local: "+type(error).__name__,file=sys.stderr)  # Classe da falha.
        raise SystemExit(1) from None  # Não publica saída incompleta.


if __name__=="__main__":  # Entrada explícita.
    main()  # Não executa por import.
