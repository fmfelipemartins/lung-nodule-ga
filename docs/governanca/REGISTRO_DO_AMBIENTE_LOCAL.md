# Registro do ambiente local — Lung Nodule GA

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Data das evidências:** 04–05/12/2026  
**Revisão documental:** 0.5 — reconciliação remota B8 e execução local de custódia; candidata  
**Escopo:** Genesis 16 e B1 (fotografias locais históricas), referência remota B8 e custódia G-RA-02B; sem sincronização do clone comprovada  
**Referência:** [Roadmap, revisão 0.3](https://github.com/fmfelipemartins/lung-nodule-ga/blob/4e47f7892639a39b912a5ab333c44bdc3f69eeab/docs/governanca/ROADMAP_DO_PROJETO.md)

## 1. Finalidade e limites

Consolidar as evidências locais apresentadas pelo pesquisador. O registro documenta a infraestrutura e sua validação básica, não especificação de desempenho, benchmark ou validação científica. A revisão 0.1 documentou GEN-16 antes da formalização; a 0.2 preservou a fotografia histórica das seções 2–8 e acrescentou B1 e RC01. A 0.3 acrescenta a fotografia C.4 sem presumir nova inspeção do computador.

As verificações locais descritas foram executadas pelo pesquisador e pelo Codex em seu computador. A conferência local consiste na análise das saídas fornecidas e dos anexos, não em acesso direto à máquina. As consultas GitHub e os logs da CI são evidências remotas distintas.

## 2. Ambiente computacional identificado

| Componente | Identificação observada |
|---|---|
| Sistema/plataforma reportada por `platform.platform()` | `Windows-10-10.0.26300-SP0` |
| Arquitetura (`platform.machine()`) | `AMD64` |
| Processador | Intel Core i3-1115G4 de 11ª geração @ 3.00 GHz |
| Núcleos físicos / processadores lógicos | 2 / 4 |
| Memória física reportada | 15,73 GiB (divisão por 1 GiB no PowerShell) |
| Shell | PowerShell no VS Code; versão do PowerShell não registrada |
| VS Code | 1.149.0, x64 |
| Commit do VS Code | `fd90a6deb021003d28f232fd2199a70348aa3d28` |
| Git | 2.56.0.windows.1 |
| uv | 0.13.13 (`f213d1e48`, `x86_64-pc-windows-msvc`) |
| Interpretador selecionado | CPython 3.11.18, x86-64, gerenciado pelo uv |
| Interpretador alternativo disponível | Python 3.14.7 (não utilizado na venv do projeto) |

A identificação retornada por `platform.platform()` foi preservada literalmente: não confirma por si só a edição comercial do Windows. A configuração de GPU, armazenamento e versão do PowerShell não foi investigada, pois não constitui requisito da validação inicial. Dados de identidade Git e caminhos absolutos com nome de usuário são omitidos deliberadamente; a configuração de identidade foi confirmada pelas saídas fornecidas.

## 3. Repositório e integridade inicial

- Repositório: <https://github.com/fmfelipemartins/lung-nodule-ga>.
- Remote `origin` (fetch e push): `https://github.com/fmfelipemartins/lung-nodule-ga.git`.
- Branch local: `main`.
- HEAD local e `origin/main`, após `git fetch origin`: `4e47f7892639a39b912a5ab333c44bdc3f69eeab`.
- Referência: [merge do PR #3](https://github.com/fmfelipemartins/lung-nodule-ga/pull/3), revisão 0.3 do roadmap.
- Diretório de trabalho: limpo (`nothing to commit, working tree clean`).
- Conteúdo inicial observado: `.git/`, `docs/`, `.gitignore`, `README.md`.
- Acesso de leitura ao repositório privado confirmado por `git ls-remote`, `git clone` e `git fetch`. Não foi realizado teste de escrita/push local.
- `git check-ignore -v -- .venv/Scripts/python.exe`: regra `.venv` na linha 155 de `.gitignore`.
- `git ls-files -- .venv`: nenhuma saída; nenhum arquivo do ambiente virtual estava rastreado.

O commit indicado corresponde ao estado observado na validação, não a uma promessa de que a `main` permanecerá nesse commit.

## 4. Configuração do Python e isolamento

Foi identificado inicialmente um CPython 3.11.18 registrado como `Astral/CPython3.11.18`, cujo executável pertencia à infraestrutura histórica `iris-ga-minimal-r64-validation`. O atalho `py -3.11` não encontrou esse runtime; o seletor completo funcionou. Para evitar dependência dessa infraestrutura, o uv foi instalado via WinGet e utilizado para provisionar uma nova instalação gerenciada do CPython 3.11.18, fora dos repositórios Iris e Lung Nodule.

O interpretador base validado está no diretório gerenciado `uv/python`, sob `%APPDATA%`. O caminho relativo ao diretório gerenciado é `cpython-3.11.18-windows-x86_64-none/python.exe`. A venv foi criada com o módulo nativo `venv`, a partir desse executável. O aviso do uv sobre `.local/bin` fora do PATH não impediu as operações; foi utilizado o caminho explícito retornado por `uv python find --managed-python 3.11.18`, sem necessidade de alterar o PATH.

Configuração observada:

| Verificação | Evidência |
|---|---|
| Executável ativo | `<raiz-do-projeto>/.venv/Scripts/python.exe` |
| `VIRTUAL_ENV` | `<raiz-do-projeto>/.venv` |
| `sys.base_prefix` | instalação gerenciada independente pelo uv |
| `sys.prefix != sys.base_prefix` | `True` |
| `include-system-site-packages` em `pyvenv.cfg` | `false` |
| Versão em `pyvenv.cfg` | `3.11.18` |
| Ativação em novo terminal integrado | evidenciada pelo prompt `(.venv)`, executável e `VIRTUAL_ENV` |

A venv depende do interpretador base gerenciado: não é um ambiente portável autossuficiente. A independência estabelecida é em relação à infraestrutura histórica da Iris, não em relação à instalação base do Python. O uso do uv para provisionamento não implica adoção de `uv.lock`, `uv init` ou definição do gerenciador de dependências científicas.

## 5. Extensões do VS Code

Inventário observado por `code --list-extensions --show-versions`:

| Identificador | Versão |
|---|---|
| `ms-python.python` | 2026.10.0 |
| `ms-python.vscode-pylance` | 2026.4.1 |
| `ms-python.debugpy` | 2026.6.0 |
| `ms-python.vscode-python-envs` | 1.46.0 |
| `ms-toolsai.jupyter` | 2025.9.1 |
| `ms-toolsai.jupyter-keymap` | 1.1.2 |
| `ms-toolsai.jupyter-renderers` | 1.3.0 |
| `ms-toolsai.vscode-jupyter-cell-tags` | 0.1.9 |
| `ms-toolsai.vscode-jupyter-slideshow` | 0.1.6 |
| `james-yu.latex-workshop` | 10.20.1 |

A presença das extensões foi confirmada; não foram executados testes funcionais de depuração ou de kernels Jupyter. O diretório do terminal integrado corresponde à raiz de `lung-nodule-ga`.

## 6. Inventário inicial de pacotes

Saída de `python -m pip freeze --all`:

```text
pip==26.3
setuptools==79.0.1
```

Saída de `python -m pip check`:

```text
No broken requirements found.
```

Não foram identificadas bibliotecas científicas de terceiros na listagem. Este inventário é uma fotografia do ambiente inicial, não um arquivo de dependências da aplicação. A especificação, instalação e validação das dependências de pesquisa serão tratadas na fundação de dados, bloco B1 da v0.1.0, mediante planejamento e revisão. Não confundir `pip check` com verificação de segurança ou compatibilidade de pacotes ainda não instalados.

## 7. Validação integrada — etapa 16.5

| Teste | Evidência fornecida | Resultado no escopo Genesis |
|---|---|---|
| Plataforma | `Windows-10-10.0.26300-SP0`, `AMD64`, `CPython` | Aprovado |
| Biblioteca padrão | `import csv, ast, json, hashlib, pathlib, statistics, random, unittest`; saída `OK: biblioteca padrao` | Aprovado |
| Dependências instaladas | `pip check`: `No broken requirements found.` | Aprovado |
| Inventário | pip 26.3 e setuptools 79.0.1 | Aprovado |
| Proteção Git | `.gitignore:155:.venv`; `git ls-files -- .venv` sem saída | Aprovado |
| Comunicação com GitHub | `git fetch origin` sem erro reportado; HEAD local igual a `origin/main` | Aprovado |
| Diretório de trabalho | limpo | Aprovado |
| Hardware | i3-1115G4; 2 núcleos, 4 processadores lógicos, 15,73 GiB | Aprovado |

Não houve execução de testes de código da aplicação, treinamento, geração sintética, experimentos ou avaliação de desempenho. A importação de módulos padrão não substitui testes automatizados da futura aplicação.

## 8. Procedimento de reprodução e conferência

O roteiro abaixo consolida os comandos utilizados. Para uma instalação futura, verificar previamente a existência do repositório e da venv; não sobrescrever ambientes válidos. Executar em PowerShell, na raiz correta do projeto. A instalação por WinGet depende de sua disponibilidade no computador. Não executar `uv init` nem instalar bibliotecas científicas por implicação.

Provisionamento, se necessário:

```powershell
winget install --id=astral-sh.uv -e
# Reabrir o terminal após instalar o uv.
uv --version
uv python install 3.11.18
uv python find --managed-python 3.11.18
```

Clonagem, caso o repositório ainda não exista no local escolhido:

```powershell
git clone https://github.com/fmfelipemartins/lung-nodule-ga.git
cd lung-nodule-ga
```

Criação do ambiente somente se `.venv` não existir (conferir antes o caminho retornado pelo uv):

```powershell
$pythonBase = uv python find --managed-python 3.11.18
& $pythonBase --version
& $pythonBase -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

No VS Code, selecionar `.venv/Scripts/python.exe` com `Python: Select Interpreter`. Conferir a ativação em um novo terminal. A mudança de política de execução aplicada pelo comando acima tem escopo apenas do processo PowerShell atual.

Comandos de conferência:

```powershell
python --version
python -c "import sys; print(sys.executable); print(sys.base_prefix); print(sys.prefix != sys.base_prefix)"
Get-Content .venv\pyvenv.cfg
python -m pip check
python -m pip freeze --all
python -c "import csv, ast, json, hashlib, pathlib, statistics, random, unittest; print('OK: biblioteca padrao')"
git check-ignore -v -- .venv/Scripts/python.exe
git ls-files -- .venv
git fetch origin
git rev-parse HEAD
git rev-parse origin/main
git status
```

A sequência é um roteiro de reprodução da configuração, não uma reexecução independente em segunda máquina. Versões de ferramentas, disponibilidade de distribuições, pacotes de bootstrap e HEAD podem variar; registrar as diferenças e não presumir identidade de ambiente.

## 9. Estado da Genesis e portão de encerramento

A [revisão 0.1](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/REGISTRO_DO_AMBIENTE_LOCAL.md) preserva a proposta de GEN-16. A formalização ocorreu pelo [PR #4](https://github.com/fmfelipemartins/lung-nodule-ga/pull/4), merge `5732b51`, e reconciliação LNG-EVT0008, em 04/12/2026 às 20h22 (Fortaleza). Genesis 16/16 (100%); nenhuma implicação de conclusão B1, aprovação acadêmica ou release. A ACL foi encerrada posteriormente em 24/24, LNG-EVT0010.

## 10. B1 — Ambiente e dependências aprovadas

| Componente | Estado reportado em RC01 |
|---|---|
| CPython gerenciado pelo uv | 3.11.18 AMD64 |
| uv | 0.13.13 |
| Git | 2.56.0.windows.1, conforme preflight B1.8.1 |
| Venv original | Criada 04/12/2026 20h09min34s (UTC−03:00), isolada; 12 distribuições |
| pyvenv.cfg SHA-256 | `1a81e975f720eb963a00c214183d0a1568a7fef0ba7022b5727b97f5ce0c1409` |
| Scripts/python.exe SHA-256 | `6c7c53e7d30cc0becd7f2b7917a07e5e8ebf57924f374dc89fa72c000e9043f7` |
| Dependência direta | pandas >=3.0,<4; resolvida 3.1.2 |
| Transitiva | NumPy 2.4.6 |
| Desenvolvimento | pytest >=9,<10; resolvido 9.2.0 |
| Configuração | `requires-python = ">=3.11,<3.12"`; `.python-version` fixa 3.11.18; `package = false`; versão 0.1.0.dev0 |

Arquivos declarativos: [.python-version](../../.python-version), [pyproject.toml](../../pyproject.toml), [uv.lock](../../uv.lock). O inventário Windows reportado contém: colorama 0.4.6, iniconfig 2.3.1, numpy 2.4.6, packaging 26.4, pandas 3.1.2, pluggy 1.7.0, pygments 2.21.0, pytest 9.2.0, python-dateutil 4.0.0, tzdata 2026.6; bootstrap fora do lock: pip 26.3 e setuptools 79.0.1. As duas distribuições de bootstrap foram preservadas na venv original. R01 sem seed terminou com 10 distribuições, R02 nativa com 12, em reprodução offline com cache existente. A ressalva CA06 de B1.4 foi resolvida operacionalmente em B1.7, sem inferir comportamento universal do uv. A CI instalou 10 distribuições externas em Windows e 9 em Linux devido ao marcador colorama; não confundir essas contagens com o inventário total da venv original.

## 11. Integração e reconciliação local

- [PR #6](https://github.com/fmfelipemartins/lung-nodule-ga/pull/6), [candidato](https://github.com/fmfelipemartins/lung-nodule-ga/commit/8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634), [merge](https://github.com/fmfelipemartins/lung-nodule-ga/commit/9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8), árvore `002c7b8e07deab4feab66aca4334c77f247486a5`. O merge possui dois pais (base `273ba724924996dfee8d0cc014db45de82ca6d01` e candidato). A CI avaliou o candidato; a árvore integrada é idêntica.
- RC01 (G-B1-08A): `git fetch` delimitado da main, `git switch main`, `git merge --ff-only origin/main`; nenhuma nova criação de commit. HEAD, main e origin/main locais em `9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8`; feat/b1-ambiente local e remota em `8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634`; status `## main...origin/main`, conforme relatório aceito.
- 21 caminhos e blobs canônicos, 12 arquivos com bytes preservados e nove convertidos LF→CRLF por checkout; equivalência normalizada conferida. Índice pós-testes reportado: SHA-256 `ec2f9db4efd74000e0e7c47d866816ee975be66f4f13bbc8539ca3793be25f5e`. Este hash descreve o índice local no momento do relato, não identidade portável.
- `.venv` e diretórios privados preservados conforme relato; `data/raw/`, `data/interim/`, `data/processed/` vazios e ignorados. Sem acesso a dados em RC01. A aprovação de TD39 não constitui controle de acesso ou análise de conteúdo.
- RC01: 47/47 em 10,54 s, exit 0, TD39 aprovado com índice real. [CI](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304): 47/47 Windows (4,65 s) e 47/47 Linux (1,10 s). Não são benchmarks nem resultados científicos.

- C.4 (G-B1-08C.4): main local sincronizada via fetch seletivo, switch e fast-forward até `23b2fa60b9303aa6199b0a84a7587d9e11f37d83`; árvore `7c0013502a5180ee43e3fc2a29c15502fe5f44f9`, 22 caminhos, HEAD/main/origin/main iguais e status limpo, conforme relatório aceito. Branches documentais e histórica preservadas, nenhum commit novo ou push. 16 arquivos mantiveram bytes brutos; seis documentos LF→CRLF (+791 bytes); total LF 316.920, CRLF 319.915. [Manifesto da baseline](https://drive.google.com/file/d/1Ew6mJYip2kaAIXx4bkwuDm81Ztlj5WFq/view).
- C.4: 47/47 em 17,47 s, exit 0, TD39 aprovado sobre índice de 22 caminhos. Venv original isolada, hashes e 12 distribuições preservados; diretórios privados vazios/ignorados segundo relatório. Nenhuma nova execução foi realizada na auditoria cruzada. [CI PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47521535715): 47/47 Windows (7,15 s) e 47/47 Ubuntu (3,19 s).
- O [parecer de auditoria cruzada](https://drive.google.com/file/d/1JFWdR5VV-tuNcDYR0V021QyYuuqldDjL/view) reconfirmou a correspondência do relatório local, não uma leitura atual do computador. OBS-B1.8-05 (parâmetros históricos) corrigida e aceita.

## 12. Procedimento vigente e limites

O [guia de reprodução](../REPRODUCAO_DO_AMBIENTE.md) substitui o roteiro histórico das seções 4 e 8 para reconstrução de B1. Reproduzir somente em checkout autorizado e índice preenchido; não instalar ou modificar a venv original por implicação. O [registro de implementação](REGISTRO_DE_IMPLEMENTACAO_B1.md) consolida evidências e autorizações. B1 — Ambiente foi encerrada por aceite expresso do pesquisador após G-B1-09D, com [LNG-EVT0014](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A17:L17), [ENT-B1-08](https://drive.google.com/file/d/1BcjPK81cuS4pPkLYKeOGOiYim0Ce4AqZ/view) custodiado e auditoria final aceita. O parecer anterior é condicional por sua data de emissão; o aceite posterior completou a condição. G-RD-01 confirmou a presença do parecer e o inventário de 47 arquivos privados, sem recálculo independente do hash. A fotografia C.4 não presume sincronização futura. Não foram validados kernel Jupyter, depuração, desempenho, uso dos dados ou método evolutivo.

A última sincronização local comprovada de B1 foi registrada no encerramento G-B1-09D, no commit `211159aad2782cd88e4eb9cf2b3dda2077948450`, com 22 arquivos, venv preservada e 47 casos. Consultar ENT-B1-08 e evidências locais custodiadas, sem confundir esse estado histórico com o atual.

A [baseline tecnológica de 05/12/2026](https://github.com/fmfelipemartins/lung-nodule-ga/tree/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9), commit `1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9`, árvore `0ebd03591f21b9b7550cf5f80ab8f1eb334f6d24`, 30 arquivos é remota. A [baseline tecnológica de 05/12/2026](https://github.com/fmfelipemartins/lung-nodule-ga/tree/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9), commit `1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9`, árvore `0ebd03591f21b9b7550cf5f80ab8f1eb334f6d24`, 30 arquivos contém 172 casos distintos: 47 de B1, 54 de B2 e 71 de B3, aprovados em Ubuntu 24.04 e Windows Server 2025 na [CI 47558463027](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47558463027), do candidato `358f27ff0124ec4e931acc19b1497fd797e43280`. A árvore do merge é idêntica à do candidato; não houve execução adicional no SHA de merge. Todos os testes de registros usam fixtures artificiais. B2/B3 não introduziram dependências ou alterações no lock. Não foi consultado o estado atual do VS Code, clone, índice ou venv; não declarar HEAD local, status limpo ou 172 testes locais atuais. A futura sincronização, preferencialmente após integração documental, exige autorização, preflight do Git, atualização não destrutiva, índice/manifesto conferidos e testes artificiais. Nenhum acesso ao CSV real nessa intervenção.

## 12.1. Atualização factual em 06/12/2026

A [baseline tecnológica B8](https://github.com/fmfelipemartins/lung-nodule-ga/tree/93052c13dd66e26f8892dc129e9c68131898ebd1) de 05/12/2026 possui commit `93052c13dd66e26f8892dc129e9c68131898ebd1`, árvore `29b80f0ad789814b7e21587f64a1e1593b61835b`, 47 blobs (699.896 bytes). A suíte nessa fotografia contém 503 casos distintos; a [CI definitiva](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47579962227) aprovou 503/503 em Windows e Ubuntu no candidato `036b8152ddeda3fc98bfe22f83e2ae47553d9cf8`, cuja árvore é idêntica à do merge. Não houve execução adicional no SHA de merge.

Em G-RA-02B, o pesquisador reportou CPython 3.11.18, GitHub CLI 2.106.1, autenticação em conta autorizada via keyring, protocolo HTTPS sem integração adicional de credenciais com Git e consulta bem-sucedida do SHA de main pela API. O coletor de custódia foi executado fora do repositório e gerou 25 objetos; a triagem local examinou 25 arquivos e seis padrões sem sinalização. A política RemoteSigned foi mantida, com desbloqueio pontual do auxiliar de triagem. O procedimento não comprova o estado do clone local, índice, lock ou suíte de testes de B8 e não constitui reprodução científica. PA05 e PA06 permanecem pendentes.

G-RA-02B foi aceito pelo pesquisador em 06/12/2026. PA08–PA12 encerradas: 25/25 objetos no [acervo privado B4–B8](https://drive.google.com/drive/folders/1ITUA9FyQmSEXRfRP8yAiZ4y6jhxxRUsO), 882.273 bytes, hashes e tamanhos integralmente conferidos após recuperação independente do Drive; inventário SHA-256 `ecc105145b10ae05a5f42a68326b669514f40db5b76904d75ccaf79df9d8d541`. Permissões privadas verificadas; triagem por seis padrões sem sinalizações, sem certificação de ausência de informações sensíveis. Restam 43 pendências (7 administrativas, 16 tecnológicas, 10 científicas P001–P010 e 10 propostas DC006–DC015). A matriz, o clone local e as referências ChatGPT ainda exigem reconciliação; PA01–PA07 permanecem abertas. Nenhuma autorização de uso do CSV real, mudança científica, merge ou release decorre da atualização documental.

## 13. Histórico de revisões

| Revisão | Data | Registro |
|---|---|---|
| 0.1 | 04/12/2026 | GEN-16; integrada no PR #4; fotografia inicial preservada. |
| 0.2 | 05/12/2026 | Reconciliação: B1 e RC01, integrada pelo PR #7; fotografia preservada. |
| 0.3 | 05/12/2026 | Evidência C.4 e condições de encerramento; não presume novo checkout. |
| 0.4 | 05/12/2026 | Última evidência local de B1 e baseline remota de B3; sincronização posterior não verificada. Candidata. |
| 0.5 | 06/12/2026 | Baseline remota B8 e custódia local assistida; estado do clone não revalidado. Candidata. |

## 14. Referência de sincronização v0.3.0 (10/12/2026)

A [release v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.3.0) aponta para `7d234c1fb24d8720d2e4001e255ff781b92b73ed` (árvore `4d19a143d85f4b23237b86f27b07f00b589a78ed`), idêntica à do candidato `be6fef1aa0106811655f14ac5027e1e09268adb3` aprovado na CI final. Python 3.11.18, uv 0.13.13, 54 entradas do lock, grupos dev/notebook e 1.538 casos artificiais por plataforma. Ver [guia de reprodução](../REPRODUCAO_DO_AMBIENTE.md#baseline-publicada-v030--103-e-104-10122026). A fotografia local reportada para o piloto integral permanece vinculada ao commit original; não foi inspecionado o estado atual do checkout, venv ou notebook. Na 10.5.2, conferir status e SHA, sincronizar de forma não destrutiva com a tag publicada, conferir lock e dependências, manter CSV e acervo privado intactos e confirmar visualmente o notebook real já existente, sem reexecutá-lo. A publicação não implica sincronização local nem autoriza alterar a proveniência original.
