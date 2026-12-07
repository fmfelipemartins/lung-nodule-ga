# Contrato técnico candidato — T3.4: integração discreta e mista

**Lung Nodule GA · PPGCC/IFCE · revisão 0.1-candidate · 07/12/2026**  
**Estado:** MINUTA — não vigente. Planejamento preliminar aceito; especificação detalhada sujeita a aceite próprio. Não autoriza implementação, publicação, execução ou merge.  
**Baseline:** PR #33 integrado, `c511a0888a3eaca3e02ab6099153065360caa68e`, árvore `d8773c87d7c957a9bf37bd0feb98f49847b8c4ff`.  
**Antecedente:** T3.3/CT3.3-01–12 encerradas no escopo tecnológico artificial, [LNG-EVT0095](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A98:L98); 748 casos distintos confirmados, 28.373 aprovações acumuladas, 75/77 suítes integrais, 33 PRs integrados.  
**Documento associado:** [Plano T3.4](PLANO_T3_4_INTEGRACAO_TIPADA.md).

## 1. Objeto e limites

Integrar seleção artificial de treino → T3.2 → contexto tipado R-SEM ou R-MIX → NSGA-II e três baselines por recorte → populações completas → avaliação externa. R-GEO e os caminhos A3/M5/F6/F7 permanecem intactos. A unidade é a anotação projetada, preservando ordem e multiplicidade, sem deduplicação, consenso ou independência presumida. Não criar entrada real, CLI/notebook novos, execução A+C real, persistência automática de populações, release ou novos aceites B4–B8. T3.5 é etapa própria. O código 5 desconhecido, as unidades, o alinhamento semântico e o uso real permanecem condicionados aos contratos e à ratificação pertinente. P001–P009 deliberadas pelo pesquisador e pendentes de validação acadêmica; P010 dispensada apenas como portão interno autônomo; PP01–PP10/DC013 e obrigações aplicáveis preservados.

Todo ensaio usa dados inventados sem calibração pelo CSV ou agregados reais. O contexto não autentica proveniência nem implementa autorização de acesso; execução exclusivamente por harness artificial autorizado é condição externa. Não afirmar plausibilidade clínica, anonimização, superioridade científica, equivalência geral ou conclusão do mestrado. Os resultados negativos de T3.3 permanecem evidência histórica, não justificativa para retuning.

## 2. Auditoria de compatibilidade da baseline

| Fonte | Fato inspecionado | Consequência |
|---|---|---|
| `integration.py` / contrato T3.2 | `prepare_reference` aceita seleção e recibo train; `generator_rows` recusa exceções; `fit_transform` preserva discretos, R-SEM identidade | Reutilizar integralmente; não alterar domínio ou adaptar por origem integral |
| `evolution.py` | ranking, torneio e sobrevivência operam por custos/IDs; caminho contínuo histórico é 3D | Reutilizar núcleo Pareto; criar variação tipada separada |
| `artificial_mixed.py` / M5 | fixture interna 3 contínuos + 1 ordinal + 1 nominal string, embedding fixo | Generalizar conceito, não chamar `evolve_mixed` nem `embed` sobre novos recortes |
| `artificial_baselines.py` / F6 | condicional agrupa pares M5, usa +1 observado e fallback n<5; `_fit_gaussian_numeric` separado em T3.3 | Reutilizar helper numérico 3D, criar agrupamento tipado; não gaussianizar discretos |
| `artificial_comparison.py` / F6–F7 | kNN e logística quadrática M5, taxa .1, 400 passos; embedding fixo | Novo avaliador de dimensão derivada; sem substituir histórico |
| `geo_integration.py`, `geo_evaluation.py` / T3.3 | domínio, preflight, ledger, escala robusta, avaliação e logs agregados; caminhos 3D | Reaproveitar padrões de contrato e primitivas compatíveis; não generalizar por refatoração ampla |

## 3. Decisões tecnológicas candidatas

