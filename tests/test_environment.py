"""Verifica o ambiente local e o lock de dependências da infraestrutura."""  # Documenta o escopo do módulo.

import platform  # Identifica a implementação e a versão efetiva do Python.
import site  # Informa se os pacotes do usuário estão habilitados.
import sys  # Expõe os prefixos do ambiente virtual.
import tomllib  # Lê o lock TOML com a biblioteca padrão.
from importlib import import_module  # Importa os módulos parametrizados pelo nome.
from importlib.metadata import distribution  # Obtém a versão e a origem da distribuição instalada.
from pathlib import Path  # Resolve caminhos sem fixar a plataforma.

import pytest  # Parametriza a verificação das dependências.

PROJECT_ROOT = Path(__file__).resolve().parents[1]  # Ancora as leituras na raiz deste projeto.


def test_python_version() -> None:  # TE01: runtime aprovado.
    """Confirma a versão efetiva de CPython declarada pelo projeto."""  # Descreve a comparação.
    expected = (PROJECT_ROOT / ".python-version").read_text(encoding="utf-8").strip()  # Lê a versão aprovada.
    assert platform.python_implementation() == "CPython"  # Exige a implementação prevista.
    assert platform.python_version() == expected  # Compara a versão efetiva com a declaração.


def test_virtual_environment_isolation() -> None:  # TE02: isolamento da venv.
    """Confirma que a venv não inclui pacotes do sistema nem do usuário."""  # Descreve o isolamento esperado.
    prefix = Path(sys.prefix).resolve()  # Identifica o ambiente em uso.
    assert prefix != Path(sys.base_prefix).resolve()  # Distingue a venv do Python base.
    config = (prefix / "pyvenv.cfg").read_text(encoding="utf-8")  # Lê a configuração da venv ativa.
    settings = {}  # Armazena as opções encontradas na configuração.
    for line in config.splitlines():  # Interpreta cada linha de configuração.
        key, separator, value = line.partition("=")  # Separa a chave do valor pelo primeiro sinal.
        if separator:  # Considera apenas linhas que definem opções.
            settings[key.strip().lower()] = value.strip().lower()  # Normaliza os espaços e a capitalização.
    assert settings.get("include-system-site-packages") == "false"  # Exclui pacotes do Python base.
    assert site.ENABLE_USER_SITE is False  # Exclui pacotes instalados no perfil do usuário.


def test_local_package_import() -> None:  # TE03: origem do namespace.
    """Confirma que o namespace é importado do checkout em teste."""  # Descreve a origem esperada.
    namespace = import_module("lung_nodule_ga")  # Importa o namespace pelo nome público.
    expected = PROJECT_ROOT / "lung_nodule_ga" / "__init__.py"  # Define o arquivo local esperado.
    assert Path(namespace.__file__).resolve() == expected.resolve()  # Compara a origem real com a esperada.


@pytest.mark.parametrize("name", ["pandas", "numpy", "pytest"], ids=["TE04", "TE05", "TE06"])  # Coleta um caso por dependência.
def test_locked_dependency_version(name: str) -> None:  # TE04 a TE06: versões travadas.
    """Confere as versões importada e instalada contra o lock."""  # Descreve as versões comparadas.
    lock = tomllib.loads((PROJECT_ROOT / "uv.lock").read_text(encoding="utf-8"))  # Carrega as versões resolvidas.
    versions = [entry["version"] for entry in lock["package"] if entry["name"] == name]  # Seleciona o registro solicitado.
    assert len(versions) == 1, f"Esperava um registro de {name} no lock: {versions!r}"  # Exige uma versão inequívoca.
    module = import_module(name)  # Carrega o módulo efetivamente disponível.
    installed = distribution(name)  # Consulta os metadados da distribuição instalada.
    prefix = Path(sys.prefix).resolve()  # Identifica a venv ativa.
    assert Path(module.__file__).resolve().is_relative_to(prefix)  # Confere a origem do módulo importado.
    assert installed.locate_file("").resolve().is_relative_to(prefix)  # Confere a origem dos metadados instalados.
    assert module.__version__ == installed.version == versions[0]  # Compara as duas versões com o lock.


def test_pandas_smoke() -> None:  # TE07: operação mínima com pandas.
    """Confere dimensões e soma de um DataFrame artificial em memória."""  # Descreve o caso artificial.
    pandas = import_module("pandas")  # Carrega a dependência que será exercitada.
    frame = pandas.DataFrame({"a": [1, 2, 3], "b": [1, 2, 3]})  # Cria as duas colunas artificiais.
    assert frame.shape == (3, 2)  # Confere o número de linhas e colunas.
    assert frame.to_numpy().sum() == 12  # Confere a soma de todos os elementos.


def test_numpy_smoke() -> None:  # TE08: operação mínima com NumPy.
    """Confere um produto escalar com resultado conhecido."""  # Descreve a operação validada.
    numpy = import_module("numpy")  # Carrega a dependência que será exercitada.
    assert numpy.dot([1, 2, 3], [4, 5, 6]) == 32  # Compara o produto dos vetores artificiais.
