# Legado técnico do Iris GA Minimal

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.1 (minuta para revisão do pesquisador)  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Escopo e marco congelado

A release histórica `v0.4.0` é preservada. A `main` no commit de origem, após PRs #1–#13, contém integração, interface operacional A-only, testes e alterações documentais posteriores à tag. PR #13 não modificou motores ou resultados. A nova aplicação não foi criada por cópia integral; os módulos abaixo são referências a inspecionar e testar antes de reutilizar.

## 2. Arquitetura e catálogo de módulos

| Responsabilidade | Módulo de origem (Iris) | Transferência candidata |
|---|---|---|
| Dataset | `iris_ga/dataset.py` | Redesenhar loader para CSV, listas, chaves e grupos |
| Configuração | `iris_ga/model_config.py` | Validar configuração, remover pressupostos Iris |
| Inicialização | `iris_ga/initialization.py` | Definir G0 nova; não reproduzir 120+30 |
| AG escalar | `iris_ga/genetic_algorithm.py`, `fitness.py` | Controle experimental, revisar representação e fitness |
| NSGA-II | `iris_ga/nsga2.py`, `nsga2_evolution.py`, `multiobjective_fitness.py` | Separar núcleo Pareto de avaliação/operadores específicos |
| Pareto | `iris_ga/pareto.py` | Diagnóstico; distinguir da seleção efetiva |
| Sobrevivência S1 | `iris_ga/e07_survival.py` | Não adotar automaticamente; maximin depende de distância |
| Genealogia | `iris_ga/genealogy.py` | Identidade de instância, nascimento, pais, ocupação |
| Orquestração | `iris_ga/model_v04.py` | Separar pipeline de dados e motor |
| Avaliação | `iris_ga/evaluation.py`, `e05_fidelity.py` | Separar métricas; redefinir para tipos mistos |
| Baselines | `iris_ga/e08_statistical_baselines.py` | Reavaliar modelos contínuos e adequação categórica |
| Discriminação | `iris_ga/discriminator.py`, `discriminative_evaluation.py` | Avaliador pós-geração; adaptar split e encoding |
| Exportação | `iris_ga/model_io.py`, `artifact_integrity.py` | Hashes, metadados e proteção contra sobrescrita |
| Visualização | `iris_ga/visualization.py` | Gráficos de evolução; projeções apenas exploratórias |
| CLI | `scripts/run_model_v04.py`, `scripts/evaluate_discriminator_v04.py` | Comandos reprodutíveis; reavaliar formatos |
| Regressão | `scripts/check_engineering_equivalence.py`, `scripts/validate_model_v04.py` | Comparações controladas antes/depois |
| Testes e CI | `tests/test_model_v04.py`, `.github/workflows/v04-integration.yml`, `.github/workflows/engineering-baseline.yml` | Novos testes de contrato e regressão |

Os caminhos foram conferidos na árvore Git do commit. Não foi feita auditoria linha a linha de todos os módulos nesta transferência.

## 3. Protocolo operacional histórico (não é configuração Lung Nodule)

| Elemento | Iris v0.4 / main de referência |
|---|---|
| Dados | 150 registros, quatro atributos numéricos |
| Split | 120 desenvolvimento / 30 holdout, estratificado, seed 42 |
| Pré-processamento | StandardScaler ajustado somente em desenvolvimento |
| G0-A | 120 reais + 30 reamostragens exatas |
| População, gerações, pais | 150, G100 padrão, 30 pais |
| Mutação | Probabilidade por atributo 0,20; escala 0,05 da amplitude |
| AG escalar | PyGAD, F = 0,70D + 0,30P |
| NSGA-II padrão | A-S0, dois objetivos separados |
| NSGA-II variante | A-S1, maximin no truncamento da última frente |
| Seeds dos estudos completos | 42–71 |

Forma histórica dos objetivos no espaço padronizado: D(x)=1−exp(−d_pop(x)/s); P(x)=exp(−d_real(x)/s), com escala s calibrada por distâncias entre vizinhos reais. D depende da população. O NSGA-II recalcula os objetivos locais após sobrevivência; o escore ponderado usado em gráficos não orienta a seleção NSGA-II. B/C permanecem em rotinas experimentais históricas e no validador, não na CLI ativa.

