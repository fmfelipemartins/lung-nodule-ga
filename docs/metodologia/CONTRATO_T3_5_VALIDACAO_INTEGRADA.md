# Contrato técnico candidato — T3.5: validação integrada

**Lung Nodule GA · PPGCC/IFCE · revisão 0.1-candidate · 07/12/2026**  
**Estado:** MINUTA — não vigente. Planejamento preliminar aprovado pelo pesquisador; especificação detalhada sujeita a aceite. Não autoriza implementação, publicação, CI, merge, release ou uso real.  
**Baseline:** PR #34 integrado, `ddc5cec7ad6d3e43df0317c384f60f5c8c941cf8`; árvore `470280dc7b44629397f9f1aefd50a708485b1680`; 93 blobs, 900 casos distintos validados por plataforma na CI nº 34.  
**Antecedente:** [LNG-EVT0097](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A100:L100), T3.4 encerrada, T3 4/5.  
**Documento associado:** [Plano T3.5](PLANO_T3_5_VALIDACAO_INTEGRADA.md).

## 1. Objeto e fronteiras

Validar transversalmente a cadeia artificial Fundação → seleção de treino e recibo → adaptador T3.2 → contextos R-GEO/R-SEM/R-MIX → NSGA-II e baselines existentes → avaliação externa → evidências e persistência explícita. Demonstrar compatibilidade, orçamento, escalabilidade observada, isolamento, reprodutibilidade e rastreabilidade; identificar limitações remanescentes para T2/T4. Não introduzir operador, objetivo, método gerativo ou avaliador científico novo. Não selecionar parâmetros pelo desempenho observado.

A unidade é a posição de anotação, preservando ordem e multiplicidade; não deduplicar nem presumir independência. R-GEO: três contínuos (diâmetro, área, volume); R-SEM: seis ordinais (subtlety, sphericity, margin, lobulation, spiculation, texture) e dois nominais (internal structure, calcification); R-MIX: concatenação ordenada GEO+SEM. Os oito campos excluídos por T3.2 permanecem fora dos genes. Não atribuir unidades físicas, significado clínico ou diagnóstico à fixture. Código 5 desconhecido de Internal Structure preservado na fonte, sem emissão gerativa SEM/MIX na ausência de decisão específica; R-GEO não é invalidado automaticamente por campo não projetado. Nenhuma alteração nas representações, schema, flags semânticas ou contratos reais.

Fixtures inteiramente inventadas; nenhum acesso a LNG-D001, estatísticas clínicas, partições reais, EDA protegida, snapshot real ou holdout. Não aceitar CSV, path de entrada, CurationResult/SplitResult integral nem callback arbitrário pela API pública de execução. O harness de teste pode produzir a origem artificial em temporário e chamar a Fundação; o motor recebe apenas seleção de treino validada, conforme T3.2. Não criar CLI ou notebook de execução real, novo release, mudança de dependências, processamento A+C real ou persistência automática de populações. `semantic_alignment_confirmed=false`, `geometry_units_confirmed=false`, `access_control_enforced=false` e ausência de autorização real não mudam por resultado de teste. Origem artificial é condição operacional do harness, não inferível de hash/flag/tipo.

P001–P009 deliberadas pelo pesquisador, validação acadêmica pendente; P010 dispensada somente como portão interno autônomo. PP01–PP10/DC013, condições de uso, custódia e exigências institucionais aplicáveis permanecem. T3.5 não encerra CB4-19/20 a CB8-19/20, não congela split real, não ativa revisão contratual e não autoriza T5/T6.

## 2. Auditoria de compatibilidade da baseline

