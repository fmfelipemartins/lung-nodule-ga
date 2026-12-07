# Plano de validação integrada candidato — T3.5

**Lung Nodule GA · PPGCC/IFCE · revisão 0.1-candidate · 07/12/2026**  
**Estado:** MINUTA — não vigente; sem implementação, publicação, execução ou merge autorizados por este documento.  
**Baseline:** `ddc5cec7ad6d3e43df0317c384f60f5c8c941cf8`, árvore `470280dc7b44629397f9f1aefd50a708485b1680`; PR #34 integrado, [LNG-EVT0097](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A100:L100). 900 casos históricos, 31.875 aprovações acumuladas, 79/81 suítes integrais (duas falhas históricas preservadas).  
**Documento associado:** [Contrato T3.5](CONTRATO_T3_5_VALIDACAO_INTEGRADA.md).

## 1. Estratégia de implementação candidata

Realizar uma única intervenção incremental, branch candidata `feat/t3-5-validacao-integrada`, sem merge intermediário. Preservar os 93 blobs históricos, código e resultados das CIs anteriores, dependências e workflow; usar interfaces existentes. Se a fachada não resolver a incompatibilidade sem alteração histórica, interromper e propor escopo adicional. Não alterar código ou documentos oficiais nesta elaboração. Não pressupor número de futuro PR.

| Caminho candidato | Responsabilidade |
|---|---|
| `docs/metodologia/CONTRATO_T3_5_VALIDACAO_INTEGRADA.md` | Especificação aprovada |
| `docs/metodologia/PLANO_T3_5_VALIDACAO_INTEGRADA.md` | Plano aprovado |
| `lung_nodule_ga/integrated_validation.py` | Fachada, agenda, contadores e esquemas de agregados |
| `lung_nodule_ga/artificial_pairing.py` | Mapa/reversão intrarregistro exclusivamente artificial |
| `lung_nodule_ga/integrated_persistence.py` | Escrita e verificação explícitas, inventário fechado |
| `tests/test_integrated_validation.py` | Fixture, nominal, escala, fronteiras, evidência, regressão de integração |
| `tests/test_artificial_pairing.py` | Oráculos de invariância, reversibilidade e isolamento de grupos |
| `tests/test_integrated_persistence.py` | Ciclo de custódia, adulterações e falhas injetadas |

Reutilizar as interfaces `prepare_geo`/`prepare_typed`, `fit_*_baselines`, `sample_*`, `evolve_*`, `describe_*`, `evaluate_*` e o núcleo existente. Não copiar matemática de operadores, distâncias, Pareto, EM ou avaliação. Não importar módulos de testes como dependência de produção. Fixture futura pode reproduzir literalmente a lei histórica em helper de teste, com oráculo de equivalência, sem editar testes antigos. Preferir Pythonic, nomes claros, type hints e comentário explicativo na mesma linha sempre que possível. Nenhum artefato de execução ficará rastreado no Git.

## 2. Fixture INTEGRATION-ENG-v0.1

Reproduzir a origem TYPED-ENG-v0.1 de T3.4 para permitir projeção comum, não confundir com a lei RGEO-ENG-v0.1 de T3.3. O nome identifica o novo ensaio, não uma alteração da fixture histórica. Todos os valores são inventados independentemente de dados ou estatísticas clínicas.

64 pacientes fictícios p=1..64, um registro lógico por paciente, duas anotações a=0,1. Identificadores `FAKE-T-P001`…`FAKE-T-P064`, `FAKE-T-STUDY`, `FAKE-T-SERIES`, `FAKE-T-NODULE`; ordem p crescente e a posicional. Schema e representação versionados. CSV em temporário UTF-8, cabeçalho identificadores seguido de campos de anotação na ordem do schema, LF, listas com repr seguro. Centroide [1,2,3] e malignidade 1 em ambas posições, excluídos do genótipo. Nenhum código 5 desconhecido na nominal. Variantes negativas separadas (código 5, inválidos, duplicatas, metadados alterados) não modificam origem nominal.

### 2.1. Lei exata

n=p−1, // divisão inteira e % resto. Para a=0, s=(1,2,3,4,5,1,1,1). Para a=1, s=(2+n%4, 1+n%5, 1+(n//5)%5, 1+(n//25)%5, 1+(n+2)%5, 1+(2*n+2)%5, 1+n%4, 1+n%6). Os seis primeiros são ordinais; os dois últimos nominais. Em cada anotação sortear u,v,w nessa ordem por `Random(701).uniform(-1,1)` na construção da origem. Com s1=primeiro ordinal, c1=Internal Structure:

