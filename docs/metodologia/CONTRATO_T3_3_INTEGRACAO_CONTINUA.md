# Contrato técnico candidato — T3.3: integração contínua R-GEO

**Lung Nodule GA · PPGCC/IFCE · revisão 0.1-candidate · 07/12/2026**  
**Estado:** MINUTA — não vigente; planejamento preliminar aceito pelo pesquisador, especificação detalhada sujeita a aceite próprio. Não autoriza implementação, publicação, execução ou merge.  
**Baseline:** PR #32 integrado, `5b6a935d68ae522e9a50a616d2ceb697f1c90fc7`. Árvore `2233db5fd8152d0dc2627c6025643768520a26cf` conforme recibo local e auditoria anterior.  
**Antecedente:** T3.2/CT3.2-01–10 encerradas no escopo tecnológico artificial; [LNG-EVT0093](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A96:L96). 659 testes distintos na CI histórica; nenhuma execução nesta elaboração.  
**Documento associado:** [Plano T3.3](PLANO_T3_3_INTEGRACAO_CONTINUA.md).

## 1. Objeto e fronteiras

Integrar seleção artificial de treino validada → adaptador T3.2 → transformação única → NSGA-II contínuo e quatro comparadores → populações completas → avaliação separada. R-GEO é candidato de engenharia com ordem fixa: Nodule Diameter, Nodule Surface Area, Nodule Volume. Os demais oito campos excluídos pelo contrato T3.2 não entram nos genes. Preservar multiplicidade, ordem e valores de referência, sem deduplicação, consenso, arredondamento, imputação ou seleção de subconjunto. O peso uniforme por anotação é apenas a convenção operacional existente, não independência ou estimando científico aprovado.

Todo teste usa fixtures inventadas, sem calibração por dados ou estatísticas clínicas. Não criar CLI/notebook de entrada real, ler LNG-D001, materializar reserva real, executar sensibilidade A+C real, ativar contratos B4–B8 ou alterar status acadêmico. P001–P009 aguardam ratificação; P010 retirada apenas como portão interno autônomo; obrigações aplicáveis, PP01–PP10/DC013 e portão real preservados. Unidades geométricas e alinhamento semântico continuam não confirmados. A plausibilidade testada é estritamente estrutural em domínio inventado. Não alegar anonimização, independência, superioridade ou indistinguibilidade geral.

## 2. Auditoria de compatibilidade (fatos da baseline)

| Fonte canônica | Restrição existente | Consequência |
|---|---|---|
| `integration.py` | `prepare_reference` valida view/receipt de treino, devolve `TrainingReference` e `ReferenceEvidence` separados; `fit_transform` usa mediana/IQR e inversa | Reutilizar; não transportar evidência ao motor; não mudar contrato T3.2 |
| `evolution.py:25–96, 159–272` | vetor 3D, `in_domain` fixo [-4,4], ajuste próprio, referência 5–4096, `Config` limita população, gerações, k e propostas; `Proposal` e `Result` históricos | Exige fronteira nova parametrizada; preservar API, aritmética e replay A3 |
| `artificial.py:24–99` | W1, energia V, Spearman, métricas e amostragens históricas; `describe` usa domínio A3 | Reutilizar primitivas; novo descritor com domínio explícito e orçamento |
| `artificial_baselines.py:13–78,107–118` | Gaussiana e GMM validam entrada por `in_domain`; `sample` recebe validador, mas não distingue coordenadas | Separar ajuste em z e validação após inversa; conservar os caminhos históricos e o condicional M5 |
| `artificial_fidelity.py:55–81`, `artificial_niches.py:84–105` | kNN fracionário, BA/AUC, logística quadrática com transformação de entrada | Reutilizar regras de avaliação, sem ajuste de escala em avaliação e sem realimentação |

## 3. Decisões tecnológicas candidatas