| Fonte existente | Fato confirmado | Tratamento candidato |
|---|---|---|
| `integration.py` | `prepare_reference` recebe seleção/recibo, retorna `TrainingReference` e `ReferenceEvidence`; `fit_transform` usa mediana/IQR | Separar evidência, manter ordem, ajustar somente treino, uma vez por contexto |
| `geo_integration.py` | `prepare_geo`, `evolve_geo`, `fit_geo_baselines`, `sample_geo`; orçamento GEO próprio; `_raw` valida sob teto do contexto | Fachada faz preflight efetivo antes da chamada; não altera núcleo |
| `typed_integration.py` | `prepare_typed`, `evolve_typed`, `fit_typed_baselines`, `sample_typed`; embedding e orçamento próprios | Despacho por recorte, preservar tipos/operadores e dimensões 16/19 |
| `geo_evaluation.py:104–124` | Recusa dois pares de alias (mesma classe entre papéis); aceita positivo explicitamente fora do domínio; escala z | Exigir todos os seis pares distintos na fachada, manter exceção apenas no positivo GEO |
| `typed_evaluation.py:145–163` | Recusa todos os seis pares de alias; orçamento obrigatório antes da revalidação; controle positivo admissível | Conservar garantia, sem transferir geometria z para embedding tipado |
| `artificial_robustness.py:87–121` | F7 cria diretório exclusivo, hashes e marcador COMPLETED/FAILED; valida manifesto | Reusar conceito, não chamar `save_study` (executa protocolo F7 próprio); restringir novo esquema e inventário |
| `split.py` | Recibo/seleção validam consistência local; não autenticam origem nem impõem ACL | Validar vínculos, separar custódia e explicitar limite |

## 3. Decisões tecnológicas candidatas DT3.5-01–06

| ID | Especificação de trabalho | Alternativa/limitação |
|---|---|---|
| DT3.5-01 | Fachada mínima de despacho e orquestração, 13 combinações recorte/método; entradas e saídas explícitas, configurações congeladas | Sem superclasse genérica de gerador, sem unificar espaços de métricas |
| DT3.5-02 | Harmonizar preflight, aliases e sanitização na nova fronteira; preservar diferenças históricas dos controles | Não declarar correção das APIs diretas antigas. Alteração histórica exige ampliação autorizada |
| DT3.5-03 | Medir escala por matriz esparsa, com orçamento por chamada e agregado; testar recusas sem trabalho oneroso | Sem promessa de capacidade real, sem aumentar teto, sem aproximação/subamostragem silenciosa |
| DT3.5-04 | P0/Pk artificiais, âncora fixa, permutações independentes dentro de registro lógico, mapa reversível | Sem inferência de correspondência clínica; política científica final e blocos de atributos em T4 |
| DT3.5-05 | Persistência explícita apenas de agregados aprovados em temporário, escrita exclusiva e verificação posterior | Sem publicação de linhas/ledger bruto; hashes não são assinatura, ACL ou prova de origem |
| DT3.5-06 | Regressão histórica + replay + evidência sanitizada comparada campo a campo, relatório de prontidão | Sem meta de superioridade/BA/AUC; não alterar tolerâncias após observar resultados |

## 4. Interface proposta (não implementada)

Nomes e assinaturas conceituais abaixo são candidatos, não APIs já disponíveis. Usar dataclasses congeladas, tuplas imutáveis, type hints e repr protegido em objetos sensíveis. Um módulo de orquestração, um de pareamento e um de persistência são suficientes inicialmente.