| ID | Proposta | Limite / alternativa não selecionada |
|---|---|---|
| DT3.4-01 | R-SEM e R-MIX canônicos, domínio por tipo; bloquear referência inteira com exceção | Não remapear código 5 nem descartar linha |
| DT3.4-02 | Peso igual por gene, contínuos por amplitude declarada, ordinais por níveis, nominais one-hot | Não confundir ordenação nominal com magnitude; pesos clínicos e alternativas de distância ficam fora |
| DT3.4-03 | Único ajuste robusto T3.2; crossover/mutação por tipo, preservação de cópias brutas | Não reajustar escala nem arredondar discretos gaussianizados |
| DT3.4-04 | NSGA-II puro, dois custos, genealogia incluindo doadores por gene | Energy Swap, nichos, objetivo populacional e ablação ficam fora |
| DT3.4-05 | Empírico, marginais e conjunto discreto suavizado (SEM) ou condicional normal (MIX) | Não enumerar 375.000 perfis nem aplicar normal aos códigos |
| DT3.4-06 | Qualidade tipada, kNN e logística quadrática externos, controles e logs sanitizados | Não selecionar por BA/AUC ou exigir superioridade |
| DT3.4-07 | Preflight dimensional, tetos por operação, evidências por seed/recorte/plataforma e regressão | Não prometer capacidade real; nenhuma redução silenciosa de referência |

Esses IDs são rótulos de engenharia, não novos DC ou atividades oficiais. As decisões são propostas detalhadas desta minuta, inclusive valores herdados. Nenhuma implica aceite científico.

## 4. Representação e domínio

Ordem fixa de R-MIX (R-SEM = posições 4–11, reindexadas 1–8):

| Posição MIX | Campo canônico | Natureza | Domínio |
|---|---|---|---|
| 1 | Nodule Diameter | contínuo | par L/U explícito |
| 2 | Nodule Surface Area | contínuo | par L/U explícito |
| 3 | Nodule Volume | contínuo | par L/U explícito |
| 4 | Nodule Subtlety | ordinal | inteiros 1–5 |
| 5 | Nodule Sphericity | ordinal | inteiros 1–5 |
| 6 | Nodule Margin | ordinal | inteiros 1–5 |
| 7 | Nodule Lobulation | ordinal | inteiros 1–5 |
| 8 | Nodule Spiculation | ordinal | inteiros 1–5 |
| 9 | Nodule Texture | ordinal | inteiros 1–5 |
| 10 | Nodule Internal Structure | nominal | inteiros 1–4 |
| 11 | Nodule Calcification | nominal | inteiros 1–6 |

Identificadores, localizadores, centroide e malignidade não integram os genes. Tupla exata; contínuos int/float finitos (não bool); discretos estritamente int, sem coerção de string/float/bool. Domínio contínuo retangular fechado, L<U e amplitude U−L finita positiva por eixo. R-SEM não recebe limites contínuos (tuplas vazias). Domínios discretos provêm do spec canônico, não da frequência observada. Código 5 de Internal Structure permanece na inspeção/evidência T3.2; `generator_rows()` bloqueia integralmente referência com essa exceção. Não excluir, imputar, reclassificar, permitir código 5 na emissão ou alterar `integration.py`. Categorias documentais não observadas podem ser propostas pelo operador nominal; isso não prova plausibilidade conjunta. A referência inteira deve ser admissível no domínio escolhido antes do ajuste. Nenhuma inferência de unidades, relações físicas ou limites clínicos.

## 5. Escalas, embedding e distância

Separar dois espaços, sem dupla estimação: (a) T3.2 ajusta mediana/IQR (tipo 7, fallback 1 se zero) exclusivamente no treino; R-SEM possui transformação identidade explícita; R-MIX usa z apenas para operadores e modelos contínuos. (b) embedding de distância, derivado deterministicamente dos domínios declarados, calculado a partir de genes brutos; não ajustar parâmetros pelo teste. Pré-computar z e embedding da referência uma vez; validação posterior pode recalcular para conferir relação, nunca refazer fit. Round-trip contínuo rel_tol=abs_tol=1e-12, discretos exatamente preservados. Rejeitar parâmetros, amplitudes ou resultados não finitos.