| ID | Escolha de trabalho proposta | Alternativa / limite |
|---|---|---|
| DT3.3-01 | Domínio retangular bruto explícito, finito, fechado, três pares com inferior estritamente menor que superior | Não inferir limites de min/max do treino nem do domínio histórico A3. Restrições interatributos e domínio clínico ficam para protocolo próprio |
| DT3.3-02 | `fit_transform` de T3.2 é o único proprietário do ajuste; contexto congela a transformação e a referência em z | Não chamar `evolve` histórico sobre referência já escalonada; não usar `fit_scale` no caminho novo |
| DT3.3-03 | Núcleo Pareto e variação contínua reutilizados, novo caminho R-GEO explícito e isolado, sem alterar contratos históricos | Refatoração ampla ou mudança do comportamento de A3/M5 exige autorização separada |
| DT3.3-04 | Dois custos em minimização, suporte médio kNN e negativo da menor distância; NSGA-II puro inicialmente | Não integrar Energy Swap, nichos, discriminador, energia populacional ou novos operadores ao fitness |
| DT3.3-05 | Limites independentes de cardinalidade, propostas, distâncias, trabalho de avaliação e ajuste; preflight conservador, rejeição sem truncamento | Sem promessa de tempo/memória absoluta ou capacidade real; otimizações e benchmark sistemático T3.5 |
| DT3.3-06 | Baselines empírico/marginal copiam valores brutos; Gaussiana/GMM ajustam e sorteiam em z, invertem e validam bruto | Não fazer round-trip desnecessário de cópias exatas; regularização em z não equivale numericamente à A3 em bruto |
| DT3.3-07 | Avaliadores externos kNN e logística quadrática, treino/teste artificiais separados e controles analíticos | Não fixar meta de BA/AUC para geradores; não confundir controles com evidência clínica |

DT3.3-06/07 explicitam escolhas derivadas do planejamento aprovado; não são novos registros DC. Todos os parâmetros desta minuta são candidatos, inclusive os que reaproveitam valores históricos.

## 4. Interface e responsabilidades (nomes candidatos, não implementados)

| Objeto / assinatura conceitual | Contrato |
|---|---|
| `GeoDomain(lower, upper)` | Três limites inferiores e superiores, tuplas finitas, em bruto; `contains(row)` verifica tipos, forma, finitude e inclusão; sem coerção/clipping |
| `GeoBudget(...)` | Limites de referência, população, propostas, distâncias, ajuste paramétrico, avaliação, amostragem; valida inteiros estritos e máximos da seção 8 |
| `GeoConfig(population, generations, seed, k, crossover, mutation, sigma)` | Configuração explícita, congelada, sem defaults científicos; valida compatibilidade com orçamento |
| `prepare_geo(view, receipt, schema, representation, *, domain, budget)` | Chama `prepare_reference(..., "R-GEO")`; retorna contexto de treino e evidência T3.2 separada. Confere forma, cardinalidade e domínio bruto antes do ajuste; fit único e round-trip; sem I/O |
| `GeoTrainingContext` | `TrainingReference`, domínio, transformação T3.2 congelada, referência z ordenada e orçamento de preparação; sem `ReferenceEvidence`, IDs ou partição integral; `repr=False` |
| `evolve_geo(context, config)` | Produz `GeoEvolutionResult` com toda a genealogia, população final e contadores; sem avaliação discriminativa ou persistência automática |
| `fit_geo_baselines(context)` | Ajusta Gaussiana/GMM uma vez por contexto; empírico e marginal não exigem ajuste paramétrico; falha controlada se qualquer modelo inválido |
| `sample_geo(context, model, *, size, seed, budget)` | População completa de tamanho solicitado, contadores e tempo; modelo deve estar associado ao contexto de ajuste; sem substituição de falhas por outro método |
| `describe_geo(context, population, *, comparison=None, budget)` | Métricas completas; referência de comparação artificial opcional fornecida explicitamente; novidade e cópias sempre relativas ao treino; transformação congelada |
| `evaluate_geo(context, reference_train, generated_train, reference_test, generated_test, *, budget)` | Avaliação discriminativa externa; entradas artificiais explícitas e separadas; não recebe partição integral, não chama evolução e não devolve sinais ao motor |

