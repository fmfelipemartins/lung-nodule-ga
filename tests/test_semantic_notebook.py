"""Testes do contrato do notebook artificial, sem gerar dados reais."""  # Escopo.
from copy import deepcopy  # Adulterações isoladas.
import json  # Representação igual ao relatório persistido.
from pathlib import Path  # Fonte do notebook.

import nbformat  # Estrutura do notebook.
import pytest  # Testes.
from lung_nodule_ga.semantic_notebook import configuration_rows, validate_report  # Apresentação e validação.
from lung_nodule_ga.semantic_pilot import METHODS, VERSION  # Contrato.


def _report():  # Relatório mínimo inventado para validação estrutural.
    return {"protocol":VERSION,"representation":"R-SEM9","source":{"kind":"artificial"},"holdout_used":False,"plan":{"seeds":[101],"population":8},"conditions":[{"seed":101,"method":m,"fit_seed":2*i,"test_seed":2*i+1,"quality":{"population_size":8,"domain_violations":0}} for i,m in enumerate(METHODS)],"controls":[{"seed":101,"control":c} for c in ("negative","positive")],"mixture_fits":[{"seed":101}],"medians":{m:{} for m in METHODS},"flow_count":10,"final_individual_count":80,"evolution_count":2}  # Campos mínimos.


def test_notebook_source():  # Fonte sem resultados fabricados ou executados.
    path = Path(__file__).resolve().parents[1]/"notebooks"/"Lung_Nodule_GA_Demo_SEM9_Artificial.ipynb"  # Fonte.
    notebook = nbformat.read(path,as_version=4)  # Decodifica.
    nbformat.validate(notebook)  # Schema válido.
    assert all(not c.outputs and c.execution_count is None for c in notebook.cells if c.cell_type=="code")  # Saídas somente em artefatos.
    assert sum(c.cell_type=="markdown" and c.source.startswith("# Parte ") for c in notebook.cells)==6  # Estrutura histórica adaptada.
    for cell in notebook.cells:  # Validação sintática.
        if cell.cell_type=="code":  # Somente Python.
            compile(cell.source,"<sem9-notebook>","exec")  # Não executa geração.


def test_notebook_report_validation():  # Estrutura e escopo.
    report = _report()  # Fixture mínima.
    validate_report(json.loads(json.dumps(report)))  # Aceita o contrato.
    for key,value in (("holdout_used",True),("flow_count",9),("conditions",report["conditions"][:-1]),("controls",[]),("source",{"kind":"real"}),("medians",{"nsga2":float("nan")})):  # Casos inválidos.
        bad = deepcopy(report)  # Cópia.
        bad[key] = value  # Adultera.
        with pytest.raises(ValueError,match="SEM-N00"):  # Falha explícita.
            validate_report(bad)  # Sem saída parcial.


def test_notebook_executes_complete_artificial_report(tmp_path):  # Regressão da leitura de frequências e renderização.
    from lung_nodule_ga.semantic_pilot import SemanticPlan, run_artificial  # Executor da fixture, não dados reais.
    from lung_nodule_ga.semantic_notebook import execute  # Mesmo caminho usado no Actions.
    plan = SemanticPlan(seeds=(101,),population=8,generations=2,reference_target=32,reference_maximum=36,mixture_iterations=10)  # Piloto reduzido.
    report = run_artificial(plan=plan,patients=80)  # Relatório completo dos cinco métodos.
    source = tmp_path/"report.json"  # Entrada persistida.
    source.write_text(json.dumps(report,allow_nan=False),encoding="utf-8")  # Mesmo contrato JSON do piloto nominal.
    output = tmp_path/"executed.ipynb"  # Cópia renderizada.
    execute(source,output,commit="artificial-regression")  # Executa todas as células.
    notebook = nbformat.read(output,as_version=4)  # Lê saídas verificadas.
    code_cells = [c for c in notebook.cells if c.cell_type=="code"]  # Todas as células de código.
    assert len(code_cells)==13 and all(c.execution_count is not None for c in code_cells)  # Nenhuma célula omitida.
    assert all(o.output_type!="error" for c in code_cells for o in c.outputs)  # Sem erros silenciosos.
    assert sum("image/png" in o.get("data",{}) for c in code_cells for o in c.outputs)==9  # Nove figuras efetivamente incorporadas.


@pytest.mark.parametrize("mode,kind", [("reduced", "artificial"), ("full", "artificial"), ("reduced", "real-local-protected"), ("full", "real-local-protected")])  # Combina modalidades e origens sem dados reais.
def test_configuration_rows_applicability(mode, kind):  # Garante que alvo e tamanho efetivo não sejam confundidos.
    from dataclasses import asdict  # Configuração declarativa.
    from lung_nodule_ga.semantic_pilot import SemanticPlan  # Somente parâmetros, sem geração.
    plan = asdict(SemanticPlan(reference_mode=mode))  # Valores originais.
    report = {"plan": plan, "source": {"kind": kind}, "reference_size": 1234 if mode == "full" else 516}  # Cardinalidades fictícias.
    original = deepcopy(report)  # Oráculo de imutabilidade.
    rows = configuration_rows(report)  # Tabela de consulta.
    values = {key: value for key, value, _ in rows}  # Todos os valores.
    labels = {key: label for key, _, label in rows}  # Aplicabilidade.
    assert [r[0] for r in rows[:2]] == ["reference_mode", "reference_size"]  # Ordem de destaque.
    assert values == dict(plan, reference_size=report["reference_size"])  # Preserva o plano integral.
    assert ("full" in labels["reference_target"]) == (mode == "full")  # Alvo não limita R integral.
    assert ("full" in labels["reference_maximum"]) == (mode == "full")  # Teto não limita R integral.
    assert ("full" in labels["reference_seed"]) == (mode == "full")  # Semente não seleciona R integral.
    assert ("Não aplicado" in labels["fixture_seed"]) == (kind == "real-local-protected")  # Origem correta.
    assert report == original  # Nenhuma alteração de entrada.


def test_configuration_rows_legacy_mode():  # Preserva leitura de planos anteriores à modalidade.
    report = {"plan": {"reference_target": 512}, "reference_size": 516, "source": {"kind": "artificial"}}  # Dados inventados.
    assert configuration_rows(report)[0] == ("reference_mode", "reduced", "Modalidade histórica implícita")  # Não atribui campo inexistente ao relatório.
