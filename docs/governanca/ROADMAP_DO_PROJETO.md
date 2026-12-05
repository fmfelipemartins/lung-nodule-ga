# Roadmap — Lung Nodule GA

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 05/12/2026 · 0.7 — consolidação G-B1-09; encerramento condicionado  
**Base de revisão:** [merge do PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/commit/23b2fa60b9303aa6199b0a84a7587d9e11f37d83); [revisão 0.6](https://github.com/fmfelipemartins/lung-nodule-ga/blob/23b2fa60b9303aa6199b0a84a7587d9e11f37d83/docs/governanca/ROADMAP_DO_PROJETO.md), blob `e793a8784709cbc2572cd2847ca8c20e4210b640`.  
**Origem do legado:** [recorte original `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884); [release científica v1.0.0 `50b1b6b`](https://github.com/fmfelipemartins/iris-ga-minimal/tree/50b1b6b0c8775d626428bf16030e511c1e554ed6); [estado editorial/engenharia NC13 `9c2757b`](https://github.com/fmfelipemartins/iris-ga-minimal/tree/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24).

## 1. Finalidade e estado

Plano incremental, sem cronograma de datas ou releases prometidas. As versões e etapas futuras são propostas sujeitas a revisão científica. Não confundir tarefas de engenharia com experimentos de pesquisa. Nenhum ID histórico da Iris será reutilizado automaticamente no Lung Nodule. E01–E08 são antecedentes, AV-01/02, E10/E11/E14 são estudos posteriores concluídos na Iris, E09 adiado e E12/E13 dispensados. NC13 é consolidação tecnológica/editorial, não nova ciência. A convenção própria `LNG-E###` integra a arquitetura aprovada da matriz; nenhum experimento Lung Nodule foi cadastrado.

Recursos oficiais: [GitHub](https://github.com/fmfelipemartins/lung-nodule-ga) | [Drive](https://drive.google.com/drive/folders/1Swbyr6A10-B50b641zj7eRZBNKTmAgun) | [Matriz](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit).

**Estado factual na preparação de G-B1-09 (05/12/2026):** Genesis encerrada em 04/12/2026 (16/16); ACL encerrada documentalmente (24/24), conforme [PR #5](https://github.com/fmfelipemartins/lung-nodule-ga/pull/5), [parecer ACL](https://drive.google.com/file/d/1R89fxoDry_yERCLWInsPTJPWnRLlgKAa/view) e [LNG-EVT0010](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A13:L13). PRs #6 e #7 integrados; RC01–RC06 e CE01–CE10 aceitos; auditoria cruzada concluída. Na baseline de 05/12/2026, B1.1–B1.7 e B1.8.1–B1.8.7 estavam aceitas e B1.8.8 aguardava formalização. O encerramento de B1 somente se torna efetivo após aceite expresso do pesquisador, publicação e integração documental auditadas, reconciliação final e cumprimento de G-B1-09D, comprovados conjuntamente por LNG-EVT0014 na matriz e ENT-B1-08 custodiado no acervo privado. A presença desta revisão no Git não basta para declarar B1 encerrada. Nenhum resultado futuro é antecipado. B2–B8 e F1–F7 permanecem propostas; DC006–DC015 propostas, P001–P010 pendentes. Nenhum experimento, execução científica, resultado válido, evolução ou síntese foi registrado como resultado de B1. v0.1.0 permanece proposta, sem release.

**Progresso antes da efetivação:** Genesis 16/16; ACL 24/24; B1 7/8 (87,5%); B1.8 7/8 (87,5%); RC01–RC06 6/6; G-B1-08D 4/4; fundação de dados 0/8; fases científicas 0/7. Após efetivação de G-B1-09D: B1 e B1.8 8/8 (100%), fundação 1/8 (12,5%), fases científicas 0/7. Os denominadores são distintos; consultar a matriz e ENT-B1-08 para determinar o estado efetivo.

## 2. Genesis — infraestrutura e migração (encerrada)

### 2.1. Diretrizes estabelecidas

- Dataset principal: `lung_nodule_image_metadata.csv` (DC001).
- Uma anotação por amostra, sem consenso; expansão simultânea das listas, preservando rastreabilidade e dependências por paciente/nódulo (DC002). A correspondência semântica das posições ainda deve ser confirmada.

As diretrizes são pressupostos da fase, não atividades adicionais. Consultar o [registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md) para distinguir decisões definidas de propostas.

### 2.2. Inventário de atividades

| Nº | Atividade | Estado verificado | Evidência/portão |
|---:|---|---|---|
| 01 | Criar repositório GitHub | Concluída | Repositório privado, `main`, acesso confirmado |
| 02 | Criar projeto ChatGPT | Concluída | Projeto ativo; comunicação do pesquisador |
| 03 | Criar pasta oficial no Google Drive | Concluída | Pasta localizada por ID e acesso confirmado |
| 04 | Criar matriz experimental | Concluída | Planilha localizada por ID; pertencimento à pasta confirmado |
| 05 | Verificar integrações | Concluída | Leitura de GitHub, Drive e matriz; não implica sincronização automática |
| 06 | Inserir os oito arquivos originais | Concluída | CSV, dois relatórios de 2024 e cinco referências disponíveis no ChatGPT |
| 07 | Elaborar quatro documentos de legado | Concluída | Documentos em `docs/legado/` no commit de referência |
| 08 | Elaborar quatro documentos de governança | Concluída | Documentos em `docs/governanca/` no commit de referência |
| 09 | Consolidar referências online | Concluída | Índice mestre publicado; não equivale a revisão integral das fontes |
| 10 | Publicar documentação inicial | Concluída | Oito Markdown submetidos no PR #1 |
| 11 | Auditar integridade documental | Concluída | Auditoria dos oito blobs no PR #1; seis cópias anexadas comparadas aos blobs canônicos |
| 12 | Integrar Pull Request #1 | Concluída | Merge 04/12/2026, 18h23 (Fortaleza), `eebdaa5` |
| 13 | Inserir seis documentos selecionados no ChatGPT | Concluída | Quatro de legado, referências e contexto; 14 arquivos de referência à época |
| 14 | Aplicar instruções personalizadas | Concluída | Instruções disponíveis; aplicação confirmada pelo pesquisador |
| 15 | Estruturar matriz experimental | Concluída | Arquitetura de 13 abas aprovada; [LNG-EVT0006](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A9:L9); PR #3 e [LNG-EVT0007](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A10:L10) |
| 16 | Configurar ambiente local no VS Code | Concluída | Clone, VS Code, Git, CPython 3.11.18 independente, `.venv` isolada; [registro local](REGISTRO_DO_AMBIENTE_LOCAL.md); PR #4 e [LNG-EVT0008](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A11:M11) |

**Progresso Genesis: 16/16 (100%).** Nenhuma atividade Genesis pendente; denominador fixo. O encerramento não certifica os dados, não aprova propostas científicas, não conclui B1 e não autoriza release.

### 2.3. Evidências e limites da validação

- [PR #1](https://github.com/fmfelipemartins/lung-nodule-ga/pull/1): integrado, oito Markdown; [merge `eebdaa5`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/eebdaa56a7d0ce6447fce317b28fdeb9653db55e).
- [PR #2](https://github.com/fmfelipemartins/lung-nodule-ga/pull/2): integrado em 04/12/2026, 19h25min46s Fortaleza; [merge `df4fc6f`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/df4fc6f2303b45e44f46c1c6ad6981e5d927a1a6); blob roadmap 0.2 `2c49f0fb0e0f5776f64e26f6a279526f4176938d`.
- [PR #3](https://github.com/fmfelipemartins/lung-nodule-ga/pull/3): integrado em 04/12/2026, 19h45min58s Fortaleza; [merge `4e47f78`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/4e47f7892639a39b912a5ab333c44bdc3f69eeab), HEAD local/remoto observado em GEN-16; blob 0.3 `76f5b4c3c7c46631c2608956d2d1bb979369a2f3`.
- [PR #4](https://github.com/fmfelipemartins/lung-nodule-ga/pull/4): integrado conforme registro LNG-EVT0008, 04/12/2026 20h22min00s Fortaleza; [merge `5732b51`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/5732b518b1325a3800b60db8b63303c33205bcaa). Roadmap 0.4 e registro local integrados; aceite do escopo e ressalvas pelo pesquisador registrado; 16/16 reconciliadas. A ACL8.1 confirmou novamente o painel, os estados e o diário por leitura delimitada. Não se inferiu novo HEAD local.
- Seis documentos Markdown disponíveis no ChatGPT tiveram hashes Git coincidentes com blobs canônicos na Genesis. A auditoria dos oito originais está no PR #1. O roadmap e as decisões permanecem canônicos no GitHub. Nesta ACL8.1 os três legados originais locais foram novamente confrontados com as identidades documentadas na ACL7.
- CSV bruto: SHA-256 `742f927821230fced1459ed19795ed38da093e9d8c921c58a8de606dcc37c7dc`, 1.440.812 bytes, 2.625 registros, 17 colunas, 875 pacientes, 13 listas com comprimentos compatíveis por registro, 6.789 anotações esperadas antes da curadoria; nenhum dataset expandido gravado pela ACL. Compatibilidade de comprimentos não comprova alinhamento semântico, proveniência completa ou validade de domínio.
- Matriz experimental: `Página1` vazia antes da implantação; 13 abas no mesmo arquivo, `pt_BR`, `America/Fortaleza`. Evidências e limites na seção 5.
- Ambiente local: evidências de terminal de 04/12/2026, [registro do ambiente](REGISTRO_DO_AMBIENTE_LOCAL.md) 0.1 aprovado. VS Code 1.149.0, Git 2.56.0.windows.1, uv 0.13.13, CPython 3.11.18, pip 26.3, setuptools 79.0.1. Plataforma `Windows-10-10.0.26300-SP0`, AMD64; Intel Core i3-1115G4, 2 núcleos/4 processadores lógicos, 15,73 GiB. O identificador não certifica edição comercial do Windows.
- Interpretador independente da Iris, `.venv` própria, `include-system-site-packages = false`, executável e `VIRTUAL_ENV` conferidos; importações padrão e `pip check` aprovados; nenhum arquivo `.venv` rastreado, leitura GitHub e fetch confirmados, HEAD/origin/main `4e47f78` e árvore limpa à época. Sem dependências científicas certificadas; gerenciador de dependências a deliberar em B1.
- Limites: análise das saídas fornecidas, sem acesso direto/auditoria independente do computador, push local, teste de kernel Jupyter, depuração, código de aplicação, benchmark ou execução científica. Sincronização posterior não presumida.

### 2.4. Portão de formalização de GEN-16 — concluído

| Subetapa | Estado | Evidência |
|---|---|---|
| 16.1 — Auditoria do ambiente local | Concluída no escopo técnico | Versões, identidade Git, leitura remota e interpretadores |
| 16.2 — Clonagem | Concluída no escopo técnico | Clone, branch, remote e HEAD |
| 16.3 — Workspace | Concluída no escopo técnico | Diretório e extensões VS Code |
| 16.4 — Ambiente virtual | Concluída no escopo técnico | CPython independente, isolamento e ativação |
| 16.5 — Validação integrada | Concluída no escopo técnico | Testes básicos, Git, pacotes, hardware |
| 16.6 — Registro de evidências | Formalizado | Documento aprovado e integrado via PR #4 |
| 16.7 — Auditoria e encerramento | Concluída | Merge, reconciliação e auditoria em LNG-EVT0008 |

O fluxo prescrito na revisão 0.4 exigia aceite do escopo, autorização de publicação/merge, integração dos dois documentos, reconciliação de GEN-16 e conferência final do painel/diário. LNG-EVT0008 documenta o cumprimento. As subetapas são controles internos de GEN-16, não atividades extras. O registro do ambiente e a [revisão 0.4 congelada no Git](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/ROADMAP_DO_PROJETO.md) conservam a redação e o portão da época; nenhuma revisão retroativa de sua evidência. O relatório ACL não certifica o computador local.

## 3. v0.1.0 — fundação de dados (proposta)

| Bloco | Entrega | Critério de aceitação |
|---|---|---|
| B1 — Ambiente | Clone local, .venv, dependências, .gitignore, README | Git status limpo; dependências registradas e imports testados; dados não enviados inadvertidamente |
| B2 — Proveniência | Hash, origem, permissões de uso, esquema e dicionário | Registrar lacunas e orientações de domínio; sem inventar unidades |
| B3 — Ingestão | Loader seguro e testes com fixtures | Esquema e tipos verificados; rejeitar listas vazias/incompatíveis; bruto imutável |
| B4 — Expansão | Uma linha por anotação, sem consenso | 6.789 linhas esperadas antes de curadoria; 2.625 grupos de nódulos e 875 pacientes preservados; integridade de valores e IDs; confirmação de alinhamento semântico |
| B5 — Curadoria | Política para código inválido, escalas e casos >4 anotações | Decisões registradas; manifestos de exclusão/correção, se houver |
| B6 — EDA e representação | Notebook e schema candidato | Distinguir contínuos, ordinais, nominais; propor população-alvo e genes; evitar decisões de tuning pelo holdout |
| B7 — Segregação | Protocolo de split e manifesto | Grupos disjuntos, distribuição reportada e transformações ajustadas apenas onde permitido |
| B8 — Consolidação | Testes, documentação, revisão e release candidata | Todos os testes aprovados no ambiente declarado; decisão explícita de release |

Reaproveitar GEN-16 em B1, que consolida dependências, configuração e documentação versionáveis. Não duplicar a configuração ou contabilizar B1 concluído por clone/venv. O escopo pode ser reduzido ou repartido por PR. Não iniciar motor evolutivo nessa fase. Registrar limitações de proveniência e decisão explícita de prosseguir ou não. A [matriz de transferência proposta](../legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md) vincula TR01–TR40 às etapas, sem alterar os critérios de aceite ou promover sua implementação. A proteção contra vazamento deve ser planejada antes da EDA que possa orientar modelagem, mesmo que o manifesto formal do split seja entregue em B7; esta é uma salvaguarda proposta, não mudança de numeração.

## 4. Fases científicas posteriores (sem versão comprometida)

| Fase | Objetivo | Dependência e evidência esperada |
|---|---|---|
| F1 — Formulação | Definir objetivo, representação inicial, papel da malignidade, restrições | Validação acadêmica e registro de decisões |
| F2 — Protocolo e baselines | Métricas primárias, avaliadores, split, geradores simples | Pré-especificação, teste de referência real × real, orçamento e tamanhos comparáveis |
| F3 — Motor mínimo | Adaptar núcleo Pareto/AG, operadores por tipo, fitness e genealogia | Testes de domínio, execução piloto, exportação rastreável |
| F4 — Experimentos controlados | Investigar inicialização, diversidade, plausibilidade, sobrevivência ou mecanismos relevantes | Uma intervenção por hipótese; pares por seed; preservar resultados negativos |
| F5 — Geração mista/condicional (se adotada) | Tratar nominais/ordinais, dependências e classe | Avaliação por tipo/classe, condições de balanceamento explicitadas |
| F6 — Avaliação comparativa | Avaliar populações completas e baselines adequados | Fidelidade, novidade, plausibilidade, BA e ROC-AUC, incerteza; não ajustar pelo teste final |
| F7 — Robustez e síntese | Validade externa, custo, limitações, redação científica | Experimentos e auditoria compatíveis com escopo aprovado |

Geometria isolada é opção de transição contínua; semântica isolada é alternativa alinhada aos trabalhos de 2024. Não fixar escolha sem discussão. Geração condicional e utilidade downstream são investigações candidatas, não promessas. Separar real × sintético de suspeita radiológica de malignidade. As métricas indicadas são candidatas, a pré-especificar. Preservar controles e qualidade conjunta sem importar as margens P2, configuração A-S0 ou resultados E14. F5 é condicional, não gate obrigatório para todo desenho. Fases B e F não avançam automaticamente por transferência documental.

## 5. Matriz de experimentos — estrutura implementada

### 5.1. Identidade e arquitetura

[Matriz oficial](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit), ID `1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo`. Arquitetura de 13 abas aprovada em 04/12/2026, LNG-EVT0004; implantação e conferência LNG-EVT0006. Arquivo original mantido; localidade `pt_BR`; fuso `America/Fortaleza`.

| Aba | Responsabilidade | Registros iniciais confirmados |
|---|---|---:|
| [01 Visão geral](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=0) | Painel e navegação | Indicadores calculados |
| [02 Roadmap](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1501) | 16 Genesis, B1–B8, F1–F7, P001–P010 | 41 |
| 03 Matriz experimental | Investigações, hipóteses, protocolos e aprovação acadêmica | 0 |
| 04 Condições experimentais | Controle, intervenção, baseline e ablação | 0 |
| 05 Execuções | Tentativas, sementes, ambiente, orçamento e avaliações subordinadas | 0 |
| 06 Resultados | Métricas por execução e recorte, formato longo | 0 |
| 07 Sínteses científicas | Contrastes, incerteza, limitações e decisões | 0 |
| 08 Hiperparâmetros | Configurações versionadas e parâmetros | 0 |
| [09 Dados](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1508) | Identidade, proveniência e metadados agregados | 1 |
| 10 Particionamentos | Manifestos de split e controles de segregação | 0 |
| 11 Baselines | Catálogo preliminar de métodos candidatos | 7 |
| 12 Dicionário de métricas | Definições preliminares e famílias candidatas | 15 |
| [13 Diário de pesquisa](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512) | Eventos efetivamente ocorridos e evidências | 6 |

Total inicial 70 registros tabulares, anterior às reconciliações GEN-15/16. Sete baselines e quinze famílias de métricas candidatas, não aprovadas; `LNG-D001` identifica o CSV bruto, não dataset expandido. Não cadastrar experimento, split ou resultados fictícios, nem identificadores individuais de pacientes na matriz.

### 5.2. Governança e granularidade

- IDs estáveis: `GEN-NN`, B1–B8, F1–F7, P001–P010; `LNG-E###` (investigação), `LNG-E###-C##` (condição), `LNG-E###-C##-R###` (execução), sufixo `-A##` (avaliação subordinada), `LNG-RES######`, `LNG-SIN###`, `LNG-CFG###`, `LNG-D###`, `LNG-SPL###`, `LNG-BL###`, `LNG-M###`, `LNG-EVT####`. Configuração + parâmetro é chave composta em Hiperparâmetros. Não renumerar IDs existentes.
- Registrar hipótese, objetivo, condição/controle, unidades experimental e inferencial, protocolo/revisão/hash, commit, dataset/hash/split, sementes, orçamento, métricas primárias, critérios de adoção, artefatos, resultados, incerteza, limites e decisão. Repetições subordinadas ao gerador não são evoluções independentes.
- Ciclo: proposto → planejado → protocolo aprovado e congelado → em execução → executado → auditado → decisão registrada. Preservar bloqueios, adiamentos, cancelamentos, dispensas, tentativas malsucedidas; distinguir operação, auditoria, resultado e aprovação acadêmica.
- Filtros, cabeçalhos congelados, validação de formato/unicidade, listas suspensas, vínculos por IDs, formatação condicional e painel calculado; proteção de fórmulas por aviso, não integridade referencial relacional. Não há sincronização automática com GitHub. Matriz organiza e referencia fontes canônicas.
- A matriz Iris é histórica, somente leitura na ACL. Não transferir automaticamente resultados, hipóteses, operadores, métricas ou parâmetros.

### 5.3. Evidência técnica e limites

Na Genesis, API Sheets confirmou 13 abas, cabeçalhos, formatação, amostras de validação, ausência de IDs duplicados observados, fuso e indicadores sem erros nas fórmulas conferidas; contagens vazias corrigidas e revalidadas em zero. Primeira coluna não congelada nas abas tabulares por conflito com títulos mesclados. Não houve inspeção visual nativa ou testes interativos exaustivos; ressalvas aceitas no LNG-EVT0007. A ACL7 e ACL8.1 leram painel e roadmap; a ACL8.1 também conferiu diário A10:M12: 16/16, 100%, dez pendências, zero experimentos/execuções/resultados, B e F propostas. Não foi repetida auditoria integral de fórmulas, abas ou regras. A ACL8.1 não editou a planilha.

### 5.4. Portão de GEN-15 — concluído

Revisão 0.3 exigia aceite, publicação em branch/PR, merge autorizado, atualização por ID GEN-15, evento no diário e painel calculado, conferência 15/16 preservando GEN-16 pendente. O portão foi cumprido conforme LNG-EVT0007 e PR #3, merge 04/12/2026 19h45min58s Fortaleza. A leitura na revisão 0.4 registrava 15/16, 93,75%, dez pendências e zero registros científicos; posteriormente, GEN-16 foi reconciliada conforme seção 2.4. A fotografia anterior não descreve o estado atual. Preservar a redação integral dos portões históricos no Git.

## 6. Fluxo de trabalho e portões

- Discussão no ChatGPT; decisão científica com origem; planejamento na matriz; branch/PR; testes locais e CI; evidências, revisão e atualização de registros. Merge, releases e divulgação exigem autorização pertinente.
- Engenharia: preservar lógica e validar equivalência no mesmo ambiente. Ciência: nova condição e protocolo, sem alterações retrospectivas. Separar aprovação, congelamento, preflight, autorização de execução, resultado, auditoria e decisão.
- Reprodutibilidade: dataset/hash, split, commits, ambiente, seeds, parâmetros, orçamento e artefatos; não misturar plataformas sem análise. Integridade não equivale a validade científica.
- Antes de cada marco, consultar [decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md), [contexto](CONTEXTO_CIENTIFICO_DO_PROJETO.md), [índice](REFERENCIAS_OFICIAIS_DO_PROJETO.md), [matriz de transferência](../legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md) e [relatório ACL](../legado/RELATORIO_AUDITORIA_COMPLEMENTAR_IRIS.md).

A revisão registra exclusivamente o avanço tecnológico de B1, sem alterar DC006–DC015, P001–P010 ou as propostas B2–B8/F1–F7. Revisões do contexto, índice e registro de decisões requerem justificativa e aprovação específica. Nenhum registro de experimento fictício deve representar a ACL ou B1.

## 7. Auditoria complementar — encerrada

A ACL é uma trilha documental entre Genesis e fundação de dados, não uma 17ª atividade Genesis. Seu próprio denominador é 24 subatividades, distinto de progresso científico. A cobertura científica encerra-se na v1.0.0; NC13 é referência tecnológica/editorial. A ACL não reexecuta ciência Iris e não valida portabilidade.

| Etapa | Subatividades | Estado reconciliado na minuta 0.6 |
|---|---:|---|
| ACL1 — Inventário e autenticidade | 3 | Concluídas no escopo documental |
| ACL2 — Reconstrução histórica | 3 | Concluídas |
| ACL3 — Auditoria metodológica | 3 | Concluídas |
| ACL4 — Auditoria experimental | 3 | Concluídas |
| ACL5 — Auditoria científica e epistemológica | 3 | Concluídas |
| ACL6 — Auditoria tecnológica | 3 | Concluídas |
| ACL7 — Transferibilidade | 3 | Concluídas |
| ACL8.1 — Minutas | 1 | Elaboradas; aceitas para continuidade |
| ACL8.2 — Revisão cruzada e aceite | 1 | Concluída e aceita |
| ACL8.3 — Publicação, reconciliação e auditoria | 1 | Concluída; integração ratificada |

A fotografia de ACL8.2 (22/24; 23/24 após aceite) está preservada na [revisão 0.5](https://github.com/fmfelipemartins/lung-nodule-ga/blob/273ba724924996dfee8d0cc014db45de82ca6d01/docs/governanca/ROADMAP_DO_PROJETO.md). O [PR #5](https://github.com/fmfelipemartins/lung-nodule-ga/pull/5), [merge `273ba72`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/273ba724924996dfee8d0cc014db45de82ca6d01), foi integrado em 04/12/2026 às 21h55min12s (Fortaleza) e ratificado posteriormente, conforme LNG-EVT0009. A auditoria final ACL8.3.7 registrou 24/24 no [LNG-EVT0010](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A13:L13) e no [parecer final](https://drive.google.com/file/d/1R89fxoDry_yERCLWInsPTJPWnRLlgKAa/view). O [acervo privado ACL](https://drive.google.com/drive/folders/1aLwse40Ect4x6YAqatqp7NdMCcZ7zABt) é distinto de B1. Limites e ressalvas do [relatório ACL](../legado/RELATORIO_AUDITORIA_COMPLEMENTAR_IRIS.md) permanecem. CI original Iris, NBFormat histórico, NC01 sem recibo individual, inspeção visual NC13, infográficos e direitos mantêm sua trilha; não há nova validação de ciência Iris.

## 8. B1 — Ambiente: implementação e integração

| Atividade | Estado na baseline de encerramento | Evidência |
|---|---|---|
| B1.1 | Concluída | ENT-B1-01, sincronização inicial |
| B1.2 | Concluída | ENT-B1-02, 18 referências e manifesto |
| B1.3 | Concluída | ENT-B1-03, especificação aprovada |
| B1.4 | Concluída | ENT-B1-04, ambiente e lock |
| B1.5 | Concluída | ENT-B1-05, política PP01–PP10 e estrutura |
| B1.6 | Concluída | ENT-B1-06, 47 testes, workflow inicial |
| B1.7 | Concluída | ENT-B1-07, README, guia, R01/R02 |
| B1.8 | B1.8.1–B1.8.7 aceitas (7/8); B1.8.8 condicionada | PRs #6/#7, RC01–RC06, CE01–CE10 e G-B1-09 |

Infraestrutura: CPython 3.11.18, uv 0.13.13, pandas direto, NumPy transitivo, pytest dev, lock por plataforma; 47 casos (8 ambiente + 39 proteção). PR #6: [CI 47513785304](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304), merge `9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8`, 21 blobs. PR #7: [CI 47521535715](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47521535715), merge `23b2fa60b9303aa6199b0a84a7587d9e11f37d83`, 22 blobs, árvore `7c0013502a5180ee43e3fc2a29c15502fe5f44f9`. Ambas as CIs passaram 47/47 em Windows e Ubuntu, nos candidatos de árvores iguais aos merges. RC01 e C.4 reportaram 47/47, TD39 e venv preservada. Até C.4: 14 execuções integrais, 658 aprovações acumuladas (188 remotas), mesmos 47 casos; não ciência ou benchmark. [Registro de implementação](REGISTRO_DE_IMPLEMENTACAO_B1.md).

**Portões:** G-B1-01–08D cumpridos nos escopos aceitos, B1.8.7 encerrada. G-B1-09A prepara minutas e audita prontidão; 09B requer aceite das minutas e autorização de publicação/validação; 09C requer autorização de merge, sincronização e reconciliação; 09D requer autorização de formalização e registros finais. CF01–CF12 devem ser satisfeitos no escopo aprovado. A publicação não encerra B1 por si só. Nenhum portão futuro é aberto por esta revisão.

**Próxima ação:** cumprir os controles autorizados de G-B1-09, com ENT-B1-08 e LNG-EVT0014 como comprovação final. Após encerramento efetivo, deliberar planejamento de B2 — Proveniência mediante autorização própria. Preservar os 41 IDs da matriz, denominadores, propostas e pendências; não criar registros de experimentos para infraestrutura. Fontes de confirmação: [matriz oficial](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit) e [acervo privado de B1](https://drive.google.com/drive/folders/1COWSwlzuqo3KRjJ_Aq562qa7zjpFHk4r); [parecer de auditoria cruzada](https://drive.google.com/file/d/1JFWdR5VV-tuNcDYR0V021QyYuuqldDjL/view).

## 9. Histórico de revisões

| Revisão | Data | Escopo | Evidência / status |
|---|---|---|---|
| 0.1 | 04/12/2026 | Roadmap inicial | PR #1, `eebdaa5` |
| 0.2 | 04/12/2026 | Estado Genesis e próximos passos | PR #2, `df4fc6f` |
| 0.3 | 04/12/2026 | GEN-15 e arquitetura da matriz | PR #3, `4e47f78`, LNG-EVT0007 |
| 0.4 | 04/12/2026 | GEN-16 e encerramento-alvo | PR #4, `5732b51`, reconciliação LNG-EVT0008 |
| 0.5 | 04/12/2026 | Fotografia Genesis e ACL8.2; estado-alvo ACL | PR #5 integrado; encerramento posterior registrado em LNG-EVT0010. Redação histórica preservada no Git. |
| 0.6 | 05/12/2026 | Estado B1 e reconciliação | Integrada no PR #7; fotografia histórica preservada no Git. |
| 0.7 | 05/12/2026 | Prontidão e condição de encerramento B1 | G-B1-09; comprovação de efetivação em LNG-EVT0014 e ENT-B1-08. |

As revisões anteriores permanecem preservadas integralmente no Git. Esta revisão consolida a baseline e a condição de encerramento; não altera a versão da aplicação nem autoriza release. Os registros finais são produzidos somente após operações autorizadas e verificadas.