Módulo candidato principal `lung_nodule_ga/geo_integration.py`; avaliação em `lung_nodule_ga/geo_evaluation.py`. Nomes, classes e funções não existem por força desta minuta. O contexto deve ser construído pelo caminho validado, sem aceitar matriz arbitrária como entrada da API pública de preparação. Validar invariantes novamente nas fronteiras de consumo, inclusive tipo/spec, formato, compatibilidade e finitude dos parâmetros, relação raw/z, domínio e orçamento; não refazer ajuste. Vincular modelos ao contexto por referência/estrutura imutável, não por hash global usado como RNG. Não presumir que dataclass congelada, hash, token ou flag autentique origem artificial. A custódia e a execução exclusivamente por harness artificial são condições externas. Se necessário expor helpers internos, não apresentá-los como API de entrada real. Erros fixos candidatos `GEO-E001` entrada/recorte; `002` domínio; `003` transformação; `004` orçamento; `005` ajuste; `006` amostragem; `007` avaliação; `008` integridade/genealogia. Sem valores, localizadores, caminhos ou hashes nas mensagens e sem encadear conteúdo externo; sem saída parcial de sucesso. Sem imprimir genótipos em repr/log padrão.

## 5. Transformação, domínio e operadores

Para eixo j, centro c_j = mediana, largura w_j = IQR tipo 7, substituída por 1 se zero e sinalizada. z_j=(x_j-c_j)/w_j; inversa x_j=z_j*w_j+c_j. Tolerâncias de round-trip de T3.2: rel_tol=abs_tol=1e-12, em dados artificiais representáveis; rejeitar overflow/perda excessiva. Não confundir IQR zero com constante: não fixar coluna automaticamente; domínio candidato poderá permitir variabilidade em coluna constante, a ser diagnosticada. Nenhuma transformação logarítmica, conversão de unidade ou ajuste por validação. Emissão validada no espaço bruto; candidato inverso fora do intervalo é rejeitado, não arredondado para dentro. A referência inteira deve ser admissível no domínio escolhido; caso contrário abortar antes de evoluir. Avaliadores podem receber controle artificial deliberadamente fora do domínio, com papel explícito, sem tratá-lo como saída gerativa válida.

Evolução: preservar genes brutos no ledger e usar z para custos/variação. Pré-calcular z da referência uma vez. G0 reamostra linhas brutas com reposição, preserva o índice posicional interno e duplicatas. Torneio binário por rank/crowding/ID; cruzamento aritmético convexo em z com alfa único, mutação gaussiana por gene em z; se operação deixa pai bruto inalterado, manter a linha original conforme semântica histórica, evitando round-trip de cópia. Inverter propostas alteradas; avaliar apenas válidas. Finitude/overflow numérico não é violação de domínio ordinária: interromper execução com erro controlado; rejeição de domínio finita conta como proposta, sem retry. Selecionar N sobreviventes de pais + filhos válidos; se todos os filhos rejeitados, preservar pais. Sem seleção customizada nesta etapa.

Para cada proposta admissível, calcular distâncias euclidianas em z à referência inteira (incluindo repetidos). Custos minimizados: f1 = média das k menores distâncias; f2 = −menor distância. G0 pode ter f2=0. Não excluir auto-coincidência nem vizinhos repetidos: referência é suporte empírico, não conjunto de pontos únicos. Não interpretar custos como probabilidade de densidade, privacidade ou plausibilidade clínica. Em empate, preservar regra de ordenação/desempate do núcleo histórico. Não alterar a matemática do núcleo Pareto para obter desempenho.

Ledger mínimo: ID sequencial, geração, genes brutos, custos ou ausência, pais, fonte posicional de G0, alfa, máscara, igualdade com primeiro pai, código de rejeição; histórico dos IDs sobreviventes, configuração, parâmetros congelados e contadores. Para G0, fonte e ausência de pais; descendentes referenciam apenas pais sobreviventes da geração anterior. Exigir P=N(G+1) propostas se sucesso; `avaliadas+rejeitadas=P`, rejeições sem custo, população final N, G+1 estados e IDs únicos por geração; contadores calculados do ledger. Evidência protegida resolve G0 para localizadores em custódia, não é parte do motor. Resultados novos com `repr=False`; reutilização de objetos internos históricos exige contenção explícita de repr/log. Não alterar `Proposal`/`Result` históricos.

