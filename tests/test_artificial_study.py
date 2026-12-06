"""Testes da consolidação artificial, sem acesso a dados reais."""  # Delimita escopo.
import json  # Lê artefatos próprios.
from pathlib import Path  # Representa diretórios temporários.
import pytest  # Fornece fixtures e asserções.
from lung_nodule_ga.artificial_study import ARMS, SEEDS, study, summary_rows, save_study, verify_saved  # Importa protocolo artificial.


@pytest.fixture(scope="module")  # Reutiliza a execução sem aumentar n.
def pilot():  # Produz seis evoluções artificiais.
    return study()  # Executa o protocolo fixo.


def test_paired_controls(pilot, capsys):  # Valida o desenho e registra resultados descritivos.
    assert tuple(block["seed"] for block in pilot["runs"]) == SEEDS  # Confere sementes.
    rows = summary_rows(pilot)  # Extrai os quatro braços por seed.
    assert len(rows) == 12  # Confere todas as condições.
    for block in pilot["runs"]:  # Audita cada bloco.
        original = block["evolutions"]["nsga2"]  # Obtém configuração original.
        ablated = block["evolutions"]["nsga2_no_mutation"]  # Obtém ablação.
        assert {**original["config"], "mutation": 0.0} == ablated["config"]  # Isola intervenção.
        assert original["proposals"][:64] == ablated["proposals"][:64]  # Confere G0 pareada.
        for arm in block["evolutions"]:  # Confere os dois braços evolutivos.
            data = block["evolutions"][arm]  # Recupera ledger.
            assert len(data["proposals"]) == data["evaluated"] + data["rejected"] == 1984  # Confere orçamento.
            assert len(data["final_ids"]) == 64 and len(block["trajectories"][arm]) == 31  # Confere população e trajetória.
            assert data["metrics"]["domain_violations"] == 0  # Confere domínio.
        assert set(block["summary"]) == set(ARMS)  # Confere inclusão de todos os braços.
    with capsys.disabled():  # Registra somente diagnóstico artificial no log.
        print("A3_CONTROLS_SUMMARY " + json.dumps(rows, allow_nan=False, sort_keys=True))  # Retém métricas por seed.
        print("A3_TRAJECTORY_ENDPOINTS " + json.dumps([{"seed": b["seed"], "arm": a, "g0": t[0], "g30": t[-1]} for b in pilot["runs"] for a, t in b["trajectories"].items()], allow_nan=False, sort_keys=True))  # Retém extremos sem seleção retrospectiva.


def test_persistence(tmp_path, monkeypatch, pilot):  # Testa gravação do piloto completo.
    monkeypatch.setattr("lung_nodule_ga.artificial_study.study", lambda: pilot)  # Reutiliza evidência artificial já executada.
    dest = tmp_path / "new"  # Define diretório exclusivo.
    marker = save_study(dest, "a" * 40)  # Usa commit artificial no teste.
    assert verify_saved(dest) == marker  # Confere integridade.
    assert set(p.name for p in dest.iterdir()) == {"study.json", "summary.json", "manifest.json", "COMPLETED.json"}  # Confere conjunto de saídas.
    assert len(json.loads((dest / "summary.json").read_text(encoding="utf-8"))) == 12  # Confere resumo completo.
    with pytest.raises(FileExistsError):  # Não sobrescreve.
        save_study(dest, "a" * 40)  # Tenta reutilização.
    assert verify_saved(dest) == marker  # Confere preservação.
    (dest / "summary.json").write_text("[]", encoding="utf-8")  # Simula corrupção artificial.
    with pytest.raises(ValueError, match="F3_HASH"):  # Exige detecção.
        verify_saved(dest)  # Audita bytes modificados.


def test_failure_marker(tmp_path, monkeypatch):  # Testa falha sem marcador de sucesso.
    def broken():  # Simula exceção do estudo.
        raise ArithmeticError("artificial")  # Interrompe piloto.
    monkeypatch.setattr("lung_nodule_ga.artificial_study.study", broken)  # Injeta falha.
    dest = tmp_path / "failed"  # Define saída nova.
    with pytest.raises(ArithmeticError):  # Preserva erro original.
        save_study(dest, "a" * 40)  # Executa falha.
    assert (dest / "FAILED.json").exists() and not (dest / "COMPLETED.json").exists()  # Confere marcador.
    with pytest.raises(ValueError, match="F3_SAIDA_FALHA"):  # Impede aceite do parcial.
        verify_saved(dest)  # Audita falha.


def test_invalid_commit(tmp_path):  # Testa proteção da proveniência.
    dest = tmp_path / "bad"  # Escolhe saída inexistente.
    with pytest.raises(ValueError, match="F3_COMMIT"):  # Rejeita formato inválido.
        save_study(dest, "bad")  # Não executa piloto.
    assert not dest.exists()  # Confere ausência de escrita.

def test_notebook_source():  # Verifica estrutura e sintaxe das células sem depender de Jupyter.
    path = Path(__file__).resolve().parents[1] / "notebooks" / "F3_controles_artificiais.ipynb"  # Localiza fonte versionada.
    notebook = json.loads(path.read_text(encoding="utf-8"))  # Lê somente notebook artificial.
    assert notebook["nbformat"] == 4 and notebook["nbformat_minor"] == 5  # Confere versão.
    ids = [cell["id"] for cell in notebook["cells"]]  # Recupera IDs.
    assert len(ids) == len(set(ids))  # Confere identidade.
    for cell in notebook["cells"]:  # Inspeciona todas as células.
        if cell["cell_type"] == "code":  # Seleciona fontes Python.
            assert cell["outputs"] == [] and cell["execution_count"] is None  # Exige fonte sem execução congelada.
            compile("".join(cell["source"]), "<artificial-notebook>", "exec")  # Confere sintaxe.
