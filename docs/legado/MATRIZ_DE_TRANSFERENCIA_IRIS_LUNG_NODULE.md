# Matriz de transferência Iris → Lung Nodule

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.1 (minuta para revisão do pesquisador)  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Regra de decisão

Preservar conhecimento, avaliar a compatibilidade do código, revalidar o método e não transportar resultados. Status abaixo são propostas técnicas, não decisões aprovadas, salvo a escolha do dataset e tratamento por anotação. Um item reutilizado só passa a implementado após PR/testes e verificação; um item revalidado só recebe evidência após protocolo, execução e auditoria.

| Componente | Estratégia | Motivo/risco | Critério de liberação |
|---|---|---|---|
| Referências clássicas, NatGenAI, NSGA-II | Preservar | Fundamentos independentes do dataset | Índice com versão e papel |
| Objetivos 21/11 | Preservar como hipótese | Aprovação acadêmica pendente | Discussão e registro do orientador |
| CSV Iris e split 120/30 | Histórico apenas | Unidade, domínio e escala distintos | Novo manifesto de dados |
| Loader, schema, G0 | Redesenhar | 13 listas e unidade amostral anotação | Expansão alinhada, chaves e testes |
| Identificadores | Adaptar | Agrupamento por paciente; risco de leakage | Provar interseção de grupos vazia |
| Consenso | Não aplicar | Orientação expressa do professor | Preservação de todos os vetores de origem antes da curadoria |
| Tipos de genes | Redesenhar | Nominais não são ordinais; medidas contínuas assimétricas | Schema/dicionário validado |
| StandardScaler | Reavaliar | Escalas, assimetria, variáveis discretas | Ajuste restrito a desenvolvimento; transformação invertível quando pertinente |
| AG escalar/PyGAD | Reutilizar como candidato | Controle histórico; viés da representação | Testes por tipo, orçamento controlado |
| Ordenação não dominada/crowding | Reutilizar e testar | Núcleo independente do domínio, mas objetivos mudam | Casos Pareto, empates, frentes, invariantes |
| S0 | Reavaliar como controle | Canônica, não comprova melhor resultado na base nova | Protocolo e testes de seleção |
| S1 | Manter como variante candidata | Maximin 4D depende de métrica; E07 inconclusivo | Métrica mista e hipótese pré-especificada |
| G0 A/B/C | Reavaliar | Escala nova e cópias naturais; E06 não generaliza | Baseline e ablação isolada |
| Crossover e mutação | Adaptar | Operadores contínuos podem criar categorias inválidas | Testes de domínio e coerência |
| Diversidade D | Adaptar | Distância euclidiana não interpreta códigos nominais | Métrica justificada e testada |
| Plausibilidade P | Adaptar | Proximidade a reais não garante coerência física | Restrições e validação de domínio |
| Novidade e genealogia | Reutilizar genealogia; redefinir novidade | Vetores discretos podem coincidir naturalmente | Distinguir cópia, instância, repetição e distância |
| Fidelidade | Adaptar | Energia 4D não é medida mista pronta | Marginais, dependências e métrica conjunta justificadas |
| Discriminador | Adaptar | Amostras correlacionadas, diferenças de encoding | Holdout por grupos, vários avaliadores pré-definidos, BA/AUC |
| Baselines Gaussiana/GMM | Reavaliar | Ajustes contínuos não representam categorias | Comparadores adequados à representação e custo |
| SMOTE/CVAE/CEVAE | Investigar | Antecedentes Saulo 2024, protocolos diferentes | Reprodução/equivalência antes de comparar |
| Tamanho, gerações, pesos e seeds | Redefinir | 150/G100/0,70/0,30 específicos da Iris | Estudo piloto e pré-registro |
| CI, testes, hashes, PRs | Preservar padrão | Reprodutibilidade sem dados privados no CI | Fixtures e verificação de artefatos |
| Resultados E01–E08 | Preservar como legado | Não constituem resultados Lung Nodule | Referência ao commit e protocolo original |

## 2. Sequência de portabilidade proposta

- **P0 — Dados:** definir schema, confirmar proveniência, expandir sem consenso, validar chaves e tipos. Tratar código inválido e grupos anômalos com decisão registrada.
- **P1 — Avaliação:** estabelecer split, métricas, baseline real × real de referência, contratos de execução e relatório.
- **P2 — Protótipo:** selecionar representação inicial com orientador; portar núcleo Pareto/genealogia e construir gerador simples com controle.
- **P3 — Intervenções:** testar uma mudança por hipótese, com orçamentos, contrastes e sementes declarados.
- **P4 — Validação:** população completa, avaliação final reservada e comparação com baselines. Não perseguir um único discriminador.

Não pressupor que a representação geométrica será a primeira oficialmente. Ela é opção de menor mudança, enquanto a representação semântica permite diálogo direto com os relatórios de 2024. Decidir escopo científico antes de implementar.

## 3. Critérios de aceitação comuns

Para cada item: origem (link/commit), justificativa, pressupostos removidos, nova configuração, testes, PR, evidência de execução, limitações e decisão (adotar/rejeitar/adiar). Registrar na matriz experimental quando a alteração for científica; registrar no GitHub as mudanças de engenharia. Não confundir aprovação técnica e eficácia científica.

## 4. Referências

[Legado científico](LEGADO_CIENTIFICO_IRIS_GA_MINIMAL.md), [legado técnico](LEGADO_TECNICO_IRIS_GA_MINIMAL.md), [legado experimental](LEGADO_EXPERIMENTAL_IRIS_GA_MINIMAL.md), [docs/problema_e_objetivos_pesquisa.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/problema_e_objetivos_pesquisa.md) e [docs/arquitetura_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/arquitetura_v04.md). A matriz é proposta e não descreve módulos já portados.