| Interface | Entrada e resultado / responsabilidade |
|---|---|
| `IntegratedPlan` | Recorte explícito, métodos ordenados, seeds base e derivadas por papel, `GeoConfig`/`TypedConfig` ou respectivos parâmetros, orçamento por chamada e agregado, fixture e cenário; sem valores-padrão científicos |
| `IntegratedBudget` | Tetos inteiros estritos por operação e por estudo; restrições específicas do recorte; sem `None` implícito, bool ou infinito |
| `IntegratedContext` | Contexto GEO ou tipado imutável e identificação de recorte; vínculo de evidência retornado separadamente; não contém origem integral, paths ou partição externa |
| `prepare_integrated(view, receipt, schema, representation, *, recorte, domain, budget)` | Preflight de tipo/partição/cardinalidade antes de inspeção; despacha `prepare_geo` ou `prepare_typed`; retorna contexto e evidência separados |
| `fit_integrated(context, *, budget)` | Ajusta conjunto de baselines canônicos uma vez por contexto/escopo; vínculo obrigatório; não refaz escala |
| `generate_integrated(context, method, *, config, model, budget)` | NSGA-II ou baseline já ajustado; parâmetros compatíveis e RNG privado; população completa, resultado e contadores; sem avaliação, I/O ou callback |
| `describe_integrated(context, population, *, comparison, budget)` | Valida entrada explícita e chama descritor do recorte; conserva métricas e significado, não converte escalas entre recortes |
| `evaluate_integrated(context, reference_train, generated_train, reference_test, generated_test, *, control, budget)` | Valida quatro papéis, cardinalidade, orçamento e regra de domínio; despacha avaliadores existentes; nenhuma realimentação |
| `run_integrated(...)` | Executa plano finito com referência de treino validada e conjuntos externos artificiais explicitamente construídos pelo harness; valida toda a agenda antes das operações onerosas; resultado completo em memória, sem persistir automaticamente |
| `plan_pairing(records, *, scenario, anchor, seed, fields)` / `apply_pairing` / `invert_pairing` | Apenas registros lógicos fictícios do harness; valida listas e grupos; mapa e resultado derivados separados, reversíveis, sem materializar holdout |
| `persist_integrated(report, directory, *, source_commit)` / `verify_integrated(directory)` | Recebe somente relatório de agregados validado; destino novo em raiz temporária controlada; escreve/verifica inventário fechado; retorna recibo sem dados individuais |

A implementação poderá escolher nomes internos mais claros sem mudar os requisitos; mudanças de interface pública, escopo ou matemática exigem nova deliberação. A seleção de método é enumeração fechada, não importação dinâmica. O plano de execução não recebe código executável. Geração retorna dados brutos em memória e ledger original quando aplicável; relatório publicado recebe apenas agregados allowlisted. Evidência de referência não entra no motor, RNG ou fitness. Uma origem integral permanece restrita ao harness, não à fachada. O papel externo de discriminação é explícito e não é materialização de partição real.

### 4.1. Métodos e semântica preservados

| Recorte | Métodos em ordem |
|---|---|
| R-GEO | nsga2, empirical, independent_marginals, gaussian, gmm_diagonal |
| R-SEM | nsga2, empirical, independent_marginals, joint_discrete |
| R-MIX | nsga2, empirical, independent_marginals, conditional_gaussian |

Preservar z robusto GEO, embedding por gene SEM/MIX, tipos estritos e domínio bruto. Não comparar magnitudes de energia/novidade entre espaços como se fossem comensuráveis. Preservar NSGA-II puro, suporte/novidade, G0 empírico, genealogia, Pareto/crowding, população integral, sem clipping ou substituição de seed/método. Preservar Gaussiana/GMM (regularização .01 em z, três componentes, 50 M-steps/51 E-steps), conjunto discreto suavizado e condicional com fallback e sorteio de novo perfil após rejeição. Empírico pode copiar integralmente; discretos repetidos não constituem automaticamente defeito.

### 4.2. Fronteiras e erros

Rejeitar antes de inspeção onerosa: recorte, contexto, orçamento, tipo de seleção/recibo, partição != train, referência excedente, configuração e agenda incompatíveis. Para GEO, verificar cardinalidade de `inspection_rows` e orçamento efetivo antes de `_raw`; para preparo, cardinalidade de `view.records` antes de `prepare_geo`/`prepare_typed`; manter validação completa canônica depois. Não confiar em cardinalidade fornecida separadamente. Operações que não recebem orçamento diretamente (fit/evolve) devem usar contexto cujo orçamento efetivo é o autorizado; para limites mais restritos na fachada, validar fórmulas e vínculos antes da chamada, sem reconstruir contexto que rompa identidade do modelo. Não substituir automaticamente contexto ou reajustar escala.