- diâmetro = 12 + .5*(s1−3) + 1.5*u;
- área = 60 + 4*(s1−3) + 6*u + 3*v + (c1−2.5);
- volume = 250 + 20*(s1−3) + 30*u + 10*v + 5*w + 5*(c1−2.5).

Manter ordem de operações e ausência de arredondamento. Domínio artificial fechado [6,18] × [30,90] × [120,380]; s1 ∈ [1,5], c1 ∈ [1,4]. Lei contida no domínio (limites analíticos [9,5;14,5], [41,5;78,5], [157,5;342,5]); não impõe física clínica. R-GEO = primeiros três, R-SEM = últimos oito, R-MIX = os onze, com mesma ordem e multiplicidade. R-SEM mantém ordinais 1–5, Internal Structure 1–4 e Calcification 1–6; código nominal não é magnitude.

### 2.2. Cadeia de seleção e oráculos

`load_records → expand_records → curate_records → split_records(SplitConfig(712,(2,1,1))) → prepare_partition(...,"train")`. Cotas esperadas: 32/16/16 pacientes e 64/32/32 anotações, disjunção por paciente. Conferir, não pressupor. Apenas treino segue para preparo dos três contextos; não materializar reserva nem validação para geração ou avaliação nominal. O harness verifica a atribuição e o vínculo com o registro de origem separadamente. Mesmo view/receipt validado, evidências separadas do motor. `GEO=MIX[:3]`, `SEM=MIX[3:]` para cada posição. A escala de GEO e a parte contínua de MIX devem coincidir no mesmo treino; isso não iguala o espaço de distâncias. SEM usa identidade contínua.

Oráculos TYPED nominal preservados: q=33 perfis (32 ocorrências do comum, 32 perfis singletos); soma de pesos 97, comum 33/97, raros 64/97 antes de aceitação. MIX 32 perfis raros, 1 modelo local frequente, 1 pooled, duas fatorizações, 384 contribuições de médias e 864 produtos de covariância. Não impor frequência de emissão exata. Ajuste GMM GEO: 3×51×64=9792 avaliações componente-linha; 50 atualizações EM. Preservar falhas de ajuste, não reduzir componentes. Cada contexto preparado e cada conjunto de baselines ajustados uma vez; não refazer entre seeds ou papéis.

### 2.3. Conjuntos externos e controles

Gerar cada conjunto externo de N linhas por `Random(seed)`: em cada linha sortear p=1+rng.randrange(64), a=rng.randrange(2), e u,v,w na ordem da lei. Projetar a mesma coleção bruta em cada recorte, preservando objetos distintos entre os quatro papéis. Não são pacientes externos nem materialização de partição da Fundação; independência do RNG não implica independência clínica. Referências treino/teste discriminativo vêm de chamadas distintas; coincidências de valores admissíveis. Controle negativo: outras amostras da mesma lei. Positivo GEO: aplicar deslocamento +8 larguras congeladas da primeira coordenada bruta aos negativos de treino e teste, podendo exceder domínio somente nesse controle explícito. Positivo SEM/MIX: substituir os oito discretos por (5,5,5,5,5,5,4,6) mantendo geometria; perfil admissível ausente da lei nominal. Preservar diferença de desenho; não exigir força equivalente nem BA/AUC exata dos controles estocásticos. Oráculos analíticos de discriminadores são testes próprios. Controles não alimentam ajuste nem fitness.

## 3. Ensaio nominal

| Configuração candidata | Valor |
|---|---|
| Ordem dos recortes | GEO, SEM, MIX |
| Ordem métodos GEO j=0..4 | nsga2, empirical, independent_marginals, gaussian, gmm_diagonal |
| Ordem métodos SEM/MIX j=0..3 | nsga2, empirical, independent_marginals, joint_discrete / conditional_gaussian |
| Seeds base s | 17, 31 |
| m, N, G, k | 64, 16, 4, 5 |
| Crossover | .9 em todos |
| Mutação por gene | GEO=1/3, SEM/MIX=.2 |
| Sigma em z | GEO/MIX=.15; SEM=0 |
| Tentativas paramétricas | 1600 por população |
| Avaliadores | kNN k=5; logística quadrática 400 passos, taxa .1, L2 .01; regras canônicas por recorte |

Seeds de geração teste/treino GEO: `100000+100*s+j` / `200000+100*s+j`. SEM/MIX preservam h=0/1 de T3.4: `1000000+10000*h+100*s+j` / `2000000+10000*h+100*s+j`. Referências externas treino/teste `300000+s` / `400000+s`; controles negativos treino/teste `500000+s` / `600000+s`. Positivo deriva deterministicamente dos negativos. Teste gerado primeiro e treino gerado depois em cada braço. Geradores RNG privado; nenhum hash/identificador como seed; sem nova seed em falha. Comparação de qualidade do papel teste frente ao treino integral e referência externa teste; discriminação com duas classes balanceadas de 16 em cada papel. Cada método gera duas populações; NSGA-II são duas evoluções distintas por seed e recorte, não avaliações subordinadas da mesma evolução. Depois de todos os braços, um replay da primeira evolução teste por recorte (s=17, j=0), sem novo relatório; comparar ledger integral/final/histórico/contadores excluindo tempos.

