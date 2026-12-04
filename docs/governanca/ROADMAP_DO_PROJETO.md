# Roadmap — Lung Nodule GA

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.3  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)  
**Base desta revisão:** [Lung Nodule GA, commit `df4fc6f`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/df4fc6f2303b45e44f46c1c6ad6981e5d927a1a6)

## 1. Finalidade e estado

Plano incremental, sem cronograma de datas ou releases prometidas. As versões e etapas futuras são propostas sujeitas a revisão científica. Não confundir tarefas de engenharia com experimentos de pesquisa. Nenhum ID histórico da Iris será reutilizado automaticamente no Lung Nodule. E01–E08 e E09 condicional pertencem ao recorte de legado originalmente transferido; os registros posteriores da Iris requerem auditoria complementar (seção 7). A convenção própria `LNG-E###` integra a arquitetura aprovada da matriz; nenhum experimento foi cadastrado.

Recursos oficiais: [GitHub](https://github.com/fmfelipemartins/lung-nodule-ga) | [Drive](https://drive.google.com/drive/folders/1Swbyr6A10-B50b641zj7eRZBNKTmAgun) | [Matriz](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit).

**Estado-alvo da revisão 0.3 (04/12/2026):** Genesis em andamento, com 15 de 16 atividades concluídas (93,75%). A documentação inicial foi incorporada à `main` pelo PR #1; a revisão 0.2 foi integrada pelo PR #2. A estruturação da matriz experimental foi implementada e tecnicamente conferida por API, conforme a seção 5. A única atividade restante no inventário proposto é a configuração do ambiente local (Genesis 16).

**Regra de vigência:** a formalização de GEN-15 depende da aprovação desta revisão pelo pesquisador, da aceitação explícita do escopo de validação e da integração autorizada à `main`, seguida da reconciliação da planilha. Na leitura anterior à publicação, a matriz ainda registra GEN-15 como “Em andamento” e 14/16 (87,5%); não se trata de um novo cálculo já efetivado. A regularização não acrescenta uma atividade ao denominador. O percentual refere-se exclusivamente à configuração Genesis, não à execução da pesquisa. A `v0.1.0` permanece proposta, sem implementação ou release declarada nesta revisão.

## 2. Genesis — infraestrutura e migração

### 2.1. Diretrizes estabelecidas

- Dataset principal: `lung_nodule_image_metadata.csv` (DC001).
- Uma anotação por amostra, sem consenso; expansão simultânea das listas, preservando rastreabilidade e dependências por paciente/nódulo (DC002). A correspondência semântica das posições ainda deve ser confirmada.

Essas duas diretrizes são pressupostos da fase e não atividades adicionais no cálculo de progresso. Consultar o [registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md) para distinguir decisões definidas de propostas.

### 2.2. Inventário de atividades

| Nº | Atividade | Estado-alvo da revisão 0.3 | Evidência/portão |
|---:|---|---|---|
| 01 | Criar repositório GitHub | Concluída | Repositório privado, `main`, acesso confirmado |
| 02 | Criar projeto ChatGPT | Concluída | Projeto ativo; comunicação do pesquisador |
| 03 | Criar pasta oficial no Google Drive | Concluída | Pasta localizada por ID e acesso confirmado |
| 04 | Criar matriz experimental | Concluída | Planilha localizada por ID; pertencimento à pasta confirmado |
| 05 | Verificar integrações | Concluída | Leitura do GitHub, da pasta Drive e da matriz realizada; não implica sincronização automática |
| 06 | Inserir os oito arquivos originais | Concluída | CSV, dois relatórios de 2024 e cinco referências disponíveis no ChatGPT |
| 07 | Elaborar quatro documentos de legado | Concluída | Documentos em `docs/legado/` no commit de referência |
| 08 | Elaborar quatro documentos de governança | Concluída | Documentos em `docs/governanca/` no commit de referência |
| 09 | Consolidar referências online | Concluída | Índice mestre publicado; não equivale à revisão integral de todas as fontes |
| 10 | Publicar documentação inicial | Concluída | Oito Markdown submetidos no PR #1 |
| 11 | Auditar integridade documental | Concluída | Auditoria dos oito blobs registrada no PR #1; seis cópias anexadas novamente comparadas aos blobs canônicos |
| 12 | Integrar Pull Request #1 | Concluída | Merge confirmado em 04/12/2026, às 18h23 (Fortaleza), commit `eebdaa5` |
| 13 | Inserir seis documentos selecionados no ChatGPT | Concluída | Quatro de legado, referências e contexto; total de 14 arquivos de referência |
| 14 | Aplicar instruções personalizadas | Concluída | Instruções disponíveis no projeto; aplicação confirmada pelo pesquisador |
| 15 | Estruturar matriz experimental | Concluída após formalização | Arquitetura de 13 abas aprovada pelo pesquisador; implementação e conferência técnica registradas em [LNG-EVT0006](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A9:L9); aceite do escopo, merge e reconciliação conforme seção 5 |
| 16 | Configurar ambiente local no VS Code | Pendente | Clonar repositório, verificar Git/Python, criar `.venv`, registrar ambiente e validar acesso ao repositório e funcionamento básico |

**Progresso Genesis após formalização e reconciliação:** 15/16 (93,75%); 1 atividade pendente (GEN-16). Até esse portão, permanece 14/16 (87,5%).

### 2.3. Evidências e limites da validação

- [PR #1](https://github.com/fmfelipemartins/lung-nodule-ga/pull/1): integrado, oito arquivos Markdown; [merge commit](https://github.com/fmfelipemartins/lung-nodule-ga/commit/eebdaa56a7d0ce6447fce317b28fdeb9653db55e) referência histórica da revisão 0.2.
- [PR #2](https://github.com/fmfelipemartins/lung-nodule-ga/pull/2): integrado em 04/12/2026 às 19h25min46s (Fortaleza); [merge commit `df4fc6f`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/df4fc6f2303b45e44f46c1c6ad6981e5d927a1a6) confirmado como HEAD da `main` na leitura que fundamenta esta proposta; blob da revisão 0.2 `2c49f0fb0e0f5776f64e26f6a279526f4176938d`.
- Seis documentos Markdown disponíveis no ChatGPT apresentam hashes Git idênticos aos respectivos blobs canônicos do commit de referência. A auditoria anterior dos oito documentos publicados está registrada no PR #1. O roadmap e o registro de decisões permanecem canônicos no GitHub.
- CSV bruto: SHA-256 `742f927821230fced1459ed19795ed38da093e9d8c921c58a8de606dcc37c7dc`, 1.440.812 bytes, 2.625 registros, 17 colunas, 875 pacientes, 13 colunas de listas com comprimentos compatíveis por registro e 6.789 anotações esperadas antes da curadoria. Não foi gravado dataset expandido nesta revisão.
- Matriz experimental: a aba original `Página1` foi verificada como vazia antes da implementação. A arquitetura aprovada de 13 abas foi implantada no mesmo arquivo, com localidade `pt_BR` e fuso `America/Fortaleza`. Evidências, registros, limites e portão de formalização na seção 5.
- Ambiente local: configuração e versões ainda não verificadas no computador do pesquisador.

A publicação documental não constitui aprovação acadêmica das propostas. A integridade do CSV e a compatibilidade dos comprimentos das listas não demonstram proveniência completa, alinhamento semântico ou validade de domínio. Permanecem abertas as questões P001–P010 do registro de decisões, incluindo origem do CSV, unidades, anotações acima de quatro, códigos inválidos, representação, split e condições de uso.

### 2.4. Critério de encerramento da Genesis (proposto)

Formalizar a atividade 15 conforme o portão da seção 5; concluir e verificar a atividade 16; reconciliar as evidências e registrar o encerramento com 16/16 atividades. A regularização do roadmap é parte da governança, não uma 17ª atividade. O encerramento da Genesis não certifica a qualidade dos dados, não aprova as propostas científicas nem autoriza por si só uma release. A validação técnica e científica da `v0.1.0` possui critérios próprios.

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

A configuração inicial do ambiente na Genesis (atividade 16) é pré-requisito de B1. Reaproveitar suas evidências em B1, que consolida dependências, configuração e documentação versionáveis; não duplicar a configuração nem contabilizar B1 como concluído apenas pelo clone e criação de `.venv`.

O escopo detalhado de v0.1.0 pode ser reduzido ou repartido por PR. Nenhum motor evolutivo deverá ser considerado validado nessa versão. Caso proveniência permaneça incompleta, registrar limitação e decisão de prosseguir ou não, sem ocultá-la.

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

Geometria isolada é opção de transição contínua; semântica isolada é alternativa alinhada aos trabalhos de 2024. Não fixar escolha sem discussão. Geração condicional e utilidade downstream são investigações candidatas, não promessas de execução. Separar tarefa de discriminação real × sintético da classificação de suspeita radiológica.

## 5. Matriz de experimentos — estrutura implementada

### 5.1. Identidade e arquitetura

[Matriz oficial](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit), ID `1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo`. Arquitetura de 13 abas aprovada pelo pesquisador em 04/12/2026, registrada em `LNG-EVT0004`; implementação e conferência técnica registradas em `LNG-EVT0006`. O arquivo original foi mantido. Localidade `pt_BR`; fuso `America/Fortaleza`.

| Aba | Responsabilidade | Registros iniciais confirmados |
|---|---|---:|
| [01 Visão geral](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=0) | Painel e navegação | Indicadores calculados |
| [02 Roadmap](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1501) | 16 atividades Genesis, B1–B8, F1–F7 e P001–P010 | 41 |
| 03 Matriz experimental | Investigações, hipóteses, protocolos e aprovação acadêmica | 0 |
| 04 Condições experimentais | Controle, intervenção, baseline e ablação | 0 |
| 05 Execuções | Tentativas, sementes, ambiente, orçamento e avaliações subordinadas | 0 |
| 06 Resultados | Métricas por execução e recorte, em formato longo | 0 |
| 07 Sínteses científicas | Contrastes, incerteza, limitações e decisões | 0 |
| 08 Hiperparâmetros | Configurações versionadas e parâmetros | 0 |
| [09 Dados](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1508) | Identidade, proveniência e metadados agregados | 1 |
| 10 Particionamentos | Manifestos de split e controles de segregação | 0 |
| 11 Baselines | Catálogo preliminar de métodos candidatos | 7 |
| 12 Dicionário de métricas | Definições preliminares e famílias candidatas | 15 |
| [13 Diário de pesquisa](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512) | Eventos efetivamente ocorridos e suas evidências | 6 |

Total inicial: 70 registros estruturados nas abas tabulares, sem contar cabeçalhos, indicadores, links ou futuras entradas de reconciliação. Os sete baselines e as quinze métricas/famílias possuem status candidato/candidata; não equivalem a aprovação ou implementação científica. `LNG-D001` identifica o CSV bruto, com 6.789 anotações esperadas antes da curadoria, não linhas expandidas. Nenhum split, execução ou resultado fictício foi cadastrado; nenhum identificador individual de paciente foi inserido.

### 5.2. Governança e granularidade

- Identificadores estáveis: `GEN-NN`, B1–B8, F1–F7, P001–P010; `LNG-E###` (investigação), `LNG-E###-C##` (condição), `LNG-E###-C##-R###` (execução), sufixo `-A##` (avaliação subordinada), `LNG-RES######`, `LNG-SIN###`, `LNG-CFG###`, `LNG-D###`, `LNG-SPL###`, `LNG-BL###`, `LNG-M###` e `LNG-EVT####`. Configuração + parâmetro constitui chave composta na aba Hiperparâmetros. Não renumerar IDs existentes.
- Cada experimento deve registrar hipótese, objetivo, condições/controle, unidade experimental e inferencial, protocolo/revisão/hash, commit, dataset/hash/split, sementes, orçamento, métricas primárias, critério de adoção, artefatos, resultados, incerteza, limitações e decisão. Repetições do discriminador permanecem subordinadas à execução geradora; não contam como novas evoluções independentes.
- Ciclo experimental: proposto → planejado → protocolo aprovado e congelado → em execução → executado → auditado → decisão registrada. Preservar bloqueios, adiamentos, cancelamentos, dispensas e tentativas malsucedidas. Distinguir estado operacional, auditoria, resultado científico e aprovação acadêmica.
- Implementação inclui filtros, cabeçalhos congelados, validação de formato/unicidade dos IDs, listas suspensas, vínculos por IDs existentes, formatação condicional e painel calculado. A proteção das fórmulas é por aviso; a validação de planilha não equivale à integridade referencial de um banco relacional. Não há sincronização automática com o GitHub. Configurações, decisões, protocolos e evidências permanecem nas fontes canônicas; a matriz organiza e referencia essas informações.
- A matriz histórica da Iris foi consultada como referência, sem alteração. Hiperparâmetros, operadores, métricas, resultados e hipóteses históricos não foram promovidos automaticamente ao Lung Nodule.

### 5.3. Evidência técnica e limites

Em 04/12/2026, as consultas à API do Google Sheets confirmaram as 13 abas, os cabeçalhos, a formatação, amostras das regras de validação, os registros iniciais sem IDs duplicados observados, a configuração de fuso horário e os indicadores do painel sem erros nas fórmulas conferidas. A contagem de experimentos e execuções vazias foi corrigida e revalidada em zero. A primeira coluna não foi congelada nas abas tabulares, para evitar conflito com os títulos mesclados; os cabeçalhos permanecem congelados. A leitura de confirmação desta revisão encontrou 10 pendências de governança, 0 experimentos, 0 execuções, 0 evoluções concluídas e 0 resultados válidos cadastrados.

A inspeção visual no navegador e os testes interativos de todas as combinações futuras de entrada não foram realizados. Não se declara validação exaustiva de usabilidade ou integridade referencial. A aceitação da atividade 15 deve considerar explicitamente essa limitação; se o pesquisador exigir verificações adicionais antes do aceite, manter GEN-15 em andamento até sua conclusão. Não foram realizados experimentos científicos, alterados dados brutos ou aprovadas propostas acadêmicas por efeito da implementação.

### 5.4. Portão de formalização de GEN-15

A estruturação e a conferência inicial estão concluídas no escopo acima. A revisão 0.3 propõe o encerramento administrativo da atividade, condicionado ao seguinte fluxo:

1. Aprovar a revisão e aceitar o escopo de validação, incluindo as ressalvas de inspeção visual e testes interativos; realizar verificações adicionais se exigidas pelo pesquisador.
2. Publicar exclusivamente este roadmap em branch dedicada e Pull Request; integrar à `main` somente mediante autorização específica de merge.
3. Após o merge confirmado, reconciliar `GEN-15` na aba `02 Roadmap` (linha identificada pelo ID, não por posição fixa): status `Concluída`, data efetiva, revisão 0.3, evidência do PR/commit e próxima ação GEN-16; registrar o evento correspondente no diário. Atualizar os metadados do painel que ainda remetem à revisão 0.2 e conferir as fórmulas, sem sobrescrever resultados.
4. Confirmar 15/16 (93,75%) no painel e concordância com o roadmap canônico, preservando GEN-16 pendente. Somente então considerar a regularização documental encerrada.

Na inspeção que fundamenta a proposta, GEN-15 permanecia `Em andamento`, GEN-16 `Pendente` e o painel em 14/16 (87,50%). A elaboração desta revisão não alterou a planilha.

## 6. Fluxo de trabalho e portões

- Discussão no ChatGPT; decisão científica registrada com origem; planejamento na matriz; alteração em branch/PR no GitHub; teste local/CI; relatório e artefato; revisão e atualização da matriz e do contexto.
- Mudanças de engenharia: preservar lógica e validar equivalência no mesmo ambiente. Mudanças científicas: especificar nova condição e não alterar resultados históricos.
- Reprodutibilidade: hash de dados e artefatos, commits, ambiente, seeds, parâmetros e orçamento; não misturar plataformas sem análise.
- Antes de cada marco, verificar [decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md), [contexto](CONTEXTO_CIENTIFICO_DO_PROJETO.md), [índice](REFERENCIAS_OFICIAIS_DO_PROJETO.md) e [matriz de transferência](../legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md).

A revisão deste roadmap não altera automaticamente o status de DC006–DC015 nem encerra P001–P010. Harmonizações futuras do registro de decisões exigem revisão própria, distinguindo diretrizes operacionais, propostas científicas e validação acadêmica.

## 7. Próxima ação imediata

Sequência proposta para concluir a Genesis:

1. Aprovar, publicar e integrar a revisão 0.3 conforme governança; reconciliar e verificar o encerramento de GEN-15 na matriz experimental (seção 5.4).
2. Configurar e verificar o ambiente local no VS Code (GEN-16): clone da `main` atual, Git/Python, `.venv`, registro das versões, comunicação com o repositório e funcionamento básico. Não confundir esta preparação com a conclusão de B1.
3. Auditar as 16 atividades, registrar as evidências e formalizar o encerramento da Genesis em nova revisão documental. Atingir 16/16 apenas após a confirmação de GEN-16 e a reconciliação da matriz.
4. Como atividade documental complementar, investigar o legado Iris GA Minimal entre o commit histórico `384821c` e a release v1.0.0, distinguindo a tag científica `50b1b6b` da edição de leitura/engenharia da `main` (`9c2757b`, na consulta de 04/12/2026). A matriz histórica registra estudos e atividades posteriores ao recorte de transferência original, incluindo E10, E11, E14, AV-01/AV-02 e NC13. Consultar os [registros históricos](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit) e a [release de referência](https://github.com/fmfelipemartins/iris-ga-minimal/tree/v1.0.0); propor atualização dos documentos de legado após auditoria e aprovação. Não reexecutar estudos históricos por implicação nem acrescentar uma 17ª atividade à Genesis. A auditoria ainda não foi realizada; recomenda-se fazê-la antes do desenvolvimento científico que dependa desses conhecimentos.
5. Iniciar a fundação de dados conforme o escopo aprovado para a `v0.1.0` e a governança científica.

Não iniciar a implementação do motor evolutivo nesta fase. A proveniência, a ingestão, a expansão, a curadoria, a representação e o particionamento constituem o foco da etapa seguinte. Nenhuma execução experimental Lung Nodule GA foi declarada nesta revisão.

## 8. Histórico de revisões

| Revisão | Data | Escopo | Evidência / status |
|---|---|---|---|
| 0.1 | 04/12/2026 | Roadmap inicial: Genesis, fundação de dados e fases científicas | Publicado no PR #1, commit `eebdaa5`; escopo científico sujeito à validação |
| 0.2 | 04/12/2026 | Atualização de estado da Genesis, evidências, pendências e próximas ações; preservação de B1–B8 e F1–F7 | Publicada e integrada pelo PR #2, commit `df4fc6f` |
| 0.3 | 04/12/2026 | Formalização de GEN-15, arquitetura e evidências da matriz, progresso-alvo 15/16 e preparação de GEN-16 | Base `df4fc6f`; vigência conforme portão da seção 5.4 |

Nesta elaboração não houve alterações no GitHub, Google Drive, matriz experimental ou dataset bruto. A revisão 0.3 deste documento não corresponde à versão da aplicação.