Para p=8 (SEM) ou 11 (MIX), cada gene tem peso 1/p na distância quadrática. Componentes do embedding: contínuo `((x−L)/(U−L))/sqrt(p)` (dividir em duas etapas para evitar overflow do denominador); ordinal `(x−1)/(4*sqrt(p))`; nominal vetor one-hot do domínio completo na ordem canônica, dividido por `sqrt(2*p)`. Dimensão d=6+4+6=16 (SEM) ou 19 (MIX). Para duas linhas válidas:

`D(x,y) = ||E(x)−E(y)||₂ = sqrt((sum δ_j²)/p)`

com δ contínuo `abs(x−y)/(U−L)`, ordinal `abs(x−y)/4`, nominal `1[x≠y]`. A faixa matemática é [0,1], sujeita a arredondamento de ponto flutuante; não clipping. Testar distância zero, simetria, desigualdade triangular, extremos, diferença nominal independente do código e invariância à permutação consistente dos rótulos no cálculo da distância (não exigir replay idêntico por seed após recodificação). A equidistância ordinal é hipótese matemática artificial. Peso igual por gene não é peso igual por família e pode dar maior peso agregado aos seis ordinais. Não usar energia de recortes distintos como ranking comparável; R-GEO histórico permanece em z robusto.

## 6. Interfaces candidatas (não implementadas)

| Interface | Responsabilidade |
|---|---|
| `TypedDomain(spec, lower, upper)` | Spec canônico SEM/MIX, limites de contínuos conforme seção 4; `contains(row)` sem reparação e `embed(row)` para linhas admissíveis |
| `TypedBudget(...)` | Tetos da seção 10, inteiros estritos, limites efetivos não maiores que os congelados |
| `TypedConfig(population, generations, seed, k, crossover, mutation, sigma)` | Parâmetros explícitos; sigma=0 em R-SEM, sigma>=0 finito em R-MIX; sem defaults científicos |
| `prepare_typed(view, receipt, schema, representation, *, recorte, domain, budget)` | Aceita apenas train e R-SEM/R-MIX; chama adaptador e ajuste uma vez; retorna `(TypedTrainingContext, ReferenceEvidence)` separados |
| `TypedTrainingContext` | `TrainingReference`, spec/domínio, transformação congelada, linhas z (tipadas), embeddings, orçamento e tempo do ajuste; sem IDs ou evidência de custódia |
| `evolve_typed(context, config)` | `TypedEvolutionResult` com ledger completo, sobreviventes, população final, contadores e tempos |
| `fit_typed_baselines(context)` | Empírico, marginal e terceiro modelo específico; ajuste uma vez por contexto; nenhum retorno parcial |
| `sample_typed(context, model, *, size, seed, budget)` | População bruta completa, contadores de emissão e fallback, tempo; modelo vinculado ao contexto |
| `describe_typed(context, population, *, comparison=None, budget)` | Avaliação de qualidade integral, referência externa artificial opcional, agregados separados |
| `evaluate_typed(context, reference_train, generated_train, reference_test, generated_test, *, budget, control=None)` | kNN e logística externos, entradas balanceadas e explícitas; não chama gerador nem retorna feedback ao fitness |

Módulos candidatos `lung_nodule_ga/typed_integration.py` e `lung_nodule_ga/typed_evaluation.py`. Contexto e resultados sensíveis congelados (`repr=False`), referências e parâmetros internos imutáveis; nenhum `asdict` amplo, log de genes ou localizadores. Em cada consumo validar tipo/spec, dimensões, domínio, parâmetros de transformação, relação raw/z/embedding e orçamento, sem refazer ajuste; validar vínculo e invariantes de modelo. Não aceitar origem integral, val/holdout, R-GEO ou matriz arbitrária pela API pública de preparo. Helpers unitários podem receber dados inventados em teste, não constituem nova API de produção. Códigos fixos candidatos `TYP-E001` entrada/recorte, `002` domínio/exceção, `003` transformação/aritmética de geração, `004` orçamento/configuração, `005` ajuste/modelo, `006` amostragem esgotada, `007` avaliação, `008` integridade/ledger. Encapsular falhas previsíveis sem encadear valores externos, caminhos, IDs ou hashes; nenhuma saída parcial de sucesso. Erro numérico aborta; rejeição de domínio finita é evento contabilizado. Não confundir proteção de representação com controle de acesso.