### 3.1. Orçamento nominal por plataforma (previsão, não resultado)

| Operação | GEO | SEM | MIX | Total |
|---|---:|---:|---:|---:|
| Contextos / conjuntos de baselines | 1 | 1 | 1 | 3 |
| Evoluções | 4 | 4 | 4 | 12 |
| Propostas (80 por evolução) | 320 | 320 | 320 | 960 |
| Fitness distâncias — teto | 20480 | 20480 | 20480 | 61440 |
| Pares dominância — teto | 9856 | 9856 | 9856 | 29568 |
| Populações geradas | 20 | 16 | 16 | 52 |
| Linhas geradas | 320 | 256 | 256 | 832 |
| Populações baseline | 16 | 12 | 12 | 40 |
| Linhas baseline | 256 | 192 | 192 | 640 |
| Tentativas baseline — teto | 12928 | 192 | 6528 | 19648 |
| Avaliações componente-linha GMM | 9792 | 0 | 0 | 9792 |
| Relatórios de qualidade | 10 | 8 | 8 | 26 |
| Distâncias qualidade — total | 81920 | 65536 | 73728 | 221184 |
| Contingências tipadas | 0 | 25088 | 46592 | 71680 |
| Avaliações discriminativas (inclui controles) | 14 | 12 | 12 | 38 |
| Distâncias kNN | 14336 | 12288 | 12288 | 38912 |
| Contribuições gradiente | 1792000 | 23500800 | 32256000 | 57548800 |
| Pares AUC (dois avaliadores) | 7168 | 6144 | 6144 | 19456 |

Cada evolução P=16×5=80; fitness ≤80×64=5120; pares Pareto ≤4×(120+496)=2464. Cada relatório base Q=64²+16²+3×64×16 + (16²+16²+16×16)=8192; MIX +1024. Contingências por relatório SEM=28×112=3136, MIX=52×112=5824. Discriminação a=b=32, kNN=1024, h=10/153/210, gradiente=400×32×h; AUC=256 pares por avaliador. Empírico/marginais e conjunto discreto exatamente N; GEO 8 populações paramétricas até 12800 tentativas +128 não paramétricas; MIX 4 condicionais até 6400 +128 não condicionais. Replays separados: 3 evoluções, +240 propostas, ≤15360 fitness, ≤7392 pares Pareto, 48 linhas; sem ajuste, avaliação ou relatório adicional. Todos os números distinguem limites e contadores efetivos.

## 4. Matriz de escalabilidade candidata

Uma passagem medida por célula e recorte, sem produto cartesiano. Mesma lei da §2, estendida para p=1..m na origem (n=p−1, fórmulas inalteradas), identificadores únicos com largura suficiente, dois registros de anotação por paciente dentro de um registro lógico; para m par, SplitConfig(712,(2,1,1)) dá m/2 pacientes de treino e m anotações de treino. A fórmula de perfil pode repetir em escala; não impor q=1+m/2. RNG de origem `Random(701)` novo por tamanho; gerar de forma independente do nominal. Referências não derivadas de estatísticas reais. Construir uma cadeia por tamanho, preparar um contexto por recorte. Aumentos de N/G reutilizam contexto m=256. Nenhum uso de holdout mesmo fictício na geração/avaliação; só atribuições de grupos para oráculos.

### 4.1. Escala de referência, população e gerações

Em B01–B06, por recorte: uma evolução NSGA-II com k=5, mesmos operadores do nominal e seed `7000000+10000*i+100*b` (i=0/1/2 GEO/SEM/MIX, b=1..6); uma amostragem empírica de N com seed anterior+1; avaliar qualidade somente da população evolutiva e somente frente ao treino quando previsto. Ajustar todos os baselines uma vez por contexto de m=64/256/1024/2048 para medir preparação e ajuste; não medir emissão paramétrica nessas escalas (nominal já verifica). Em B05/B06 reusar ajuste B02. Para B07/B08 preparar contexto e exercer recusa de qualidade com N=16 população admissível inventada pela lei (sem gerar via motor, sem fit de baseline). Para B09 usar view artificial malformada com 8193 posições inertes, validar recusa antes de inspecionar linhas ou recibo; não executar cadeia para cardinalidade acima do teto. O teste é de prioridade do preflight, não prova de validade da seleção malformada.

