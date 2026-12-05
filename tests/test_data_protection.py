"""Verifica as exclusões do Git com caminhos hipotéticos e um índice isolado."""  # Documenta o escopo do módulo.

import os  # Prepara o ambiente do Git e decodifica caminhos para diagnóstico.
import shutil  # Copia somente as regras de exclusão para o repositório descartável.
import subprocess  # Executa os comandos locais do Git.
from pathlib import Path  # Localiza a raiz e os diretórios descartáveis.

import pytest  # Fornece a fixture temporária e os casos parametrizados.

PROJECT_ROOT = Path(__file__).resolve().parents[1]  # Identifica o repositório que contém os testes.


def _git(  # Executa o Git para os controles de proteção.
    directory: Path,  # Define o repositório sobre o qual o comando opera.
    *args: str,  # Recebe os argumentos do comando sem invocar um shell.
    input_data: bytes | None = None,  # Permite fornecer caminhos delimitados por NUL.
) -> subprocess.CompletedProcess[bytes]:  # Preserva os códigos e a saída em bytes.
    """Roda o Git com os redirecionamentos do ambiente removidos."""  # Descreve o isolamento do subprocesso.
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}  # Remove overrides herdados, inclusive de índice.
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)  # Desabilita as configurações de sistema e de usuário.
    return subprocess.run(  # Mantém a saída disponível para as asserções.
        ["git", "--no-optional-locks", *args],  # Executa somente o subcomando explícito.
        cwd=directory,  # Ancora a operação no repositório indicado.
        env=env,  # Aplica o isolamento somente ao subprocesso.
        input=input_data,  # Envia os caminhos sem conversão de codificação.
        capture_output=True,  # Captura mensagens de erro e caminhos ignorados.
        timeout=30,  # Evita bloqueio indefinido em caso de falha do Git.
    )  # Retorna o resultado do subprocesso.


@pytest.fixture  # Fornece um repositório distinto para cada caso.
def isolated_git_repo(tmp_path: Path) -> Path:  # Usa a área temporária fornecida pelo pytest.
    """Prepara um repositório descartável que usa o .gitignore do projeto."""  # Descreve a fixture descartável.
    _git(tmp_path, "init", "--quiet", "--template=").check_returncode()  # Inicializa sem templates ou hooks externos.
    _git(tmp_path, "config", "--local", "core.ignorecase", "false").check_returncode()  # Exige padrões portáveis de capitalização.
    _git(tmp_path, "config", "--local", "core.excludesFile", os.devnull).check_returncode()  # Neutraliza exclusões externas.
    shutil.copyfile(PROJECT_ROOT / ".gitignore", tmp_path / ".gitignore")  # Copia as únicas regras que devem ser avaliadas.
    return tmp_path  # Entrega a raiz isolada aos testes.