Nos quatro papéis discriminativos exigir quatro objetos distintos (seis pares), classes balanceadas por papel, valores finitos, tipos e domínios; objetos distintos com valores coincidentes são admissíveis. Referências externas devem pertencer à lei artificial definida; positivo GEO pode exceder domínio somente na classe gerada do controle explícito; positivo SEM/MIX permanece admissível. A fachada não torna as APIs legadas diretas mais restritivas. Não confundir identidade de objetos com independência ou disjunção de pacientes. Separação por grupos é verificada no harness para as seleções da Fundação; externos por lei/RNG não são validação clínica.

Erros novos candidatos `INT-E001` entrada/recorte; `002` partição/vínculo/domínio; `003` orçamento/configuração; `004` execução/resultado inválido; `005` papéis/avaliação; `006` pareamento; `007` persistência/inventário; `008` integridade/evidência. Encapsular falhas previsíveis sem interpolar valores, caminhos, localizadores, hashes protegidos ou exceção encadeada; conservar categoria canônica GEO/TYP quando apropriado em enumeração fechada. Falha aborta operação, sem sucesso parcial; recusas esperadas de benchmark são registros explícitos distintos de falha inesperada. Não ocultar falhas/rejeições nem simular sucesso. Logs, repr e captura de saída sem genes, pesos ajustados, ledger bruto, IDs ou mapas.

## 5. Orçamento computacional e escalabilidade (DT3.5-03)

Preservar os tetos de T3.3/T3.4, sem aumentá-los: m 6–8192; N 2–256; G 0–1000; k 1–min(m,4096); seed 0–2^64−1; P=N(G+1)≤100000; Pm≤10 milhões; G[C(N,2)+C(2N,2)]≤20 milhões; tentativas paramétricas até 6400 por população; GMM 153m≤1253376; perfis≤8192, médias≤49152, covariâncias≤147456, fatorizações≤8193 no tipado; qualidade≤10 milhões; contingência≤1 milhão; kNN≤1 milhão; gradiente GEO≤2 milhões, tipado≤3 milhões; AUC≤1 milhão de pares por avaliador. Orçamento nominal de tentativas paramétricas 1600 permanece. Inteiros estritos, não ampliar orçamento do contexto.

Para qualidade, Q=m²+N²+3mN, acrescentar r²+N²+rN quando referência externa de r linhas; em MIX acrescentar mN de busca contínua. Contingência 28( m+N+[r+N] ) em SEM, 52( m+N+[r+N] ) em MIX. Em discriminação, a e b são totais das duas classes no treino/teste; kNN=ab; gradiente=400ah, h=10/153/210; AUC=n0n1 por avaliador. Guardar contagens efetivas quando instrumentadas e distinguir tetos de estimativas. Não materializar matriz quadrática completa nem truncar/selecionar referência para caber; manter energia V exata definida nos contratos. A mera admissibilidade de m não implica admissibilidade de qualidade ou logística. Para m=8192, m²=67108864 excede teto de qualidade mesmo sem os demais termos.

O plano associado especifica a matriz finita, contagens agregadas e limites candidatos de estudos; nunca executar produto cartesiano não previsto. Medir por estágio com relógio monotônico, excluindo overhead de fixture quando separado; registrar ambiente e tempos sem impor equivalência entre runners. Memória: opcional `tracemalloc` em medições isoladas, como pico de alocação Python e não RSS; não ligar no ensaio nominal, não declarar memória medida se indisponível. Não estabelecer SLA a partir de uma passagem. Se inviável, preservar falha/recusa e propor alteração separada; não elevar teto, trocar métrica ou esconder condição.

## 6. Pareamento artificial (DT3.5-04)

