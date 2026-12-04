# Roadmap — Lung Nodule GA

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.1 (minuta para revisão do pesquisador)  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Finalidade e estado

Plano incremental, sem cronograma de datas ou releases prometidas. As versões e etapas futuras são propostas sujeitas a revisão científica. Não confundir tarefas de engenharia com experimentos de pesquisa. Nenhum ID E01–E08 histórico da Iris será reutilizado automaticamente; E09 da Iris continua condicional. Definir uma convenção própria de experimentos após aprovar a matriz.

Recursos oficiais: [GitHub](https://github.com/fmfelipemartins/lung-nodule-ga) | [Drive](https://drive.google.com/drive/folders/1Swbyr6A10-B50b641zj7eRZBNKTmAgun) | [Matriz](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit).

## 2. Genesis — infraestrutura e migração

| Atividade | Estado em 04/12/2026 | Evidência/portão |
|---|---|---|
| Definição do dataset principal | Definida | Comunicação do pesquisador |
| Orientação por anotação, sem consenso | Definida | Comunicação de Saulo via pesquisador |
| Criar repositório GitHub privado | Concluída | Acesso verificado anteriormente |
| Criar projeto ChatGPT | Concluída | Relato do pesquisador |
| Criar pasta e matriz no Drive | Concluída | Recursos localizados |
| Transferir CSV, relatórios e cinco referências | Concluída | Captura de tela com oito arquivos |
| Redigir quatro documentos de legado e quatro de governança | Minutas preparadas | Pacote desta revisão |
| Revisar e publicar Markdown em GitHub | Pendente | Aprovação, branch/PR, merge e commit canônico |
| Anexar seis documentos selecionados ao ChatGPT | Pendente | Quatro de legado + referências + contexto |
| Consolidar instruções do projeto | Pendente de confirmação | Links e status científicos coerentes |
| Estruturar matriz e ambiente local | Pendente | Inspeção da planilha, clone e testes de dependências |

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

O escopo detalhado de v0.1.0 pode ser reduzido ou repartido por PR. Nenhum motor evolutivo deverá ser considerado validado nessa versão. Caso proveniência permaneça incompleta, registrar limitação e decisão de prosseguir ou não, sem ocultá-la.

## 4. Fases científicas posteriores (sem versão comprometida)

| Fase | Objetivo | Dependência e evidência esperada |
|---|---|---|
| F1 — Formulação | Definir objetivo, representação inicial, papel da malignidade, restrições | Validação acadêmica e registro de decisões |
| F2 — Protocolo e baselines | Métricas primárias, avaliadores, split, geradores simples | Pré-especificação, teste de referência real × real, orçamento e tamanhos comparáveis |
| F3 — Motor mínimo | Adaptar núcleo Pareto/AG, operadores por tipo, fitness e genealogia | Testes de domínio, execução piloto, exportação rastreável |
| F4 — Experimentos controlados | Investigar inicialização, diversidade, plausibilidade, sobrevivência ou mecanismos relevantes | Uma intervenção por hipótese; pares por seed; preservar resultados negativos |
| F5 — Geração mista/condicional (se adotada) | Tratar nominais/ordinais, dependências e classe | Avaliação por tipo/classe, condições de balanceamento explicitadas |
| F6 — Avaliação comparativa | Avaliar populações completas e baselines adequados | Fidelity, novidade, plausibilidade, BA e ROC-AUC, incerteza; não ajustar pelo teste final |
| F7 — Robustez e síntese | Validade externa, custo, limitações, redação científica | Experimentos e auditoria compatíveis com escopo aprovado |

Geometria isolada é opção de transição contínua; semântica isolada é alternativa alinhada aos trabalhos de 2024. Não fixar escolha sem discussão. Geração condicional e utilidade downstream são investigações candidatas, não promessas de execução. Separar tarefa de discriminação real × sintético da classificação de suspeita radiológica.

## 5. Matriz de experimentos — estrutura candidata

Não editar a planilha sem inspeção. Propor abas Visão geral, Matriz experimental, Execuções, Resultados, Hiperparâmetros, Baselines, Dicionário de métricas. Para cada experimento: ID, hipótese, objetivo, condições/controle, data, status, commit, dataset/hash/split, seed, orçamento, métricas primárias, critério de adoção, artefatos, resultados, incerteza, limitações e decisão. Execuções individuais têm ID vinculado ao experimento; repetições do discriminador ficam aninhadas sob a execução, não contadas como novas evoluções. A matriz aponta para resultados versionados, não substitui artefatos.

Status sugeridos: proposta → planejado → protocolo aprovado/congelado → executado → auditado → decisão registrada. Separar falha técnica, resultado negativo e inconclusivo. Não preencher resultados ainda inexistentes.

## 6. Fluxo de trabalho e portões

- Discussão no ChatGPT; decisão científica registrada com origem; planejamento na matriz; alteração em branch/PR no GitHub; teste local/CI; relatório e artefato; revisão e atualização da matriz e do contexto.
- Mudanças de engenharia: preservar lógica e validar equivalência no mesmo ambiente. Mudanças científicas: especificar nova condição e não alterar resultados históricos.
- Reprodutibilidade: hash de dados e artefatos, commits, ambiente, seeds, parâmetros e orçamento; não misturar plataformas sem análise.
- Antes de cada marco, verificar [decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md), [contexto](CONTEXTO_CIENTIFICO_DO_PROJETO.md), [índice](REFERENCIAS_OFICIAIS_DO_PROJETO.md) e [matriz de transferência](../legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md).

## 7. Próxima ação imediata

Revisar as oito minutas; publicar somente mediante autorização do pesquisador. Depois anexar os seis documentos definidos no ChatGPT, configurar instruções e organizar a matriz experimental. A clonagem, instalação e implementação serão etapas próprias. Não houve alterações no GitHub/Drive nesta elaboração.