| ID | m | N | G | Preparar/fit | Evolução + empírico | Qualidade treino | P | Pm | Pareto teto |
|---|---:|---:|---:|---|---|---|---:|---:|---:|
| B01 | 64 | 16 | 1 | Sim | Sim | Executar | 32 | 2048 | 616 |
| B02 | 256 | 16 | 1 | Sim | Sim | Executar | 32 | 8192 | 616 |
| B03 | 1024 | 16 | 1 | Sim | Sim | Executar | 32 | 32768 | 616 |
| B04 | 2048 | 16 | 1 | Sim | Sim | Não prevista (custo) | 32 | 65536 | 616 |
| B05 | 256 | 32 | 1 | Reuso B02 | Sim | Executar | 64 | 16384 | 2512 |
| B06 | 256 | 16 | 4 | Reuso B02 | Sim | Executar | 80 | 20480 | 2464 |
| B07 | 4096 | 16 | — | Preparar só | Não prevista | Recusar por teto | — | — | — |
| B08 | 8192 | 16 | — | Preparar só | Não prevista | Recusar por teto | — | — | — |
| B09 | 8193 | — | — | Recusar cedo | Não executar | Não executar | — | — | — |

B04 qualidade seria admissível pelo teto de distâncias (4.292.864 GEO/SEM, 4.325.632 MIX); omissão é pré-especificada para limitar CI, não recusa ou medição. B07/B08 Q excede 10 milhões em todos recortes; exigir erro de orçamento antes da primeira chamada quadrática (espionar rotina pertinente), sem truncar. B09 recusa antes de ajuste e inspeção; não afirmar capacidade operacional total para 8192. Em B01–06 todos os dados são artificiais, sem meta de desempenho gerativo.

| Qualidade B01/B02/B03/B05/B06 | GEO/SEM por relatório | MIX por relatório |
|---|---:|---:|
| B01 | 7424 | 8448 |
| B02 | 78080 | 82176 |
| B03 | 1097984 | 1114368 |
| B05 | 91136 | 99328 |
| B06 | 78080 | 82176 |

Totais B01–09 (três recortes): 18 preparações (seis tamanhos × três), 12 ajustes de conjuntos de baselines, 18 evoluções, 816 propostas, ≤436224 distâncias fitness, ≤22320 pares Pareto, 18 amostragens empíricas com 336 linhas/tentativas, 336 linhas evolutivas (36 populações/672 linhas); 15 relatórios, 4091904 distâncias de qualidade e 156160 contribuições de contingência. GMM: 153×(64+256+1024+2048)=518976 avaliações componente-linha; MIX ajuste: até 20352 médias, 61056 produtos centrados, 3396 fatorizações (limites derivados de 6m,18m,m+1); contabilizar efetivo. B07/B08 total seis recusas de qualidade, B09 três recusas de preparo. Não medir tempo de geração/ajuste que não ocorreu; usar null e status `not_planned` ou `expected_refusal`. Avaliar cardinalidades antes de operações onerosas. Registrar tempos de cadeia/preparo/ajuste/geração/qualidade separadamente; sem comparações de custo como equivalência científica.

### 4.2. Escala de avaliação discriminativa

Usar contextos B01 (m=64), sem ajuste novo e sem geração evolutiva. Quatro conjuntos inventados por lei externa, dois por classe/papel, RNG próprio; para cada n e papel t=0..3, seed `8000000+100*n+t`, compartilhando lei bruta entre recortes, objetos distintos. rótulo de controle negativo explícito (mesma lei para ambas classes). n=8,16,24,32,64 linhas por classe em treino e teste, a=b=2n. kNN=4n², gradiente=800nh, pares AUC por avaliador=n². Usar oráculos de cálculo do teto antes de chamar discriminadores. Nenhuma meta de BA/AUC. Medir ambos avaliadores juntos e custo previsto por avaliador, tempos separados somente se instrumentação não alterar cálculo.

| n | GEO h=10 | SEM h=153 | MIX h=210 |
|---:|---|---|---|
| 8 | 64000, executar | 979200, executar | 1344000, executar |
| 16 | 128000, executar | 1958400, executar | 2688000, executar |
| 24 | 192000, executar | 2937600, executar | 4032000, recusar |
| 32 | 256000, executar | 3916800, recusar | 5376000, recusar |
| 64 | 512000, executar | 7833600, recusar | 10752000, recusar |

Valores na tabela são contribuições de gradiente planejadas; limites GEO 2 milhões, SEM/MIX 3 milhões. Dez avaliações efetivas e cinco recusas esperadas; 28928 distâncias kNN, 11059200 contribuições de gradiente e 14464 pares AUC para dois avaliadores. Casos leves adicionais de fronteira: SEM 24 admissível e 25 recusado, MIX 17 admissível e 18 recusado, confirmar por preflight analítico e spy (não duplicar benchmark oneroso). GEO limites exatos por fórmula e orçamento reduzido, sem forçar máximo populacional. Não aceitar apenas um discriminador quando logística excede teto; operação integral recusada.

