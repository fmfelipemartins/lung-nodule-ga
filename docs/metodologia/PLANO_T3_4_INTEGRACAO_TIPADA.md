# Plano de implementação candidato — T3.4: integração discreta e mista

**Lung Nodule GA · PPGCC/IFCE · revisão 0.1-candidate · 07/12/2026**  
**Estado:** MINUTA — não vigente, sujeita a aprovação detalhada e autorização específica de implementação.  
**Baseline:** `c511a0888a3eaca3e02ab6099153065360caa68e` (PR #33 integrado; T3.3 encerrada no [LNG-EVT0095](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A98:L98)); 87 arquivos rastreados, 748 casos distintos históricos.  
**Contrato associado:** [CONTRATO_T3_4_INTEGRACAO_TIPADA.md](CONTRATO_T3_4_INTEGRACAO_TIPADA.md), DT3.4-01–07 e CT3.4-01–14. As fontes canônicas e blobs estão no contrato; todas as especificações abaixo são propostas detalhadas.

## 1. Estratégia e escopo de arquivos

Trabalhar primeiro R-SEM, depois R-MIX, em uma única branch dedicada candidata `feat/t3-4-integracao-tipada`, sem merge intermediário. Usar o núcleo Pareto histórico e o adaptador T3.2. Preservar todos os 87 blobs históricos (exceto se uma futura revisão de escopo for expressamente aprovada); o helper `_fit_gaussian_numeric` existente é suficiente em princípio. Não abrir o CSV real, ler agregados reais, materializar holdout, alterar contratos de dados, mover critérios científicos, incluir dependências, criar CLI, notebook ou persistência automática. Comentário explicativo ao lado de cada linha Python quando sintaticamente possível; nomes claros, type hints e docstrings pertinentes; reutilização mínima sem arquitetura genérica prematura.

| Caminho candidato | Ação |
|---|---|
| `docs/metodologia/CONTRATO_T3_4_INTEGRACAO_TIPADA.md` | Adicionar minuta aprovada, sem ativação real |
| `docs/metodologia/PLANO_T3_4_INTEGRACAO_TIPADA.md` | Adicionar plano aprovado |
| `lung_nodule_ga/typed_integration.py` | Adicionar domínio, orçamento, contexto, evolução, baselines |
| `lung_nodule_ga/typed_evaluation.py` | Adicionar avaliação tipada independente |
| `tests/test_typed_integration.py` | Adicionar harness de fixture, cadeia, oráculos e testes de integração |
| `tests/test_typed_evaluation.py` | Adicionar qualidade, discriminação e ensaio nominal com evidência sanitizada |

Nenhuma alteração de arquivo preexistente está prevista. Se a implementação exigir extração ou alteração histórica, interromper e justificar em nova proposta; não ampliar silenciosamente a lista. Não pressupor número do futuro PR. Usar CI existente, Python/dependências bloqueados, Windows e Ubuntu no SHA candidato. Não declarar teste local sem evidência. Documentos aprovados permanecem como histórico da especificação, sem substituir sua condição de minuta real. Nenhuma ação desta seção foi realizada agora.

## 2. Fixture candidata TYPED-ENG-v0.1

Fixture inventada independentemente de estatísticas clínicas. Reaproveita somente formato de harness RGEO-ENG-v0.1 e contratos versionados. Uma origem fictícia com 64 pacientes, um nódulo por paciente, duas anotações posicionais simultâneas por nódulo. Paciente `FAKE-T-P001`…`FAKE-T-P064`, identificadores restantes `FAKE-T-STUDY`, `FAKE-T-SERIES`, `FAKE-T-NODULE` (chave composta por paciente). Schema e representação candidatos da baseline. Ordem de geração p=1…64, anotação a=0,1, sem shuffle da origem. CSV temporário UTF-8, cabeçalho na ordem de `schema["identifiers"]` e `schema["annotation_fields"]`, newline LF, listas serializadas com `repr` para parsing seguro existente. Centroide [1,2,3], malignidade 1 nas duas anotações; não são genes. Fixture não representa radiologistas ou diagnóstico real.

### 2.1. Lei discreta e geométrica exata

`n=p−1`, divisão inteira `//` e resto `%`. Perfil s com seis ordinais seguidos de Internal Structure e Calcification:

- Para a=0, `s=(1,2,3,4,5,1,1,1)` (comum, uma vez por paciente).
- Para a=1, `s=(2+n%4, 1+n%5, 1+(n//5)%5, 1+(n//25)%5, 1+(n+2)%5, 1+(2*n+2)%5, 1+n%4, 1+n%6)` (raro, único por paciente: segundo–quarto ordinais codificam n em base 5; primeiro >=2 distingue do comum).

Para cada anotação, sortear u,v,w nessa ordem de `Random(701).uniform(-1,1)` na construção da origem. Se s1 é o primeiro ordinal e c1 é Internal Structure, definir:

- `diameter = 12 + .5*(s1−3) + 1.5*u`
- `surface = 60 + 4*(s1−3) + 6*u + 3*v + (c1−2.5)`
- `volume = 250 + 20*(s1−3) + 30*u + 10*v + 5*w + 5*(c1−2.5)`

Ordem aritmética conforme expressões, sem arredondamento. Domínio bruto MIX `[6,18] × [30,90] × [120,380]` (artificial, não unidades clínicas). Pela álgebra, os intervalos máximos da lei são [9,5;14,5], [41,5;78,5], [157,5;342,5], todos internos. Dependências deliberadas por latentes compartilhados e perfil; sem alegação de física de nódulo. R-SEM usa os oito discretos da mesma linha, não outra lei. Todas as listas são serializadas na mesma ordem a=0,1, preservando tipos. Nenhum código 5 de Internal Structure na nominal; variante negativa específica injeta 5 em anotação de paciente de treino fictício, reemite recibo válido e testa bloqueio integral sem ajuste. Não corrigir nem retirar essa linha para obter sucesso.

### 2.2. Cadeia e oráculos de cardinalidade

Executar futuramente `load_records → expand_records → curate_records → split_records(SplitConfig(712,(2,1,1))) → prepare_partition(...,"train")`, conforme harness histórico. Quotas agrupadas por paciente 32/16/16, amostras 64/32/32; não materializar outras seleções no caminho gerativo. Construir os dois contextos usando a mesma seleção de treino fictícia e recibo, com evidência separada; provar relação de projeção posicional SEM=MIX[3:], multiplicidade e ordem. Os 32 pacientes de treino garantem exatamente 32 perfis comuns e 32 perfis singletos distintos (q=33), independentemente de quais pacientes foram selecionados. Oráculo dos modelos: soma pesos m+q=97, peso comum=33, cada raro=2, massa de amostragem comum=33/97, rara total=64/97 antes de rejeição geométrica. MIX tem 32 perfis de fallback n<5; 1 modelo local frequente e 1 pooled; fatorizações efetivas=2, contribuição de médias=3*(64+64)=384, covariâncias=9*(64+32)=864 produtos centrados. Contagens não são resultados executados nesta minuta. Não impor frequência exata em amostra aleatória, nem igualar massa antes de rejeição à emissão final.

### 2.3. Referências artificiais externas e controles

Para cada conjunto externo de 16 linhas, instanciar `Random(seed)`, para cada linha sortear `p=1+rng.randrange(64)`, `a=rng.randrange(2)`, depois u,v,w pela mesma lei geométrica e ordem. Isso é uma lei artificial de referência com seleção de latentes com reposição, não um split da origem nem uma validação clínica. Mesma lei e mesmos conjuntos externos brutos compartilhados pelos recortes, projetando SEM a partir de MIX. Treino/teste discriminativos são chamadas distintas, não exigir disjunção de valores (cópias naturais possíveis). Controle negativo usa outras amostras da mesma lei; positivo substitui os oito discretos dos respectivos negativos por `(5,5,5,5,5,5,4,6)` e mantém os contínuos. Perfil válido, não pertencente à lei (quarto ordinal de raro <=3 e comum=4), intervenção artificial forte; não exigir BA/AUC exata dos controles estocásticos. Oráculos analíticos separados exigem valores conhecidos. Os controles nunca entram no ajuste gerativo.

## 3. Ensaio nominal pré-especificado (por plataforma)

| Parâmetro | Candidato |
|---|---|
| Recortes e índice h_r | R-SEM=0, R-MIX=1, nesta ordem |
| Seeds base s | 17, 31, nesta ordem |
| Métodos e índice j | 0 nsga2; 1 empirical; 2 independent_marginals; 3 joint_discrete (SEM) / conditional_gaussian (MIX) |
| Tamanho N, gerações G, k | 16, 4, 5 |
| crossover / mutação por gene | .9 / .2 (M5 histórico; escolha de engenharia nova para 8/11 genes) |
| sigma | SEM=0; MIX=.15 em z (não unidades brutas M5) |
| Orçamento condicional por população | 1600 tentativas |
| Avaliadores | kNN k=5; logística 400 passos, taxa .1, L2 .01, embedding quadrático |

Uma preparação/ajuste de escala por recorte (SEM identidade) e um ajuste de baselines por recorte no nominal. Não reajustar entre seeds ou papéis. Geração teste `seed=1000000+10000*h_r+100*s+j`; geração treino `2000000+10000*h_r+100*s+j`; referência externa treino `300000+s`; teste `400000+s`; controle negativo treino `500000+s`; teste `600000+s`. Geração teste primeiro e treino depois, para cada método; RNG privado. Controle positivo deriva deterministicamente do negativo, sem novas seeds. Dois papéis gerativos distintos por método/recorte/seed (para NSGA-II, duas evoluções, não duas avaliações da mesma evolução). Avaliar qualidade das populações completas do papel teste frente ao treino de ajuste e referência externa teste. Discriminação usa rt/gt/re/ge completos; não realimentar motor. Depois de todos os braços, um replay por recorte da primeira evolução de teste (s=17, j=0) com mesmo contexto/configuração, confrontando ledger, final, histórico e contadores na mesma plataforma, excluindo tempos. Replay não é braço/seed científica independente e não adiciona relatório de qualidade/discriminação.

## 4. Contabilidade nominal e limites agregados

O contrato fixa tetos por chamada. O harness limita as chamadas ao desenho acima, mais dois replays explicitados; casos unitários e regressões devem ser inventariados separadamente antes do primeiro PR. Nenhuma reexecução silenciosa ou seed substituta. Os números abaixo são calculados, não observados.

| Operação | SEM | MIX | Total por plataforma |
|---|---:|---:|---:|
| Contextos / ajustes de escala (identidade SEM) | 1 | 1 | 2 |
| Evoluções (2 seeds × 2 papéis) | 4 | 4 | 8 |
| Propostas (80/evolução) | 320 | 320 | 640 |
| Fitness distâncias (64/proposta válida; teto) | 20.480 | 20.480 | 40.960 |
| Pares de dominância (limite 4×[120+496]/evolução) | 9.856 | 9.856 | 19.712 |
| Populações geradas | 16 | 16 | 32 |
| Linhas nas populações | 256 | 256 | 512 |
| Populações de baselines | 12 | 12 | 24 |
| Linhas dos baselines | 192 | 192 | 384 |
| Tentativas baselines (teto) | 192 | 6.528 | 6.720 |
| Tentativas condicionais (parte do anterior, teto) | 0 | 6.400 | 6.400 |
| Relatórios de qualidade (2 seeds × 4 métodos) | 8 | 8 | 16 |
| Distâncias tipadas de qualidade (8.192/relatório) | 65.536 | 65.536 | 131.072 |
| Distâncias contínuas adicionais (64×16/relatório MIX) | 0 | 8.192 | 8.192 |
| Distâncias totais de qualidade | 65.536 | 73.728 | 139.264 |
| Contribuições contingências (28/52 × [64+16+16+16]) | 25.088 | 46.592 | 71.680 |
| Avaliações discriminativas (2 seeds × [4 métodos+2 controles]) | 12 | 12 | 24 |
| Distâncias kNN (32×32/avaliação) | 12.288 | 12.288 | 24.576 |
| Gradiente (400×32×153/210) | 23.500.800 | 32.256.000 | 55.756.800 |
| Pares AUC (2 avaliadores × 16×16) | 6.144 | 6.144 | 12.288 |
| Replay adicional — evoluções | 1 | 1 | 2 |
| Replay — propostas | 80 | 80 | 160 |
| Replay — distâncias fitness (teto) | 5.120 | 5.120 | 10.240 |
| Replay — pares de dominância (teto) | 2.464 | 2.464 | 4.928 |

Fitness nominal + replay: 10 evoluções, 800 propostas, até 51.200 distâncias, até 24.640 pares de dominância; 34 populações incluindo replay (544 linhas), 16 relatórios e 24 avaliações. Cada relatório de qualidade usa 64²+16²+3×64×16 + 16²+16²+16×16 = 8192 distâncias tipadas; MIX soma 1024 contínuas, total 9216. A contribuição de contingências por relatório é 112×b_pairs. Logística por avaliação 1.958.400 SEM ou 2.688.000 MIX, ambas sob teto 3 milhões, não sob o teto GEO de 2 milhões no MIX. Custos de ajuste MIX: 384 contribuições de média, 864 de covariância, 2 fatorizações; contagem de agrupamento 64 linhas por recorte. Registro de contagem planejada vs observada explícito; nenhuma obrigação de zero rejeições, mas todas as populações devem ser completas e admissíveis. Não usar tempo observado como limiar de aceite sem benchmark próprio.

## 5. Matriz de testes candidatos (casos mínimos)

Cada família deve ser rastreada aos CT; quantidade final de casos depende das parametrizações, não prometer total antes da coleta. Oráculos independentes de funções sob teste, não apenas asserts de finitude. Testes analíticos com tolerância rel/abs 1e-12 para floats; igualdade de inteiros, categorias, IDs e contadores. Não ajustar tolerâncias após observar resultados. Uma função de teste pode cumprir vários casos, mas registrar cobertura nominal e lacunas. Preservar falhas. As operações adicionais dos casos abaixo não contam como experimentos; antes da CI, inventariar número de evoluções, propostas, ajustes, chamadas de amostragem/avaliação e tetos no PR. Preferir N=2 ou 4 e G=0–2 em unitários, fixtures mínimas m=6, testes amplos leves.

| Família | Casos mínimos e oráculo | Critérios |
|---|---|---|
| TT01 — Cadeia | 64 pacientes/128 anotações; quotas; 64 linhas treino; projeções independentes por nome, SEM=MIX[3:], ordem/duplicatas; evidência separada; recibo adulterado, schema/representação inválidos, origem integral, recorte GEO e partições não train recusados antes de inspeção/fit | 01,02 |
| TT02 — Tipos/domínio | Limites contínuos inclusivos; amplitudes degeneradas/invertidas/overflow; forma incorreta, bool, float/string em discreto, NaN/Inf, ordinal 0/6, nominais fora dos domínios. Código 5 preservado em inspeção T3.2, bloqueio integral antes de fit no SEM e MIX, sem truncar | 02,03 |
| TT03 — Embedding | d=16/19; identidade, simetria, extremos, triangular; uma mudança nominal dá 1/sqrt(p), ordinal 1→4 dá .75/sqrt(p), contínuo L→U dá 1/sqrt(p). Todos genes em extremos diferentes dão 1; troca consistente de rótulos deixa distância inalterada; nominal 1→2 e 1→4 têm mesmo custo | 04 |
| TT04 — Escala | Instrumentar uma chamada fit por contexto; SEM identidade e ausência de sorteio gaussiano; MIX IQR zero (constante e não constante), inversa, overflow, parâmetros/contexto forjados; ausência de reajuste em todos os consumidores e cópias brutas exatas | 03,05,11 |
| TT05 — Operadores | RNG controlado: crossover inativo/ativo, alfa conhecido MIX, doadores por gene; ordinal em 1/5 só vizinho válido, interior ambos possíveis; nominal troca para distinta inclusive não observada, sem aritmética; máscaras 0/1, sigma=0, sem operadores preserva pai bruto; contínuo fora do domínio finito não é reparado, overflow aborta | 05,06,07 |
| TT06 — Custos/Pareto | Referência analítica com distâncias 0, t, 2t (t=.25/sqrt(p)), k=2 → suporte t/2, novidade 0 para candidato coincidente; duplicar zero → suporte 0; custos não calculados em rejeição; fronts/desempate e sobrevivência herdados | 04,06,07 |
| TT07 — SEM | G0, G=0 e G=2, população completa, P e histórico, todos os discretos válidos; ledger fonte/doadores/parents/IDs/máscaras; replay exato; no-op e RNG global intacto | 05,06,11 |
| TT08 — MIX | G0 e G=2, genes válidos, genealogia tipada; forçar todos filhos finitos fora do domínio e conservar pais sem retry; forçar overflow e abortar; cópias exatas dos genes não alterados; replay exato | 05,07,11 |
| TT09 — Orçamento | Validar tipos/tetos, igualdade e um acima/abaixo de cada limite: m,N,G,k,P,fitness,Pareto,tentativas,perfil/médias/cov/fatores, qualidade tipada+contínua, contingências,kNN,gradiente,AUC; instrumentar ausência de trabalho oneroso antes de preflight; orçamento efetivo não pode ampliar contexto; 4097/8192 linhas em ambos recortes (N=2,G=0), sem truncar; qualidade excessiva recusada | 11 |
| TT10 — Empírico/marginais | Cópias brutas exatamente iguais ao oráculo de RNG; marginais somente valores observados por coluna; N tentativas; domínio e RNG global; não invocar inversa na emissão de cópias; modelo de outro contexto recusado | 08,11 |
| TT11 — Joint discrete | Perfis e pesos analíticos (fixture q=33, pesos 33 e 2, soma97); oráculo `Random(seed).choices` na ordem definida; suporte observado, grupos repetidos preservados; nulo/forjado/fora de domínio recusado; não enumerar produto | 08 |
| TT12 — Conditional | Grupos n=1,4,5, constante; média local, pooled e local ML+ridge reconstruídos de Cholesky; grupo raro usa exatamente pooled, frequência/fallback tentado/aceito; sorteio/inversa e rejeição sem clipping; esgotamento, não finitude, modelo forjado, pesos incompatíveis → erro controlado; sem população parcial; fit único | 08,11 |
| TT13 — Qualidade | Identidade W1/TV/energia/novidade/cobertura zero, coincidência=1; constantes Spearman null. Oráculo não trivial ordinal: referência (1,5), população (3,5), demais genes iguais → W1 ordinal .25, energia V .25/sqrt(p), novidade e cobertura .25/sqrt(p), cópia .5. Nominal disjunto TV=1, distância=1/sqrt(p); contingência XOR com marginais idênticas e TV conjunta=1; teste de perfil inédito; MIX vizinho geométrico diferente do misto; bins no limiar; energia negativa pequena preservada, substancial aborta; comparação externa não muda novidade; linhas inválidas recusadas | 09,11 |
| TT14 — Discriminação | BA/AUC separação=1, empate=.5 (sensibilidade=1/especificidade=0 no limiar), kNN empate fracionário, h=153/210 e ordem features, gradiente de um passo analítico (x=0,1 em um eixo: peso linear e quadrático .025, intercepto 0), logística separável; mudar apenas teste não altera pesos; papel inválido, classes desbalanceadas, não finitude, domínio inválido e preflight rejeitados; sem limiar imposto aos geradores | 10,11 |
| TT15 — Isolamento | Alterar metadados/linhas externas fictícias e reemitir recibo mantendo treino; depois mutar origem de seleção preparada: genes/resultados invariantes; proibir I/O, seleção integral e novo ajuste após preparação; erros fixos, repr e stdout/stderr vazios fora do harness de evidência; não capturar dados reais | 01,02,11 |
| TT16 — Nominal | TYPED-ENG-v0.1 completo, cardinalidades/contadores da seção 4, todos os métodos e controles, 2 replays; todos domínios válidos e métricas finitas quando definidas; evidência 26 JSON por plataforma; não selecionar subconjunto nem avaliar desempenho por limiar | 06–12 |
| TT17 — Regressão | 748 IDs históricos presentes, todos novos, zero casos removidos/skip/xfail inesperado; CI em Windows/Ubuntu no SHA exato; diff/árvore/blobs e logs auditados; comparar agregados por chave e preservar diferenças | 01,12,13 |

Para TT13, os exemplos analíticos mínimos de métricas podem testar primitivas com referência de duas linhas ou repetições iguais para m>=6, sem abrir a API pública a referências arbitrárias. Para TT14, gradiente de um passo é teste de helper analítico, não novo estimador autorizado. A expressão de energia ordinal usa distâncias no embedding, não W1 não normalizada. Testar também que métricas de qualidade não chamam o gerador. Casos com injeção de falha alteram apenas primitiva no teste, não implementação nem fixture nominal.

## 6. Evidência e reprodutibilidade

Desde a primeira CI candidata, harness nominal emite marcador `TYPED_ENG_V01 ` seguido de JSON por linha, `allow_nan=False`, ordenação de chaves estável e lista positiva de campos. Exatamente 26 registros esperados por plataforma: 2 metadados (um por recorte) + 16 condições gerativas + 8 controles. Chave `recorte/seed/método/papel` (metadado por recorte; condição contém ambos papéis gerativos explicitamente identificados). Metadados: fixture, plataforma/Python, cardinalidade, dimensão, parâmetros de engenharia e tempos, contadores agregados de ajuste (incluindo número de perfis raros, pesos totais, fatorizações e replays); não incluir perfis, médias por perfil ou parâmetros ajustados individuais. Condições: métricas de qualidade por atributo/par agregadas, discriminação, contadores e tempos por papel, violações de domínio, flags de falha; controles: métricas discriminativas e contadores. Não imprimir linhas brutas, categorias por amostra, IDs de pacientes, localizadores, ledger, pesos individuais de classificador ou objetos serializados integralmente. Campos indefinidos legítimos null; NaN/Inf aborta. Emitir somente após validar esquema/contabilidade de todos os registros; falha reportada pelo pytest, não simular sucesso parcial. Logs de CI contêm somente agregados de fixture inventada; evidência privada posterior contém JSONL recuperados, resumo de comparação, SHA e recibo, não logs brutos integrais por padrão.

Auditar todas as chaves, ausência de duplicatas, comparação de inteiros, categorias, contadores e null exatos, floats rel_tol=abs_tol=1e-12; tempos e identificação de plataforma não sujeitos a equivalência. Qualquer diferença discreta, campo ausente ou float fora de tolerância deve ser registrada e investigada antes do parecer, sem alterar tolerância ou excluir casos. Comparação de agregados não prova identidade de genótipos/ledgers entre plataformas. Replay dentro da plataforma verifica ledger integral, não depende de hash de genótipos publicado. Não ocultar falhas de métodos, nem interpretar controles positivos/negativos como evidência de validade clínica. Custódia privada dos registros completos autorizada somente na etapa própria, com manifesto SHA-256/permissões e vínculo ao SHA da CI; T3.5 tratará persistência/proteção transversal.

## 7. Sequência e portões

| ID | Entrega | Condição de passagem |
|---|---|---|
| T3.4.1 | Revisão/aceite das duas minutas | DT, fixture, orçamento, matriz de testes, CT explicitamente aprovados; autorização própria de implementação/publicação/CI |
| T3.4.2 | Baseline e branch | Reconfirmar main c511a088, branch dedicada, árvore e 87 blobs; interromper se divergência |
| T3.4.3 | Domínio/embedding | TT01–04, oráculos por tipo; bloqueio código 5 |
| T3.4.4 | Operadores | TT05–06, preservar núcleo e semântica bruta |
| T3.4.5 | Motor R-SEM | TT07 e partes TT09/15 |
| T3.4.6 | Motor R-MIX | TT08 e partes TT09/15 |
| T3.4.7 | Baselines | TT10–12, orçamento e vínculo |
| T3.4.8 | Avaliação | TT13–14, logs agregados e isolamento |
| T3.4.9 | Validação/auditoria | TT09/15–17, testes novos, regressão, evidência nas duas plataformas; checar todos CT01–13, preservar falhas |
| T3.4.10 | Aceite/merge/reconciliação | Aceite explícito do pesquisador; autorização de merge com SHA guard; árvores iguais; cinco ambientes reconciliados antes de CT14 |

Portões propostos G-T3.4-A (aprovação/implementação), B (diff e candidato), C (CI e auditoria), D (aceite e merge), E (reconciliação). Após A, implementar incrementalmente dentro da branch; antes de B, conferir lista dos seis arquivos, nenhuma exclusão/alteração histórica, inventário de operações e ausência de dados reais. Publicar PR apenas se autorizado, sem merge até D. C compara testes por ID com CI32, verifica os registros em ambas plataformas e distingue teste aprovado, cobertura contratual e aceite. Se falhar, preservar execução histórica e revisar somente dentro de autorização; novas decisões exigem deliberação. E registra diário tecnológico/administrativo (D/E/K vazios enquanto rótulos não forem IDs oficiais), Drive privado, recibo VS Code fast-forward e referências ChatGPT, sem novos aceites da Fundação, resultados científicos ou release. T3.5 não começa automaticamente. Nenhum processamento real, holdout ou ativação contratual decorre do encerramento.

## 8. Estado e ressalvas

Planejamento preliminar autorizado; DT3.4-01–07, interfaces, escolha de lei artificial e seeds, orçamento, TT01–17 e CT3.4-01–14 apresentados para revisão. T3.4.1 aguarda aprovação detalhada; T3.4.2–10 não iniciadas. Fundação 47/57, T3 3/5, F1–F7 científicas não encerradas; 748 casos históricos não reexecutados. Esta elaboração não acessou CSV real, não instanciou a fixture, não executou testes, não implementou código, não criou branch/PR, não publicou arquivos e não modificou matriz ou Drive. Os cálculos nominais são expectativas analíticas; limites de engenharia não garantem capacidade de escala real. Fonte e hashes no contrato associado.