## 6. Baselines contínuos

| Método (rótulo, não ID oficial) | Ajuste e emissão |
|---|---|
| empirical | Reamostra linhas brutas uniformemente com reposição, exatamente; coincidência empírica = 1, novidade 0 para distância definida; preserva multiplicidade |
| independent_marginals | Reamostra cada coordenada bruta da coluna correspondente, independentemente, com reposição; não pressupõe conservação conjunta; domínio retangular garante admissibilidade |
| gaussian | Ajustar média e covariância ML completa em z + ridge 0,01 I; fatoração Cholesky; gerar em z, inverter e testar domínio bruto |
| gmm_diagonal | Três componentes diagonais em z; ordenar lexicograficamente pela primeira coordenada e desempates, separar tercis por índices; 50 atualizações EM e diagnóstico final; piso de variância 0,01; massa <1e-8 interrompe (inclusive verificar estado final); log-sum-exp; verificar finitude, pesos positivos e normalização; não certificar convergência |

Ridge e piso são unidades escalonadas de engenharia, não estimativas clínicas. Emissão paramétrica é distribuição condicionada à aceitação no domínio, não Gaussiana/GMM irrestrita. Mesmo tamanho de saída N e mesmo contexto que NSGA-II; RNG privado por método e papel, sem compartilhar estado com evolução. Limite de tentativas explícito, uma tentativa por sorteio; não devolver população incompleta, repetir automaticamente com outra seed, relaxar domínio, trocar número de componentes, nem imputar falha. Registrar ajuste, tentativas, aceitas, rejeitadas, tempo e trajetória EM em evidência artificial protegida; sem `asdict` de contexto completo em logs. Comparar custo, não alegar equivalência de orçamento entre métodos.

## 7. Avaliação externa

Qualidade em toda a população final, sem escolher subconjunto: W1 por eixo em z e média dos três; energia V em z (2 média cruzada − médias internas, diagonais incluídas); três correlações Spearman em bruto (constante → indefinida/null, não zero); mediana e média da menor distância ao treino em z; distância reversa média treino→gerados; taxa de coincidência numérica exata em bruto; número/fração de genótipos únicos e quantis por eixo em z; violações de domínio bruto; custo tecnológico. Reportar fidelidade também frente à referência artificial de teste, identificando qual conjunto foi comparado. Não recalibrar transformação. Energia negativa de arredondamento: preservar e sinalizar com regra histórica (menor que −1e-12 × max(1, termos) é erro); nenhuma raiz ou clipping. Todos os denominadores explícitos; sem comparação de energia entre recortes.

Discriminação: referência artificial classe 0, gerado classe 1, conjuntos de treino/teste externos distintos, classes balanceadas por desenho de teste. kNN k=5, distância euclidiana em z, voto fracionário nos empates de fronteira, classificação positiva em escore ≥0,5; AUC por pares com meio crédito a empates. Logística quadrática: intercepto, 3 termos lineares, 3 quadrados, 3 interações, inicialização zero, 400 passos gradiente batch, taxa 0,03, L2=0,01 exceto intercepto, sigmoide estável; escore ≥0,5 positivo. Regras herdadas de A3 para teste de interface; não garantir convergência. Computar BA, AUC, sensibilidade e especificidade. Nenhum ajuste pelo conjunto de teste, seleção por BA, treino sobre a reserva ou chamada de avaliação dentro da evolução. Modelos gerativos partilham a mesma referência de ajuste; duas seeds de geração não garantem independência da fonte nem ausência de cópias. Controle negativo de mesma lei artificial; positivo com deslocamento pré-especificado; apenas testes analíticos conhecidos têm limiar exato de aceitação. Sem exigência de BA/AUC próxima a 0,5 para o gerador.

## 8. Orçamento candidato e preflight

Limites máximos de engenharia propostos (não medidas de capacidade ou escolhas para o dataset real). Configuração explícita pode ser mais restritiva, nunca exceder os tetos sem nova revisão. `m`=linhas de referência, `N`=população, `G`=gerações, `P`=propostas previstas. Inteiros estritos (bool rejeitado), sem parâmetros ilimitados.