### 4.3. Medição e interpretação

Cada caso medido uma vez por plataforma com relógio monotônico e contadores; medir construção da cadeia separadamente do preparo dos contextos. Não chamar isso de benchmark estatístico de desempenho. Registrar Python, versões bloqueadas, runner, CPU/memória se metadados autorizados disponíveis, sem identifiers de máquina. Não medir RSS por inferência a partir de `tracemalloc`; memória opcional em execução isolada e separadamente autorizada, não integra orçamento atual. Recusas são parte da matriz, não falhas científicas. Se um caso aprovado em orçamento não concluir, preservar falha e causa sanitizada; não eliminar, reduzir ou repetir automaticamente. Nenhuma otimização prevista neste PR; propor trabalho separado caso evidência indique necessidade. Parecer por estágio e recorte, incluindo operações não testadas.

## 5. Pareamento artificial — oráculos delimitados

Sem evolução Pk nesta minuta; objetivo é validar mecanismo de permutação e mapa reversível, não medir robustez gerativa. Criar fixture de teste independente da nominal com quatro registros lógicos de comprimentos 1,2,3,5; dois dos registros têm a mesma chave composta fictícia, mas números de origem distintos, e dois pacientes diferentes pertencem a grupos artificiais train/validation já atribuídos. Acrescentar variante de teste com reserva apenas como rótulo sentinela (não selecionar/materializar reserva); alteração de partição proibida. Usar valores da lei inventada ou valores admissíveis fixos, incluindo repetição exata de ordinais e nominais, e preservar todos os campos excluídos. Para oráculo explícito, registro de três posições com diâmetro (10,12,14), ordinal (1,3,5), calcificação (2,2,4); mapa manual ordinal (2,0,1) destino→origem produz (5,1,3); inversa restitui (1,3,5); W1 marginal entre vetores igual a zero; associação ordinal-diâmetro muda (Spearman 1 para −.5). Calcificação repetida demonstra necessidade de mapa posicional, não de inferência por valor. Âncora e metadados invariantes.

Cenários P0 identidade e P1/P2 com seeds 901/902, regra Fisher–Yates descrita no contrato; oráculo manual independente do sorteio. Para cada cenário, conferir cardinalidade por registro/campo, multiconjunto com tipos, identidade de grupo, registro e partição, ausência de mutação, mapa bijetivo, reversão exata, estabilidade na repetição e invariância singleton; não exigir que seeds diferentes produzam mapas diferentes. Recusar listas desiguais/vazias, mapa duplicado/faltante/fora da faixa, tipo inválido e identidade de registro duplicada. Não aceitar transformação parcial. Testar identidade de atribuições e preservação de P0, sem fusão de chaves repetidas. Se for implementável sem alterar contratos históricos, demonstrar reemissão de recibo derivado somente para seleção artificial de treino com atribuições fixas e rejeição do recibo original; caso contrário, registrar explicitamente limitação da interface e não simular essa garantia. Nenhum Pk gerativo neste desenho; não validar P002 academicamente. Âncora, número de cenários e sementes reais ficam para T4.

## 6. Persistência e evidência

Persistir uma vez o relatório completo nominal + escala, sem repetir estudo; testes de persistência adicionais usam envelopes reduzidos artificialmente construídos ou cópias do relatório em memória, não executam geradores. Destino temporário novo, nomes fechados, limite 2 MiB por arquivo/8 MiB por execução. Manifesto SHA-256 e tamanho dos três arquivos de conteúdo; marcador de conclusão somente após releitura. Verificador rejeita conteúdo/marcador adulterado, arquivos extras/ausentes, campos inesperados, links, chaves duplicadas, tipos inválidos e falhas parciais. Testar tentativas de sobrescrita, nome inválido, limite exato/rejeição por tamanho, erro de escrita antes/depois de cada fase lógica, perda do marcador, dois marcadores e erro de releitura. Preservar diretório parcial e código sanitizado; não apagar falhas anteriores. Não afirmar ACL, assinatura ou atomicidade crash-safe. Sem logs brutos, genes, localizadores, mapas ou hashes de dados reais. Relatório sanitizado com allowlists positivas, tipos e contadores, conforme contrato.

### 6.1. Registros e chaves esperadas