## 7. Evolução tipada

NSGA-II puro: minimizar média das k menores D à referência completa e negativo da menor D. Duplicatas de treino e coincidências permanecem; não excluir vizinho idêntico. G0 reamostra linhas brutas uniformemente com reposição e fonte posicional. Usar ranking/crowding/torneio/sobrevivência históricos sem alterar desempates. RNG `Random(seed)` privado; ordem de sorteio definida antes do código: por proposta, dois torneios, um Bernoulli de crossover, se ativo e MIX alfa uniforme único, se ativo um doador 0/1 por gene discreto em ordem canônica; se inativo todos doadores=0. Sortear máscara Bernoulli por gene em ordem canônica; depois aplicar mutações nessa ordem. R-SEM não sorteia alfa nem consome RNG gaussiano; sigma=0 obrigatório. Contínuos: cruzamento aritmético convexo em z e mutação gaussiana N(0,sigma²) em z. Ordinais: escolher uniformemente entre vizinhos ±1 válidos (extremidade tem um vizinho); nominais: escolher uniformemente categoria documental distinta, inclusive não observada. No crossover inativo, genes discretos vêm do primeiro pai; sem interpolação, clipping ou arredondamento discreto. Para componentes contínuos inalterados em z relativamente ao primeiro pai, manter escalar bruto original; inverter apenas quando necessário (pode usar inversa T3.2 da tupla e restaurar componentes inalterados), preservando discretos. Testar igualdade, não equivalência aproximada, de cópias. Não fazer ida/volta de R-SEM. Se candidato finito fora do domínio bruto, registrar uma rejeição sem custo/retry; erro numérico não vira rejeição ordinária. Gerações seguintes escolhem N sobreviventes de pais+filhos válidos; todos rejeitados → pais preservados.

Ledger mínimo: ID sequencial, geração, genes brutos, custos ou ausência, dois pais, fonte G0, alfa (None em SEM), doadores discretos em ordem, máscara por gene, igualdade com primeiro pai, código de rejeição, histórico dos IDs sobreviventes, configuração, escala e contadores. G0 não tem pais/doadores de crossover; fonte exata. Descendentes só referenciam sobreviventes da geração anterior; `P=N(G+1)`, avaliadas+rejeitadas=P, N finais admissíveis, G+1 estados, IDs únicos por estado, custos apenas para propostas válidas. Replay na mesma plataforma igual em ledger, genótipos, custos, contadores, sobrevivência, excluindo tempos. IDs internos resolvíveis para origem apenas em custódia, nunca em logs. Não interpretar novidade como privacidade.

## 8. Baselines por recorte

| Método | Regra |
|---|---|
| `empirical` (ambos) | Amostra linhas brutas uniformemente com reposição; preserva multiplicidade e cópias exatamente |
| `independent_marginals` (ambos) | Sorteia cada coluna bruta independentemente com reposição; domínio produto garante admissibilidade estrutural; não preserva dependência necessariamente |
| `joint_discrete` (SEM) | Perfis completos observados s, ordenados lexicograficamente apenas para enumeração; peso n_s+1; probabilidade (n_s+1)/(m+q), q perfis observados; nenhum perfil não observado |
| `conditional_gaussian` (MIX) | Mesmo sorteio de perfil observado; normal 3D em z condicionada ao perfil; média local; covariância ML completa local + .01 I se n_s>=5, senão covariância ML agrupada de toda a referência + .01 I; Cholesky e finitude verificadas |