Cenário P0 é identidade posicional. Pk usa âncora fixa (diâmetro no oráculo candidato, não escolha clínica), e permuta cada lista dos outros dez genes separadamente dentro de cada registro lógico fictício. Metadados excluídos ficam na posição original; não tratar malignidade como gene. Usar `Random(seed)` local, ordem estável dos registros por número de origem e campos na ordem de T3.2, Fisher–Yates via `randrange(i+1)` descendo i; não derivar RNG de hash/ID. Para cada atributo mapa destino→origem é uma bijeção de 0..L−1; âncora e campos excluídos têm identidade. Um único RNG por cenário; mesmo seed/entrada/ordem reproduz mapa; permutações idênticas são legítimas. Não permutar entre registros de mesma chave composta repetida; `source_record_number` distingue registros. Não trocar grupos, pacientes ou partições. Listas vazias, cardinalidades incompatíveis, tipos inválidos, mapa não bijetivo e identidade de registro duplicada são recusados sem transformação parcial. Nódulo singleton permanece intacto; valores repetidos preservam multiplicidade e posição de origem.

Manter origem e P0 intactos, cenário derivado com evidência própria e vínculo ao original; nunca reaproveitar recibo original para conteúdo alterado. O harness, se necessário, reemite recibo para seleção derivada sob as atribuições de pacientes já fixadas, sem re-split adaptativo; não expor origem integral ao gerador. Se a Fundação não oferecer interface compatível para reemissão segura com atribuição fixa, limitar a intervenção a oráculos de mapa/reversão e registrar bloqueio antes de propor integração adicional. Não reivindicar execução completa de análise científica A+C. O teste nominal usa P0; oráculos Pk não são novas evoluções. Provar invariância multiconjunto marginal por registro e atributo, cardinalidade, ordem de registros, grupos, partições, reversão exata inclusive tipos e metadados, mapa determinístico e não mutação; demonstrar por caso analítico que associações podem mudar. Guardar mapas apenas em memória/temporário de teste, não em logs nem relatório sanitizado. T4 definirá âncora/blocos, cenários, seeds, desenho de sensibilidade e estimando reais após ratificação.

## 7. Persistência artificial (DT3.5-05)

Sem persistência automática. Destino novo, filho direto de raiz temporária explicitamente controlada pelo harness; nome de execução restrito a ASCII alfanumérico, hífen/sublinhado; sem path absoluto do usuário, `..`, separadores, symlink/junction/reparse quando detectáveis. Validar resolução e contenção antes de escrever, não aceitar destino existente, não sobrescrever nem apagar artefatos anteriores. Escopo não adversarial do temporário privado; verificações de caminho e abertura exclusiva não garantem proteção contra concorrência maliciosa/TOCTOU ou ACL. Não alterar permissões de arquivos reais. Nenhuma rede.

Inventário fechado candidato: `configuration.json` (fixture, versão, recorte/métodos, seeds, configuração e commit declarado), `metrics.json` (agregados nominais e controles), `resources.json` (previsões, contadores, benchmark, recusas, replays, ambiente/tempos), `manifest.json` (versão, commit, nomes, byte length e SHA-256 dos três arquivos), `COMPLETED.json` (status e hash do manifesto). JSON UTF-8/LF, ordenação de chaves, separadores fixos, `allow_nan=False`, valores indefinidos somente null; rejeitar chaves duplicadas na leitura, tipos incompatíveis, extras e nomes arbitrários. Não incluir linhas, mapas, genótipos, ledger, localizadores, parâmetros ajustados individuais nem hashes de dados reais. Commit é identificação declarada, não assinatura. Limite candidato de tamanho: 2 MiB por arquivo e 8 MiB por execução; verificar antes da gravação e antes da leitura, sem truncar. Escrever em modo exclusivo, fechar e verificar bytes/tamanho/hash antes do marcador final, depois verificar todo inventário. Não declarar atomicidade/durabilidade garantida em crash; sucesso requer releitura e ausência de FAILED. Se falhar após criar diretório, tentar `FAILED.json` exclusivo com código sanitizado, preservar parcial e não apagar/reexecutar automaticamente. Se falhar ao gravar marcador, ausência de COMPLETED válido continua sendo falha; ambos marcadores implicam rejeição. Verificador recusa extras, ausentes, links, JSON inválido, hash/size/commit divergente, conteúdo não allowlisted, marcador inválido, falha parcial e arquivos acima do limite. Não confiar em manifesto produzido pelo mesmo agente não confiável como autenticação. Testar alteração de payload, de manifesto e de marcador isoladamente.