| Marcador | Registros por plataforma | Chave |
|---|---:|---|
| `INTEGRATION_ENG_V01` | 41 = 3 metadados + 26 condições + 12 controles | recorte / seed / método (metadado por recorte) |
| `INTEGRATION_SCALE_V01` | 45 = 3 metadados + 27 B01–09 + 15 discriminações de escala | recorte / bloco / ID (metadado por recorte) |
| Total novo | 86 | 172 em dois jobs |

Metadados nominais: fixture, cenário, versão, cardinalidade, dimensão, configuração, contadores e tempos de ajuste, resumo de replay. Condições: dois papéis de geração, qualidade completa, discriminação e contadores. Controles: discriminação e contadores. Benchmark: dimensões planejadas, operações, status `executed`/`expected_refusal`/`not_planned` por estágio, código fixo quando pertinente, medidas observadas ou null; não atribuir tempo de execução a operação recusada, nem fabricar métrica. Metadados de escala: inventário, limites e ambiente. Preservar diferenças de esquema GEO e tipado; campos específicos obrigatórios por recorte, sem preencher ausências com zero. Esquema fechado antes de emissão; chaves únicas; validação de denominadores, cardinalidades, métricas, valores finitos, null legítimo, contadores e ausência de campos inesperados. Em caso de falha inesperada, reportar pytest e marcador sanitizado de falha, sem emissão parcial de conjunto como sucesso. Pareamento e persistência: recibo/testes sanitizados sem mapas, genótipos ou artefatos brutos; não adicionam registros nominais.

### 6.2. Comparações e custódia

Auditar CI por SHA candidato, IDs dos 900 testes anteriores e novos; recuperar também `RGEO_ENG_V01` (CI32, 15 registros por job) e `TYPED_ENG_V01` (CI34, 26 registros por job) da regressão; comparar dentro da mesma plataforma com suas respectivas baselines anteriores, excluindo tempos e identificação de ambiente, sem exigir que ensaio GEO integrado (lei diferente) iguale RGEO histórico. SEM/MIX integrado usa a mesma lei, seeds e parâmetros T3.4: comparar agregados comuns aos dois esquemas como teste adicional de orquestração, excluindo campos novos e tempos de forma pré-declarada. Comparar novos 86 registros Windows/Ubuntu por chaves/estrutura, inteiros, booleanos, categorias e null exatos; floats equivalentes abs_tol=rel_tol=1e-12; tempos, memória e identificação do ambiente separados. Se qualquer diferença material surgir, preservar e investigar antes do aceite. Replays do próprio estudo são igualdade integral intra-plataforma, não comparação bit a bit entre plataformas. Custódia privada posterior dos registros sanitizados, comparação, manifesto e recibos mediante autorização; nenhuma publicação antecipada nesta minuta. Se evidências históricas indisponíveis, recuperar custódia privada autorizada, documentar lacuna e não alegar equivalência sem fonte.

## 7. Orçamento agregado e controle de agenda

Os tetos por chamada do contrato permanecem. O plano impõe também limites agregados por plataforma para os ensaios novos, separados de testes leves e regressão histórica. Não somar custos heterogêneos como se fossem uma única unidade de trabalho.

| Operação | Nominal | Replays | Escala | Total planejado/teto |
|---|---:|---:|---:|---:|
| Evoluções | 12 | 3 | 18 | 33 |
| Propostas | 960 | 240 | 816 | 2016 |
| Fitness distâncias — teto | 61440 | 15360 | 436224 | 513024 |
| Pareto pares — teto | 29568 | 7392 | 22320 | 59280 |
| Populações emitidas | 52 | 3 | 36 | 91 |
| Linhas emitidas | 832 | 48 | 672 | 1552 |
| Tentativas de baseline — teto | 19648 | 0 | 336 | 19984 |
| Avaliações componente-linha GMM | 9792 | 0 | 518976 | 528768 |
| Relatórios qualidade | 26 | 0 | 15 | 41 |
| Distâncias qualidade | 221184 | 0 | 4091904 | 4313088 |
| Contingências | 71680 | 0 | 156160 | 227840 |
| Avaliações discriminativas | 38 | 0 | 10 | 48 |
| kNN distâncias | 38912 | 0 | 28928 | 67840 |
| Gradiente | 57548800 | 0 | 11059200 | 68608000 |
| AUC pares (dois avaliadores) | 19456 | 0 | 14464 | 33920 |

Preparações 21 contextos e 15 conjuntos de baselines; seis recusas de qualidade, três de preparo e cinco discriminativas na escala. Ajuste nominal MIX 384/864/2 (médias/covariâncias/fatorizações) e escala ≤20352/61056/3396: agregado ≤20736/61920/3398. Nenhuma previsão de duração ou SLA; registrar custos auxiliares e I/O onde medidos. Teto agregado e agenda verificados antes de disparar o estudo; não executar plano desconhecido. Se implementação precisar de trabalho adicional, não ampliar automaticamente.

