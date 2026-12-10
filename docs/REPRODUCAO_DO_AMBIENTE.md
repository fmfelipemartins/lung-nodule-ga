# Reprodução do ambiente

**Revisão 0.5 · 06/12/2026 — reconciliação documental B8; candidata**

## 1. Objetivo e escopo

Este guia descreve como configurar e verificar a infraestrutura de `lung-nodule-ga`. O procedimento usa apenas código, configuração, documentação e testes artificiais. A política PP01–PP10 rege a proteção dos diretórios privados. [Política de proteção dos dados](governanca/POLITICA_PROTECAO_DADOS.md)

## 2. Pré-requisitos e arquivos de referência

Use Git, uv **0.13.13** e CPython **3.11.18** gerenciado pelo uv. Execute os comandos na raiz de uma cópia autorizada e use um diretório próprio para cada ambiente. Os arquivos declarativos são [.python-version](../.python-version), [pyproject.toml](../pyproject.toml) e [uv.lock](../uv.lock). O projeto usa layout plano e `package = false`. A versão histórica de desenvolvimento era `0.1.0.dev0`; a versão declarativa do marco de distribuição é `0.2.0`. pandas é dependência direta, NumPy é transitiva e pytest pertence ao grupo `dev`.

## 3. Obtenção do código e identidade

