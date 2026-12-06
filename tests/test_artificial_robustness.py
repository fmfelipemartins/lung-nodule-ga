"""Testes tecnológicos F7, somente fixtures inventadas."""  # Delimita escopo.
import json  # Serializa evidência.
import pytest  # Fornece testes.
from lung_nodule_ga.artificial_robustness import study,save_study,verify_saved,SEEDS  # Importa protocolo.
from lung_nodule_ga.artificial_comparison import study as compare  # Importa validação de seeds.


@pytest.fixture(scope="module")  # Evita repetir piloto completo.
def report():  # Constrói evidência artificial.
    return study()  # Executa protocolo fixo.


@pytest.mark.parametrize("seeds",[(),(11,11),(-1,),(1000,),[11]])  # Exercita configurações inválidas.
def test_seeds(seeds):  # Confere validação.
    with pytest.raises(ValueError,match="F7_SEEDS"):  # Exige falha antes da geração.
        compare(seeds=seeds)  # Recusa desenho inválido.


def test_robustness(report,capsys):  # Confere desenho e publica resumos.
    rows=report["robustness"]["rows"]  # Recupera condições.
    assert len(rows)==85 and len(report["summary"])==17  # Confere 17 braços em cinco blocos.
    assert all(s["n"]==5 for s in report["summary"])  # Confere denominador.
    assert {r["seed"] for r in rows}==set(SEEDS)  # Confere seeds.
    assert len(report["sensitivity"])==10 and len(report["evaluator"])==20  # Confere intervenções.
    assert all(r.get("violations",0)==0 for r in rows+report["sensitivity"])  # Confere domínio.
    assert all(r["proposals"]==1984 for r in report["sensitivity"])  # Confere orçamento.
    assert len(report["replay"]["ledger"])==1984 and len(report["replay"]["stages"])==31  # Confere replay.
    assert all(0<=r[m][k]<=1 for r in rows+report["evaluator"] for m in ("knn","logistic") for k in ("balanced_accuracy","roc_auc"))  # Confere métricas.
    with capsys.disabled():  # Emite evidências artificiais.
        for key in ("summary","sensitivity","evaluator"):  # Emite cada resumo.
            print("F7_"+key.upper()+" "+json.dumps(report[key],allow_nan=False,sort_keys=True))  # Preserva resultados.
        for stage in report["replay"]["stages"]:  # Emite rastreabilidade por geração.
            print("F7_REPLAY "+json.dumps(stage,allow_nan=False,sort_keys=True))  # Localiza divergências.
        print("F7_COST "+json.dumps(report["robustness"]["costs"],allow_nan=False,sort_keys=True))  # Retém custos por bloco.
        print("F7_ROWS "+json.dumps(rows,allow_nan=False,sort_keys=True))  # Retém resultados por seed.


def test_persistence(report,tmp_path,monkeypatch):  # Testa persistência completa do relatório.
    monkeypatch.setattr("lung_nodule_ga.artificial_robustness.study",lambda:report)  # Reutiliza piloto.
    dest=tmp_path/"new"  # Cria saída exclusiva.
    marker=save_study(dest,"a"*40)  # Usa commit fictício.
    assert verify_saved(dest)==marker  # Confere hashes.
    with pytest.raises(FileExistsError):  # Impede sobrescrita.
        save_study(dest,"a"*40)  # Tenta reutilizar.
    (dest/"summary.json").write_text("{}",encoding="utf-8")  # Simula corrupção.
    with pytest.raises(ValueError,match="F7_HASH"):  # Exige detecção.
        verify_saved(dest)  # Audita.


def test_failure(tmp_path,monkeypatch):  # Exercita falha explícita.
    def fail():  # Simula execução interrompida.
        raise ArithmeticError("artificial")  # Interrompe.
    monkeypatch.setattr("lung_nodule_ga.artificial_robustness.study",fail)  # Injeta falha.
    dest=tmp_path/"failed"  # Define destino.
    with pytest.raises(ArithmeticError):  # Exige propagação.
        save_study(dest,"a"*40)  # Executa falha.
    assert (dest/"FAILED.json").exists() and not (dest/"COMPLETED.json").exists()  # Confere marcadores.
    with pytest.raises(ValueError,match="F7_FAILED"):  # Recusa parcial.
        verify_saved(dest)  # Audita.