Reserva candidata para testes unitários novos com retorno (fora dos ensaios): até 24 evoluções leves, 512 propostas, 32768 fitness, 20000 pares Pareto; referência efetiva para esses trabalhos ≤64, N≤16, G≤4. Até 24 amostragens, 384 linhas aceitas, 2048 tentativas; até 12 ajustes de conjuntos de baselines em m≤64, 117504 avaliações componente-linha GMM, ≤4608 médias/13824 produtos/780 fatorizações MIX; até 24 relatórios leves, 200000 distâncias qualidade e 100000 contingências; até 24 avaliações discriminativas, 25000 distâncias kNN, 8000000 contribuições de gradiente e 13000 pares AUC (dois avaliadores). Injeções de falha/recusa não podem chamar trabalho oneroso não previsto; se fizerem chamadas antes de falhar, contabilizar o efetivamente realizado. Casos analíticos de cardinalidade/preflight e persistência não executam novos motores. Antes de publicar primeiro PR, inventariar funções parametrizadas, número de chamadas, custo máximo e adequação aos limites; se exceder, revisão expressa. Regressão histórica executada integralmente como já especificada, não incluída nessas reservas nem convertida em evoluções novas. Sem repetições automáticas ou execução de memória adicional sem orçamento.

## 8. Matriz de testes candidata TI01–20

Famílias são rótulos de cobertura, não número de casos ou IDs oficiais. Cada oráculo deverá ter teste identificável e evidência de execução, não basta CI verde. Priorizar casos analíticos leves e spies de ausência de chamada; testes nominal/escala únicos por plataforma, sem parametrização que repita estudo integral desnecessariamente.

| Família | Casos mínimos | CT relacionado |
|---|---|---|
| TI01 — escopo | diff oito adições, 93 blobs, fixture inventada; bloquear I/O real, CLI, callbacks | 01 |
| TI02 — cadeia | 64/128, split 32/16/16, 64/32/32, disjunção grupos, recibo consistente; 3/8/11 projeções e ordem | 02,09 |
| TI03 — domínio/exceção | desconhecido 5 preservado e bloqueia SEM/MIX, GEO campo excluído; tipos estritos, duplicatas, nominal opaco | 02,04 |
| TI04 — ajuste único | GEO=MIX contínuo em treino, SEM identidade; spy sem refit nos consumidores, referência/origem mutada após preparo | 02,05,09 |
| TI05 — despacho | enum fechada, 13 caminhos, modelo/recorte/contexto incompatível recusado, sem fallback de método/seed; resultados completos | 03 |
| TI06 — matemática | direto versus fachada com mesmos parâmetros, oráculos históricos, contadores/ledger/genes/ordem; tolerância pré-fixada | 05 |
| TI07 — fronteira de avaliação | 6 aliases × 3 recortes, objetos distintos com valores iguais, não finitude nos 4 papéis, controles específicos e classes balanceadas | 04,09 |
| TI08 — preflight | orçamento nulo/incompatível, teto efetivo menor antes de inspeção GEO/TYP, 8193, recorte/partição inválida, agenda agregada excedida antes de trabalho | 04,06 |
| TI09 — isolamento | não materializar seleção/holdout dentro da fachada, nenhuma I/O/rede/refit, RNG global intacto, metadados fora dos genes, avaliação não chama gerador | 09 |
| TI10 — nominal | 13 métodos×2 seeds×2 papéis, 12 evoluções, 41 registros, contadores, nenhum resultado parcial; replay 3 contextos | 03,06,12 |
| TI11 — escala referência | B01–09 exatos, custos e status, 6 recusas qualidade/3 preparo, spies e ausência de truncamento | 06,07 |
| TI12 — escala discriminação | 15 células, 10 executadas/5 recusadas, SEM 24/25 e MIX 17/18 analíticos; sem avaliação parcial | 06,07 |
| TI13 — pareamento identidade | P0, singleton, registros repetidos por chave, mapa manual e reversão inclusive valores repetidos | 08 |
| TI14 — pareamento estocástico | P1/P2, RNG privado, marginal multiconjunto, determinismo e associação alterável, sem mutação e sem cruzar registros | 08,09 |
| TI15 — pareamento inválido | listas desiguais/vazias, mapa não bijetivo, tipo, registro duplicado, alteração de partição recusados; recibo derivado somente se interface permitir | 08,09 |
| TI16 — persistência válida | escrita exclusiva, hashes/bytes, inventário fechado, releitura, limite de bytes, nenhum I/O implícito de gerador | 10,11 |
| TI17 — falhas de persistência | destino existente, traversal/link detectável, ausentes/extras, JSON duplicado/inválido, payload/manifesto/marcador adulterado, falha injetada e parcial | 10,11 |
| TI18 — evidência | 41+45 chaves únicas, campos/tipos/dimensões/denominadores, contadores, null/NaN/Inf, extras/ausentes, sem dados individuais, falhas sem sucesso parcial | 12 |
| TI19 — regressão | 900 IDs históricos em ambos runners, comparação RGEO/TYPED com CIs anteriores e novos registros, nenhuma alteração histórica | 01,05,12,13 |
| TI20 — parecer | inventário, custos, negativos, bloqueios e não medidos, vínculos T2/T4; revisão humana, aceite/merge/reconciliação separados | 14,15 |

