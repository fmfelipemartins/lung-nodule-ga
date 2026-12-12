# Legado experimental do Iris GA Minimal

**Classificação histórica — percurso exclusivamente didático (12/12/2026).** Conforme [DC016](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), os trabalhos desenvolvidos com o dataset Iris possuem natureza exclusivamente didática e formativa. Este documento é preservado para rastreabilidade histórica e tecnológica, mas não constitui fonte de fundamentação científica, trabalho relacionado, antecedente experimental, evidência metodológica, baseline ou resultado da pesquisa de mestrado. As formulações e classificações abaixo pertencem a seu contexto original; estão superadas quaisquer atribuições de relevância científica desses trabalhos ao mestrado. Métodos comuns exigem fundamentação independente na literatura pertinente e evidências próprias do Lung Nodule GA. Nenhuma alteração retroativa de resultados ou condições.

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão proposta:** 04/12/2026 · 0.2 — candidata revisada em ACL8.2; minuta não publicada  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

**Base canônica do destino:** [`5732b51`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/5732b518b1325a3800b60db8b63303c33205bcaa); blob anterior `42ce52e0e0e5f7aeab8512a98364adf91b18f7e8`.  
**Complementação:** [release científica v1.0.0](https://github.com/fmfelipemartins/iris-ga-minimal/tree/50b1b6b0c8775d626428bf16030e511c1e554ed6); [edição tecnológica/editorial NC13](https://github.com/fmfelipemartins/iris-ga-minimal/tree/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24).  
**Estado:** revisão cruzada técnica realizada em ACL8.2; aceite explícito do pesquisador e publicação autorizada ACL8.3 pendentes; nenhuma adoção científica ou implementação no destino.

## 1. Como interpretar este registro

E01–E08 concluídos nos recortes documentados; AV-02, AV-01, E10, E11 e E14 executados posteriormente; E09 adiado, E12 e E13 dispensados, sem execução. Os números da seção histórica abaixo são preservados em seu contexto; os estudos posteriores possuem desenhos próprios. Este é um catálogo de evidência documental, não nova auditoria numérica nem reexecução. Todos os números são da Iris. A análise principal E05–E08 usa Top100, dados reais de desenvolvimento (120), G100 e 30 sementes evolutivas 42–71; a divisão 120/30 é fixa. O holdout é utilizado para avaliação discriminativa nos protocolos correspondentes, não para geração. As séries Windows e Linux têm diferenças numéricas e não são intercambiáveis. Os intervalos bootstrap históricos são descritivos, 2.000 reamostragens pareadas por seed. Não inferir generalização a outras divisões ou bases.

## 2. Catálogo de experimentos e resultados

| ID atual / antigo | Pergunta e desenho | Evidência principal | Decisão/limite |
|---|---|---|---|
| E01 / E22, E22.1 | Associação D/P no AG escalar, 30 seeds | Spearman G100 médio −0,3095; negativo 29/30 | Diagnóstico, não causalidade dos pesos |
| E02 / E23 | Frentes de Pareto pós-hoc nos mesmos indivíduos | 3.030 populações; 7,23 não dominados em média em G100 | Não altera a seleção; não é NSGA-II |
| E03 / E24 | AG escalar × NSGA-II, G0 compartilhada, 30 pares, G100 | NSGA-II menor gap BA e melhor cobertura no protocolo | Orçamentos distintos; séries Windows/Linux separadas |
| E04-A / E25-A | Coincidências reais em G100 | Windows: NSGA-II 249/4.500, AG 0; 94,47% não coincidentes | Limiar 1e−8 no espaço padronizado; não é privacidade |
| E04-B / E25-B | Genealogia das coincidências | 206 sobreviventes G0 e 43 descendentes coincidentes | Instância nova ≠ genótipo novo |
| E04-C / E25-C | Remoção pós-evolutiva dirigida × controle equiparado | Δ gap BA +0,026297; IC [0,018704; 0,033616] | Efeito parcial das coincidências; não intervenção no motor |
| E05 | Fidelidade multivariada e efeito das coincidências | Energia NSGA-II 0,428130, AG 0,926619; filtrado 0,435988 | Top100 auditado; Top10/30/50/70 secundários não executados no pacote |
| E06 | G0 A/B/C, intervenção só na inicialização, 90 evoluções | C aumenta descendentes novos, perde fidelidade | Manter A como referência histórica |
| E07 | A/C × S0/S1, 120 evoluções | A-S1 aumenta dispersão, sem melhoria conjunta robusta | S0 permanece referência; S1 não adotada |
| E08 | Gaussiana e GMM × evolutivos, tamanhos integrais/equiparados | GMM melhor fidelidade no protocolo | Não testou BA equivalente nem custo equiparado |

Fontes: [E01](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/experimento_e01.md); [E02](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/experimento_e02.md); [E03](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/experimento_e03.md); [E04](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/experimento_e04.md); [E05](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e05.md); [E06](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e06.md); [E07](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e07.md); [E08](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e08.md).

## 3. E03/E04: discriminação e novidade

O gap BA é |média(BA)−0,5|, não média dos gaps absolutos. Reportar BA bruta e ROC-AUC. NSGA-II Top10 histórico: gap ≈ 0,0431, somente 15 sintéticos. Top100 E03/E24 CI Linux: gap ≈ 0,2895; Windows E04-C original Top100 ≈ 0,285037 (índice mestre anterior, seção 2.2). Nunca misturar as séries. E04-C manteve vantagem relativa do NSGA-II filtrado ante AG de tamanho equiparado; não demonstra que o efeito seria igual sem cópias em G0.

## 4. E05: fidelidade em relação ao desenvolvimento

| Condição (Windows, médias de 30 seeds) | Energia 4D | Wasserstein médio | KS médio | Erro correlação | Cobertura |
|---|---:|---:|---:|---:|---:|
| AG original | 0,926619 | 0,725404 | 0,444819 | 0,618400 | 1,432655 |
| NSGA-II original | 0,428130 | 0,328800 | 0,220361 | 0,133205 | 0,403581 |
| NSGA-II filtrado (n médio 141,7) | 0,435988 | 0,337426 | 0,226395 | 0,134532 | 0,411188 |
| NSGA-II remoção aleatória equiparada | 0,428536 | 0,329097 | 0,220512 | 0,132894 | 0,408807 |

Δ energia dirigida − aleatória = +0,007452. A auditoria relatou 1.950 conjuntos avaliados, 60/60 hashes Top100 E03 e 21/21 resumos bootstrap reconstruídos. O resultado caracteriza fidelidade sobre desenvolvimento, não teste externo.

## 5. E06/E07: intervenções no gerador

E06: A = 120 reais + 30 reamostragens; B = 120 intactos + 30 perturbados; C = 150 âncoras perturbadas. Ruído gaussiano padronizado sigma 0,07640486721597708, derivado da mediana de distância real leave-one-out; reflexão nos limites. O mecanismo foi mantido fixo e não é parâmetro para Lung Nodule.

| E06 | Descendentes novos não coincidentes | Energia 4D |
|---|---:|---:|
| A | 94,47% | 0,428130 |
| B | 94,07% | 0,484655 |
| C | 99,93% | 1,029881 |

C piorou energia nas 30 sementes. Perdeu dispersão ao longo da evolução; não foi isolada causalmente a responsabilidade de seleção ou sobrevivência.

E07: S0 = Pareto/crowding; S1 = maximin 4D apenas no truncamento da última frente. Desfechos primários separados: energia e fração de indivíduos nascidos após G0 e não coincidentes.

| E07 | Descendentes novos | Energia | Distância média entre pares |
|---|---:|---:|---:|
| A-S0 | 0,944667 | 0,428130 | 1,786663 |
| A-S1 | 0,941556 | 0,399825 | 1,914100 |
| C-S0 | 0,999333 | 1,029881 | 0,983007 |
| C-S1 | 0,999556 | 0,969631 | 1,111922 |

A-S1 − A-S0: Δ novidade −0,003111, IC [−0,010444; 0,003561]; Δ energia −0,028306, IC [−0,089418; 0,038591]; dispersão +0,127437, IC [0,025970; 0,227424]. Apenas 6/30 seeds apresentaram aumento estrito de novidade com energia não maior. A auditoria não reconstruiu todas as decisões de sobrevivência desde os 300 candidatos, não exportados. Não promover S1 a configuração padrão.

## 6. E08: baselines estatísticos

| Condição | Energia 4D | Novidade geométrica |
|---|---:|---:|
| AG escalar | 0,926619 | 100% |
| NSGA-II original | 0,428130 | 94,47% |
| NSGA-II filtrado | 0,435988 | 100% |
| Gaussiana integral | 0,263528 | 100% |
| GMM integral | 0,151316 | 100% |
| GMM equiparado | 0,155491 | 100% |

GMM: covariância completa, `reg_covar=1e-6`, `n_init=10`, `random_state=42`; BIC selecionou dois componentes entre 1–4, só no desenvolvimento. Contraste primário NSGA-II filtrado − GMM equiparado: +0,280496, IC [0,240905; 0,323804], positivo em 30/30. GMM original: 274/4.500 (6,09%) fora de limites empíricos, 21/4.500 não positivos. NSGA-II não apresentou essas violações no protocolo restrito. Limites empíricos não garantem validade geral, e comparar um gerador restrito a outro não restrito exige cautela. Auditoria relatou 210/210 populações e 60/60 CSVs dos baselines reproduzidos. Não há resultado BA equivalente.

## 7. Consolidação no recorte original (registro histórico)

A-S0 é referência operacional, A-S1 variante; AG escalar controle. G100/seed42 na consolidação local Windows/Python 3.14.7: A-S0 BA 0,750556/ROC-AUC 0,760148; A-S1 BA 0,741111/ROC-AUC 0,767019 (índice mestre anterior). Uma seed e métricas discordantes não comprovam superioridade de S1. Na revisão 0.1, a comparação discriminativa integrada em 30 seeds pareadas permanecia prospectiva e E09 condicional para robustez, restrições/equidade de custos/variação de dados. Esses estados foram sucedidos por AV-01 concluída e E09 adiado, conforme a seção seguinte. Não renumerar automaticamente o estudo nem executar a Iris como pré-requisito obrigatório ao Lung Nodule.

## 8. Complementação experimental — ACL4

Os registros abaixo reproduzem de forma documental as fichas auditadas na ACL4. As referências S01–S18 são as da relação ao final desta seção; contagens de verificações referem-se aos pareceres originais e não a novos recálculos. E08 antecedeu E06/E07; AV-02 antecedeu AV-01.

### 8.1. ACL4.1 — AV-02 e AV-01

#### 8.1.1. Ficha AV-02 (P4): capacidade discriminativa

- Identidade: 25/11/2026, execução `7a3e0bb018ec684453188c8161d009dd19c9e684`, PR #50; protocolo P2-v1.0, commit `7a2f83f87ce390753132c439170595c6c07053cc`. Base v0.5.0. Fontes S01, S02, S03.
- Motivação: um discriminador fraco pode produzir BA próxima de 0,5 mesmo diante de diferenças reais. Validar o instrumento antes de interpretar AV-01.
- Pergunta: a árvore histórica primária e a logística L2 complementar satisfazem a regra operacional de capacidade D09 nos controles especificados? Não é teste de indistinguibilidade dos sintéticos.
- Desenho: 120 registros reais de desenvolvimento; 30 seeds 42–71; grupos de 60 sem reposição, 48 treino/12 teste por grupo (96/24 agregados). Mesmas partições nos controles real_real, permuted_labels e obvious_shift, sem holdout. Deslocamento de +3 DP populacionais do atributo índice 2, estimados no grupo 1 de treino, aplicados ao grupo 2 de treino e teste. StandardScaler somente no treino. 30×3×2=180 ajustes, 90 por modelo. As partições são dependentes por reutilizarem os 120 reais; não são 30 fontes independentes. Nenhuma evolução.
- H1: seis famílias artificiais, 500 fontes/família, 3.000 estudos/modelo; quantis higher de 95% e envelope por modelo. I1: 6.000 fontes independentes, 500 por família e braço placebo/positivo; limites Clopper–Pearson unilaterais de 95% por célula (U da taxa de falso CAPAZ ≤ 0,05; L da detecção ≥ 0,80), sem pooling ou recalibração; 24/24 critérios atendidos, zero inválidos, 605 discordâncias; validação específica da regra, não do gerador. Não somar estudos por modelo como fontes independentes. Ver S04–S05.
- Critérios: T_D = máximo dos quatro gaps absolutos das médias de BA/AUC em relação a 0,5 nos dois controles negativos. N: T_D ≤ q_D; B/A: BA/AUC média positiva −0,5 > q_D; P: fração de partições positivas com BA e AUC >0,5 estritamente > q_P. CAPAZ exige N/B/A/P e validade técnica; INCAPAZ_OPERACIONALMENTE se N e nenhum B/A/P; demais válidos INCONCLUSIVO, inclusive calibração inadequada/ausente; falha técnica INVALIDO_TECNICAMENTE, sem imputação. Logística sem resgate/veto do primário.

| Indicador | Árvore | Logística |
|---|---:|---:|
| BA real × real | 0,504167 | 0,472222 |
| AUC real × real | 0,502778 | 0,475694 |
| BA permutação | 0,487500 | 0,518056 |
| AUC permutação | 0,484954 | 0,509491 |
| BA/AUC deslocamento | 0,979167 | 1,000000 |
| T_D | 0,0150463 | 0,0277778 |
| q_D | 0,043055555555555514 | 0,05138888888888904 |
| q_P | 0,6 | 0,5333333333333333 |
| Persistência | 30/30 | 30/30 |
| Veredito | CAPAZ | CAPAZ |

Resultado: 180/180 válidas, N/B/A/P satisfeitos em ambos. Decisão: P4 cumpriu o requisito de capacidade; P3 exigia liberação adicional expressa. Preflight 001 interrompido por divergência de manifesto; 002 verificado antes dos ajustes. O relatório documenta diferença de LF terminal do manifesto e restauração de bytes, sem alteração do blob congelado. A falha anterior não foi ocultada.

Custódia: pacote de 17 arquivos, SHA-256 `6e0772cfc29146404a04b7cf00ba1f5fa5e3e846812d68d2bc5f2d3946e3786a`; [pacote](https://drive.google.com/file/d/1KTEBLPbsCnfPDynTeiOWP19tKXsCYxj1/view); [recibo](https://drive.google.com/file/d/1eeHHBH94STYtfbATf5dMScV4hirGxaS-/view). Auditoria histórica: 30 partições reconstruídas, zero IDs de holdout, 180 escores reconciliados, zero refits. Predições/probabilidades não preservadas; não houve recálculo de BA/AUC a partir delas. Fontes E07/H1 não incluídas no pacote, identidade pelos recibos históricos.

Limites: deslocamento forte, quatro atributos numéricos, um conjunto fixo; 96/24 não equivale a 240/60 do AV-01. Não demonstra potência universal, privacidade, equivalência, qualidade gerativa ou validade externa. p_null_max não é p-valor. Transferência proposta: preservar controles e validação do instrumento, redesenhar partições por paciente e testar discrepâncias de marginais, dependências, categorias e intensidades plausíveis sem retuning pelo holdout. Não transportar q_D/q_P, modelos ou intensidade sem calibração.

#### 8.1.2. Ficha AV-01 (P3): intervenção na sobrevivência

- Identidade: 25/11/2026, execução `2be3b0f2a4d7ebe98e6c6e0119dea061678a9f7f`; PRs #51–53. Protocolo P2-v1.0. S01, S06–S07.
- Motivação: E07 observou maior dispersão S1 sem ganho conjunto demonstrado. Pergunta: A-S1 reduz relevantemente gap BA preservando energia, novidade e salvaguardas? Controle A-S0; intervenção exclusiva no truncamento da última frente.
- Dados: 60 populações G100 de E07, 150×4, 30 pares de seeds 42–71, G0-A compartilhada; nenhum replay de E07. Iris histórica 120/30, seed de dados 42. Árvore primária somente, 30 partições sintéticas por população; treino 120 reais+120 sintéticos, teste 30 reais+30 sintéticos. 1.800/1.800 fits válidos; n inferencial=30 pares, condicionado à divisão real e inicialização. AUC/BA/accuracy brutas e diagnósticos complementares. Sem Top-K, seleção pós-hoc ou resgate auxiliar.
- Desfecho G_BA = |média das BA da população −0,5|; delta S1−S0. t pareado df=29, limites unilaterais 95%; IC bilateral descritivo, bootstrap percentil/BCa 20k e 50k como sensibilidades. IUT para uma única alegação conjunta, três testes válidos a alfa 0,05, todos os limites exigidos; não implica cobertura simultânea, equivalência ou três alegações confirmatórias separadas. P2 foi congelado prospectivamente em relação à avaliação AV-01, mas E07 e a avaliação isolada da seed 42 já eram conhecidos: não é pré-registro cego nem confirmação independente em dados inéditos.

| Indicador | A-S0 | A-S1 |
|---|---:|---:|
| BA média | 0,788462963 | 0,767407407 |
| AUC média | 0,797355556 | 0,774112963 |
| Gap BA médio | 0,288462963 | 0,267407407 |
| Energia 4D média | 0,428130328 | 0,399824730 |
| Fração descendentes novos | 0,944666667 | 0,941555556 |
| Quase cópias em 4.500 posições/ braço | 249 | 263 |
| Não positivos / fora limites | 0/0 | 0/0 |

Definições P2: D06-N é a fração de posições finais ocupadas por descendentes pós-G0 não coincidentes com reais (limiar 1e-8 no espaço padronizado), com denominador 150, e não a fração condicional entre descendentes. C0 avalia média observada de quase cópias, sem veto por semente. D07 rejeita valores não finitos e exige zero linhas com comprimento/largura não positivos em cada população; extrapolação de extremos empíricos é alerta obrigatório, não veto por si só. Energia é a raiz da V-estatística enviesada no espaço 4D padronizado. D08: bootstrap B=20.000/seed 20261124 e B=50.000/seed 20261125, com índices comuns de pares; IC principal inutilizável/degenerado implica inconclusão. Fonte S01, protocolo P2-v1.0 congelado.

| Critério | Delta médio | IC bilateral descritivo | Limite unilateral | Regra | Atendido? |
|---|---:|---|---:|---|---|
| D04 gap | -0,021055556 | [-0,040158427; -0,001952684] | U=-0,005185354 | U < -0,05 | Não |
| D05 energia | -0,028305597 | [-0,098230816; 0,041619621] | U=0,029786573 | U < 0,01 | Não |
| D06-N novidade | -0,003111111 | [-0,010755511; 0,004533289] | L=-0,009461892 | L > -1/150 | Não |

IUT 0/3, C0 +14/30=+0,466667 cópia por população (não aumento observado não atendido), D07 atendido, D08 seis diagnósticos de estabilidade concordantes, D09 primário CAPAZ. A queda descritiva de gap 2,11 pontos percentuais não demonstrou a redução mínima de 5 pontos exigida. Falha da não inferioridade não prova inferioridade. Decisão prospectiva: manter A-S0. Nenhuma alegação de equivalência ou indistinguibilidade geral.

Custódia: [pacote final](https://drive.google.com/file/d/1x_lhFbo9v3W9QHE3i6BcjwJ8ptuVE5mY/view), SHA-256 `e05ce7b3d0d47aef3d19416ab14239d1ea84685be8e650322463c09126a47f88`; [recibo](https://drive.google.com/file/d/1pKHCPu2mN_DgwjpfUwDkaGC5muageNzt/view). 213 arquivos regulares, 180 arquivos journal, 60 sumários, 1.800 hashes de partição (30 partições distintas), 54 intervalos históricos conferidos sem refit. Ausência de predições individuais e vetores sintéticos originais no pacote final: inferência foi reconstruída de escores e tabelas, geometria/genealogia não recalculadas a partir dos vetores nesse parecer. Holdout reutilizado, inferência exploratória condicionada a um split. Transferência: comparações controladas, critérios conjuntos e margens justificadas prospectivamente; guardar predições, probabilidades, grupos e IDs, não adotar S0/S1 ou margens como padrão do Lung Nodule.

### 8.2. ACL4.2 — Composição probabilística e decisões condicionais

#### 8.2.1. Ficha E10: composição probabilística 2D

- Identidade: 26/11/2026, `430cc48e9a0abc1bdfe9c232dc0af23a1ead9666`, run 45758607146, PR #55; S08. Python 3.11.18, NumPy 2.4.6, SciPy 1.17.1, pandas 2.3.3, Matplotlib 3.11.2; ambiente histórico não transferido automaticamente.
- Motivação: isolar propriedades matemáticas inspiradas em NatGenAI antes de introduzir operadores na evolução. Pergunta: os momentos e as distribuições de mecanismos de composição correspondem a seus alvos analíticos, e qual fidelidade à mistura preservam?
- Cenários A e B: pais gaussianos independentes com covariâncias diagonais diag(0,09;1,44) e diag(1,44;0,09); médias (-1,-1)/(1,1) e (-3,-3)/(3,3). C: médias de A, covariâncias [[0,36;0,45],[0,45;1,44]] e [[1,44;-0,45],[-0,45;0,36]]. Seis mecanismos: mistura 50/50, aritmético, OB-Scan marginal KDE, produto full-cov, modOB, média geométrica normalizada. Seeds 601–603; 3 cenários ×6 braços×3 seeds=54 condições principais, 10.000 filhos/condição. 27 diagnósticos de parâmetros estimados +6 via pais, total 33 condições diagnósticas. 870.000 amostras, 540.000 principais e 330.000 diagnósticas. Sem Iris, mutação, clipping, fitness, evolução ou classificação.
- Unidades: cenário×seed×mecanismo, com pares/referência compartilhados onde previsto; três seeds por cenário, não 870 mil réplicas de um teste de eficácia. Descritivo; energia/cobertura subamostras de até 1.000, momentos em amostras completas.
- Gates: erros normalizados de média/covariância 0,05/0,08 nos alvos correspondentes do produto, modOB e média geométrica; 27/27 principais +6/6 via pais atendidos. Máximos 0,030366/0,036506. 16/27 diagnósticos estimados com erro de média contra alvo verdadeiro >0,05; não era gate de seleção. Não afirmar que todos os 87 testes eram gates de momentos.

Para gaussianas SPD, produto normalizado tem covariância S=(S_A^-1+S_B^-1)^-1 e média S(S_A^-1 m_A+S_B^-1 m_B). A média geométrica normalizada tem mesma média e covariância 2S. Sob independência parental e covariâncias diagonais, modOB com pesos de precisão por atributo coincide com produto. Em C, modOB média (-0,6;0,6) e covariância 0,288I; produto full-cov (-0,1;1,1), 0,1755I. O cancelamento dos termos cruzados em C resulta da simetria particular, não regra geral. Correção dos momentos em seus alvos não significa fidelidade à mistura.

| Mecanismo | Energia A | Energia B | Energia C |
|---|---:|---:|---:|
| Mistura | 0,05682 | 0,08398 | 0,08060 |
| Aritmético | 0,37544 | 0,96584 | 0,34014 |
| OB-Scan | 1,08748 | 2,26101 | 0,79184 |
| Produto | 1,13409 | 2,42600 | 0,95372 |
| modOB | 1,13630 | 2,42176 | 0,81754 |
| Média geométrica | 1,06715 | 2,38189 | 0,86247 |

Mistura tem a mesma lei da referência independente; sua vantagem é esperada nesse desenho. Em B, BC≈3,6584e-6 e 100% dos filhos produto/modOB/geométrica ficaram fora de ambas as elipses parentais de 95%; não equivale a densidade zero ou impossibilidade clínica. Média geométrica melhora energia/cobertura frente ao produto sem restaurar modos. E10 não implementa CAN/MTEC completos e não demonstra criatividade funcional ou benefício evolutivo. Decisão: prosseguir para teste empírico isolado E11, sem escolher candidato E12.

Custódia: [ZIP](https://drive.google.com/file/d/1HrPnXtjrncWPtJqwkfvMEnDX9krPTJH-/view), SHA-256 `e7269b39f4d87b35d6072a5e483369494c95ec71fb7ada70051b6a20bbd67485`; 40 hashes internos, 1.815 comparações históricas, 13 PNG inspecionados e 13 SVG estruturalmente válidos. Transferência: testar propriedades matemáticas, dependências, sobreposição e estabilidade de estimativas antes da aplicação a domínio misto. Não aplicar fórmulas gaussianas a códigos nominais ou ordinais sem representação fundamentada.

#### 8.2.2. Ficha E11: transferência tabular sem evolução

- Identidade: 26/11/2026, `cbcc4fb14d2d42797152beb5976d5594a02b1c61`, run 45813315083, PR #56; S09. Python 3.11.18, lock de 24 dependências. Motivação: examinar se a composição parcial melhora fidelidade em dados empíricos antes de integrar ao motor. Pergunta: IN-03/IN-04 satisfazem todos os critérios comparados ao aritmético?
- Desenho: dev Iris 120×4, split histórico 42, holdout excluído; scaler/limites dev. KMeans K=3, seed42, n_init10, grupos mínimos8; gaussianas diagonais MLE, piso variância 1e-6. Elegibilidade BC≥0,10 ou mesmo grupo; tentativa Bernoulli p=0,30, pares/alpha/máscaras compartilhados; fallback aritmético idêntico. Diagnóstico full-cov não é braço de geração. Cinco braços: aritmético, mistura diagonal, IN-03 modOB, IN-04 modOB+ruído independente de covariância produto diagonal, GMM full-cov BIC K=1..4. Ajustes compartilhados uma vez. Seeds610–619, 50 condições válidas, 150 filhos/condição=7.500. Clipping comum min/max dev, guardar bruto/reparado. Sem seleção, fitness, mutação, classificação ou evolução. Blocos de 10 seeds, descritivo, não inferência confirmatória; filhos não são réplicas independentes de um teste de método.

| Braço | Energia mediana | Energia média | Erro correlação médio | Cobertura média | Linhas reparadas/1500 |
|---|---:|---:|---:|---:|---:|
| Aritmético | 0,223129 | 0,229020 | 0,036417 | 0,280480 | 0 |
| Mistura | 0,158384 | 0,163371 | 0,051092 | 0,377881 | 114 |
| IN-03 | 0,228265 | 0,233298 | 0,033491 | 0,290105 | 0 |
| IN-04 | 0,229201 | 0,234109 | 0,040002 | 0,293566 | 8 |
| GMM | 0,135770 | 0,146006 | 0,034092 | 0,318963 | 101 |

C01 energia mediana ≤ aritmético: ambos falharam. C02 erro correlação médio ≤ aritmético+0,02; C03 quase cópias médias ≤ controle; C04 novidade média ≥ controle−1/150; C05 zero inválidos após reparo: ambos satisfeitos. Todos os braços 100% novidade geométrica e zero quase cópias; uma duplicata interna IN-03 (arredondamento 8 casas). GMM K=2 e mistura menores energias nas dez seeds, aritmético melhor cobertura média. IN-03/04 diferenças médias pareadas +0,004278/+0,005089; melhora em 1/10 e 3/10 seeds. Não equivale a teste de inferioridade.

Grupos31/40/49; 821 pares elegíveis e 444 tentativas (conjuntos que se intersectam), 245 composições efetivas/1.500 por candidato (16,33%), 1.255 fallbacks. BC G0/G2 diagonal 0,132692 e full 0,285320; diagnóstico de sensibilidade à dependência, não identificação causal. Mistura e GMM eram controles, não candidatos à integração. Decisão: nenhum elegível; E12 dispensado com autorização I6, A-S0 mantido. Não afrouxar C01, não trocar os candidatos pelo GMM depois de observar resultados.

Custódia: [ZIP](https://drive.google.com/file/d/1KCtLAunMSEqzP5OcOO8rCdPGxNhfeP5d/view), SHA-256 `05185b6f09fb89bd0a6a7c0a843ac0b2e5df0fcf629a6bb618b5e9889efc3359`; 35 hashes, 165.154 comparações numéricas históricas, 7 PNG inspecionados e 14 figuras estruturalmente válidas. Limitações: pequeno dev, split único, parâmetros compartilhados, composição parcial, sem holdout e sem efeitos de seleção. Transferência: isolar operador, taxa efetiva/fallback, qualidade pré/pós-reparo, critérios prospectivos. Não inferir fracasso dentro do NSGA-II nem transferir K=3, BC, p, ruído ou clipping sem justificativa.

#### 8.2.3. Registros de decisão, não de execução

| ID | Estado final | Justificativa documentada | Orçamento realizado | Destino sugerido |
|---|---|---|---|---|
| E09 | Adiado | Robustez multi-split, novos dados e custo rigoroso mais pertinentes à pesquisa definitiva | Não executado | F7, mediante protocolo próprio |
| E12 | Dispensado | Nenhum candidato E11 atendeu C01; condição de entrada não satisfeita | Zero pilotos/evoluções/ajustes E12 | Não reabrir por implicação; novos candidatos exigem evidência |
| E13 | Dispensado | RC8: DG-01 insuficientemente fundamentado; IN-01 exige diagnóstico de mutação e IN-02 é hipótese de alinhamento | Zero execuções | F4 somente mediante hipótese e diagnóstico próprios |

Fontes: S09, S10 (RC8), S11 (R1). Não atribuir hipótese rejeitada empiricamente a estudos não executados. Dispensa e adiamento são estados de governança distintos; nenhum estudo do roteiro ativo permaneceu sem decisão.

### 8.3. ACL4.3 — E14: comparação final

#### 8.3.1. Identidade, desenho e orçamento

26/11/2026, execução `5945f86c3022277da6c5a70c1982ca54720e5a95`, run 45881654415 tentativa1, PR #58 merge `211089fec54ad2a124214680036d905636b52e6e`; base v0.7.0. Protocolo E14 v1.0 SHA-256 `cc56ac3b38feebb00c5413c45129ebcfc543007f984a97ddd9add1e127fc0007`. S10, S12–S14.

Pergunta: como A-S0, Gaussiana multivariada e GMM se comparam em qualidade gerativa e dificuldade discriminativa sob condições comuns? Não hipótese confirmatória de superioridade/equivalência. A-S0 preservado prospectivamente, sem candidato de adoção. Iris 120/30, seed42, ajuste gerativo apenas dev; G0-A fixa; espécies só para split. Seeds110–119: 10 evoluções G100, 20 lotes estatísticos, 30 populações completas de150, 4.500 vetores finais. A-S0: 150 mil filhos transitórios, 451.500 avaliações de vetores, 2.010 chamadas evolutivas, não custos integrais equiparados. Gaussiana MLE ridge quando necessário; GMM full-cov K1..4, BIC, K2 escolhido, 4 fits e 40 inicializações internas; uma estimação Gaussiana e ajustes compartilhados. Baselines clipping comum aos limites dev; raw evolutivo não exposto. Treino 240/teste60, 10 repetições por população/avaliador, 600 principais; árvore primária, logística L2 complementar. Controles 96/24 dev-only, seeds310–319, 60 ajustes. 660/660 válidos. Unidade analítica 10 blocos de seed, condicional a split/G0/modelos compartilhados; bootstrap descritivo 2.000, sem IUT/p-values. Não equiparar orçamento computacional nem considerar os 660 ajustes independentes.

#### 8.3.2. Resultados gerativos

| Média por braço | A-S0 | Gaussiana | GMM |
|---|---:|---:|---:|
| Energia | 0,471703 | 0,267136 | 0,144657 |
| Wasserstein | 0,357696 | 0,190595 | 0,111386 |
| KS | 0,242208 | 0,151833 | 0,114458 |
| Erro correlação | 0,169525 | 0,045888 | 0,026339 |
| Real→sintético | 0,524677 | 0,425846 | 0,329489 |
| Sintético→real | 0,213212 | 0,594820 | 0,350491 |
| Fração acima q95 LOO | 0,060667 | 0,396667 | 0,074000 |
| Distância média entre pares | 1,731599 | 2,390352 | 2,454738 |
| Novidade geométrica | 0,942000 | 1,000000 | 1,000000 |
| Quase cópias/1500 | 87 | 0 | 0 |
| Não positivos/fora dos limites pós-reparo | 0/0 | 0/0 | 0/0 |

Energia A-S0−Gaussiana +0,204568 [0,106946;0,310445]; A-S0−GMM +0,327046 [0,230495;0,425149]; GMM−Gaussiana −0,122479 [−0,142927;−0,100998]. Intervalos bootstrap 95% descritivos. GMM tem menor energia, marginais, erro correlação e distância cobertura no painel; A-S0 mais próximo de reais individuais, mas menor dispersão e quase cópias. Baselines: 216/1500 e 84/1500 linhas reparadas, 79 e 1 não positivas no bruto. Raw evolutivo indisponível; comparação simétrica do custo/taxa de reparo não possível. Zero inválidos finais não comprova plausibilidade semântica ou privacidade.

#### 8.3.3. Discriminação

| Indicador | A-S0 | Gaussiana | GMM |
|---|---:|---:|---:|
| BA árvore | 0,774000 | 0,753000 | 0,772000 |
| Gap BA árvore | 0,274000 | 0,253000 | 0,272000 |
| AUC árvore | 0,785972 | 0,753000 | 0,772000 |
| Gap AUC árvore | 0,285972 | 0,253000 | 0,272000 |
| BA logística | 0,568000 | 0,494333 | 0,511333 |
| Gap BA logística | 0,073000 | 0,038000 | 0,018000 |
| AUC logística | 0,617322 | 0,493489 | 0,510700 |
| Gap AUC logística | 0,117322 | 0,040956 | 0,019056 |

| Avaliador | Contraste gap BA | Delta médio | IC bootstrap 95% descritivo |
|---|---|---:|---|
| Árvore | A-S0−Gaussiana | +0,021000 | [-0,013333;0,052508] |
| Árvore | A-S0−GMM | +0,002000 | [-0,030000;0,031671] |
| Árvore | GMM−Gaussiana | +0,019000 | [-0,006671;0,041833] |
| Logística | A-S0−Gaussiana | +0,035000 | [0,009667;0,059337] |
| Logística | A-S0−GMM | +0,055000 | [0,025329;0,082000] |
| Logística | GMM−Gaussiana | -0,020000 | [-0,037667;-0,003500] |

Controles E14 (não D09): negativos gaps absolutos das médias BA/AUC ≤0,15, positivo médias BA/AUC≥0,80, 30/30 válidos por avaliador, ambos operational_pass. Não igualar estes limiares à calibração H1/I1. Gap por braço é média dos gaps por população, não módulo da BA média global. Os contrastes primários incluem zero; isso não demonstra equivalência. Logística favorece baselines descritivamente; não resgata primário. Maior fidelidade não garantiu menor gap primário. Meta robusta não demonstrada.

#### 8.3.4. Custos, decisão e evidências

Tempo médio evolução/amostragem por população: A-S0 3,479311s, Gaussiana 0,000164s, GMM 0,000284s. Ajustes compartilhados 0,000171s/0,164349s; full 43,102391s. Ambiente Linux Python3.13.5, 2 CPUs lógicas, threads1; I5 não aferiu precisão dos tempos, sem pico memória comparável ou orçamento equalizado. Não inferir complexidade/escalabilidade universal.

[Full](https://drive.google.com/file/d/1ugav-AnT1CB2PFQq2oSGeKpG3lbOn8zd/view) SHA-256 `b435fbde855955d6ab7469dd9d152252e456046afb454cb915c05a9c85076398`; [preflight](https://drive.google.com/file/d/1y0w_xsZQLZUCSj3boWUdbjIgylMIz-IR/view) `43bce910a1f042ca0f799dc962fde442b24e9963dd70df98a8073dbc4cae4019`; [audit bundle](https://drive.google.com/file/d/1vCSo8TxP7SVoOYKGDnR3iDxODKuH71wl/view) `23b37e37e0d610486f70cb2cb3757316968e4c209e22789baca3a1b74f9b695f`. Auditoria histórica 209 hashes internos e 474.187 comparações, sem refit; I6 notebook leitura 21 células/8 código. Protocolo passou a exigir predições/probabilidades/IDs, avanço de rastreabilidade em relação aos AVs. Decisão I7 e R1: ciclo encerrado, A-S0 mantido por regra anterior ao resultado, não vitória. Sem validade externa, utilidade downstream, garantia de privacidade, equivalência, superioridade evolutiva global.

### 8.4. Contrastes entre estudos e achados ACL4 (IDs provisórios)

| Estudo | Questão e regime | Limite de comparação |
|---|---|---|
| E08 | 30 blocos, comparação fidelidade, sem discriminação equivalente | Restrições/reparo e condições de amostragem distintos de E14 |
| AV-01 | 30 pares históricos E07, variante S1 vs S0, IUT, árvore | Não é confronto com GMM; margem P2 não vale para E14 |
| E10 | 2D artificial, referência mistura, até 1000 pontos nas distâncias | Energia não comparável numericamente com Iris 4D |
| E11 | Dev 4D, cinco braços, mediana energia, sem seleção ou discriminação | Não demonstra resultado de geração evolutiva integrada |
| E14 | 10 blocos, três geradores completos, dois avaliadores, bootstrap descritivo | Não é teste confirmatório; split reutilizado e custo desigual |

E08 histórico: energia NSGA-II 0,428130, Gaussiana 0,263528, GMM 0,151316; E14 reproduz direção qualitativa do ranking em outro desenho. Não constitui replicação externa: mesmos dados, sementes diferentes, regimes de reparo distintos. E08 usa também ablação/equiparação de tamanho; não misturar subconjuntos com populações completas. E11 GMM menor energia mas aritmético melhor cobertura; E14 GMM melhor cobertura no painel específico. A-S0 de AV-01 e E14 não tem mesma série de seeds/partições. Não calcular tendência evolutiva a partir de energia entre E08/E11/E14.

- ACL4-A01: unidade de inferência difere da contagem de fits e amostras; não agregar 2.640 ajustes AVs/E14 como réplicas. 180+1.800+660=2.640 tentativas classificatórias válidas nesses estudos, não inclui H1/I1 nem ajustes generativos.
- ACL4-A02: capacidade AV-02 e operational_pass E14 são regras distintas, sem equivalência automática.
- ACL4-A03: predições individuais ausentes nos AVs; preservar ledger por exemplo na nova pesquisa.
- ACL4-A04: E10 demonstra consistência condicional, não benefício empírico ou evolutivo; E11 não avalia seleção.
- ACL4-A05: E12/E13 dispensados, E09 adiado: não são resultados negativos executados.
- ACL4-A06: fidelidade e dificuldade discriminativa divergem; comparadores estatísticos indispensáveis como referência candidata, não vencedores universais.
- ACL4-A07: reparos e custos não comparáveis simetricamente; separar bruto, reparado, taxa, custo, qualidade e regras de domínio.
- ACL4-A08: holdout reutilizado, ausência de validação externa e dependência dos blocos limitam generalização; resultado Iris não valida Lung Nodule.
- ACL4-A09: pareceres e contagens de auditoria históricas não equivalem à nova reprodução numérica; preservar fonte, data, commit de execução, recibo e autoridade de decisão.

### Referências S da ACL4

- S01 [P2-v1.0 congelado](https://github.com/fmfelipemartins/iris-ga-minimal/blob/7a2f83f87ce390753132c439170595c6c07053cc/docs/p2_protocolo_v1.md).
- S02 [AV-02 auditoria](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/relatorio_auditoria_av02.md), blob 42889255064e5721f87164b8bf7b89e57cda167c.
- S03 [AV-02 encerramento](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/p4_av02_encerramento.md).
- S04 [H1 auditoria](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/p2_d09_h1_auditoria.md).
- S05 [I1 auditoria](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/p2_d09_i1_auditoria.md).
- S06 [AV-01 auditoria](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/relatorio_auditoria_av01.md), blob 01883379684aaad128b0763d83d94348b9fa2e20.
- S07 [AV-01 encerramento](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/p3_av01_encerramento.md).
- S08 [E10](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/experimento_e10.md), blob af85450e05e1f8d37090135e8d3b9ecd84b1e47b.
- S09 [E11](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/experimento_e11.md), blob 42d4ec4536fe18c10f1356fe027fc02d3f3cb368.
- S10 [RC8](https://drive.google.com/file/d/1NGyslXyORbWZC59qiHjU1LZOvcZVfOi2/view).
- S11 [R1](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/release_v1_r1_encerramento.md), blob f1744f8e1a75690c3ae7499193c4732a41675d14.
- S12 [E14 protocolo](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/e14_protocolo_v1.md), blob c69d6512f502eb61c77d767743ec18101a5a1552.
- S13 [E14 síntese I6](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/e14_sintese_i6.md), blob 1c28fbb1e8542a4fc836687b03d199cf77d62186.
- S14 [E14 parecer I7](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/e14_encerramento_i7.md), blob 888f441407c4169d24c1c0a2f443b991dc44234e.
- S15 [E08 auditoria](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/relatorio_auditoria_e08.md), blob 5c4859a99311393fdac55bc0226570cdfa0c9c9f.
- S16 [Estudos experimentais consolidados](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/estudos_experimentais.md), blob d820d234a9d53706119d0da52505ffb448f9c892.
- S17 [Matriz histórica v0.7](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit#gid=1607102026), consultada na ACL2, não relida integralmente nesta ACL4.
- S18 [Contexto Lung Nodule](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md) e [decisões](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md), consultados na ACL3, não revalidados nesta intervenção.

## 9. Registro de origem e limites do recorte 0.1

- [docs/avaliacao_discriminativa_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/avaliacao_discriminativa_v04.md), [docs/arquitetura_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/arquitetura_v04.md), [docs/relatorio_regressao_historica_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_regressao_historica_v04.md).
- [Notebook científico](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/notebooks/resultados_cientificos_v04.ipynb) apresenta snapshot versionado, não reexecuta 150 evoluções.
- [Matriz histórica Iris v0.3](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit#gid=1467817284), referenciada pelo índice de 21/11; não foi reaberta nesta auditoria.
- Os artefatos RAR brutos de E05–E08 não foram acessados nesta elaboração; as cifras provêm dos relatórios auditados versionados. Não declarar auditoria independente nova. Preservar os arquivos e IDs históricos sem importar os valores como evidência do Lung Nodule.

### Fontes da complementação ACL

- [Revisão 0.1 preservada](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/legado/LEGADO_EXPERIMENTAL_IRIS_GA_MINIMAL.md).
- [Estudos experimentais v1.0.0](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/estudos_experimentais.md); [R1 — encerramento](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/release_v1_r1_encerramento.md); [RC8 — deliberação prospectiva](https://drive.google.com/file/d/1NGyslXyORbWZC59qiHjU1LZOvcZVfOi2/view).
- [Matriz histórica consolidada](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit#gid=1610002026); [Handoff R7.2](https://docs.google.com/spreadsheets/d/1mGeRYvh3yir2ho0cRyX-t_qaBVb9EYMhdM9NAvE56YY/edit).
- [Relatório da auditoria complementar](RELATORIO_AUDITORIA_COMPLEMENTAR_IRIS.md) — inventário de evidências de trabalho, método, ressalvas e portão de formalização.
- [Matriz de transferência 0.2 proposta](MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md); [roadmap 0.5 proposto](../governanca/ROADMAP_DO_PROJETO.md).

## Histórico de revisões

| Revisão | Escopo | Estado |
|---|---|---|
| 0.1 | Transferência original, recorte 384821c | Preservada no Git |
| 0.2 | Complementação ACL até v1.0.0 e NC13 | Minuta ACL8.1 revisada tecnicamente na ACL8.2; aceite pendente, não publicada |