| Recurso | Teto / regra |
|---|---|
| Referência R-GEO comum | 6 ≤ m ≤ 8192; mínimo 6 permite GMM; `1 ≤ k ≤ min(m,4096)` |
| População / gerações | 2 ≤ N ≤ 256; 0 ≤ G ≤ 1000 |
| Seed / operadores | 0 ≤ seed ≤ 2^64−1; crossover e mutação em [0,1]; sigma finito ≥0; sem defaults científicos |
| Propostas evolutivas | P=N(G+1) ≤ 100000 |
| Distâncias para fitness | D_gen=P*m ≤ 10000000 por evolução (pior caso, rejeitadas não calculam custo); registrar efetivas `avaliadas*m` |
| Ordenação Pareto | Limite conservador `G*[C(N,2)+C(2N,2)] ≤ 20000000` de pares de dominância para ranking/seleção; não equivale ao custo total de ordenação/crowding |
| Amostragem paramétrica | N ≤ tentativas máximas ≤ 6400 por método/população; empírico/marginal exatamente N sorteios de linhas/tuplas |
| Ajuste GMM | 3 componentes × 51 E-steps × m ≤ 1253376 avaliações componente-linha; 50 M-steps; sem guardar matriz histórica de responsabilidades |
| Avaliação de qualidade | Para cada comparação de tamanho r contra N: `r² + N² + r*N` distâncias energia V; novidade+cobertura ao treino `2*m*N` adicionais por relatório que as calcula. Somar comparações e diagnósticos efetivamente planejados; ≤10000000 distâncias por relatório de qualidade |
| Avaliação kNN | Se a,b são tamanhos totais de treino e teste discriminativos, `a*b ≤ 1000000` distâncias |
| Logística | `400*a*10 ≤ 2000000` contribuições de gradiente; prever também construção de features e predição |
| AUC | `n_0*n_1 ≤ 1000000` comparações de pares por avaliador |

Os tetos não são cumulativos automaticamente: harness registra orçamento agregado de todas as chamadas, incluindo replays, controles e relatórios, e limita o número de execuções planejadas. Preflight de cada chamada antes de ajuste/amostragem/evolução/avaliação pertinente; não materializar matrizes completas de distâncias nem truncar referência para caber. Verificar contadores efetivos e abortar se plano/execução excederem contrato. O preflight é uma estimativa de operações dominantes, não certificado de complexidade ou segurança de recurso; ordenações, validação, transformações e alocações também custam. A energia com m=8192 excede 10 milhões mesmo para N pequeno: aceitar geração sob orçamento não implica aceitar avaliação. Reportar como operação não autorizada por orçamento, sem substituir silenciosamente a energia por amostra. T3.5 tratará escalabilidade sistemática.

## 9. Critérios candidatos CT3.3

| ID | Evidência de aceite necessária |
|---|---|
| CT3.3-01 | Diff conforme escopo autorizado, fixtures inventadas e arquivos históricos protegidos; sem CSV real ou pipeline real |
| CT3.3-02 | View/receipt validados por T3.2, recorte R-GEO explícito, 3 genes ordenados, multiplicidade e separação de evidência preservadas |
| CT3.3-03 | Domínio bruto explícito testado nas fronteiras, rejeição sem clipping/retry evolutivo e sem inferência clínica |
| CT3.3-04 | Ajuste único instrumentado, round-trip e IQR zero verificados, referência z reutilizada e cópias brutas preservadas |
| CT3.3-05 | NSGA-II puro integrado, custos analíticos, elitismo e população completa, sem seleção customizada |
| CT3.3-06 | Ledger completo, relações genealógicas e contadores P/avaliações/rejeições consistentes; RNG isolado/replay na mesma plataforma |
| CT3.3-07 | Quatro baselines integrados, domínio após inversa, regularização declarada, populações completas ou falha explícita |
| CT3.3-08 | Métricas e dois discriminadores externos, controles conhecidos, partições artificiais independentes por desenho, sem realimentação |
| CT3.3-09 | Preflight e limites, testes negativos, isolamento, ausência de exposição e de truncamento, nenhum resultado parcial apresentado como sucesso |
| CT3.3-10 | Comportamento histórico A3/M5 e T3.2 preservado; APIs, protocolo e replays históricos verificados, regressão sem supressão de casos |
| CT3.3-11 | CI integral no SHA candidato em Windows e Ubuntu; contagens, tempos, resultados e limitações auditados; não presumir equivalência numérica por CI verde |
| CT3.3-12 | Aceite expresso do pesquisador no escopo artificial; merge autorizado e reconciliação administrativa em etapa própria |

