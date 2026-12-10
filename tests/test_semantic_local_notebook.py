"""Testes artificiais da leitura do notebook real; nenhuma fonte clínica."""  # Escopo CI.
from copy import deepcopy  # Alterações isoladas.
import json  # Serialização.
from pathlib import Path  # Fonte versionada.
import nbformat  # Notebook.
import pytest  # Testes.
from lung_nodule_ga import semantic_local_notebook as local_nb, semantic_notebook as artificial_nb, typed_integration as typed  # Fronteiras.
from lung_nodule_ga.semantic_pilot import SemanticPlan, run_artificial  # Apenas fixture inventada.


@pytest.mark.parametrize("mode",("reduced","full"))  # As duas modalidades mantêm o demonstrativo.
def test_local_notebook_template(mode):  # Adaptação sem dados e sem saídas.
    source = local_nb.local.ROOT/"notebooks"/"Lung_Nodule_GA_Demo_SEM9_Artificial.ipynb"  # Template.
    notebook = local_nb._real_template(nbformat.read(source,as_version=4),mode)  # Converte.
    nbformat.validate(notebook)  # Estrutura válida.
    assert len(notebook.cells)==31 and sum(c.cell_type=="code" for c in notebook.cells)==13  # Mesma estrutura.
    assert all(not c.outputs and c.execution_count is None for c in notebook.cells if c.cell_type=="code")  # Nada publicado.
    for c in notebook.cells:  # Sintaxe.
        if c.cell_type=="code":  # Python.
            compile(c.source,"<real-template>","exec")  # Não abre dados.
    assert "read_completed" in notebook.cells[4].source and "piloto exploratório com metadados reais" in notebook.cells[0].source  # Rótulo explícito.
    assert sum(c.source.count("plt.show()") for c in notebook.cells if c.cell_type=="code")==9  # Mesmas figuras.
    assert any("utiliza integralmente a partição" in c.source for c in notebook.cells)==(mode=="full")  # Texto da modalidade.
    assert any("Distâncias de qualidade (custo lógico)" in c.source for c in notebook.cells)==(mode=="full")  # Rótulo correto.


def test_local_notebook_ci_guard(monkeypatch,tmp_path):  # Antes de qualquer leitura.
    monkeypatch.setenv("GITHUB_ACTIONS","true")  # CI declarada.
    def forbidden(*args,**kwargs):  # Detecta acesso indevido.
        raise AssertionError("leitura proibida")  # Não lê nada.
    monkeypatch.setattr(local_nb.archive,"_read",forbidden)  # Guarda.
    with pytest.raises(typed.TypedError,match="SEM-L001"):  # Bloqueio anterior ao arquivo.
        local_nb.read_completed(tmp_path/"pilot-real-fake","0"*64)  # Somente caminho inventado.


def test_local_notebook_completed_contract():  # Envelope sintético para testar o contrato, não execução real.
    plan = SemanticPlan(seeds=(101,),population=8,generations=2,reference_target=32,reference_maximum=36,mixture_iterations=10)  # Fixture reduzida.
    report = json.loads(json.dumps(run_artificial(plan=plan,patients=80)))  # Dados totalmente artificiais.
    report["source"].update(kind="real-local-protected",csv_sha256="1"*64)  # Rótulo simulado somente para testar validação.
    report["provenance"] = {"commit":"2"*40,"preflight_sha256":"3"*64,"manifest_sha256":"4"*64,"reference_sha256":"5"*64}  # Vínculos inventados.
    preflight = dict(report["source"],state="READY",blocking_reason=None,patient_overlap=0,holdout_materialized_for_evaluation=False,plan=report["plan"],reference_patients=report["reference_patients"],validation_patients=report["validation_patients"],manifest_sha256="4"*64,reference_sha256="5"*64,domain_checks={"reference":{"annotations":report["reference_size"]},"validation":{"annotations":report["validation_size"]}})  # Envelope fictício.
    terminal = {"state":"COMPLETED","executed":True,"blocking_reason":None,"report_sha256":"6"*64,"preflight_sha256":"3"*64,"flow_count":report["flow_count"],"final_individual_count":report["final_individual_count"],"conditions":len(report["conditions"]),"controls":len(report["controls"])}  # Contagens.
    started = {"mode":"execute","source_kind":"real-local-protected","representation":"R-SEM9","metadata":{"commit":"2"*40}}  # Proveniência fictícia.
    local_nb._validate_completed(report,preflight,terminal,started,"6"*64,"3"*64)  # Contrato coerente.
    with pytest.raises(ValueError,match="SEM-N001"):  # Artificial continua recusando o rótulo real.
        artificial_nb.validate_report(report)  # Sem confundir escopos.
    for key,value in (("state","FAILED"),("report_sha256","7"*64),("flow_count",1)):  # Evidência alterada.
        bad = dict(terminal,**{key:value})  # Cópia.
        with pytest.raises(ValueError,match="SEM-LN001"):  # Recusa.
            local_nb._validate_completed(report,preflight,bad,started,"6"*64,"3"*64)  # Sem arquivo real.
    bad = deepcopy(report)  # Adultera síntese.
    bad["medians"]["nsga2"]["knn_balanced_accuracy"] += .1  # Mediana inconsistente.
    with pytest.raises(ValueError,match="SEM-LN001"):  # Reconciliação.
        local_nb._validate_completed(bad,preflight,terminal,started,"6"*64,"3"*64)  # Falha.

def test_render_validates_before_kernel(monkeypatch,tmp_path):  # Regressão da chamada de validação antes da execução.
    import nbclient  # Kernel que não deve ser iniciado neste teste.
    source = local_nb.local.ROOT/"notebooks"/"Lung_Nodule_GA_Demo_SEM9_Artificial.ipynb"  # Fonte inventada.
    notebook = nbformat.read(source,as_version=4)  # Lê antes de instrumentar a validação.
    monkeypatch.setattr(local_nb,"read_completed",lambda *_: ({"plan":{"reference_mode":"full"}},{},"0"*64))  # Envelope simulado, sem dados reais.
    monkeypatch.setattr(nbformat,"read",lambda *args,**kwargs: notebook)  # Isola a chamada explícita.
    calls = []  # Observa a fronteira anterior ao kernel.
    def reject(candidate):  # Recusa sintética da estrutura.
        calls.append(candidate)  # Registra a validação.
        raise ValueError("synthetic-invalid-notebook")  # Falha controlada.
    def forbidden(*args,**kwargs):  # Recusa qualquer tentativa de iniciar kernel.
        pytest.fail("kernel iniciado antes da validação")  # Oráculo de ordem.
    monkeypatch.setattr(nbformat,"validate",reject)  # Instrumenta a validação explícita.
    monkeypatch.setattr(nbclient,"NotebookClient",forbidden)  # Nenhum kernel é criado.
    with pytest.raises(ValueError,match="synthetic-invalid-notebook"):  # Falha deve propagar.
        local_nb.render(tmp_path,"0"*64)  # Somente fixture artificial.
    assert len(calls)==1 and calls[0] is notebook  # Validação efetivamente chamada.
    assert not (tmp_path/local_nb.FILENAME).exists()  # Nenhuma saída gravada.