## 4. Avaliação e artefatos

A interface gera G0, `final_synthetic.csv`, métricas, `evolution.csv`, `population_evolution.png`, PCA, genealogia, `run_metadata.json` e hashes. O avaliador opcional grava `discriminator/discriminator_repeats.csv`, `discriminator_summary.csv` e `discriminator_metadata.json`. A reavaliação pós-hoc valida hash, split e metadados e grava em diretório separado; não sobrescreve a origem. CSVs históricos E07 não são automaticamente compatíveis.

No discriminador histórico, 120 reais desenvolvimento + 120 sintéticos treinam StandardScaler e árvore de decisão; 30 reais holdout + 30 sintéticos testam. São 30 repetições por população com seeds 42–71. O real holdout não participa da evolução; sua utilização reiterada para escolher novos geradores seria ajuste adaptativo. Não importar os números nem o protocolo fixo como regra universal.

## 5. Engenharia e reprodutibilidade

A documentação registra 227 testes aprovados em CI Linux/Windows (Python 3.11) e em reprodução local Windows/Python 3.14.7, comparação G2 de três cenários com uma seed, dois notebooks executados e validações G100 locais. A regressão histórica relatou 240/240 confrontos dentro da tolerância; o pacote complementar teve 300/300 hashes conferidos, mas não permitiu recalcular todos os desvios de forma independente por falta de fontes históricas naquele pacote. O notebook científico usa snapshot, não refaz 150 evoluções. A aprovação de testes não é validação científica nem garante portabilidade para Lung Nodule.

Regras de engenharia a reaproveitar: validação de entradas/config, funções modulares, testes determinísticos, controle de sementes, isolamento de dependências, metadados, revisão de diff e PR, proteção contra sobrescrita, validação de hashes e comparação no mesmo ambiente. Em explicações didáticas, comentários laterais; em código científico, nomes claros, docstrings e comentários pertinentes. Alterações de lógica científica requerem protocolo e revisão próprios, não simples equivalência de refatoração.

## 6. Contratos técnicos propostos para o Lung Nodule

1. Loader sem mutação do bruto; validação de esquema e parse seguro (`ast.literal_eval` ou parser equivalente); rejeitar listas vazias e desalinhadas com mensagem rastreável.
2. Expandir as 13 listas simultaneamente, jamais produto cartesiano. Preservar `Patient ID`, `Study UID`, `Series UID`, `Nodule ID`, índice da anotação e ID derivado estável. Índice posicional não é ID do radiologista.
3. Testes: contagens, chaves, ordenação, preservação de valores, fixture sintética com listas, caso inválido, manifesto de origem; checar o hash do bruto e não publicar registros de pacientes no CI.
4. Separar representações dos dados e dos genes, com schema explícito (contínuo/ordinal/nominal; malignidade conforme finalidade). Testar operadores por tipo e invariantes do domínio.
5. Propor split agrupado por paciente, manifesto de grupos e teste de interseção vazia; ajustar scaler, codificador, baselines e plausibilidade apenas nas partições permitidas.
6. Projetar avaliação populacional e discriminadores sem realimentação do holdout; registrar repetições aninhadas e seeds distintas.

Não implementar G0, fitness, hiperparâmetros ou geração antes de consolidar contratos e decisão experimental. Preferir testar módulos genéricos isolados e portar por PRs pequenos.

## 7. Fontes

- [docs/arquitetura_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/arquitetura_v04.md); [docs/linha_base_engenharia_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/linha_base_engenharia_v04.md); [docs/avaliacao_discriminativa_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/avaliacao_discriminativa_v04.md).
- [README.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/README.md); [docs/relatorio_regressao_historica_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_regressao_historica_v04.md); [docs/relatorio_validacao_local_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_validacao_local_v04.md) (validação inicial A-S0/B-S1, não estado operacional final).
- [Árvore do commit](https://github.com/fmfelipemartins/iris-ga-minimal/tree/384821c0963eb5e5fd1fbb028d1ecfcca006b884); índice mestre anterior, revisão 21/11/2026.
