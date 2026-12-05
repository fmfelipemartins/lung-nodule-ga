# Registro de implementação de B1 — Ambiente

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 0.2 · 05/12/2026 — consolidação documental G-B1-09; encerramento condicionado  
**Escopo:** engenharia, governança operacional e reprodutibilidade tecnológica; não resultado científico ou autorização de uso de dados.

## 1. Estado e fontes

Genesis 16/16 e ACL 24/24 encerradas em 04/12/2026 (LNG-EVT0008 e LNG-EVT0010; PR #5 ratificado posteriormente). B1 7/8, B1.8 7/8, RC01–RC06 6/6 e CE01–CE10 10/10. Fundação de dados 0/8 antes do encerramento efetivo; fases científicas 0/7. A [matriz](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit) foi reconciliada em RC06: B1 em andamento, LNG-EVT0011–0013. Na baseline de 05/12/2026, B1.1–B1.7 e B1.8.1–B1.8.7 estavam aceitas e B1.8.8 aguardava formalização. O encerramento de B1 somente se torna efetivo após aceite expresso do pesquisador, publicação e integração documental auditadas, reconciliação final e cumprimento de G-B1-09D, comprovados conjuntamente por LNG-EVT0014 na matriz e ENT-B1-08 custodiado no acervo privado. A presença desta revisão no Git não basta para declarar B1 encerrada. Nenhum resultado futuro é antecipado. Nenhuma aprovação acadêmica, release, expansão do dataset ou experimento científico decorre de B1.

Fontes: recibos e relatórios originais recebidos; logs e consultas GitHub; autorizações expressas do pesquisador; arquivos originais disponíveis para recálculo; [roadmap](ROADMAP_DO_PROJETO.md), [registro local](REGISTRO_DO_AMBIENTE_LOCAL.md), [índice](REFERENCIAS_OFICIAIS_DO_PROJETO.md). Estado local e operações Codex são reportados, não observados diretamente no computador. A CI, PR, commits e árvore foram consultados diretamente. Os manifestos privados distinguem arquivos com SHA-256 recalculado de referências sem arquivo bruto persistido. Não atribuir hash a logs não exportados ou a mensagens de conversa.

## 2. Cadeia de implementação

| Etapa | Entrega e limites | Estado |
|---|---|---|
| B1.1 | Fast-forward até `273ba724924996dfee8d0cc014db45de82ca6d01`; preservação da venv inicial | Aceita |
| B1.2 | 18 referências do ChatGPT (10 MD, 7 PDF, CSV); 10 blobs MD conferidos; INC-B1.2-001 resolvida por exportação de blobs brutos; PDFs preservados por identidade, não rehash | Aceita |
| B1.3 | Python/uv, configuração declarativa, pandas direto e pytest dev; adiar dependências não necessárias | Aceita |
| B1.4 | Branch dedicada, pyproject, .python-version, lock, sincronização e smoke tests; CA06 bootstrap fora do lock | Aceita com ressalva posteriormente resolvida operacionalmente |
| B1.5 | Namespace, .gitignore, PP01–PP10, três diretórios privados vazios; 35 controles de exclusão reportados | Aceita |
| B1.6 | 8 TE + 39 TD, quatro controles negativos, workflow inicial; CI ainda pendente à época | Aceita |
| B1.7 | README, guia, duas condições descartáveis R01/R02, 47 testes cada, bootstrap esclarecido | Aceita |
| B1.8.1–2a | Preflight, OBS-B1.8-01, sete linhas adicionadas à CI com checksums explícitos, regressão 47/47 | Aceitas |
| B1.8.3–5 | G-B1-06, staging seletivo, TD39, commit, push, PR #6, CI dupla | Aceitas |
| B1.8.6 | Merge commit encontrado já integrado na primeira consulta; resultado auditado e aceito | Aceita |
| B1.8.7 RC01 | Fetch, switch main, fast-forward, 21 blobs e 47 testes; OBS-B1.8-02 corrigida | Aceita |
| B1.8.7 RC02–06 | PR #7, C.4, referências ChatGPT, custódia, matriz e auditoria cruzada | Aceitas |
| B1.8.8 | Revisão final e ENT-B1-08 sob G-B1-09A–D | Encerramento condicionado |

## 3. Autorizações e escopo

G-B1-01–07 cobriram planejamento, sincronização, configuração, implementação, publicação e integração tecnológica. O PR #6 já constava integrado na primeira consulta de G-B1-07; não foi executado pelo ChatGPT nessa intervenção. G-B1-08A encerrou RC01; B.1 consolidou evidências e minutas; B.2 publicou a branch documental e abriu PR #7 após auditoria; C integrou o PR mediante autorização e C.4 sincronizou a main local. D.1–D.4 reconciliaram ChatGPT, Drive e matriz e auditaram os cinco ambientes; G-B1-08D e B1.8.7 foram aceitos e encerrados. G-B1-09A autoriza somente preparação local. Publicação, merge, reconciliação e formalização dependem dos respectivos portões 09B–D; não inferir autorização pelo texto. Não excluir branches, criar releases, acessar o dataset ou iniciar B2.

## 4. Baseline tecnológica e identidade

CPython 3.11.18 AMD64, uv 0.13.13, `.venv` isolada, `package = false`, versão de desenvolvimento 0.1.0.dev0. pandas 3.1.2 direto; NumPy 2.4.6 transitivo; pytest 9.2.0 dev. Lock 11 registros (10 externos e projeto virtual), seleção de plataforma. A venv original preservou 12 distribuições, incluindo pip 26.3 e setuptools 79.0.1 fora do lock. Ver [registro local](REGISTRO_DO_AMBIENTE_LOCAL.md) e [guia](../REPRODUCAO_DO_AMBIENTE.md). Dependências adiadas não estão aprovadas/instaladas por este registro.

| Referência | Valor |
|---|---|
| Base | `273ba724924996dfee8d0cc014db45de82ca6d01` |
| Candidato | `8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634` |
| Merge | `9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8` |
| Árvore comum | `002c7b8e07deab4feab66aca4334c77f247486a5` |
| PR | [#6](https://github.com/fmfelipemartins/lung-nodule-ga/pull/6) |
| CI | [47513785304](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304), tentativa 1, success |
| Diff base → candidato | 9 adições, 2 modificações, 0 exclusões; +646/−1 linha |

O commit candidato foi criado em 05/12/2026 às 08h03min10s (UTC−03:00); merge registrado às 08h20min37s. Dois pais na ordem base, candidato. A árvore contém 21 arquivos regulares (`100644`), sem links simbólicos ou submódulos. O SHA-256 de diff local `116f439349b17195d0ce62b66aee7a1d5a3a1c074d9fe7d75052363828c85c4c` é reportado pelo Codex, não recálculo do formato de diff remoto.

| Caminho técnico integrado | Blob Git (LF) |
|---|---|
| `.github/workflows/ci.yml` | `907c9543232505027602ff6611138d474ce6282a` |
| `.gitignore` | `8efba9d533232c591c8ec4a087182f9dd9431981` |
| `.python-version` | `4e4afc13e64c44d583402df5b2ace60bd81d929e` |
| `README.md` | `ced02cad092262b03ce70080c7d6334fd1a8a22c` |
| `docs/REPRODUCAO_DO_AMBIENTE.md` | `44b307bd348580537c3fad4dcc81b3988fbf575a` |
| `docs/governanca/POLITICA_PROTECAO_DADOS.md` | `12e261f5725fc4abfac11dae3da289a012a098cb` |
| `lung_nodule_ga/__init__.py` | `7766faec0f403302ff49213f9d1665e496d772c8` |
| `pyproject.toml` | `5ae80201fd6c06d00abe004695a9e3d21bd9437f` |
| `tests/test_data_protection.py` | `8034442a53e0ef024a7f5ae8c440bab722326a4e` |
| `tests/test_environment.py` | `eeff703a4aac83faec0be3103dd63e2ad87329bd` |
| `uv.lock` | `b8e09e903fb2c0f44fa6cf72b4a9e5fda1390ab3` |

A baseline histórica de 11 artefatos antes de RC01 tinha 54.158 bytes (representação mista). Os 21 arquivos do PR #6 em LF somam 289.967 bytes; CRLF reconstruído, 292.759 bytes. O manifesto histórico preserva essa fotografia. O [PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/pull/7) modificou cinco documentos e adicionou este registro; base `9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8`, candidato `93fdc6ec034e238137480c0094aec93e7a84ddbe`, merge `23b2fa60b9303aa6199b0a84a7587d9e11f37d83` (dois pais base e candidato), árvore comum `7c0013502a5180ee43e3fc2a29c15502fe5f44f9`. Diff +240/−37; 22 arquivos regulares. [Manifesto de baseline PR #7](https://drive.google.com/file/d/1Ew6mJYip2kaAIXx4bkwuDm81Ztlj5WFq/view): LF 316.920 bytes, CRLF reconstruído 319.915 bytes. Essa árvore é a fotografia anterior à revisão de encerramento, não o SHA futuro.

## 5. Testes e reprodutibilidade

| Execução | Fonte | Aprovados | Tempo pytest (s) |
|---|---|---:|---:|
| B1.6 Codex 1 | local reportado | 47/47 | 8,44 |
| B1.6 Codex 2 | local reportado | 47/47 | 8,43 |
| B1.6 VS Code | log fornecido | 47/47 | 13,46 |
| B1.7 R01 | local reportado | 47/47 | 26,06 |
| B1.7 R02 | local reportado | 47/47 | 27,31 |
| B1.8.2a | local reportado | 47/47 | 52,38 |
| B1.8.4 staging | local reportado | 47/47 | 13,70 |
| B1.8.5 Windows | logs GitHub | 47/47 | 4,65 |
| B1.8.5 Ubuntu | logs GitHub | 47/47 | 1,10 |
| RC01 | local reportado | 47/47 | 10,54 |
| G-B1-08B.2 índice documental | local reportado | 47/47 | 12,96 |
| PR #7 Windows | logs GitHub | 47/47 | 7,15 |
| PR #7 Ubuntu | logs GitHub | 47/47 | 3,19 |
| G-B1-08C.4 main integrada | local reportado | 47/47 | 17,47 |

Total descritivo até C.4: 658 aprovações em 14 execuções integrais dos mesmos 47 casos (10 locais reportadas, quatro remotas verificadas, 188 aprovações remotas); não são casos independentes nem benchmark. Não somar reexecuções parciais, coleta ou controles negativos. B1.6 VN01–VN04 detectaram regressões esperadas em cópias artificiais; auditorias parciais Python 3.13.5/Linux não equivalem ao ambiente oficial. B1.7 R01/R02 reproduziram com cache existente; CA06 resolvida operacionalmente: R01 sem seed 0→10 distribuições, R02 nativa 2→12. N1–N4 demonstrados nos escopos declarados; N5 científico não executado. Resultados futuros de G-B1-09B/C serão registrados em ENT-B1-08, não antecipados aqui.

CI: actions checkout `3d3c42e5aac5ba805825da76410c181273ba90b1`, setup-uv `36300bab3f61b84e19f32b6bd26b7897f3c7e951`; `contents: read`, checkout do head exato, `persist-credentials: false`, cache persistente desabilitado, sincronização pelo lock sem builds, verificação offline e `--no-sync` para testes. Checksum Windows `b656d0fee47bfac6d2656743c74131b248aaadcfa7359fa0b0c05b07d8ed576a`; Linux `f5721ccf97321af0b405ca7d615a830a332848e3dfb293bcd93e95c829ab37a9`. Instalações e 47 testes passaram nos [jobs Windows](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304/job/145654708204) e [Linux](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304/job/145654708440); os logs mostram inputs obrigatórios e instalação bem-sucedida, não recálculo independente dos binários. TD39 aprovado após staging, na CI e em RC01; exige índice real preenchido; regras de ignore não são controles de acesso, inspeção de conteúdo ou garantia de anonimato.

A [CI do PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47521535715) aprovou a suíte no candidato documental; C.4 confirmou 22 blobs, 47/47, TD39 e venv original preservada, conforme relatório aceito. Os seis documentos LF passaram a CRLF no checkout (+791 bytes), sem alteração normalizada. As evidências locais não são acesso direto ao host.

## 6. Ocorrências e limites

- INC-B1.2-001: exportação inicial divergente, resolvida pela extração dos blobs brutos, sem relaxar hash.
- INC-B1.4-001/002: restrições DNS GitHub/PyPI relatadas; reexecução autorizada; instalação e verificações concluídas. Avisos de hardlink tratados por cópia.
- CA06 B1.4: bootstrap fora do lock; resolução operacional em B1.7. INC-B1.6-001/002: configuração Git descartável e limpeza Windows corrigidas conforme ENT-B1-06; não são falhas da ciência.
- OBS-B1.8-01: blob correto da matriz de transferência `3ef3943f7d5c6b2c88b99cfe2ae2c1a6c1bbb9b1` (faltava `1`). OBS-B1.8-02: blob correto do legado experimental `9e7c0c98da2022877aa2c11144ef9cf4cc94e67c` (faltava `9cf`). Ambas aprovadas pelo pesquisador; originais preservados.
- LF/CRLF: RC01 12 arquivos com bytes brutos preservados, nove convertidos no checkout; equivalência normalizada e 21 blobs confirmados. Aviso de PATH no runner Windows não impediu instalação/testes. Logs locais não foram obtidos diretamente do computador; relatório e arquivos são evidências distintas.
O PR #6 foi integrado antes da primeira consulta de G-B1-07; o PR #7 foi integrado mediante autorização específica em 05/12/2026 às 09h56min39s (Fortaleza). Não houve CI específica dos SHAs de merge; a igualdade das árvores dos candidatos e merges sustenta equivalência do conteúdo.
- OBS-B1.8-03: nove hard breaks Markdown preservados na publicação anterior; 04: estados temporais históricos mantidos na revisão anterior e reconciliados nesta consolidação; 05: parâmetros históricos reutilizados em C.4, corrigidos e revalidados; 06: exclusão acidental do legado técnico e restauração por identidade de bytes; 07: reconhecimento automático de quatro URLs como hiperlinks na matriz. Todas tratadas e aceitas.
- Drive verificado por checksums do serviço, sem baixar novamente todos os objetos; FNV-1a da matriz não é prova criptográfica; metadados de PDFs/CSV não comprovam identidade binária; logs são textos recuperados pelo conector.
- Não há validação do dataset, desempenho do algoritmo, segurança integral, licença, privacidade, independência estatística, uso clínico ou reprodutibilidade científica. P001–P010 pendentes; DC006–DC015 propostas. Não acessar dados, ajustar hipóteses ou promover decisões por implicação.

## 7. Acervo privado e referências de integridade

Os sete entregáveis anteriores e o manifesto de B1.2 foram localizados e tiveram seus hashes recalculados nesta elaboração. As cópias originais e relatórios complementares destinam-se ao acervo privado, não ao repositório. Os hashes abaixo são de bytes dos arquivos históricos, não dos documentos canônicos que eles descrevem.

| ID | Arquivo | Bytes | SHA-256 |
|---|---|---:|---|
| ENT-B1-01 | `RECIBO_SINCRONIZACAO_B1.1.md` | 4868 | `1da52ec954e3517fab287a2ee1db5b3d8dd91d4179173ce0320d64108db8a2f2` |
| ENT-B1-02 | `RECIBO_SINCRONIZACAO_B1.2.md` | 5110 | `ab5649d27d8ff608830d75733ed226834a49f68e9f7f4857f2533d678a52520f` |
| ENT-B1-03 | `ESPECIFICACAO_DEPENDENCIAS_B1.3.md` | 8227 | `764ccebf5d7b38039e1e393a8351a34cffb63e08283af24b084ac657a2448dd4` |
| ENT-B1-04 | `RECIBO_IMPLEMENTACAO_B1.4.md` | 10534 | `0854ee944589c5eaf9275c9fdaad303b87ae386700c19b0b775a8f6abda72f39` |
| ENT-B1-05 | `RECIBO_IMPLEMENTACAO_B1.5.md` | 12968 | `418a0fd3085d18f521eeeab5aa154a8fc1dec500de401d384e17b05f6d945d1d` |
| ENT-B1-06 | `RECIBO_IMPLEMENTACAO_B1.6.md` | 18111 | `c95f97a83668720e134891c15fc9ba3e6fed335ba9bc2a0008505a0e50f12865` |
| ENT-B1-07 | `RECIBO_IMPLEMENTACAO_B1.7.md` | 20553 | `d1c45ce8902d6db935d456485da8b00a3e8be3498ffaca36f3081c5511dfc495` |
| B1.2-MAN | `MANIFESTO_REFERENCIAS_B1.2.csv` | 2993 | `ab1c18a1289e857e71db36fb99b619aead8e5465ea9e3e71a4dbfbf4eb6fb4fe` |

Os sete entregáveis, relatórios Codex e manifestos históricos foram custodiados no [Drive privado](https://drive.google.com/drive/folders/1COWSwlzuqo3KRjJ_Aq562qa7zjpFHk4r). RC05 constituiu 33 arquivos; D.4 acrescentou quatro, total 37 (720.845 bytes, cinco pastas). O [parecer D.4](https://drive.google.com/file/d/1JFWdR5VV-tuNcDYR0V021QyYuuqldDjL/view) foi conferido após upload e aceito. A matriz tem 13 abas, 41 IDs e 13 eventos; 39 células alteradas em RC06, 13 fórmulas e 14 impressões digitais preservadas. RC04: 21 anexos, 13 Markdown com hashes/blobs correspondentes; PDFs e CSV por inventário, sem rehash. ENT-B1-08 ainda não emitido nesta baseline; consultar os registros de G-B1-09D para seu estado efetivo.

## 8. Próximos controles

Na baseline de 05/12/2026, B1.1–B1.7 e B1.8.1–B1.8.7 estavam aceitas e B1.8.8 aguardava formalização. O encerramento de B1 somente se torna efetivo após aceite expresso do pesquisador, publicação e integração documental auditadas, reconciliação final e cumprimento de G-B1-09D, comprovados conjuntamente por LNG-EVT0014 na matriz e ENT-B1-08 custodiado no acervo privado. A presença desta revisão no Git não basta para declarar B1 encerrada. Nenhum resultado futuro é antecipado. G-B1-09B/C/D pressupõem novas autorizações e evidências verificadas. O marco final não exige editar o Git para inserir o hash de seu próprio commit ou parecer. A fonte do encerramento efetivo será [matriz oficial](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit) e [acervo privado de B1](https://drive.google.com/drive/folders/1COWSwlzuqo3KRjJ_Aq562qa7zjpFHk4r), com LNG-EVT0014 e ENT-B1-08. B2 não iniciado e sujeito a autorização própria.