Critérios exclusivos de engenharia; não substituem CB4-19/20…CB8-19/20, decisões científicas ou portão real. O plano associado mapeia famílias de testes e evidências. Nenhum critério foi executado/aceito nesta minuta.

## 10. Escopo de arquivos e rastreabilidade

Candidatos novos: `docs/metodologia/CONTRATO_T3_3_INTEGRACAO_CONTINUA.md`, `docs/metodologia/PLANO_T3_3_INTEGRACAO_CONTINUA.md`, `lung_nodule_ga/geo_integration.py`, `lung_nodule_ga/geo_evaluation.py`, `tests/test_geo_integration.py`, `tests/test_geo_evaluation.py`. Para evitar duplicar algoritmos, admitir **somente após aceite desta especificação e autorização de implementação** uma extração interna mínima em `artificial_baselines.py` para ajuste numérico desacoplado do domínio A3: wrappers históricos com validação e ordem de operações preservadas; helpers privados para ajuste em z com checagens finitas no novo caminho. Não modificar `evolution.py` inicialmente: reutilizar Pareto, seleção e variação por interface compatível ou helper novo limitado à orquestração; se alteração histórica for necessária, interromper e pedir ampliação justificada antes de editar. Não duplicar matemática de frentes/crowding, Cholesky ou EM. `integration.py`, schema, representação, protocolos, lockfile, workflow, notebooks e testes históricos protegidos. Se contrato exigir outros caminhos, registrar proposta de escopo e obter aprovação. Nenhuma alteração em main nesta intervenção.

### Referências canônicas fixadas na baseline

- [Contrato T3.2](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5b6a935d68ae522e9a50a616d2ceb697f1c90fc7/docs/metodologia/CONTRATO_T3_2_ADAPTADOR_TIPADO.md) — blob `8acb0c9d676b814150a750985d6574026a411155`.
- [Plano T3.2](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5b6a935d68ae522e9a50a616d2ceb697f1c90fc7/docs/metodologia/PLANO_T3_2_ADAPTADOR_TIPADO.md) — `1ad8bbe9315cca0a203df2c2bd5c4f7fcbb7d6c6`.
- `lung_nodule_ga/integration.py` — `97cd8a4a2be4b04e830b76eab3393944939823cf`; `evolution.py` — `83f95ea7282b83fd70e64cbe112f2e210b2fa2ef`.
- `artificial.py` — `b6c53dfbea625764dad0a2706570ad78ac06de54`; `artificial_baselines.py` — `8c74e9682eecbaf68f459f0a52897209e987e80c`; `artificial_fidelity.py` — `e7e944ec73552a1ae2e782e2dc78e86992637c52`; `artificial_niches.py` — `fc7c7f36bef355677d61f16f9ac7235059f04576`.
- `tests/test_evolution.py` — `569317b129fcda2dfb9bbaf78fdce159aa25dd85`; `tests/test_integration.py` — `416b858f9ef3b91cc54733e29928c67e4afc2f39`.
- [Plano de transição](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5b6a935d68ae522e9a50a616d2ceb697f1c90fc7/docs/metodologia/PLANO_TRANSICAO_DADOS_REAIS.md) — `147de0f05adff232ca46f4b4caf012745e11f93e`.
- [CI histórica PR32](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47802795726); [PR32](https://github.com/fmfelipemartins/lung-nodule-ga/pull/32).

Revisão documental apenas: nenhum código, teste, experimento, processamento de dados, publicação ou atualização da matriz ocorreu nesta elaboração.