Use um checkout Git autorizado. A base histórica de B1.4–B1.7 foi `273ba724924996dfee8d0cc014db45de82ca6d01`. A infraestrutura refinada foi publicada no [candidato](https://github.com/fmfelipemartins/lung-nodule-ga/commit/8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634) e integrada no [merge](https://github.com/fmfelipemartins/lung-nodule-ga/commit/9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8); ambos possuem árvore `002c7b8e07deab4feab66aca4334c77f247486a5` (21 arquivos). Para reprodução dessa fotografia, use um desses SHAs em checkout próprio, sem alterar a árvore oficial. O [PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/pull/7) integrou a árvore `7c0013502a5180ee43e3fc2a29c15502fe5f44f9` no merge `23b2fa60b9303aa6199b0a84a7587d9e11f37d83` (22 arquivos), com os mesmos blobs do candidato `93fdc6ec034e238137480c0094aec93e7a84ddbe`. Consulte o [manifesto histórico de 22 caminhos](https://drive.google.com/file/d/1Ew6mJYip2kaAIXx4bkwuDm81Ztlj5WFq/view). Revisões documentais posteriores mudam a árvore; registre o SHA efetivo e confronte seu manifesto correspondente, não o da fotografia anterior. Confira branch, status, árvore, índice real e manifesto SHA-256 dos arquivos fornecidos:

A última fotografia de B1 é `211159aad2782cd88e4eb9cf2b3dda2077948450` (22 arquivos). A fotografia histórica de B3 é `1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9` (30 arquivos). A [baseline tecnológica B8](https://github.com/fmfelipemartins/lung-nodule-ga/tree/93052c13dd66e26f8892dc129e9c68131898ebd1) de 05/12/2026 possui commit `93052c13dd66e26f8892dc129e9c68131898ebd1`, árvore `29b80f0ad789814b7e21587f64a1e1593b61835b`, 47 blobs (699.896 bytes). A suíte nessa fotografia contém 503 casos distintos; a [CI definitiva](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47579962227) aprovou 503/503 em Windows e Ubuntu no candidato `036b8152ddeda3fc98bfe22f83e2ae47553d9cf8`, cuja árvore é idêntica à do merge. Não houve execução adicional no SHA de merge. Consulte o [manifesto tecnológico privado B8](https://drive.google.com/file/d/1jCZcosBU-Tktw6ER7UtY6lLEMsya0ytk/view), que registra os identificadores Git de seus blobs, não hashes SHA-256 individuais de código. A revisão documental altera a árvore sem alterar código/testes; conferir sempre o SHA e os caminhos do checkout efetivamente reproduzido.

```text
git rev-parse HEAD
git rev-parse "HEAD^{tree}"
git status --short --branch
git ls-files --cached
uv --version
```

## 4. Criação e sincronização para uso futuro

Selecione um Python gerenciado já disponível. Crie uma nova `.venv` apenas quando o destino estiver livre. Para usar um cache existente sem rede, execute:

```text
uv venv --python 3.11.18 --managed-python --no-python-downloads --offline .venv
uv lock --check --offline
uv sync --locked --group dev --python 3.11.18 --managed-python --no-python-downloads --no-build --offline --link-mode copy --dry-run
uv sync --locked --group dev --python 3.11.18 --managed-python --no-python-downloads --no-build --offline --link-mode copy
```

O dry-run mostra o plano. A instalação depende de os artefatos selecionados para a plataforma estarem no cache. Na reprodução offline, `UV_CACHE_DIR` pode selecionar um cache existente e `UV_PROJECT_ENVIRONMENT` deve apontar para a venv pretendida quando o destino precisar ser explícito. Confira os caminhos antes de sincronizar.

A configuração **com novos downloads** é uma operação distinta e depende de autorização de rede. Quando autorizada, `uv python install 3.11.18` provisiona o interpretador se necessário, e a sincronização travada pode obter dependências sem a opção `--offline`. Mantenha o `uv.lock` como fonte de versões.

## 5. Verificação e testes

```text
uv lock --check --offline
uv pip check --offline
uv sync --locked --check --offline --group dev --python 3.11.18 --managed-python --no-python-downloads
uv run --no-sync --no-python-downloads --offline python -B -m pytest tests/ --collect-only -q -p no:cacheprovider
uv run --no-sync --no-python-downloads --offline python -B -m pytest tests/ -v -p no:cacheprovider
```

Para as fotografias de B1, a suíte deve coletar 47 casos (oito de ambiente e 39 de proteção). Para a baseline tecnológica após B2 e antes de B3, 101 (mais 54 de proveniência); após B3, 172 (mais 71 de ingestão); após B4, 244; após B5, 323; após B6, 379; após B7, 443; após B8, 503. A expectativa depende do SHA escolhido. Antes de executar TD39 (`test_tracked_paths_are_not_ignored`), confirme que existe um repositório Git válido na raiz e que o índice está preenchido com o conjunto de caminhos autorizado para o SHA escolhido. Uma cópia sem `.git` não reproduz o controle, e um índice vazio pode produzir aprovação vacuamente verdadeira. Para a baseline do PR #6 são 21 caminhos; em revisões posteriores confronte o manifesto da revisão, não um número fixo. Não prepare o índice oficial sem autorização. Em reprodução descartável autorizada, use inclusão seletiva dos caminhos do manifesto e verifique os blobs. TD39 avalia nomes do índice contra as regras da raiz, não conteúdo, histórico completo, segurança de acesso ou todos os formatos possíveis. Os testes de ambiente verificam a versão, o isolamento, a origem do namespace e das dependências e os resultados de operações artificiais. Para inventário, use `uv pip list --offline` ou `importlib.metadata` pelo Python da venv. Para diagnósticos, confira `sys.executable`, `sys.prefix`, `sys.base_prefix`, `pyvenv.cfg`, `site.ENABLE_USER_SITE` e os atributos `__file__` e `__version__` dos módulos importados.

## 6. Diretórios privados

```text
git check-ignore --no-index --verbose -- data/raw/ data/interim/ data/processed/
```

Confira que cada um dos três caminhos aparece na saída sob a regra `/data/` antes de criá-los. Em PowerShell, use `New-Item -ItemType Directory -Path data/raw,data/interim,data/processed` para caminhos ausentes. No Linux, use `mkdir -p data/raw data/interim data/processed`. Mantenha os diretórios vazios na reprodução da infraestrutura e confira a regra novamente após criá-los. [Política de proteção dos dados](governanca/POLITICA_PROTECAO_DADOS.md)

## 7. R01, R02 e componentes de bootstrap

Na auditoria descartável, cada condição recebe sua própria cópia seletiva e seu próprio índice Git. R01 usa `uv venv` com o executável base absoluto, em modo offline e sem `--seed`. R02 usa o mesmo executável base com `-B -I -m venv .venv`, com o bootstrap nativo e sem `--upgrade-deps`. Em ambas, os comandos operam na raiz descartável, com `UV_PROJECT_ENVIRONMENT` apontando para sua própria venv e `UV_CACHE_DIR` para o cache aprovado.

Registre T0 após a criação, T1 após o plano de sincronização e T2 após a instalação. Compare `pip` e `setuptools` separadamente dos registros externos selecionados do lock. A presença desses componentes depende da condição de criação e deve ser observada antes e depois da sincronização. A auditoria usa o executável da respectiva venv diretamente e não requer ativação.

## 8. Windows, Linux e diagnóstico

- **Executável** · no Windows, use `.\.venv\Scripts\python.exe`. No Linux, use `./.venv/bin/python`. Os mesmos argumentos do Python e do pytest valem para ambos.
- **Cache e permissões** · confirme o diretório efetivamente usado e a permissão de acesso antes de reproduzir. Se faltar um artefato no modo offline, registre-o e interrompa a operação afetada. `--link-mode copy` evita depender de hard links entre volumes.
- **Seleção do ambiente** · confira a raiz, o destino de `UV_PROJECT_ENVIRONMENT`, o caminho do Python original e o `sys.prefix` da venv selecionada. Variáveis herdadas de uv, Python e Git podem interferir na reprodução.
- **Finais de linha** · compare hashes dos bytes antes de preparar os índices descartáveis. Para reproduzir um manifesto da árvore local, copie os arquivos em modo binário e controle a conversão de CRLF e LF no Git descartável.
- **Plataforma** · o lock contém marcadores de plataforma. Compare as distribuições selecionadas para o sistema e a arquitetura em uso. [Workflow Windows–Linux](../.github/workflows/ci.yml)

## 9. Evidências e limitações

As condições foram preparadas localmente em CPython 3.11.18 AMD64 e uv 0.13.13. Cada índice descartável recebeu os mesmos 21 arquivos, com verificação de SHA-256 das cópias e dos bytes dos blobs.

| Condição | T0 após criação | T1 plano offline | T2 após sincronização | Validação |
|---|---|---|---|---|
| R01 | nenhuma distribuição | Instalar 10 do lock, remover nenhuma distribuição, preservar nenhuma distribuição | 10 distribuições. Bootstrap: nenhuma distribuição | Lock, pip check e sync check aprovados. Coleta em 0,04 s e 47 aprovados em 26,06 s. |
| R02 | pip 26.3, setuptools 79.0.1 | Instalar 10 do lock, remover nenhuma distribuição, preservar pip 26.3, setuptools 79.0.1 | 12 distribuições. Bootstrap: pip 26.3, setuptools 79.0.1 | Lock, pip check e sync check aprovados. Coleta em 0,04 s e 47 aprovados em 27,31 s. |

A seleção Windows AMD64 do lock contém dez distribuições externas: colorama 0.4.6, iniconfig 2.3.1, numpy 2.4.6, packaging 26.4, pandas 3.1.2, pluggy 1.7.0, pygments 2.21.0, pytest 9.2.0, python-dateutil 4.0.0, tzdata 2026.6. O registro virtual do projeto fica fora dessa contagem.

R01 foi criada sem pacotes de bootstrap. R02 recebeu do Python base pip 26.3 e setuptools 79.0.1, nas mesmas versões da venv original. Os inventários T0, T1 e T2 distinguem esses componentes do conjunto instalado pelo uv. A observação refere-se às condições executadas.

Os documentos foram consolidados após as duas execuções integrais. A validação final do índice e do manifesto documental foi separada da execução da suíte completa.

O workflow inicial de B1.6 foi refinado em B1.8.2a com checksums explícitos do uv 0.13.13 para Windows x86-64 e Linux x86-64 GNU, `require-checksums: true`, preservando os demais controles. [Workflow integrado](https://github.com/fmfelipemartins/lung-nodule-ga/blob/9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8/.github/workflows/ci.yml), blob `907c9543232505027602ff6611138d474ce6282a`.

| CI remota (primeira tentativa) | Distribuições externas do lock | Testes | Tempo pytest |
|---|---:|---:|---:|
| [Windows 2025](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304/job/145654708204) | 10 | 47/47 | 4,65 s |
| [Ubuntu 24.04](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304/job/145654708440) | 9 | 47/47 | 1,10 s |

A [CI](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304) foi concluída com sucesso no candidato `8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634`, com CPython 3.11.18 e uv 0.13.13. Os logs confirmaram os checksums explícitos recebidos e instalação bem-sucedida; não houve recálculo independente dos arquivos compactados baixados. O merge possui árvore idêntica. A diferença de plataforma é coerente com colorama; não equivale a contagem total da venv original. RC01 reportou sincronização fast-forward e 47/47 em 10,54 s, TD39 sobre índice real e venv preservada. O [registro de implementação](governanca/REGISTRO_DE_IMPLEMENTACAO_B1.md) consolida as evidências.

A reprodução offline R01/R02 demonstrou disponibilidade do cache então existente, não cache frio ou qualquer outra máquina offline. A CI demonstrou reconstrução autorizada com downloads em dois runners específicos, não toda combinação de plataforma, arquitetura ou dependências futuras. N1–N4 têm evidências tecnológicas nos escopos registrados; N5 (reprodução científica) não executado. As verificações não constituem evidência científica, benchmark, certificação de segurança ou autorização de acesso ao dataset. A CI do PR #7 passou em Windows (47/47, 7,15 s) e Ubuntu (47/47, 3,19 s) no [run 47521535715](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47521535715); C.4 reportou 47/47 em 17,47 s com 22 caminhos e venv preservada. B1 — Ambiente foi encerrada por aceite expresso do pesquisador após G-B1-09D, com [LNG-EVT0014](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A17:L17), [ENT-B1-08](https://drive.google.com/file/d/1BcjPK81cuS4pPkLYKeOGOiYim0Ce4AqZ/view) custodiado e auditoria final aceita. O parecer anterior é condicional por sua data de emissão; o aceite posterior completou a condição. G-RD-01 confirmou a presença do parecer e o inventário de 47 arquivos privados, sem recálculo independente do hash. Consulte [matriz oficial](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit) e [acervo privado de B1](https://drive.google.com/drive/folders/1COWSwlzuqo3KRjJ_Aq562qa7zjpFHk4r).

A [baseline tecnológica de 05/12/2026](https://github.com/fmfelipemartins/lung-nodule-ga/tree/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9), commit `1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9`, árvore `0ebd03591f21b9b7550cf5f80ab8f1eb334f6d24`, 30 arquivos contém 172 casos distintos: 47 de B1, 54 de B2 e 71 de B3, aprovados em Ubuntu 24.04 e Windows Server 2025 na [CI 47558463027](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47558463027), do candidato `358f27ff0124ec4e931acc19b1497fd797e43280`. A árvore do merge é idêntica à do candidato; não houve execução adicional no SHA de merge. Todos os testes de registros usam fixtures artificiais.

Até o encerramento de B1: 18 execuções integrais, 846 aprovações acumuladas (564 locais, 282 remotas). Depois de B1: quatro workflows, oito jobs e 842 aprovações adicionais, total histórico de 26 execuções integrais e 1.688 aprovações (564 locais, 1.124 remotas). Cada aprovação corresponde a um caso executado em uma plataforma/execução; não são 1.688 casos distintos, evoluções independentes, benchmarks ou resultados científicos. Contagem encerrada no marco tecnológico de G-B3-02; a CI desta revisão documental ainda não é contabilizada.

Nenhuma dependência ou workflow foi acrescentado em B2–B8. A sincronização do clone local e a execução local da suíte de 503 casos ainda não foram verificadas; não recriar a venv por implicação. Usar somente checkout autorizado e preservar índice e diretórios privados. Nenhuma operação no CSV real está autorizada por esta revisão. B2–B8 permanecem abertas.

A [baseline tecnológica B8](https://github.com/fmfelipemartins/lung-nodule-ga/tree/93052c13dd66e26f8892dc129e9c68131898ebd1) de 05/12/2026 possui commit `93052c13dd66e26f8892dc129e9c68131898ebd1`, árvore `29b80f0ad789814b7e21587f64a1e1593b61835b`, 47 blobs (699.896 bytes). A suíte nessa fotografia contém 503 casos distintos; a [CI definitiva](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47579962227) aprovou 503/503 em Windows e Ubuntu no candidato `036b8152ddeda3fc98bfe22f83e2ae47553d9cf8`, cuja árvore é idêntica à do merge. Não houve execução adicional no SHA de merge.

Contagem histórica até B8 (antes da CI de G-RA-03): 40 execuções de suíte por plataforma, das quais 38 integralmente aprovadas e duas com uma falha cada; 6.820 aprovações acumuladas (564 locais e 6.256 remotas), não casos distintos, evoluções independentes, benchmarks ou resultados científicos. À fotografia G-RD-02 (28 execuções, 2.032 aprovações) somam-se 12 execuções, 4.788 aprovações e duas falhas históricas de B4–B8.

[Registro consolidado da Fundação](governanca/REGISTRO_DE_IMPLEMENTACAO_DA_FUNDACAO.md).

## 10. Histórico

| Revisão | Data | Registro |
|---|---|---|
| 0.1 | 05/12/2026 | Procedimento inicial e evidências locais; integrado no PR #6. |
| 0.2 | 05/12/2026 | Reconciliação publicada pelo PR #7: SHA integrado, CI remota, RC01 e índice preenchido; redação histórica preservada no Git. |
| 0.3 | 05/12/2026 | Evidências do PR #7 e C.4, condição de encerramento G-B1-09; procedimentos técnicos preservados. |
| 0.4 | 05/12/2026 | Baselines históricas e expectativa de 172 casos; evidências B2/B3 e limites de reprodução local. Candidata. |
| 0.5 | 06/12/2026 | Baseline B8, 503 casos e custódia; sincronização local pendente. Candidata. |

## Etapa 07 — Candidato da versão demonstrativa 0.1

Em 09/12/2026, a validação tecnológica usou CPython 3.11.18, uv 0.13.13, pytest 9.2.0 e os grupos `dev` e `notebook` já definidos no lock. As verificações locais `uv lock --check`, `uv pip check` e `uv sync --locked --check` passaram em modo offline após apontar o cache para um temporário gravável e explicitar a `.venv`. A validação local preservou as instalações.

| Execução | Resultado |
|---|---|
| CI Ubuntu 24.04 | 1.494 aprovados em 262,43 s |
| CI Windows Server 2025 | 1.494 aprovados em 300,63 s |
| Windows local | 1.492 aprovados e duas recusas de custódia artificial na primeira rodada. Os dois casos passaram na revalidação dirigida. |

Os dois casos locais recusaram um `--basetemp` fora da raiz temporária reconhecida pelo processo (`INT-E007`). A revalidação alinhou `TEMP`, `TMP` e `TMPDIR` ao temporário dedicado. As duas plataformas da CI executaram a suíte integral, inclusive o teste de persistência do acervo artificial, sem falhas ou saltos. A evidência de compatibilidade se refere aos runners e ao candidato validados. [CI 48217433869](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48217433869)

O workflow preservou a matriz e as actions fixadas. O gatilho adicional de push é restrito à branch de validação. A raiz legada de custódia foi expressa como caminho relativo ao checkout no candidato, preservando o checkout operacional e a configuração científica. Nenhum artefato privado foi enviado. [Estado no roadmap](governanca/ROADMAP_DO_PROJETO.md#encerramento-da-etapa-07--validação-tecnológica-final-09122026)

### Reprodução do candidato demonstrativo

Para a versão demonstrativa, use o procedimento atualizado abaixo em checkout Git autorizado, com o Python gerenciado já instalado. As seções anteriores são evidências históricas das respectivas baselines, não expectativas para o candidato atual.

```text
uv sync --locked --group dev --group notebook --python 3.11.18 --managed-python --no-python-downloads --no-build
uv lock --check --offline
uv pip check --offline
uv sync --locked --check --offline --group dev --group notebook
```

A sincronização pode obter dependências quando a rede estiver autorizada. O [workflow](../.github/workflows/ci.yml) usa `LUNG_NODULE_GA_ARCHIVE_ROOT` na raiz temporária do runner, nome de acervo artificial exclusivo e o comando abaixo. Em execução local equivalente, escolher temporário dedicado gravável reconhecido pelo processo (alinhar TEMP, TMP e TMPDIR quando necessário), preservar acervos existentes e não indicar dados reais.

```text
uv run --no-sync --no-python-downloads python -B -m pytest tests/ -v -p no:cacheprovider
```

Expectativa no candidato validado da etapa 07: 1.494 casos. A execução de testes não reproduz por si as figuras do [notebook artificial](../notebooks/Lung_Nodule_GA_Demo_Artificial.ipynb), que depende do acervo artificial selado descrito no [roteiro](metodologia/DEMONSTRACAO_ARTIFICIAL_DO_PROTOTIPO.md). O acervo específico não acompanha o candidato remoto; sua ausência impede a renderização empírica, sem invalidar a CI de infraestrutura. Não reexecutar o piloto real como parte da reprodução tecnológica.

## R-SEM9 — evidência da Etapa 09B

Candidato `949e03e65a0ba4f6d33bff1cb44605474de0382d`, Python 3.11.18, uv 0.13.13, dependências travadas. [Infrastructure CI 48449012327](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48449012327): 1.537 testes aprovados em cada plataforma (Ubuntu 24.04: 180,88 s; Windows Server 2025: 245,09 s, um aviso ZeroMQ). [Piloto artificial 48449012364](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48449012364): notebook de 31 células, 13 de código e nove figuras executadas. Evidência válida para aquele SHA; a correção posterior de nbformat.validate requer nova CI artificial. O piloto e o notebook reais foram executados em ambiente local autorizado, conforme terminal reportado, sem reexecução na CI. Não copiar CSV, artefatos, caminhos particulares ou métricas reais para o Git. Ver [registro de consolidação](governanca/REGISTRO_CONSOLIDACAO_SEM9_09B.md) para ressalvas do kernel e custódia.

## Baseline tecnológica R-SEM9 — encerramento 09B e preparação 0.3.0

O candidato `3fe81b69b1742842a575e79c1d5b3491ec8d07ba` aprovou a [Infrastructure CI 48463286846](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48463286846): Ubuntu 24.04 1.538/1.538 em 278,92 s; Windows Server 2025 1.538/1.538 em 325,41 s, um aviso ZeroMQ/Proactor. O [piloto artificial 48463286859](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48463286859) executou 31 células, 13 códigos e nove figuras, com 70 medianas artificiais idênticas à execução anterior. Novo teste de validação antes do kernel aprovado. Ver [encerramento](governanca/REGISTRO_CONSOLIDACAO_SEM9_09B.md#encerramento-definitivo--evidência-posterior-10122026). A evidência antecede o commit de versionamento e não valida automaticamente seu SHA.

Na preparação 0.3.0, apenas a versão do projeto em `pyproject.toml` e na entrada virtual correspondente em `uv.lock` muda; preservar Python 3.11.18, uv 0.13.13, grupos e todas as dependências resolvidas. `package = false` permanece. O identificador científico `sem9-pilot-v0.3-candidate` permanece por integrar a derivação de sementes. Na Etapa 10.3, confirmar `uv lock --check --offline`, `uv pip check --offline`, `uv sync --locked --check --offline --group dev --group notebook`, infraestrutura com 1.538 casos por plataforma e piloto artificial do novo SHA. O gatilho e comandos constam dos [workflows](../.github/workflows/ci.yml) e [piloto](../.github/workflows/semantic-pilot.yml). Não repetir o piloto real para certificar o versionamento.

## Baseline publicada v0.3.0 — 10.3 e 10.4 (10/12/2026)

Candidato `be6fef1aa0106811655f14ac5027e1e09268adb3` aprovado na [Infrastructure CI 48466704980](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704980) e no [piloto artificial 48466704990](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704990). Ubuntu 24.04: 1.538/1.538 em 180,63 s; Windows Server 2025: 1.538/1.538 em 317,16 s, um aviso ZeroMQ/Proactor não impeditivo. O piloto artificial manteve 25 condições, 50 fluxos, 3.200 indivíduos finais, 31 células/13 códigos/9 figuras, 20 diagnósticos aprovados, cinco ajustes EM convergentes e igualdade exata das 70 medianas comparadas à baseline anterior. A validação de ambiente e lock passou nas duas plataformas. São 1.538 casos distintos, 3.076 aprovações, não repetições científicas.

A [release v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.3.0) (ID 476630158) foi publicada em 10/12/2026 às 12:21:59 UTC (09:21:59 em Fortaleza), marcada Latest, sem draft ou pre-release e sem anexos adicionais. A tag `v0.3.0` aponta para o merge `7d234c1fb24d8720d2e4001e255ff781b92b73ed` do PR #40, com árvore `4d19a143d85f4b23237b86f27b07f00b589a78ed` idêntica à do candidato validado. A tag v0.2.0 permanece em `e7ed767f2b422e8023a2067c3be7c3902cb3b216`. A release não será retagueada por esta reconciliação documental. Para reprodução da versão publicada, conferir a tag e o SHA acima; não presumir que HEAD de main após adendos documentais seja a tag. O protocolo interno `sem9-pilot-v0.3-candidate`, os 86 arquivos Python, os contratos, o notebook-fonte e as dependências foram preservados no versionamento. A sincronização local da 10.5.2 ainda depende de evidência do pesquisador; não executar novo piloto real.