TI20 é auditoria documental/administrativa, não caso pytest que encerra critério automaticamente. TI01/TI19 incluem inspeção Git e logs além de testes automatizados. Casos novos não provam independência estatística, autenticação, ausência de toda falha possível ou capacidade real. CT3.5-14 exige parecer explícito sobre cada limitação e não deve ser substituído por contagem de testes.

## 9. Sequência, portões e entregas

| ID | Entrega | Condição de passagem |
|---|---|---|
| T3.5.1 | Contrato/plano | Aprovação expressa DT01–06, interfaces, fixture, orçamento, TI01–20, CT01–15; autorização própria de implementação/publicação/CI |
| T3.5.2 | Baseline e auditoria transversal | Confirmar main ddc5cec7, árvore, 93 blobs; delimitar diferenças GEO/TYP; abrir branch só se autorizado |
| T3.5.3 | Orquestração | TI02–07, despacho e matemática preservados |
| T3.5.4 | Escala | TI08, TI11–12; contabilidade e recusas, sem otimização não autorizada |
| T3.5.5 | Pareamento | TI13–15; oráculos artificiais, limites da interface |
| T3.5.6 | Persistência | TI16–18; escrita/validação explícita e agregados fechados |
| T3.5.7 | CI e evidência | TI01,09,10,18,19; inventário de chamadas, diff, 900 regressões, logs e comparações auditados; preservar falhas |
| T3.5.8 | Parecer de prontidão | TI20, CT01–14; registrar custos por recorte/operação, limites não testados, bloqueios e relação T1/T2/T4 |
| T3.5.9 | Aceite e reconciliação | Aceite expresso, merge autorizado com SHA guard, árvore idêntica e cinco ambientes; CT15 e T3 encerradas somente após verificação |

Portões candidatos G-T3.5-A (aceite das minutas + autorização específica), B (diff e candidato), C (CI e auditoria), D (aceite tecnológico/merge), E (custódia e reconciliação). Nenhum portão posterior decorre automaticamente do anterior. Se a CI falhar, preservar execução e revisar dentro do escopo autorizado; nova decisão/otimização requer deliberação. Após D/E, atualizar diário tecnológico/administrativo, não registrar como experimento científico, D/E/K vazios se rótulos não forem IDs oficiais; preservar anexos existentes e consultar GitHub canônico conforme estratégia autorizada para etapas anteriores, confirmar reconciliação local via recibo. Não alterar roadmap ou decisões científicas sem autorização correspondente.

## 10. Estado e relação com T1/T2/T4

T3.5.1 em revisão, demais não iniciadas. Futura conclusão de T3 indica prontidão tecnológica no escopo demonstrado, não autorização de piloto real. T1 ratificação acadêmica de A+C e decisões; T2 auditoria/aceite dos critérios CB4-19/20 a CB8-19/20 e revisão contratual explícita quando necessária; T4 pré-especificar recorte, estimando, split congelado, orçamento, seeds, métricas/controles, pareamento e regra de decisão. T3.5 contribui evidência a essas etapas, não substitui seus aceites. T5 somente treino/validação protegidos com autorização específica, T6 reserva sob autorização própria e protocolo congelado. EDA global histórica e alinhamento não confirmado devem permanecer declarados. P001–P009 pendentes de validação acadêmica; P010 dispensada apenas como portão autônomo; PP01–PP10/DC013 preservadas. Fundação 47/57, B1–B3 encerradas, B4–B8 abertas; T3 4/5, F1–F7 científicos não encerrados; zero experimentos científicos cadastrados.

Esta elaboração consultou documentos e código canônicos, realizou apenas cálculos analíticos de orçamento e criou as duas minutas locais. Não instanciou fixtures, executou testes/benchmark, criou branch, PR, release, editou GitHub/Drive/matriz, processou dados reais ou acessou holdout. A capacidade computacional e a compatibilidade executável ainda precisam ser demonstradas. Parâmetros, escopo de oito arquivos, agenda, sementes novas, esquema, limites de tamanho e reserva unitária são propostas a aprovar; nenhuma escolha científica definitiva é introduzida.
