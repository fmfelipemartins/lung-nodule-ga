# Lung Nodule GA — Transição CF07 → F1/F2

**Adendo de delimitação — 12/12/2026.** Conforme [DC016](REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), as referências históricas à Iris e aos identificadores TR documentam exclusivamente a origem de escolhas de engenharia, não fundamentação científica, validação metodológica ou evidência do mestrado. O corpo original deste documento é preservado como registro de sua data. Métodos e condições próprias do Lung Nodule GA requerem fundamentação independente na literatura pertinente e evidências do domínio. Nenhum parâmetro, protocolo, condição experimental, critério de aceite ou resultado é alterado por este adendo; não há autorização de reexecução, acesso ao holdout ou divulgação.

**Aceite posterior — 06/12/2026:** o pesquisador aprovou expressamente esta minuta, as escolhas metodológicas provisórias e a revisão proposta do roadmap; autorizou publicação em branch, PR, CI e preparação do contrato F3 artificial. O corpo abaixo preserva a fotografia histórica anterior ao aceite. Não é protocolo congelado, autorização de execução real ou autorização de merge. A permissão de prototipação artificial só se torna operante após integração autorizada da revisão do roadmap.

**Data:** 06/12/2026 · **Revisão:** 0.1 (minuta de trabalho, não publicada)  
**Baseline:** `1af6c6aad44cee7431680304a887d1499417db27` (PR #20).  
**Escopo:** consolidação provisória e planejamento. Sem dados novos, execução experimental, aprovação acadêmica, alteração de contratos ou release. Nenhum agregado recente da EDA está incluído; a autorização de apresentação privada não é estendida a esta minuta.

## 1. Parecer CF07.4–CF07.5

DC006, DC007, DC011, DC012 e DC013 receberam aceite expresso do pesquisador na conversa. Formalizar posteriormente preservando as redações aprovadas e o histórico. DC008, DC009, DC010, DC014 e DC015 são escolhas de trabalho delegadas, não validações acadêmicas nem decisões canônicas já publicadas. P001–P010 continuam abertas. CF07.1–3 aceitas; CF07.4 possui consolidação provisória; CF07.5 possui parecer condicionado, não aceite formal. Fundação: 47/57 subatividades e 3/8 blocos formalmente encerrados, 8/8 implementados preliminarmente. Nenhum experimento Lung Nodule foi executado.

| Bloco | Evidência já reconhecida | Requisito restante |
|---|---|---|
| B4.6/7 | Expansão posicional reportada | Confirmação semântica P002, condições de uso e aceite |
| B5.6/7 | preserve-only-v0.1 executada | P003–P005, P002/P010, dependências B4 e aceite |
| B6.6/7 | EDA de treino e representação candidata | Complementação local, condições de uso, deliberação e aceite |
| B7.6/7 | Segregação agrupada exploratória | Distribuição, protocolo, congelamento, condições de uso e aceite |
| B8.6/7 | Persistência auditada e reconciliação CF06 | Auditoria dos requisitos restantes; decisão explícita de encerramento e release |

### Adendo proposto ao roadmap (não vigente)

Autorizar planejamento prospectivo de F1 e F2 em paralelo às pendências de B4–B8. Após aprovação explícita do adendo, permitir prototipação F3 exclusivamente com fixtures artificiais, sem importação de dados reais, artefatos protegidos ou informações derivadas. Preservar todos os critérios B4–B8. Qualquer execução real exige portão próprio: proveniência e semântica adequadas ao recorte, condições de uso, curadoria, protocolo, split congelado e autorização específica. O avanço exploratório não encerra F1–F7, não autoriza acesso ao holdout e não aprova release. F5 permanece condicional. Nenhuma alteração direta da main; PR e merge separados.

## 2. F1 — Formulação candidata

**Problema:** como desenvolver e avaliar um método evolutivo para geração de metadados tabulares sintéticos de nódulos pulmonares, tornando populações sintéticas difíceis de distinguir de observações reais sob avaliação independente, preservando fidelidade estatística, novidade e plausibilidade diante de atributos heterogêneos e dependência entre anotações?

**Objetivo geral:** desenvolver, aperfeiçoar e avaliar experimentalmente um método evolutivo multiobjetivo para geração tabular sintética no domínio Lung Nodule, visando indistinguibilidade operacional demonstrável, preservando fidelidade, novidade e plausibilidade.

**Objetivos específicos:** OE-L1 caracterizar e preparar dados; OE-L2 definir representação, restrições e critérios; OE-L3 construir e validar o gerador; OE-L4 comparar variantes controladas e baselines; OE-L5 avaliar qualidade e robustez. Identificadores provisórios herdados do contexto canônico; não substituem objetivos históricos Iris.

**População-alvo inicial:** distribuição empírica de anotações elegíveis no recorte geométrico. A anotação é a unidade representada, paciente é unidade de segregação e agrupamento inferencial. Nódulos com múltiplas anotações recebem maior peso sob amostragem uniforme por anotação; ponderação por paciente/nódulo será sensibilidade pré-especificada, não mudança retrospectiva. Um cromossomo representa uma anotação sintética, não um paciente nem uma lesão independente. O conjunto gerado inicialmente é uma tabela de atributos, não imagens ou prontuários. Não existe finalidade diagnóstica.

**Representação R-GEO-v0.1 (candidata):** diâmetro, área superficial e volume (3 reais finitos). IDs, localizadores, centroide e malignidade fora dos genes iniciais; preservados na origem. Geometria não elimina a necessidade de confirmar correspondência semântica e unidades. Não impor relações de esfera perfeita nem intervalos clínicos inventados. Regras de domínio somente quando fundamentadas. Escalonamento robusto por mediana/IQR ajustado exclusivamente no treino autorizado, com política explícita para IQR zero; avaliar log1p somente para domínio não negativo verificado e em braço pré-especificado. Não usar estatísticas de holdout. Transformação invertível para exportar na escala original quando aplicável.

**Extensões:** R-SEM (6 ordinais e 2 nominais) e R-MIX (3 contínuos, 6 ordinais e 2 nominais). Malignidade ordinal 1–5 permanece preservada; eventual geração condicional exige protocolo próprio. Centroide não tratado como magnitude escalar. O código inválido permanece na origem, sem imputação arbitrária; somente restringir geração nominal após deliberar domínio e tratamento da categoria inválida.

### Hipóteses de trabalho (não confirmadas)

H1: evolução multiobjetivo poderá aumentar novidade em relação à reamostragem empírica sem degradação relevante de fidelidade/plausibilidade, conforme margens futuras calibradas. H2: operadores conscientes da dependência podem melhorar fidelidade conjunta em comparação com perturbações independentes. H3: operadores específicos por tipo poderão reduzir violações de domínio em representação mista frente a uma alternativa compatível pré-especificada. H4: a capacidade discriminativa e o custo podem variar entre geradores; não há expectativa obrigatória de superioridade evolutiva. H2/H3 são braços posteriores, não requisitos do primeiro motor.

## 3. F2 — Protocolo candidato v0.1

### 3.1 Baselines e controles

- B0: reamostragem empírica com reposição (controle de fidelidade; cópias esperadas, não anonimização).
- B1: amostragem independente das marginais empíricas (controle de dependências; não pressupor fidelidade conjunta).
- B2: Gaussiana multivariada regularizada, se suporte e transformação forem adequados.
- B3: GMM contínuo com complexidade selecionada apenas no desenvolvimento, sem herdar K da Iris. Não promover baseline a vencedor por legado.
- Controle real × real: subconjuntos reais disjuntos por paciente, sob desenho e tamanho comparáveis; estimar variação natural. Controle artificial positivo: alterações conhecidas em marginais e dependências, calibradas antes da avaliação final. Permutação deve respeitar unidade de intercambiabilidade; não permutar anotações dependentes indiscriminadamente.
- Códigos B0–B3 são rótulos locais do protocolo, não IDs oficiais LNG-BL. Cruzar com catálogo existente antes de cadastrar.

### 3.2 Avaliação de populações completas

| Dimensão | Métrica candidata | Direção / limite |
|---|---|---|
| Fidelidade conjunta (primária candidata) | Distância de energia em espaço contínuo escalonado pelo treino | Menor; comparar com real × real e tamanhos equivalentes. Não comprova igualdade |
| Fidelidade marginal | Wasserstein-1 por atributo e quantis | Menor, reportar cada atributo, sem esconder falhas em média |
| Dependências | Erro absoluto de Spearman por par | Menor, não implica causalidade |
| Novidade | Distância ao vizinho real mais próximo, taxa de igualdade exata e distribuição de distâncias | Interpretar em conjunto; distâncias muito altas podem indicar baixa plausibilidade |
| Genealogia | Cópias diretas, IDs de instância, pais, geração de nascimento | Separar novidade geométrica de origem genealógica |
| Plausibilidade | Taxa de violações de regras confirmadas; cobertura de suporte empírico e diagnóstico de distância | Zero para regras rígidas válidas; suporte empírico não é validade clínica |
| Discriminação | BA, ROC-AUC e variação entre avaliadores | Proximidade de 0,5 apenas sob protocolo com poder adequado; relatar valores brutos |
| Custo | Tempo, memória, avaliações de objetivo, fit e amostragem | Comparar orçamento e ambiente explicitamente |

Para R-SEM/R-MIX, acrescentar divergências de frequências e associações categóricas; não calcular médias de códigos nominais nem aplicar distância euclidiana a todos os tipos. Não fixar limiares de indistinguibilidade/equivalência antes de calibração; ausência de significância não demonstra equivalência. Limiares e margens deverão ser registrados antes de acesso final.

### 3.3 Protocolo discriminativo independente

Treino/validação: geradores ajustados somente em treino; seleção e calibração apenas no desenvolvimento autorizado. Avaliadores candidatos: regressão logística e árvore/ensemble (não assumir um único discriminador suficiente). Preparar exemplos sintéticos de desenvolvimento e avaliação por execuções independentes ou política de separação explícita; evitar cópias/famílias atravessando os conjuntos quando rastreáveis. Reais agrupados por paciente. Congelar transformações, configurações, avaliadores, comparações, tamanhos e sementes antes de avaliação final. Holdout não usado para calibrar ou escolher métodos; execução final autorizada separadamente. Declarar EDA global histórica anterior; não chamar holdout de externo ou historicamente intocado. Se o holdout não estiver apto, restringir o relato ao desenvolvimento. BA e ROC-AUC não comprovam anonimato ou eficácia clínica.

Unidade de repetição de gerador: execução completa com seed própria. Repetições de avaliadores e gerações são subordinadas; pacientes são grupos para incerteza amostral real. Comparações pareadas por seed/configuração e desenho de avaliação, respeitando a estrutura hierárquica. Para inferência, planejar reamostragem por pacientes e execuções, não tratar todas as anotações como IID; calibrar número de repetições, margens, intervalos e multiplicidade no desenvolvimento. Não fixar número de repetições científicas sem justificativa de precisão/custo.

### 3.4 Núcleo evolutivo candidato para F3

NSGA-II minimiza dois custos por indivíduo: distância a uma região de suporte de referência e custo de baixa novidade, por exemplo via transformação monotônica de distância ao vizinho mais próximo. Definir estimadores e escalas na fixture antes da implementação; suporte baseado em vizinhos é proxy, não garantia de plausibilidade; reconhecer que dois objetivos baseados em distâncias podem ser redundantes ou gerar trade-offs triviais. Comparar alternativas no desenvolvimento e manter métricas populacionais externas. Restrições rígidas fundamentadas em domínio; registrar rejeições, não fazer clipping arbitrário. Inicialização empírica; crossover aritmético e mutação gaussiana em coordenadas escalonadas são candidatos de engenharia, não hiperparâmetros científicos herdados. RNG explícito, seleção por rank/crowding, sobrevivência elitista, genealogia e população inteira exportável.

**Smoke test artificial proposto:** fixture contínua 3D inventada, com dependência conhecida; população 64, 30 gerações, seeds 11, 23, 47. Estes números são escolhas de baixo custo para teste de engenharia e não protocolo real. Orçamento nominal de 64 + 30×64 = 1.984 novos candidatos por execução se 64 descendentes por geração, sem retries; contar separadamente reavaliações, rejeições, tentativas e computação de métricas. Testar determinismo, frentes conhecidas, empates, orientação dos custos, finitude, invariantes de população e genealogia, transformação e restrições. Nenhum desses testes constitui experimento sobre Lung Nodule real.

## 4. Plano de avanço F3–F7

| Fase | Entrega e portão |
|---|---|
| F3 | Contrato do motor e protótipo artificial; validar operadores, seleção e exportação, depois piloto real apenas autorizado |
| F4 | Ablação de inicialização, novidade/suporte, operador correlacionado ou sobrevivência; uma intervenção por hipótese, controle e orçamento pareados |
| F5 | Somente se justificado: operadores ordinais por níveis e nominais por domínio, fidelidade mista, eventual geração condicional |
| F6 | Comparação prospectiva com baselines, controles discriminativos válidos, métricas conjuntas, população completa, incerteza e custo |
| F7 | Sensibilidade por seed/peso/split autorizado, eventual validação externa legítima, limitações e síntese; sem inventar evidência de generalização |

Cada fase mantém pré-especificação e rastreabilidade; desvios documentados antes de análise confirmatória. Não criar IDs de experimentos oficiais antes do cadastro efetivo. Não alterar main, merge ou release sem autorização pertinente.

## 5. Inventário cumulativo para Saulo

| ID | Questão | Escolha provisória / evidência necessária |
|---|---|---|
| P001 | Origem do CSV | Registrar indisponibilidade alegada; recuperar código ou documentação do responsável |
| P002 | Alinhamento semântico | Premissa posicional não comprovada, inclusive geometria; confirmar origem ou deliberar revisão explícita do contrato |
| P003 | Mais de quatro anotações | Preservar inicialmente, investigar agrupamento e origem |
| P004 | Código nominal inválido | Preservar na origem, deliberar tratamento na representação |
| P005 | Unidades e escalas | Confirmar documentação/extrator; não inferir unidades ou inverter códigos |
| P006 | Genes, malignidade e centroide | R-GEO primeiro, R-SEM/R-MIX posteriores; decidir finalidade de malignidade |
| P007 | População-alvo, peso e split | Anotação como unidade representada, paciente como grupo; validar distribuição, congelamento e sensibilidade |
| P008 | Novidade em espaços discretos | Coincidências naturais distintas de cópias e genealogia |
| P009 | Objetivos, operadores, métricas e orçamento | NSGA-II candidato, protocolo prévio e calibração de critérios |
| P010 | Condições de uso e exigências institucionais | Confirmar nas instâncias competentes; aceite privado da apresentação não autoriza novos experimentos ou redistribuição |

Questões complementares (rótulos locais, não novos IDs P): Q-A — aprovar formulação e contribuição pretendida; Q-B — aceitar recorte geométrico inicial e critérios de transição; Q-C — definir evidência suficiente para equivalência operacional, controles e margens; Q-D — adequação de comparação e orçamento; Q-E — política de continuidade diante de proveniência incompleta; Q-F — condições de uso, eventual validação externa e escopo de divulgação. Não contar como pendências oficiais adicionais.

## 6. Fontes e governança

Fontes canônicas na baseline indicada: [Roadmap](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1af6c6aad44cee7431680304a887d1499417db27/docs/governanca/ROADMAP_DO_PROJETO.md), [Contexto científico](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1af6c6aad44cee7431680304a887d1499417db27/docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md), [Decisões](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1af6c6aad44cee7431680304a887d1499417db27/docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md), [Registro da Fundação](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1af6c6aad44cee7431680304a887d1499417db27/docs/governanca/REGISTRO_DE_IMPLEMENTACAO_DA_FUNDACAO.md), [Matriz de transferência TR01–TR40](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1af6c6aad44cee7431680304a887d1499417db27/docs/legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md). As escolhas novas nesta minuta são propostas metodológicas, não reprodução literal dos documentos. Não houve consulta a artefatos protegidos nem edição externa. Próximo marco: autorizar revisão agrupada do roadmap e formalização documental, com plano F3 artificial; validar contrato do motor e CI em branch dedicada após aprovação do adendo. Merge separado.
