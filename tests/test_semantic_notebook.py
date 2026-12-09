"""Testes do contrato do notebook artificial, sem gerar dados reais."""  # Escopo.
from copy import deepcopy  # Adulterações isoladas.
import json  # Representação igual ao relatório persistido.
from pathlib import Path  # Fonte do notebook.

import nbformat  # Estrutura do notebook.
import pytest  # Testes.
from lung_nodule_ga.semantic_notebook import validate_report  # Validador.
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
