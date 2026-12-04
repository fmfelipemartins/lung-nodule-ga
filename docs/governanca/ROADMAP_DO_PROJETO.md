# Roadmap — Lung Nodule GA

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.2 (proposta para revisão do pesquisador)  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)  
**Base desta revisão:** [Lung Nodule GA, commit `eebdaa5`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/eebdaa56a7d0ce6447fce317b28fdeb9653db55e)

## 1. Finalidade e estado

Plano incremental, sem cronograma de datas ou releases prometidas. As versões e etapas futuras são propostas sujeitas a revisão científica. Não confundir tarefas de engenharia com experimentos de pesquisa. Nenhum ID E01–E08 histórico da Iris será reutilizado automaticamente; E09 da Iris continua condicional. Definir uma convenção própria de experimentos após aprovar a matriz.

Recursos oficiais: [GitHub](https://github.com/fmfelipemartins/lung-nodule-ga) | [Drive](https://drive.google.com/drive/folders/1Swbyr6A10-B50b641zj7eRZBNKTmAgun) | [Matriz](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit).

**Estado em 04/12/2026:** Genesis em andamento, com 14 de 16 atividades concluídas (87,5%) segundo o inventário consolidado pelo pesquisador. A documentação inicial foi incorporada à `main` pelo PR #1. Permanecem pendentes a estruturação da matriz experimental e a configuração do ambiente local. A regularização deste roadmap não acrescenta uma atividade ao denominador original. O percentual refere-se exclusivamente à configuração Genesis, não à execução da pesquisa. A `v0.1.0` permanece proposta, sem implementação ou release declarada nesta revisão.

## 2. Genesis — infraestrutura e migração

### 2.1. Diretrizes estabelecidas

- Dataset principal: `lung_nodule_image_metadata.csv` (DC001).
- Uma anotação por amostra, sem consenso; expansão simultânea das listas, preservando rastreabilidade e dependências por paciente/nódulo (DC002). A correspondência semântica das posições ainda deve ser confirmada.

Essas duas diretrizes são pressupostos da fase e não atividades adicionais no cálculo de progresso. Consultar o [registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md) para distinguir decisões definidas de propostas.

### 2.2. Inventário de atividades

| Nº | Atividade | Estado em 04/12/2026 | Evidência/portão |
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
| 15 | Estruturar matriz experimental | Pendente | Planejar e aprovar estrutura; implementar e verificar abas, campos, vínculos e estados, sem inventar resultados |
| 16 | Configurar ambiente local no VS Code | Pendente | Clonar repositório, verificar Git/Python, criar `.venv`, registrar ambiente e validar acesso ao repositório e funcionamento básico |

**Progresso Genesis:** 14/16 (87,5%); 2 atividades pendentes.

### 2.3. Evidências e limites da validação

- [PR #1](https://github.com/fmfelipemartins/lung-nodule-ga/pull/1): integrado, oito arquivos Markdown; [merge commit](https://github.com/fmfelipemartins/lung-nodule-ga/commit/eebdaa56a7d0ce6447fce317b28fdeb9653db55e) confirmado como HEAD da `main` nesta revisão.
- Seis documentos Markdown disponíveis no ChatGPT apresentam hashes Git idênticos aos respectivos blobs canônicos do commit de referência. A auditoria anterior dos oito documentos publicados está registrada no PR #1. O roadmap e o registro de decisões permanecem canônicos no GitHub.
- CSV bruto: SHA-256 `742f927821230fced1459ed19795ed38da093e9d8c921c58a8de606dcc37c7dc`, 1.440.812 bytes, 2.625 registros, 17 colunas, 875 pacientes, 13 colunas de listas com comprimentos compatíveis por registro e 6.789 anotações esperadas antes da curadoria. Não foi gravado dataset expandido nesta revisão.
- Matriz experimental: acesso confirmado, uma aba (`Página1`), região A1:Z20 vazia na inspeção Genesis. A estruturação permanece pendente; não se afirma que todo o intervalo da planilha foi auditado.
- Ambiente local: configuração e versões ainda não verificadas no computador do pesquisador.

A publicação documental não constitui aprovação acadêmica das propostas. A integridade do CSV e a compatibilidade dos comprimentos das listas não demonstram proveniência completa, alinhamento semântico ou validade de domínio. Permanecem abertas as questões P001–P010 do registro de decisões, incluindo origem do CSV, unidades, anotações acima de quatro, códigos inválidos, representação, split e condições de uso.

### 2.4. Critério de encerramento da Genesis (proposto)

Concluir e verificar as atividades 15 e 16, atualizar o estado documental com as evidências correspondentes e registrar o encerramento com 16/16 atividades. A regularização do roadmap é parte da governança, não uma 17ª atividade. O encerramento da Genesis não certifica a qualidade dos dados, não aprova as propostas científicas nem autoriza por si só uma release. A validação técnica e científica da `v0.1.0` possui critérios próprios.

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

## 5. Matriz de experimentos — estrutura candidata

A inspeção Genesis confirmou acesso à matriz e à aba `Página1` (1.000 linhas, 26 colunas; A1:Z20 vazio). Localidade `pt_BR`; fuso horário `Etc/GMT`. A estruturação permanece pendente. Propõe-se avaliar o ajuste do fuso horário para `America/Fortaleza` durante a configuração, sem alteração nesta revisão.

Não editar a planilha sem aprovação da estrutura. Propor abas Visão geral, Matriz experimental, Execuções, Resultados, Hiperparâmetros, Baselines, Dicionário de métricas. Para cada experimento: ID, hipótese, objetivo, condições/controle, data, status, commit, dataset/hash/split, seed, orçamento, métricas primárias, critério de adoção, artefatos, resultados, incerteza, limitações e decisão. Execuções individuais têm ID vinculado ao experimento; repetições do discriminador ficam aninhadas sob a execução, não contadas como novas evoluções. A matriz aponta para resultados versionados, não substitui artefatos.

Status sugeridos: proposta → planejado → protocolo aprovado/congelado → executado → auditado → decisão registrada. Separar falha técnica, resultado negativo e inconclusivo. Não preencher resultados ainda inexistentes.

## 6. Fluxo de trabalho e portões

- Discussão no ChatGPT; decisão científica registrada com origem; planejamento na matriz; alteração em branch/PR no GitHub; teste local/CI; relatório e artefato; revisão e atualização da matriz e do contexto.
- Mudanças de engenharia: preservar lógica e validar equivalência no mesmo ambiente. Mudanças científicas: especificar nova condição e não alterar resultados históricos.
- Reprodutibilidade: hash de dados e artefatos, commits, ambiente, seeds, parâmetros e orçamento; não misturar plataformas sem análise.
- Antes de cada marco, verificar [decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md), [contexto](CONTEXTO_CIENTIFICO_DO_PROJETO.md), [índice](REFERENCIAS_OFICIAIS_DO_PROJETO.md) e [matriz de transferência](../legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md).

A revisão deste roadmap não altera automaticamente o status de DC006–DC015 nem encerra P001–P010. Harmonizações futuras do registro de decisões exigem revisão própria, distinguindo diretrizes operacionais, propostas científicas e validação acadêmica.

## 7. Próxima ação imediata

Sequência proposta para concluir a Genesis:

1. Revisar esta proposta de atualização do roadmap e, mediante autorização do pesquisador, publicá-la via branch dedicada e Pull Request, com merge autorizado separadamente conforme a governança do projeto.
2. Planejar a estrutura da matriz experimental, incluindo abas, identificadores, granularidade das execuções, estados e rastreabilidade; submeter o desenho à revisão do pesquisador.
3. Implementar e validar a estrutura aprovada da matriz (atividade 15).
4. Configurar e verificar o ambiente local no VS Code (atividade 16).
5. Auditar as 16 atividades, registrar evidências das duas pendências concluídas e formalizar o encerramento da Genesis. Em seguida, iniciar o desenvolvimento da fundação de dados conforme o escopo aprovado para a `v0.1.0`.

Não iniciar a implementação do motor evolutivo nesta fase. A proveniência, a ingestão, a expansão, a curadoria, a representação e o particionamento constituem o foco da etapa seguinte. Nenhuma execução experimental Lung Nodule GA foi declarada nesta revisão.

## 8. Histórico de revisões

| Revisão | Data | Escopo | Evidência / status |
|---|---|---|---|
| 0.1 | 04/12/2026 | Roadmap inicial: Genesis, fundação de dados e fases científicas | Publicado no PR #1, commit `eebdaa5`; escopo científico sujeito à validação |
| 0.2 | 04/12/2026 | Atualização de estado da Genesis, evidências, pendências e próximas ações; preservação de B1–B8 e F1–F7 | Proposta baseada no commit `eebdaa5`; publicação pendente de autorização |

Nesta elaboração não houve alterações no GitHub, Google Drive, matriz experimental ou dataset bruto. A revisão 0.2 deste documento não corresponde à versão da aplicação.