O espaço teórico discreto contém 5^6×4×6=375.000 perfis, mas só agrupar perfis observados; não enumerar produto. `joint_discrete` é reponderação de perfis observados, não modelo capaz de inovar combinatoriamente. O condicional pode inovar geometricamente, mas preserva suporte discreto observado; fallback não é imputação de dados. Usar `_fit_gaussian_numeric` 3D canônico sem modificação; calcular média local para grupos raros e reutilizar fator agrupado, sem covariância local desnecessária. Validar pesos positivos, soma m+q, grupos e parâmetros, finitude e diagonal Cholesky positiva; não recalibrar por teste. Ordem de sorteio: perfil via `rng.choices` com pesos inteiros e k=1, depois três normais padrão pelo `Gaussian.draw`; inversa contínua T3.2 com perfil intacto. Se fora do domínio finito, rejeitar e sortear novamente perfil+geometria, não manter perfil por força; distribuição emitida é condicionada à aceitação. Até 6400 tentativas por população, ou limite mais restritivo; esgotamento aborta sem população parcial, sem seed substituta ou fallback de método. Empírico, marginais e conjunto discreto têm exatamente N tentativas. Registrar contagem de perfis/grupos raros, ajuste, tentativas/aceitas/rejeitadas, fallback tentado/aceito (somente MIX) e tempos; nenhum perfil/valor individual nos logs. Ajuste e amostragem com RNG privado, mesmos N e contexto por recorte; não afirmar orçamento computacional equiparado.

## 9. Avaliação externa

Qualidade de populações completas (sem seleção favorável): para treino e comparação externa opcional de forma independente, W1 contínua por amplitude (unidades normalizadas, MIX apenas), W1 ordinal por 4, TV nominal por atributo (metade da soma absoluta de diferenças de frequência), energia V no embedding (`2*mean_cross−mean_within_reference−mean_within_population`, diagonais incluídas), Spearman bruto entre todos os pares de contínuos/ordinais (15 SEM; 36 MIX; constante → null); TV conjunta de todos os 28 pares discretos (ordinal–ordinal, ordinal–nominal, nominal–nominal) e, em MIX, dos 24 pares contínuo–discreto após binarizar contínuo em ponto médio do domínio (`x >= L+(U−L)/2`), sem ajustar bins. TV contingência só sobre união de chaves observadas. Sem Pearson ou ordem aritmética nominal. Reportar por atributo/par e médias por família (família inexistente → null, não zero). Energia negativa pequena preservada/sinalizada conforme regra histórica de `energy`; abaixo de −1e-12×max(1,termos) é erro, não clipping. 

Novidade/cobertura sempre relativamente ao treino: média/mediana do menor D, média da menor D reversa treino→gerados; em MIX adicionalmente média/mediana da menor distância contínua RMS das três diferenças normalizadas por amplitude, com busca independente (não usar vizinho misto por conveniência). Coincidências numéricas exatas de linha bruta, fração/número de linhas únicas, perfis discretos inéditos (fração de linhas cujo perfil não pertence ao treino; número de perfis inéditos distintos e número/fração de perfis únicos na população). Em SEM, coincidência de perfil equivale à de linha e não implica vazamento. Denominadores explícitos; quantis contínuos normalizados, distribuição ordinal/nominal comparada por W1/TV; contagem de violações. `describe_typed` exige linhas estruturalmente bem formadas, finitas e no domínio para calcular embedding; população inválida aborta TYP-E007 em vez de gerar métricas parciais. Diagnóstico separado de violações pelo domínio antes da avaliação (contagem nas emissões e testes negativos); relatório válido inclui zero. Comparação externa também admissível. Sem inferência clínica.

Discriminação: classe 0 referência artificial, 1 gerada; treino/teste externos distintos por papel, balanceados, sem uso de seleção integral ou reserva. Mesmo embedding congelado, kNN k=5, empate fracionário na fronteira, limiar escore >=.5; BA, AUC por pares (meio crédito no empate), sensibilidade/especificidade. Logística quadrática: intercepto, d lineares, todos os produtos i<=j em ordem lexicográfica de índices, `h=1+d+d(d+1)/2` (153 SEM, 210 MIX). Inicialização zero, 400 atualizações batch, taxa .1 (F6 M5, escolha candidata, não .03 de T3.3), L2=.01 exceto intercepto; sigmoide estável, sem ajuste de features/hiperparâmetros pelo teste, sem certificar convergência. Controles negativos de mesma lei e positivos por intervenção discreta dentro do domínio conforme plano; nenhum rótulo de controle permite contornar domínio. Limiar exato só para oráculos analíticos conhecidos; nenhuma meta de BA/AUC dos geradores/controles estocásticos. BA/AUC abaixo de .5 não é prova de indistinguibilidade; nenhuma realimentação ao motor.