## 8. Evidência e reprodutibilidade (DT3.5-06)

Marcador candidato `INTEGRATION_ENG_V01 ` seguido de JSON estrito por linha. Nominal: 3 metadados + 26 condições + 12 controles = 41 registros por plataforma, 82 em dois jobs; chave recorte/seed/método, metadado por recorte. Benchmark em marcador separado `INTEGRATION_SCALE_V01 `; contagem e chaves no plano. Pareamento/persistência produzem apenas resultados de testes e recibos sanitizados, sem mapa ou artefato bruto em CI. Emitir somente após validação positiva de todo conjunto (campos fechados, chaves, denominadores, tipos, dimensões, contadores, flags e faixas matemáticas); não serializar dataclass inteira. Metadados separam previsão e medição; execução inesperadamente falha não emite conjunto nominal parcial. Recusas previstas no benchmark registradas com código, fase e trabalho previsto/efetivo zero quando instrumentado, sem métricas inventadas.

Comparar por chave; inteiros, categorias, null, booleanos e estrutura exatos, floats com `rel_tol=abs_tol=1e-12` para cálculos equivalentes; tempo, memória e identificadores de ambiente são diagnósticos, não sujeitos a igualdade. Registar diferenças e investigá-las antes do aceite, sem relaxar critérios a posteriori. Replay integral de ledger/final/histórico/contadores dentro da plataforma, sem tempos; comparação de agregados não prova identidade binária entre plataformas. Regressão da CI anterior por identificadores e evidências RGEO_ENG_V01/TYPED_ENG_V01 nas mesmas plataformas; ensaio novo GEO tem lei diferente do RGEO histórico, não exigir igualdade entre estudos distintos. Não confundir replays, plataformas, controles, populações ou linhas com repetições científicas independentes. Preservar falhas históricas de CI e resultados desfavoráveis do NSGA-II; não impor meta de BA/AUC, energia ou novidade para aceite tecnológico.

## 9. Critérios de aceite candidatos CT3.5-01–15

| ID | Evidência mínima de aceite |
|---|---|
| CT3.5-01 | Diff dentro da lista autorizada; 93 blobs históricos intactos ou revisão expressa; fixtures inventadas, nenhuma entrada real ou holdout |
| CT3.5-02 | Um treino validado projeta três recortes na ordem correta, escala por recorte uma vez, evidência separada, cardinalidade/multiplicidade preservadas |
| CT3.5-03 | 13 caminhos gerativos completos, vínculo de modelos, domínios, contadores, nenhum método substituído; controles externos separados |
| CT3.5-04 | Seis aliases recusados em cada recorte, orçamento explícito antes de inspeção, controle positivo específico, sanitização e proteção de fronteira |
| CT3.5-05 | Oráculos e regressões demonstram preservação das definições e agregados históricos; nenhuma intervenção científica disfarçada |
| CT3.5-06 | Preflight por chamada e agregado, contagem coerente, recusa antes do trabalho pertinente, falhas preservadas |
| CT3.5-07 | Matriz de escala executada conforme plano, tempos/contadores e recusas registrados; limites e operações não medidas declarados |
| CT3.5-08 | P0/Pk reversíveis, marginais/multiplicidades invariantes, casos singleton/repetidos e associações alteráveis, sem confirmação semântica |
| CT3.5-09 | Separação de grupos e registros em harness, partições não autorizadas recusadas, origem não mutada, ajuste isolado, nenhuma realimentação |
| CT3.5-10 | Persistência explícita em destino novo, sem sobrescrita, fora de entrada real, falhas preservadas e sem sucesso parcial |
| CT3.5-11 | Manifesto fechado, hashes/bytes, identificação do commit, marcadores e verificador adversarial aprovados; limitações de autenticidade/ACL explícitas |
| CT3.5-12 | Esquema positivo, logs sanitizados, registros completos, replays e comparação entre plataformas/CI histórica auditados |
| CT3.5-13 | 900 IDs históricos preservados, novos testes aprovados em Windows/Ubuntu no SHA candidato, cobertura das famílias conferida |
| CT3.5-14 | Parecer consolidado delimita prontidão por operação/recorte, custos, bloqueios, resultados negativos e itens T1/T2/T4; nenhum aceite científico implícito |
| CT3.5-15 | Aceite expresso CT01–14, merge autorizado com SHA guard, árvore conferida, custódia e reconciliação cinco ambientes; encerramento T3 separado do portão real |

