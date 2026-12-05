# Registro de implementação de B1 — Ambiente

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 0.1 · 05/12/2026 — minuta G-B1-08B.1, não integrada  
**Escopo:** engenharia, governança operacional e reprodutibilidade tecnológica; não encerramento formal, resultado científico ou autorização de uso de dados.

## 1. Estado e fontes

Genesis 16/16 e ACL 24/24 encerradas em 04/12/2026 (LNG-EVT0008 e LNG-EVT0010; [PR #5](https://github.com/fmfelipemartins/lung-nodule-ga/pull/5) ratificado posteriormente). B1.1–B1.7 aceitas; B1.8 em execução (6/8), RC01 aceita. B1 7/8 (87,5%), fundação de dados 0/8, fases científicas 0/7. RC02/RC03 em elaboração, RC04–RC06 pendentes. A [matriz](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit) ainda refletia encerramento ACL na última leitura delimitada; reconciliar sob G-B1-08D. Nenhuma aprovação acadêmica, release, expansão do dataset ou experimento científico decorre de B1.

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
| B1.8.7 RC02–06 | Minutas/evidências, futura integração documental e reconciliação externa | Em execução/pendentes |
| B1.8.8 | ENT-B1-08 e encerramento G-B1-09 | Não autorizado |

## 3. Autorizações e escopo

G-B1-01 planejamento; 02 sincronização inicial; 03 referências; 04 especificação; 05 implementação local e ampliações B1.5–B1.7/B1.8.2a; 06 staging seletivo, commit/push, PR e CI; 07 integração do PR #6 pelo método merge commit, condicionado a head/base/CI. O merge já constava concluído na primeira consulta da interação de G-B1-07; não foi executado pelo ChatGPT nessa interação. O pesquisador autorizou o escopo e o resultado foi auditado; não inferir o instante de autorização em relação à operação externa além do registrado. G-B1-08A autorizou RC01, depois aceitou seu parecer e OBS-B1.8-02. G-B1-08B.1 autoriza apenas consolidação e minutas; B.2, C, D e G-B1-09 fechados na elaboração. Não realizar push, PR, merge documental, atualizar matriz, substituir referências, upload ou acessar dataset por implicação. Não excluir branches, criar release ou iniciar B2.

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

A baseline histórica de 11 artefatos antes do checkout RC01 tinha 54.158 bytes (representação mista). Os 21 arquivos integrados em LF somam 289.967 bytes; a representação CRLF reconstruída soma 292.759 bytes. O manifesto privado `MANIFESTO_BASELINE_B1.csv` identifica todos os 21 blobs e os dois SHA-256 por caminho, inclusive correção OBS-B1.8-02. Os cinco documentos modificados e o novo registro desta reconciliação serão candidatos a nova árvore, não pertencem ao PR #6; as referências acima identificam a fotografia tecnológica original, preservada no histórico Git.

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

Total descritivo: 470 aprovações em 10 execuções integrais dos mesmos 47 casos (8 locais reportadas, duas remotas verificadas); não são casos independentes nem benchmark. Não somar reexecuções parciais, coleta ou controles negativos ao total. B1.6: VN01–VN04 detectaram regressões esperadas em cópias artificiais; auditorias independentes parciais com Python 3.13.5/Linux não equivalem ao ambiente oficial. B1.7: R01/R02 reproduziram com cache existente; 47/47 por condição e TD39 adicional após consolidação dos documentos. CA06 foi resolvida operacionalmente: R01 sem seed 0→10 distribuições, R02 bootstrap nativo 2→12. Não atribuir mecanismo interno não verificado ao uv. N1 reexecução, N2 reconstrução, N3 cópia independente e N4 plataformas distintas demonstrados nos escopos declarados; N5 científico não executado.

CI: actions checkout `3d3c42e5aac5ba805825da76410c181273ba90b1`, setup-uv `36300bab3f61b84e19f32b6bd26b7897f3c7e951`; `contents: read`, checkout do head exato, `persist-credentials: false`, cache persistente desabilitado, sincronização pelo lock sem builds, verificação offline e `--no-sync` para testes. Checksum Windows `b656d0fee47bfac6d2656743c74131b248aaadcfa7359fa0b0c05b07d8ed576a`; Linux `f5721ccf97321af0b405ca7d615a830a332848e3dfb293bcd93e95c829ab37a9`. Instalações e 47 testes passaram nos [jobs Windows](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304/job/145654708204) e [Linux](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304/job/145654708440); os logs mostram inputs obrigatórios e instalação bem-sucedida, não recálculo independente dos binários. TD39 aprovado após staging, na CI e em RC01; exige índice real preenchido; regras de ignore não são controles de acesso, inspeção de conteúdo ou garantia de anonimato.

## 6. Ocorrências e limites

- INC-B1.2-001: exportação inicial divergente, resolvida pela extração dos blobs brutos, sem relaxar hash.
- INC-B1.4-001/002: restrições DNS GitHub/PyPI relatadas; reexecução autorizada; instalação e verificações concluídas. Avisos de hardlink tratados por cópia.
- CA06 B1.4: bootstrap fora do lock; resolução operacional em B1.7. INC-B1.6-001/002: configuração Git descartável e limpeza Windows corrigidas conforme ENT-B1-06; não são falhas da ciência.
- OBS-B1.8-01: blob correto da matriz de transferência `3ef3943f7d5c6b2c88b99cfe2ae2c1a6c1bbb9b1` (faltava `1`). OBS-B1.8-02: blob correto do legado experimental `9e7c0c98da2022877aa2c11144ef9cf4cc94e67c` (faltava `9cf`). Ambas aprovadas pelo pesquisador; originais preservados.
- LF/CRLF: RC01 12 arquivos com bytes brutos preservados, nove convertidos no checkout; equivalência normalizada e 21 blobs confirmados. Aviso de PATH no runner Windows não impediu instalação/testes. Logs locais não foram obtidos diretamente do computador; relatório e arquivos são evidências distintas.
- A integração ocorreu antes da primeira consulta de G-B1-07; preservada a cronologia observável. Não houve CI específica do SHA de merge; a igualdade de árvores sustenta equivalência de conteúdo.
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

Outras fontes: relatórios recebidos B1.5, B1.6, preflight B1.7.1, B1.7, B1.8.1 e RC01; relatórios B1.8.2a e B1.8.4 na conversa; consultas PR #6/CI/merge. Os dois manifestos e o parecer de integração são entregáveis de RC03 ainda sem upload. ENT-B1-08 não emitido. Não inventar links de Drive, hashes de mensagens ou IDs de diário futuros.

## 8. Próximos controles

RC01 aceita; RC02/RC03 minutas e acervo em revisão. RC04, RC05, RC06 dependem da integração documental e da autorização G-B1-08D. Após a auditoria das minutas, deliberar B.2 para branch documental, commit/push/PR e nova CI; C para merge; D para checkout final, referências, custódia privada e matriz, preservando 41 IDs e indicadores científicos. Somente G-B1-09 poderá formalizar B1 e emitir ENT-B1-08. B2 não iniciado. A próxima ação não é uma autorização.