@pytest.mark.parametrize(  # Coleta os 38 controles de caminhos hipotéticos.
    ("path", "expected_code"),  # Associa cada caminho ao resultado esperado.
    [  # Registra os caminhos aprovados pelo protocolo.
        pytest.param("data/raw/example.csv", 0, id="TD01"),  # Diretório de dados brutos.
        pytest.param("data/interim/example.json", 0, id="TD02"),  # Diretório de dados intermediários.
        pytest.param("data/processed/example.parquet", 0, id="TD03"),  # Diretório de dados processados.
        pytest.param("artifacts/example.json", 0, id="TD04"),  # Diretório de artefatos.
        pytest.param("results/example.csv", 0, id="TD05"),  # Diretório de resultados.
        pytest.param("outputs/example.csv", 0, id="TD06"),  # Diretório de saídas.
        pytest.param("example.csv", 0, id="TD07"),  # CSV em minúsculas.
        pytest.param("example.CSV", 0, id="TD08"),  # CSV em maiúsculas.
        pytest.param("example.csv.gz", 0, id="TD09"),  # CSV compactado.
        pytest.param("example.tsv", 0, id="TD10"),  # TSV.
        pytest.param("example.parquet", 0, id="TD11"),  # Parquet.
        pytest.param("example.xlsx", 0, id="TD12"),  # Planilha XLSX.
        pytest.param("example.dcm", 0, id="TD13"),  # Imagem DCM.
        pytest.param("example.nii.gz", 0, id="TD14"),  # Imagem NIfTI compactada.
        pytest.param("tests/fixtures/example.csv", 0, id="TD15"),  # CSV de fixture.
        pytest.param("example.DICOM", 0, id="TD16"),  # Imagem DICOM em maiúsculas.
        pytest.param("example.TsV.Gz", 0, id="TD17"),  # TSV compactado com capitalização mista.
        pytest.param("example.NII", 0, id="TD18"),  # Imagem NIfTI em maiúsculas.
        pytest.param("example.NII.GZ", 0, id="TD19"),  # Imagem NIfTI compactada em maiúsculas.
        pytest.param("example.PARQUET", 0, id="TD20"),  # Parquet em maiúsculas.
        pytest.param("example.XLSX", 0, id="TD21"),  # Planilha XLSX em maiúsculas.
        pytest.param(".venv/Scripts/python.exe", 0, id="TD22"),  # Executável da venv.
        pytest.param("lung_nodule_ga/__pycache__/example.pyc", 0, id="TD23"),  # Bytecode do Python.
        pytest.param("tests/.pytest_cache/example", 0, id="TD24"),  # Cache do pytest.
        pytest.param(".env", 0, id="TD25"),  # Arquivo de ambiente.
        pytest.param("lung_nodule_ga/__init__.py", 1, id="TD26"),  # Código do namespace.
        pytest.param("docs/governanca/POLITICA_PROTECAO_DADOS.md", 1, id="TD27"),  # Política de proteção.
        pytest.param("pyproject.toml", 1, id="TD28"),  # Configuração do projeto.
        pytest.param("uv.lock", 1, id="TD29"),  # Lock de dependências.
        pytest.param(".python-version", 1, id="TD30"),  # Versão do Python.
        pytest.param("README.md", 1, id="TD31"),  # README.
        pytest.param("tests/test_protection.py", 1, id="TD32"),  # Código de teste.
        pytest.param(".github/workflows/ci.yml", 1, id="TD33"),  # Workflow de CI.
        pytest.param("notebooks/example.ipynb", 1, id="TD34"),  # Notebook.
        pytest.param(".gitignore", 1, id="TD35"),  # Regras do Git.
        pytest.param("data/raw/", 0, id="TD36"),  # Diretório bruto hipotético.
        pytest.param("data/interim/", 0, id="TD37"),  # Diretório intermediário hipotético.
        pytest.param("data/processed/", 0, id="TD38"),  # Diretório processado hipotético.
    ],  # Fecha a lista de controles hipotéticos.
)  # Encerra a parametrização.
def test_ignore_rule(isolated_git_repo: Path, path: str, expected_code: int) -> None:  # TD01 a TD38: exclusões por caminho.
    """Confere a proteção de cada caminho sem materializar seu conteúdo."""  # Descreve os controles regulares.
    result = _git(isolated_git_repo, "check-ignore", "--no-index", "--", path)  # Avalia o caminho hipotético.
    assert result.returncode in (0, 1), result.stderr.decode(errors="replace")  # Separa erros de execução da decisão de exclusão.
    assert result.returncode == expected_code, (  # Compara a decisão do Git com a política esperada.
        f"{path}: esperado {expected_code}, obtido {result.returncode}"  # Expõe caminho e códigos em caso de regressão.
    )  # Conclui a asserção do controle.


def test_tracked_paths_are_not_ignored(isolated_git_repo: Path) -> None:  # TD39: auditoria do índice.
    """Detecta caminhos rastreados que correspondem a regras de exclusão."""  # Descreve a condição de reprovação.
    tracked = _git(PROJECT_ROOT, "ls-files", "--cached", "-z")  # Lê somente os nomes presentes no índice real.
    tracked.check_returncode()  # Interrompe o teste se o índice não puder ser consultado.
    paths = b"".join(b"./" + path + b"\0" for path in tracked.stdout.split(b"\0") if path)  # Preserva nomes em bytes e ancora caminhos literais.
    result = _git(isolated_git_repo, "check-ignore", "--no-index", "-z", "--stdin", input_data=paths)  # Aplica as regras isoladas aos nomes rastreados.
    assert result.returncode in (0, 1), result.stderr.decode(errors="replace")  # Distingue falhas do Git de arquivos protegidos.
    ignored = [os.fsdecode(path) for path in result.stdout.split(b"\0") if path]  # Identifica somente os caminhos reprovados.
    assert result.returncode == 1, f"Caminhos rastreados ignorados: {ignored!r}"  # Reprova inclusões de caminhos protegidos.