Todos pendentes. Parecer favorável não é aceite formal. Se uma exigência não puder ser demonstrada no escopo, registrar bloqueio e submeter revisão, não alterar critério retrospectivamente.

## 10. Escopo de arquivos e fontes

Proposta aditiva: os dois documentos, `lung_nodule_ga/integrated_validation.py`, `lung_nodule_ga/artificial_pairing.py`, `lung_nodule_ga/integrated_persistence.py`, `tests/test_integrated_validation.py`, `tests/test_artificial_pairing.py`, `tests/test_integrated_persistence.py`. Oito adições candidatas; todos os 93 blobs preexistentes protegidos. Se necessária alteração de API histórica, extração ou dependência, parar e obter autorização específica. Sem alteração de workflow, lockfile, notebooks, schema, roadmap, matriz ou contratos preexistentes por esta minuta. Código futuro Pythonic, comentários explicativos na mesma linha sempre que sintaticamente possível, testes pequenos e interfaces claras.

Fontes inspecionadas no [commit baseline](https://github.com/fmfelipemartins/lung-nodule-ga/tree/ddc5cec7ad6d3e43df0317c384f60f5c8c941cf8):

| Documento / módulo | Blob SHA |
|---|---|
| [Plano de transição](https://github.com/fmfelipemartins/lung-nodule-ga/blob/ddc5cec7ad6d3e43df0317c384f60f5c8c941cf8/docs/metodologia/PLANO_TRANSICAO_DADOS_REAIS.md) | `147de0f05adff232ca46f4b4caf012745e11f93e` |
| Contrato T3.2 | `8acb0c9d676b814150a750985d6574026a411155` |
| Contrato T3.3 | `21148b1e8530dbdb04f67ae3f0fbdb3fe5b48ab2` |
| Contrato T3.4 | `f6deb08a16c5b77664ad8dddfc0eaa90f36bcf2d` |
| Plano T3.4 | `1bc09cf5cd71fefe102ce1bf5a00708c0c439aea` |
| integration.py | `97cd8a4a2be4b04e830b76eab3393944939823cf` |
| split.py | `2b8f35bcd7bff1bf252400ad4dea9bfac6606015` |
| geo_integration.py | `342347e827c26f0426c441a66de20b504ecc8319` |
| geo_evaluation.py | `d30a3b1847f2eaef08d8cf9171d86ab503dedf35` |
| typed_integration.py | `fe368a1d6e901c04e73f406e87908a880b6c2b35` |
| typed_evaluation.py | `be4bfcbb7748626595d511de79a8f60bd033644f` |
| artificial_robustness.py | `f527399e7a76c11cce1812210addeffbd931d217` |

CI histórica: [nº 34](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47857901988); [custódia privada T3.4](https://drive.google.com/drive/folders/1mUT_Z0Bd-eNUHNza59EbdoAf7ZdJ4Jlz). Não houve execução nesta elaboração. Todos os nomes, limites adicionais de estudo, protocolos de benchmark/persistência e decisões novos são candidatos para aprovação.