## 10. Orçamento candidato

Tetos por chamada (engenharia, não garantia de memória/tempo). `m` treino, `N` saída, `G` gerações, `P=N(G+1)`, `r` comparação externa, `a,b` totais de treino/teste discriminativo, `n0,n1` classes teste, `q` perfis observados. Inteiros estritos; configuração pode restringir, nunca aumentar máximos. Preflight antes de trabalho oneroso, sem truncar referência, mudar métrica ou materializar matriz completa de distâncias.

| Recurso | Limite/regra |
|---|---|
| Referência | 6<=m<=8192; 1<=k<=min(m,4096); 1<=q<=m |
| População/gerações/seed | 2<=N<=256; 0<=G<=1000; seed 0..2^64−1 |
| Operadores | crossover/mutation [0,1]; sigma finito >=0 (SEM=0) |
| Propostas | P<=100000 |
| Fitness | P*m<=10000000 distâncias tipadas; efetivas=avaliadas*m; d<=19, até 190 milhões de termos de coordenada no teto |
| Pareto | G*[C(N,2)+C(2N,2)]<=20000000 pares (limite planejado, não contagem total de ordenação) |
| Ajuste por perfis | <=8192 linhas/perfis; no MIX até 6m<=49152 contribuições de médias e 18m<=147456 produtos centrados de covariância (limites superiores; pooled + locais frequentes), até q+1<=8193 fatorizações 3D; SEM só contagem |
| Amostragem | N<=tentativas<=6400 para condicional; outros exatamente N; nominal 1600 por condicional |
| Qualidade | `m²+N²+3mN + [r²+N²+rN se externa]` distâncias tipadas + `mN` distâncias contínuas adicionais se MIX; total <=10000000; contadores separados e total |
| Dependências | `b_pairs*(m+N + [r+N se externa])<=1000000` contribuições de contingência, b_pairs=28 SEM ou 52 MIX; Spearman/W1 têm ordenações adicionais limitadas por tamanhos, não contadas nesse teto |
| kNN | a*b<=1000000 distâncias |
| Logística | 400*a*h<=3000000 contribuições de gradiente; h<=210; prever adicionalmente construção de features, logits e predição; cap distinto do GEO |
| AUC | n0*n1<=1000000 pares por avaliador; dois avaliadores reportados |

Contagem de qualidade assume implementação histórica de energia V com uma avaliação de cada par cruzado (multiplicada por dois), e buscas ida/volta separadas; se implementar reuso, declarar contagem efetiva e preservar teto, sem fingir trabalho não executado. Os oráculos nominais do plano fixam essa contabilidade sem reuso para a primeira versão. Ajuste agrupado usa covariância global uma vez e covariâncias apenas de grupos frequentes; contabilizar operações conforme fórmula e fatorizações efetivas. Teto de propostas/distâncias não implica capacidade para qualidade quadrática em m=8192. Registrar limites e contadores observados, custo de ajuste e emissão/avaliação separadamente; registrar custos previstos onde não instrumentados. Orçamento não é certificado de complexidade total. A matriz de testes deve exercitar limites reduzidos e referências amplas leves, sem testar máximos onerosos por força.

## 11. Critérios candidatos CT3.4-01–14

| ID | Evidência exigida |
|---|---|
| CT3.4-01 | Diff no escopo autorizado; harness e logs exclusivamente artificiais; legado preservado |
| CT3.4-02 | Train/recibo T3.2, 8/11 genes ordenados, multiplicidade, evidência separada, recorte explícito |
| CT3.4-03 | Tipos/domínios, código 5 preservado em inspeção e bloqueado antes de ajuste, rejeição sem reparação |
| CT3.4-04 | Oráculos de embedding/distância, d/p corretos, nominal sem ordem, limites e equidistância explicitada |
| CT3.4-05 | Fit único, identidade SEM, robusta MIX, crossover/mutação tipados, preservação de cópias e RNG |
| CT3.4-06 | NSGA-II SEM, ledger e população completa, custos corretos, G0 e gerações válidas |
| CT3.4-07 | NSGA-II MIX, mesmas invariantes, rejeição finita e ausência de retry/clipping |
| CT3.4-08 | Três baselines por recorte, oráculos de suporte, pesos, fallback raro, regularização, falhas e contadores |
| CT3.4-09 | Métricas tipadas completas, comparação externa separada, oráculos não triviais e tratamento de constantes |
| CT3.4-10 | kNN/logística externos, oráculos, controles, treino/teste distintos e sem reajuste/feedback |
| CT3.4-11 | Genealogia, preflight, contabilidade, referências amplas, falhas sanitizadas, isolamento e replay |
| CT3.4-12 | Evidência nominal sanitizada por método/seed/recorte/plataforma; comparação numérica e preservação de resultados negativos |
| CT3.4-13 | 748 casos históricos nominalmente preservados; testes novos e CI Windows/Ubuntu no SHA candidato; auditoria da matriz de testes |
| CT3.4-14 | Aceite expresso e autorização de merge, integração e reconciliação dos cinco ambientes; sem abertura do portão real |

