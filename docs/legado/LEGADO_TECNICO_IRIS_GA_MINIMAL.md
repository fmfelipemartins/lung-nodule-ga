# Legado técnico do Iris GA Minimal

**Classificação histórica — percurso exclusivamente didático (12/12/2026).** Conforme [DC016](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), os trabalhos desenvolvidos com o dataset Iris possuem natureza exclusivamente didática e formativa. Este documento é preservado para rastreabilidade histórica e tecnológica, mas não constitui fonte de fundamentação científica, trabalho relacionado, antecedente experimental, evidência metodológica, baseline ou resultado da pesquisa de mestrado. As formulações e classificações abaixo pertencem a seu contexto original; estão superadas quaisquer atribuições de relevância científica desses trabalhos ao mestrado. Métodos comuns exigem fundamentação independente na literatura pertinente e evidências próprias do Lung Nodule GA. Nenhuma alteração retroativa de resultados ou condições.

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão proposta:** 04/12/2026 · 0.2 — candidata revisada em ACL8.2; minuta não publicada  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

**Base canônica do destino:** [`5732b51`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/5732b518b1325a3800b60db8b63303c33205bcaa); blob anterior `2a42011477116e387138eeaef74916ea91503387`.  
**Complementação:** [release científica v1.0.0](https://github.com/fmfelipemartins/iris-ga-minimal/tree/50b1b6b0c8775d626428bf16030e511c1e554ed6); [edição tecnológica/editorial NC13](https://github.com/fmfelipemartins/iris-ga-minimal/tree/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24).  
**Estado:** revisão cruzada técnica realizada em ACL8.2; aceite explícito do pesquisador e publicação autorizada ACL8.3 pendentes; nenhuma adoção científica ou implementação no destino.

## 1. Escopo e marco congelado

A release histórica `v0.4.0` é preservada. A `main` no commit de origem, após PRs #1–#13, contém integração, interface operacional A-only, testes e alterações documentais posteriores à tag. PR #13 não modificou motores ou resultados. A nova aplicação não foi criada por cópia integral; os módulos abaixo são referências a inspecionar e testar antes de reutilizar.

## 2. Arquitetura e catálogo de módulos — recorte original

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

## 5. Engenharia e reprodutibilidade — recorte original

A documentação registra 227 testes aprovados em CI Linux/Windows (Python 3.11) e em reprodução local Windows/Python 3.14.7, comparação G2 de três cenários com uma seed, dois notebooks executados e validações G100 locais. A regressão histórica relatou 240/240 confrontos dentro da tolerância; o pacote complementar teve 300/300 hashes conferidos, mas não permitiu recalcular todos os desvios de forma independente por falta de fontes históricas naquele pacote. O notebook científico usa snapshot, não refaz 150 evoluções. A aprovação de testes não é validação científica nem garante portabilidade para Lung Nodule.

Regras de engenharia a reaproveitar: validação de entradas/config, funções modulares, testes determinísticos, controle de sementes, isolamento de dependências, metadados, revisão de diff e PR, proteção contra sobrescrita, validação de hashes e comparação no mesmo ambiente. No Lung Nodule, nomes autoexplicativos, docstrings, type hints pertinentes e comentário explicativo na mesma linha de cada linha Python, sempre que sintaticamente possível; preservar clareza e simplicidade. Alterações de lógica científica requerem protocolo e revisão próprios, não simples equivalência de refatoração.

## 6. Contratos técnicos propostos para o Lung Nodule

1. Loader sem mutação do bruto; validação de esquema e parse seguro (`ast.literal_eval` ou parser equivalente); rejeitar listas vazias e desalinhadas com mensagem rastreável.
2. Expandir as 13 listas simultaneamente, jamais produto cartesiano. Preservar `Patient ID`, `Study UID`, `Series UID`, `Nodule ID`, índice da anotação e ID derivado estável. Índice posicional não é ID do radiologista.
3. Testes: contagens, chaves, ordenação, preservação de valores, fixture sintética com listas, caso inválido, manifesto de origem; checar o hash do bruto e não publicar registros de pacientes no CI.
4. Separar representações dos dados e dos genes, com schema explícito (contínuo/ordinal/nominal; malignidade conforme finalidade). Testar operadores por tipo e invariantes do domínio.
5. Propor split agrupado por paciente, manifesto de grupos e teste de interseção vazia; ajustar scaler, codificador, baselines e plausibilidade apenas nas partições permitidas.
6. Projetar avaliação populacional e discriminadores sem realimentação do holdout; registrar repetições aninhadas e seeds distintas.

Não implementar G0, fitness, hiperparâmetros ou geração antes de consolidar contratos e decisão experimental. Preferir testar módulos genéricos isolados e portar por PRs pequenos.

## 7. Complementação tecnológica — ACL6

A leitura focalizada do código e das comparações Git confirma a preservação de A-S0 e o acréscimo de infraestrutura de investigação e validação. Os catálogos CT são localizadores analíticos, não componentes portados. O texto abaixo recupera os contratos e evidências da ACL6; referências S01–S28 constam ao final desta seção.

### 7.1. ACL6.1 — Identidades e diferenças versionadas

| Marco | SHA do commit | Papel |
|---|---|---|
| v0.4.0 | `2382e31361b1a48e6ca54fcdf18de058da160c2d` | Protótipo histórico |
| Transferência original | `384821c0963eb5e5fd1fbb028d1ecfcca006b884` | Recorte dos documentos legado 0.1 |
| v0.5.0 | `a94f204f22381f3e3d0d3b12ae0ff2653e8eb9b4` | Protocolo e prontidão |
| v0.6.0 | `83f265e03fdd3bd3280899b759d624ea7a63560a` | AV-01/02 |
| v0.7.0 | `6e885eb6210d79770bf5051db9036fc624cd4c41` | E10/E11 |
| v1.0.0 | `50b1b6b0c8775d626428bf16030e511c1e554ed6` | Release científica privada |
| Pós-NC13 | `9c2757b061e06fcc9c0156a3f09bb97cb15fcd24` | Estado posterior de engenharia/editorial |

As comparações novamente consultadas nesta etapa apontaram 307 commits à frente, zero atrás, 190 caminhos entre transferência e v1.0.0; 28 à frente, zero atrás, 38 caminhos entre v1.0.0 e NC13. Total de 335 commits posteriores; contagens de arquivos são por comparação, não soma de caminhos únicos. A primeira apresenta 34 adições em iris_ga/, sem modificação de módulo pré-existente nesse conjunto de diffs; a segunda não altera iris_ga/ nem scripts/.

| Grupo | Transferência → release | Release → NC13 |
|---|---:|---:|
| docs | 79 | 12 |
| iris_ga | 34 | 0 |
| tests (inclui fixture) | 29 | 5 |
| scripts | 23 | 0 |
| .github | 14 | 5 |
| notebooks (inclui suporte) | 5 | 13 |
| results | 0 | 1 |
| raiz | 6 | 2 |
| Total | 190 | 38 |

Fonte S01/S02. Os quantitativos por grupo provêm da classificação por prefixo utilizada na ACL1, reconfirmada nas comparações. Não significam número de funcionalidades, complexidade, desempenho ou tamanho do software. O catálogo R7.3 (S03) registra historicamente 334 arquivos na árvore canônica, 80 módulos Python iris_ga, 41 caminhos scripts, 56 tests, 8 notebooks, 107 docs e 28 workflows. A distribuição independente R6.3 contém 177 membros, 73 módulos Python iris_ga, 28 scripts, 44 arquivos de teste e cinco notebooks. As 16 famílias C01–C16 são agrupamentos editoriais, não uma correspondência um-para-um de módulos. Esta ACL6 não repetiu o parse dos 73 módulos nem recalculou a árvore completa do ZIP.

#### 7.1.1. Arquitetura científica e contratos

O modelo histórico separa referência real, geração, qualidade populacional, discriminação, comparadores, estudos isolados e evidências. Desenvolvimento fornece scaler, G0, limites e ajuste dos modelos; holdout entra na avaliação externa real × sintético. A avaliação posterior não realimenta o fitness. O modelo de dados usa quatro atributos contínuos, espécie somente na estratificação, desenvolvimento 120, holdout 30; G0 contém os 120 reais e 30 reamostragens. A proposta Lung Nodule exige schema e partições próprios.

A-S0: população 150, pool parental 30 posições, G100, seed evolutiva padrão 42, seed de dados fixa 42; mutação por atributo 0,20, ruído de escala 0,05 da amplitude no desenvolvimento padronizado; crossover aritmético com alpha comum aos atributos; clipping por extremos; torneio rank/crowding; seleção de sobreviventes e recálculo de objetivos contextuais. O escore 0,70D+0,30P é diagnóstico no NSGA-II e fitness no comparador escalar. G100 conta 15.000 filhos, 45.150 vetores avaliados pelo rastreador contextual e 201 chamadas; não são orçamento total de toda a instrumentação. Não transferir esses números.

A-S1 é alternativa operacional, limitada à última frente truncada; AG escalar A-S0 é comparador. B/C são históricos; B-S1 não avaliado conforme SCIENTIFIC_STATUS. IN-03/04 isolados, IN-01/02 hipóteses, E12/13 dispensados. Separar API de modelo e interfaces legadas da versão de release. S04/S05.

#### 7.1.2. Catálogo de componentes (identificadores provisórios CT01–CT28)

Classificação preliminar: P = preservar princípio/infraestrutura; A = adaptar; R = redesenhar; I = investigar; H = histórico. Esta taxonomia não substitui a ACL7, não presume autorização, e não é contagem de módulos. As linhas marcadas como leitura focalizada têm assinaturas/imports ou corpo diretamente consultados; demais fundamentam-se no diff, arquitetura e R7.3. Toda implementação candidata exige testes no destino.

| ID | Componente | Contrato e acoplamento | Direção | Condição mínima para eventual uso |
|---|---|---|---|---|
| CT01 | dataset.py / initialization.py | Iris embutida, split 42, 120/30, forma Nx4, scaler dev, G0 fixa; PreparedModelData devolve cópia de G0 | R | B2–B7: loader CSV, parsing seguro, grupos e schema próprios; nenhuma reprodução 120+30 |
| CT02 | model_config.py / config.py | ModelV04Config e HistoricalModelV04Config, opções operacionais A e regressão B/C separadas | A | Parâmetros validados, configuração versionada, sem constantes Iris |
| CT03 | nsga2.py | _objectives exige Nx2 finito, maximização; dominância estrita; sort estável, crowding, torneio RNG explícito, sobreviventes índices únicos | A | Testes de empates, dominância, direções e restrições; verificar custo quadrático e memória |
| CT04 | hypervolume_2d | Referência (0,0), dois objetivos no intervalo [0,1] | A | Definir escala, referência e dimensão previamente |
| CT05 | nsga2_evolution.py | ExperimentConfig, ContextualObjectives, genealogia, clipping e mutação contínua | A | Injeção explícita de operadores/objetivos por tipo; medir reparos e preservar índices |
| CT06 | fitness.py / multiobjective_fitness.py | D/P por distância local, ContextualObjectives avalia no contexto; contador de vetores e chamadas | R | Distância por tipo, qualidade populacional, regras de domínio; hipótese e testes próprios |
| CT07 | genetic_algorithm.py | Comparador escalar histórico PyGAD | I | Definir se comparação escalar é pertinente, com orçamento comum |
| CT08 | genealogy.py | Linhagem, IDs de instância e descendência, distintos de igualdade de valores | A | Preservar pais/nascimento/instância; separar proveniência de pacientes e genealogia sintética |
| CT09 | model_v04.py | Orquestra resultados, preparação, métricas e observador; MILESTONES G0,1,10,25,50,75,100 | A | API independente de dados e estudos; milestones configuráveis |
| CT10 | e05_fidelity.py | FidelityReference, make_reference, measure_fidelity, energia, cdist e FEATURES da Iris; inclui runner histórico | A | Separar primitivas de análise histórica; escolher representação e métrica válidas, controlar memória |
| CT11 | discriminator.py / discriminative_evaluation.py | Discriminação posterior, scaler e split legados | R | Protocolo por grupo, encoding/transformações de treino, diagnóstico por avaliador, predições individuais |
| CT12 | e07_discriminator_adapter.py e audit_p1_e07.py | Autenticar fontes históricas E07 e adaptá-las ao P2 | H | Não importar formatos ou dados; preservar padrão de adaptador, validação e provenance |
| CT13 | p2_operational.py | FROZEN_COMMIT, FROZEN_FILES, thresholds, margens, validação de G2, run_av02, run_av01, infer_av01 | A | Separar política do executor, identidade congelada nova, autorizações e unidades próprias |
| CT14 | p2_av01_endpoints.py / p2_quality_guardrails.py / p2_d06_novelty.py / p2_d07_plausibility.py | Endpoints, quase cópias, validade numérica, guardrails específicos Iris | R | Critérios por tipo e restrições justificadas; não importar margens ou limiar 1e-8 |
| CT15 | p2_av02_controls.py / p2_d09_evaluators.py | Controles negativos/positivos e modelos fixados | A | Redesenhar controles para grupos, tipos mistos, magnitude e dependências; capacidade condicionada |
| CT16 | p2_d09_calibration.py / capacity.py / f1.py / i1.py / i1_statistics.py / i1_audit.py | Calibração artificial, regra, validação independente e auditoria | A | Famílias artificiais e limiares próprios; reprodutibilidade sem seleção retrospectiva |
| CT17 | p2_d05_calibration.py / p2_d08_inference_methods.py / p2_paired_inference.py | Margens, inferência pareada, bootstrap | A | Estimando, unidades e distribuição dos contrastes justificados; margens prospectivas |
| CT18 | p2_f6_governance.py | Validação de ratificação e registros congelados | P | Adaptar schema; separar aceite, congelamento e autorização; não transpor decisões Iris |
| CT19 | e08_statistical_baselines.py | Gaussiana multivariada e GMM contínuo BIC | I | Representação, tipos e condições comparáveis; alternativas para nominais/ordinais |
| CT20 | probabilistic_composition.py | Gaussian, covariância SPD, Cholesky, RNG explícito, mistura, produto, média geométrica, modOB-Scan | I | Condições matemáticas, sobreposição, estimação e triagem; sem pressupor validade categórica |
| CT21 | e10_composition/metrics/runner/visualization | Piloto artificial 2D, alvos analíticos e diagnósticos separados | H | Preservar desenho de teste matemático antes da avaliação empírica |
| CT22 | e11_composition/generators/metrics/runner/visualization | Triagem fora da evolução com fallback e clipping, C01–C05 | I | Novo diagnóstico, hipótese, representação, regras e registro da intensidade efetiva |
| CT23 | e14_design/discrimination/generators/metrics/reporting/runner | Comparadores, grade congelada, seeds, partições, ledger, autorização e exportação | A | Novo protocolo e parâmetros; registrar pré/pós-reparo simetricamente; custos e repetições aninhadas |
| CT24 | model_io.py / artifact_integrity.py / runners | Saída exclusiva, metadados, manifestos, checksums e proteção de sobrescrita | P | Schema próprio, dados privados fora do Git, teste de falhas e saídas parciais |
| CT25 | visualization.py / reporting | Painéis, gráficos de comparação e trajetórias | A | Métricas e tipos do destino; identificar unidades, escalas, incerteza e fontes |
| CT26 | scripts / workflows / tests | CLI, preflight, regressão determinística, validação de versões e isolamento de campanhas | P | CI com fixtures artificiais, orçamento e gatilhos explícitos, sem dados clínicos reais |
| CT27 | consolidado_support/ambiente.py, integridade.py, evidencias.py | Raiz, origem de importação, manifesto, CRC, hashes, caminhos e catálogos | P | Extrair funções genéricas dos contratos E14/NC10 específicos; testes de caminhos e falhas |
| CT28 | consolidado_support/leitura.py, apresentacao.py, figura_gap_ba.py, nc12/nc13 helpers | Leitura autenticada, visualização, transformação editorial determinística e verificador | A | Separar leitura da execução, fonte e saída histórica, testes estruturais e evidência rastreável |

Observações de leitura direta (S06–S15): _objectives em nsga2.py não é genérico em quantidade/direção de objetivos; a matriz de dominância usa broadcasting N×N×2, o que implica custo espacial quadrático em N. A rotina hypervolume_2d é específica a [0,1]^2. ContextualObjectives depende de DiversityFitness; a sensibilidade ao arredondamento é diagnóstico, não mecanismo de seleção. _prepare_model_data rejeita data_seed diferente de 42; valida 120, 30, 4 dimensões e G0 histórica. FidelityReference acopla utilitários históricos e FEATURES; não é contrato genérico pronto para os dados pulmonares. O módulo Gaussian usa SciPy para Cholesky e KDE; independência de Iris no código não valida o domínio. O runner E14 contém verify_authorization, lock e manifestos, com parâmetros específicos do estudo. O executor P2 contém verificações de identidade, margens e fases. A leitura não foi revisão linha a linha de todo o acervo.

#### 7.1.3. Ambientes e dependências

| Arquivo | Contrato |
|---|---|
| requirements.txt | pygad==3.8.1; numpy>=1.26,<3; pandas>=2.2,<3; scikit-learn>=1.5,<2; matplotlib>=3.8,<4; scipy>=1.11,<2 |
| requirements-dev.txt | inclui requirements.txt e pytest>=8,<10; blob congelado `0765da3ed33147b56ff17caa45b6b1db29264f79` |
| requirements-p2-operational.txt | 15 pins, Python 3.13.5 Ubuntu 24.04 x86_64; NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, sklearn 1.8.0, threadpoolctl 3.6.0 |
| requirements-e14.lock | 25 pins, inclusive pip; Python 3.13.5; pins de NumPy/SciPy/pandas/sklearn/PyGAD/Matplotlib e dependências transitivas |
| requirements-notebook.txt | inclui requirements-dev.txt; IPython>=8,<10, nbclient>=0.10,<1, nbformat>=5,<6, ipykernel>=6,<8 |

A distinção entre faixa declarada e lock é importante. Não inferir reprodutibilidade binária de dependências por faixas. threadpoolctl é importado pelo runner E14 e explicitado nos locks científicos, mas não como dependência direta no requirements.txt histórico; verificar dependências diretas em B1. E10/E11 usaram Python 3.11.18 com lock específico no pacote; P2 e E14 3.13.5 Linux; engenharia local recomendada 3.11.18/PyGAD 3.8.1; ambiente original 3.14.7 preservado sem cobertura equivalente; NC13 3.11.18, Matplotlib 3.10.8, NumPy 2.3.5, pandas 2.2.3. OMP/OPENBLAS/MKL=1 e PYTHONHASHSEED=0 são condições históricas científicas, não garantia universal de determinismo. Ambiente Lung Nodule .venv inicial da Genesis não equivale a B1 concluído; selecionar dependências conforme necessidade real, testes e lock próprios. Nenhuma instalação nesta auditoria.

### 7.2. ACL6.2 — Evidências de engenharia e reprodutibilidade

#### 7.2.1. Release v1.0.0 e distribuição independente

R6.7 registra publicação privada em 29/11/2026 15:33:39 BRT, PR #59, commit 50b1b6b e árvore `58927290ff2fdb1ee88e636fe6d3738db6d2573f` (334 arquivos). Tag anotada objeto `25f3f3cf5b0726af0faa9f30af42691f8ef4e545`. A candidata validada `16217481ef307e78a3101ce03c163aa1ead52637` possui a mesma árvore. Não confundir distribuição ZIP R6.3 com source archives automáticos.

| Asset | Bytes | SHA-256 registrado |
|---|---:|---|
| iris-ga-minimal-v1.0.0.zip | 666636 | 9c5f7470a40b33a9df889fed02c8affca9f660b083ef0494f2459acfc0a171b4 |
| R6_3_manifesto_independente.json | 21287 | c16505a488d3ea2467e0fc3338f6a63b24e8e43b1e2bfbcaac0ff362ae4cc053 |
| SHA256SUMS | 291 | 3626d74584d3aa77715c9eb2ec57050ec2f3d8358991b876977729e05f15140b |
| R5_6_evidencias_selecionadas.zip | 26753687 | da5b71f681670b43da9d5d638ed452188ce359ecd36b6ad8cc4295b46b49c770 |

Hashes são registros históricos R6.7; ACL1 já confrontou metadados de parte do acervo. ACL6 não baixou/recalculou os bytes desses assets. A distribuição privada não autoriza divulgação ou licenciamento.

#### 7.2.2. Validações históricas VL1–VL6

| Controle | Resultado histórico |
|---|---|
| Checks Windows / Ubuntu WSL2 | 20/20 e 26/26; 46 execuções em 27 checks distintos |
| Regressão canônica por sistema | 760 aprovados, 1 skip previsto |
| Regressão independente por sistema | 574 aprovados |
| Ocorrências aprovadas / casos únicos por candidata | 2.789 / 1.335 (761 + 574) |
| Equivalência/repetibilidade | 334/334 confrontos G2 seed 42 no mesmo ambiente |
| Controles artificiais P2/P3/P4 | 16/16, 40/40, 17/17; 73/73 |
| Notebooks | 20/20 execuções, 160 células, 144 PNG, zero erros |

A primeira execução Windows teve 756 aprovados, 4 falhas, 1 skip: limite de caminho temporário. VL4.C1 corrigiu automação, cinco testes focalizados e nova execução integral válida; não apagar a tentativa anterior. R6.4 aceitou excepcionalmente validação local auditada para lançamento privado. Isso não demonstra equivalência entre ambientes, novas seeds, dados ou G100, nem validação científica. A equivalência de engenharia é restrita aos contratos e à execução reduzida no mesmo ambiente. S16.

R6.6 registrou fast-forward local de v0.7.0 a v1.0.0, backup e igualdade de 39.414 registros de inventário (22.627 ambiente original, 16.650 validado, 132 ignorados fora .venv, cinco rastreados em áreas científicas). Não equivale a inspeção física do host. A sincronização posterior com NC13 continua a confirmar. Débito NBFormat: notebook histórico integrado declara 4.4 com IDs nas 24 células; VL4 ajustou esquema apenas em memória. A edição consolidada 4.5 é diferente, não corrige retroativamente a tag. Não alterar tag ou autorizações.

#### 7.2.3. CI consultada diretamente nesta ACL6

| Identidade | Run | Jobs | Estado |
|---|---|---:|---|
| v1.0.0 50b1b6b | 46295566269 | 4 falhas | Bloqueio anterior a runner segundo R6.7; sem aprovação remota |
| NC13 9c2757b | 46942877119 | 4/4 sucesso | Regressão Windows e Linux, comparação no mesmo runner, notebooks históricos/snapshot |
| NC13 9c2757b | 46942877110 | 1/1 sucesso | Validação focalizada do consolidado |

Logs consultados diretamente (S17–S19): job 143682224436 Windows, 919 passed/1 skipped, 213,76 s; job 143682224785 Linux, 916 passed/4 skipped, 89,00 s; job 143682223490 Linux focalizado, 156 passed/3 skipped, 10,95 s. Zero falhas nas três suítes. Os três skips focalizados são duas âncoras parciais Windows e uma junção de diretório específica Windows. Não somar testes focalizados às suítes gerais como casos únicos. Não atribuir a validação NC13 à árvore exata v1.0.0 ou ao ZIP independente. A matriz histórica ainda conserva pendência explícita de CI original; não reexecutar workflows sem autorização. Foram lidos os estados dos cinco jobs e logs das três suítes, não toda saída de cada job nem todos os artifacts.

#### 7.2.4. Proteção de protocolo demonstrada no PR #60

Primeira rodada no head 55e3ccf: 13 falhas em cada regressão integral; Linux 889 aprovados/4 skips; Windows 892 aprovados/1 skip. Única divergência entre 34 fontes protegidas: requirements-dev.txt, blob esperado 0765da3ed33147b56ff17caa45b6b1db29264f79, observado f53e596f6be639d041e1739f4549f8c9f037b51c. C01 restaurou o blob original e separou requirements-notebook.txt, incluindo o original e quatro intervalos de dependências. O manifesto não foi reescrito; o workflow focalizado verifica identidade das fontes P2 antes dos testes. O caso comprova acionamento de uma proteção específica, não invulnerabilidade universal. A ACL6 leu o arquivo restaurado e os logs recentes; não recalculou os 34 blobs integralmente. S20.

#### 7.2.5. Níveis de reprodutibilidade (distinções de trabalho)

1. Identidade de fonte: commit, blob, SHA-256 de bytes e domínio de normalização. Hash identifica conteúdo, não autoria, licença ou validade científica.
2. Leitura autenticada: catálogo, CRC, hashes internos, esquema, tabelas, limites de proveniência. Executar análise de saída não reproduz geração.
3. Regressão de engenharia: fixtures, testes de contratos, comparação reduzida no mesmo ambiente. Não é validação científica.
4. Reprodução científica: protocolo, fontes, versões, seeds, autorização, orçamento e execução integral; exige condições específicas. Não foi realizada pela ACL.
5. Validade externa: novos dados, grupos, condições e avaliação; não é consequência automática dos níveis anteriores.

### 7.3. ACL6.3 — Notebook consolidado e história NC01–NC13

A matriz nativa histórica, aba Consolidação do Notebook v1.0.0 (S21), foi consultada em A1:E120, com leitura específica A95:E120 para verificar NC13. O planejamento, registros de refatoração e recibos NC12/NC13 confirmam as etapas. Há diferença entre conclusão global NC01–NC10 e o registro individual NC01: linha 41 está Pendente por falta de recibo específico. Preservar essa lacuna, não afirmar comprovação individual.

| Marco | Estado e função |
|---|---|
| NC01 | Contexto inicial; recibo específico não localizado, pendente na linha 41 da matriz |
| NC02 | Projeto executivo de 75 células, autenticado na NC05-A em 30/11 |
| NC03 | Abertura e Parte I, 13 células (7 Markdown, 6 Python) |
| NC04 | Parte II, 28 células (14/14), demonstração opcional G10 |
| NC05-A/B | Curadoria e Parte III, 31 novos membros obrigatórios e execuções padrão em kernels limpos; projeto executivo reconciliado |
| NC06 | Parte IV, 54 células (27/27), AV-01/02 com pacote R5.6 autenticado |
| NC07 | Parte V, 67 células (31/36), E14 |
| NC08 | Parte VI, 72 células (35/37), síntese e continuidade |
| NC09 | Apêndice, 75 células (36/39), NBFormat 4.5, correções C01–C03 |
| NC10 | Consolidação técnica da edição, IDs e ordem preservados; referência científica v1.0.0 |
| NC11 | Refatoração, comentários, narrativa e execução integrada; validação de leitura |
| NC-GIT01–04 | Publicação privada e integração PR #60 (7b0c9d6), CI focalizada e correção de dependências |
| NC12 | Simplificação editorial sem reexecução; PR #61, 6ce9d0d; 128 saídas |
| NC13 | Figura adicional V10 de gap BA E14, preservação histórica, PR #62, 9c2757b; 129 saídas; custódia NC13.7 concluída |

#### 7.3.1. NC11 — Separação das responsabilidades

| Módulo | Responsabilidade | Evidência histórica |
|---|---|---|
| ambiente.py | localizar_raiz, resolver_configuracao_evidencia, preparar_ambiente, ContextoAmbiente; origem do pacote | NC11.2, 11 contratos |
| integridade.py | ler_manifesto (chaves únicas), caminho relativo seguro, confinamento à raiz, verificar_fonte, CRC/links/duplicatas, índices e hashes | NC11.3, 25 contratos com evidencias.py, 60 cenários negativos |
| evidencias.py | FontesAutenticadas, EvidenciasParteIII, EvidenciasAV, EvidenciasAutenticadas; carregar_evidencias, catálogos e pacotes | NC11.3/C01, origem de importação/cache, invalidação da pré-validação |
| leitura.py | ler_tabela, ler_json_iii/v, conferir_grade_iii, conferir_valores_iii | NC11.4, 17 contratos com apresentacao.py, 24 comparações negativas |
| apresentacao.py | configurar_estilos, mostrar_figura_historica_iii, mostrar_tabela_iii, mostrar_proveniencia | NC11.4, captura estruturada e comparação isolada |

A03–A05 passaram de 881 para 354 linhas (redução de 59,82%, calculada sobre contagens históricas), sem significar redução do custo de execução científico. NC11.5: equivalência estática das 39 ASTs e tokens significativos, 28 docstrings, 36 Markdown, ordem, IDs; comentários didáticos. NC11.4 comparou 52 CSVs, 21 JSONs e 4 PNGs. A fixture A05-original.py é necessária para 32 casos de comparação direta; ausência reduz cobertura, por isso seu hash deve ser verificado. NC11.8: 39 células Python sem erro, demonstração G10 desativada, 32 PNGs e 48 tabelas científicas/didáticas preservados, 435 valores/campos comparados, 134 saídas, 52 HTML. 17 capturas Chromium offline, inspeção amostral. 144 aprovados/1 skip Windows local e 142/3 skips Linux focalizado. Primeira tentativa integral interrompida por falso positivo do monitor em StandardScaler.partial_fit, corrigido monitor, fonte científica inalterada. A auditoria independente histórica não recalculou bytes de todos os 37 insumos. S22–S24.

Contratos de integridade observados diretamente: manifesto exige versão/esquema/edição coerentes e versão VERSION; rejeita chaves duplicadas; confere resolução relativa confinada; membros ZIP sem caminhos vazios/pontos/parent traversal, barras invertidas, dois-pontos, NUL, links simbólicos ou nomes duplicados, CRC; hash LF normalizado somente quando declarado e bruto quando exigido. ler_indice_e14 exige exatamente 209 hashes e conjunto de nomes correspondente; portanto separar funções genéricas das regras próprias do estudo. Não afirmar proteção contra todo ataque a arquivos; testar casos de caminho, origem, tamanho e falhas no destino. Os dados externos permanecem fora do Git; caminhos relativos confinados, absolutos explícitos aceitos pela preparação documentada.

#### 7.3.2. NC12 e NC13 — Transformações editoriais determinísticas

NC12 remove cinco quadros (AP02 1–3 e VI02 A/B) e uma nota introdutória AP02; preserva cálculo, manifesto, AP03, nota científica VI02, 75 células, 32 PNGs e 46 HTML científicos/didáticos remanescentes. 134 → 128 saídas. 47 HTML totais. Cópia derivada de NC11 sem reexecução. NC13 adiciona somente uma figura a V10, com 60 linhas E14 (10 blocos × 3 métodos × 2 avaliadores), duas escalas iguais, pareamento e médias; 128 → 129 saídas, 32 → 33 PNGs, 47 HTML, 46 tabelas históricas preservadas, demais 74 células preservadas. Sem refit e sem reexecução integral do notebook. A figura isolada foi inspecionada historicamente; não há inspeção visual integral atual. S25–S27.

| Edição | Células | Saídas | PNG | HTML |
|---|---:|---:|---:|---:|
| NC11 | 75 | 134 | 32 | 52 |
| NC12 | 75 | 128 | 32 | 47 |
| NC13 | 75 | 129 | 33 | 47 |

| Cópia NC13 | SHA-256 registrado no recibo NC13 |
|---|---|
| notebooks/iris_ga_consolidado.ipynb (fonte) | 3f809dd407d626d58a52ae8c0defcb77439fcb3883a21e42960a434a190014b7 |
| notebooks/iris_ga_consolidado.revisado.executado.ipynb (leitura vigente) | e25520adacd3b15782b2203b09cf4423737139eb9936192e214b7cf96555eb6e |
| notebooks/iris_ga_consolidado.executado.ipynb (P01 histórico) | afb1a953b7956df9e187d7d2faf9456f1d8358d7bf8159df6ceeb7bbfceb5d89 |

Recibo NC13: figura SHA-256 49d4b84aee7b943b4fae0823e398f0dc8e596088a799671f429793c42bf49848, E14 CSV 53c643b4ce678e435e149523fb24863dedf20065e4437b041850dc1c1b040825, ZIP b435fbde855955d6ab7469dd9d152252e456046afb454cb915c05a9c85076398. Médias do gap: árvore 0,274/0,253/0,272 e logística 0,073/0,038/0,018. Não são novos resultados científicos. O arquivo encerramento.md registra NC11, não a identidade da edição NC13; o recibo específico prevalece no seu escopo. Os hashes foram lidos, não recalculados a partir dos notebooks nesta ACL6. A validação focalizada observada no GitHub é evidência adicional; não substitui inspeção visual integral.

NC13.2 figura e dez testes isolados; .3 integração em V10 e 14 testes; .4 geração editorial; .5 validação focalizada; .6 PR #62, 7/7 pré e 5/5 pós conforme matriz (pós consultados diretamente); .7 custódia três ZIPs focalizados e reconciliação concluídas conforme linha 120. Pendências nas linhas 101–107: inspeção visual integral, sincronização local, infográficos, CI original e NBFormat, discussão acadêmica e divulgação bloqueada. A questão histórica de escolha da nova base deve ser separada de DC001 Lung Nodule; não inferir aprovação acadêmica definitiva. NC01 lacuna de recibo, sem impedimento documental para prosseguir ACL7.

### Referências S da ACL6

S01: [Compare transferência → v1.0.0](https://github.com/fmfelipemartins/iris-ga-minimal/compare/384821c0963eb5e5fd1fbb028d1ecfcca006b884...50b1b6b0c8775d626428bf16030e511c1e554ed6).
S02: [Compare v1.0.0 → NC13](https://github.com/fmfelipemartins/iris-ga-minimal/compare/50b1b6b0c8775d626428bf16030e511c1e554ed6...9c2757b061e06fcc9c0156a3f09bb97cb15fcd24).
S03: [R7.3 catálogo de componentes](https://drive.google.com/file/d/1t0RR3_bX3UZ3KULo7j1N-LwIyodOC29_/view).
S04: [Arquitetura v1.0.0](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/arquitetura_v05.md), blob a02cf0228f3005b12f1bf31f621857519f45afb7.
S05: [R2 configuração final](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/release_v1_r2_configuracao_final.md), blob cbcccd57df1d054c927b35b5a590375d6c74c87c.
S06: [nsga2.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/iris_ga/nsga2.py), 3d9f19ec6c8ae345e2cb7fb081647a0788fc5d9a.
S07: [initialization.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/iris_ga/initialization.py), e83213f93cfc25eba0bb0f43fc296a24f7c191e1.
S08: [multiobjective_fitness.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/iris_ga/multiobjective_fitness.py), 6a34e62520d2b6e5219cb45d5e9491bb3c6b13a5.
S09: [model_v04.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/iris_ga/model_v04.py), 3fc2939fe7ff3b9720c8dddf4c068c80c5048f7c; [model_config.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/iris_ga/model_config.py), 7b7f8c6e623e779761629a9f5a488a99bf41c3ed; [nsga2_evolution.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/iris_ga/nsga2_evolution.py), 48d99ba01257792069a3cccd7a75547b33caeca0.
S10: [e05_fidelity.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/iris_ga/e05_fidelity.py), 552d896885ee65451264164a96d4110df82efc48.
S11: [probabilistic_composition.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/iris_ga/probabilistic_composition.py), c5d8cb4d91976eab5dde82024a1e3015a85c73ff.
S12: [p2_operational.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/iris_ga/p2_operational.py), bcb59fb3fd0ebba37b9e5efbd0199787f350954a.
S13: [e14_runner.py](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/iris_ga/e14_runner.py), e50166f1771ca917d0056f0def9264a601e07682.
S14: [Guia execução](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/guia_execucao_v05.md), e612282c95b75144903b752b663f73626f0591f5.
S15: [requirements.txt](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/requirements.txt), 8074c5159b6fdd8702d517adca812206293b8c3c; [requirements-dev.txt](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/requirements-dev.txt), 0765da3ed33147b56ff17caa45b6b1db29264f79; [P2](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/requirements-p2-operational.txt), 1bb19db7c2a6fe1abbb915294616e2c238afae29; [E14](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/requirements-e14.lock), 2e1b085b5f638b1643ee312206718f1a48c31a26; [notebook](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/requirements-notebook.txt), 325fe54298d5eed5c80f737d1b5ac04300dddd1a.
S16: [R6.7 parecer técnico](https://drive.google.com/file/d/1i9KlOPEH_vFyH2dc8ahRSzdT27dXuesu/view).
S17: [CI original v1.0.0](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46295566269).
S18: [CI pós-NC13 engenharia](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46942877119), jobs 143682224436/143682224785.
S19: [CI pós-NC13 focalizada](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46942877110), job 143682223490.
S20: [Integração main e C01](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/integracao_main.md), 20ade6b7fcf84b8eb149b3da7cf03ae3a026c648.
S21: [Matriz histórica: Consolidação do Notebook](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit#gid=1610202026), A1:E120; especialmente 41–50, 53–60, 63–78 e 101–120.
S22: [Planejamento](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/planejamento.md), 9f90196d18a1d26c61321b4710d2260a9ac0330a; [refatoração](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/registro_refatoracao.md), 099ce3d34895b5f3d8a7b076b0768db8ddf57a84.
S23: [Revisão editorial](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/revisao_editorial.md), ba007671b3d3c210d085ec991823d14becb23aef; [encerramento NC11](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/encerramento.md), 2cd8f869eb07ba1df98d9364a12c7bbf1534bd8e.
S24: [Suporte do notebook](https://github.com/fmfelipemartins/iris-ga-minimal/tree/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/notebooks/consolidado_support), módulos ambiente (5d712d5422747bcb9384a0b43f6eb14689f6c83a), integridade (b27cb0bf81c2986f5253ab74ee9dc5043490938b), evidencias (ad8e48eb2cc1c235f25ae241da74de16e02c1fcb), leitura (f5f6f7e6250ad3867b491ff2eab435b8953ba8f0), apresentacao (2429c3c6e1927b0bd4cd65a1fb2dc84fec8cb52e), nc13_verify (2fca946af4669b7c26c65880359b60cd76df163f).
S25: [Recibo NC12](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/nc12.json), 29b7e561eb3fe9663de6c0480b35631f6f94a718.
S26: [Recibo NC13](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/nc13.json), 87ce572a2c66e3ebb22e11fcf402c295cd186d36; [validação NC13.5](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/nc13_5.md), 0670cb5a7e293af3f47bab4b9077171d19a58d26.
S27: [NC13.7 custódia](https://drive.google.com/file/d/1YuSNoFxvMLTux8hTbY6puxSEJM7I2iqE/view), referência da matriz linha 120; estado reconciliado segundo leitura da matriz, não nova inspeção dos ZIPs.
S28: [Legado técnico Lung Nodule 0.1](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/legado/LEGADO_TECNICO_IRIS_GA_MINIMAL.md), blob 2a42011477116e387138eeaef74916ea91503387, consultado nesta etapa.

## 8. Fontes do recorte original

- [docs/arquitetura_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/arquitetura_v04.md); [docs/linha_base_engenharia_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/linha_base_engenharia_v04.md); [docs/avaliacao_discriminativa_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/avaliacao_discriminativa_v04.md).
- [README.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/README.md); [docs/relatorio_regressao_historica_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_regressao_historica_v04.md); [docs/relatorio_validacao_local_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_validacao_local_v04.md) (validação inicial A-S0/B-S1, não estado operacional final).
- [Árvore do commit](https://github.com/fmfelipemartins/iris-ga-minimal/tree/384821c0963eb5e5fd1fbb028d1ecfcca006b884); índice mestre anterior, revisão 21/11/2026.

### Fontes da complementação ACL

- [Revisão 0.1 preservada](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/legado/LEGADO_TECNICO_IRIS_GA_MINIMAL.md).
- [Arquitetura v1.0.0](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/arquitetura_v05.md); [R2 — configuração final](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/release_v1_r2_configuracao_final.md); [R7.3 — componentes](https://drive.google.com/file/d/1t0RR3_bX3UZ3KULo7j1N-LwIyodOC29_/view).
- [CI original](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46295566269); [CI NC13 engenharia](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46942877119); [CI NC13 focalizada](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46942877110); [recibo NC13](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/nc13.json); [R6.7](https://drive.google.com/file/d/1i9KlOPEH_vFyH2dc8ahRSzdT27dXuesu/view).
- [Relatório da auditoria complementar](RELATORIO_AUDITORIA_COMPLEMENTAR_IRIS.md) — inventário de evidências de trabalho, método, ressalvas e portão de formalização.
- [Matriz de transferência 0.2 proposta](MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md); [roadmap 0.5 proposto](../governanca/ROADMAP_DO_PROJETO.md).

## Histórico de revisões

| Revisão | Escopo | Estado |
|---|---|---|
| 0.1 | Transferência original, recorte 384821c | Preservada no Git |
| 0.2 | Complementação ACL até v1.0.0 e NC13 | Minuta ACL8.1 revisada tecnicamente na ACL8.2; aceite pendente, não publicada |