Os critérios são candidatos; nenhum foi avaliado nesta elaboração. Divergências de CI/evidência requerem investigação e autorização pertinente antes do aceite. Equivalência de agregados não é identidade bit a bit de genealogias, nem validação científica.

## 12. Fontes canônicas consultadas

Todos os caminhos abaixo são relativos à baseline `c511a0888a3eaca3e02ab6099153065360caa68e`, consultada diretamente no GitHub. As novas escolhas estão identificadas como propostas e não alteram esses documentos.

| Caminho | Blob Git |
|---|---|
| `docs/metodologia/CONTRATO_T3_2_ADAPTADOR_TIPADO.md` | `8acb0c9d676b814150a750985d6574026a411155` |
| `docs/metodologia/CONTRATO_T3_3_INTEGRACAO_CONTINUA.md` | `21148b1e8530dbdb04f67ae3f0fbdb3fe5b48ab2` |
| `docs/metodologia/PLANO_T3_3_INTEGRACAO_CONTINUA.md` | `df09fcf644cfda23c9aea699296a7aefed58cc73` |
| `docs/metodologia/PROTOCOLO_M5_TYPED.md` | `b0dec45377d0babe75df9d62152bb09353bd5c22` |
| `docs/metodologia/PROTOCOLO_F6_COMPARE.md` | `b19c42254565e83ecab5817d2b93aad378911942` |
| `docs/metodologia/PROTOCOLO_F7_ROBUST.md` | `0df0380b2f206ae43baa33e0523257882d9c11c4` |
| `docs/metodologia/PLANO_TRANSICAO_DADOS_REAIS.md` | `147de0f05adff232ca46f4b4caf012745e11f93e` |
| `docs/dados/representacao_candidata.json` | `40afb9be5d82fcfc81f5655e0c629ec70ce907f3` |
| `docs/dados/schema.json` | `ba9d30afaf1f1d05d5f8dc48ab331c876c17945b` |
| `lung_nodule_ga/integration.py` | `97cd8a4a2be4b04e830b76eab3393944939823cf` |
| `lung_nodule_ga/artificial_mixed.py` | `4e2fca6e8245fc09ad2c6929fc0279c7ec2b6332` |
| `lung_nodule_ga/artificial_baselines.py` | `cdf404a611c35386baf714da37425dc4cd56f6bc` |
| `lung_nodule_ga/artificial_comparison.py` | `e32da85fd08219f658403222ab0e21873746196d` |
| `lung_nodule_ga/geo_integration.py` | `342347e827c26f0426c441a66de20b504ecc8319` |
| `lung_nodule_ga/geo_evaluation.py` | `d30a3b1847f2eaef08d8cf9171d86ab503dedf35` |
| `tests/test_geo_integration.py` | `80048162b65737eed3ce270576ab616c14de6b3c` |
| `tests/test_geo_evaluation.py` | `74763e916e10f57b5da3de9b21202d6f7b44e321` |

[Árvore canônica da baseline](https://github.com/fmfelipemartins/lung-nodule-ga/tree/c511a0888a3eaca3e02ab6099153065360caa68e). Nenhuma fonte real foi aberta nesta elaboração. Nenhuma implementação, publicação, execução ou mudança de estado oficial.
