# Minuta — plano de transição do percurso artificial aos dados reais

**Revisão candidata 0.2 · 06/12/2026 · Não vigente; não constitui autorização de execução.** Base `31725ecfda9c45b0ca9ebd253393757144c7c3a5` (LNG-EVT0086); F7 encerrada administrativamente (LNG-EVT0082). Fundação 47/57, B1–B3 encerradas, B4–B8 abertas; 605 casos distintos aprovados por plataforma na CI histórica. Não confundir CI e ensaios artificiais com resultados reais. O plano não altera o código nem transfere dados.

## 1. Objetivo e recorte

Desenvolver e avaliar geração evolutiva de dados tabulares sintéticos visando indistinguibilidade discriminativa operacional, fidelidade, novidade e plausibilidade. Não reivindicar diagnóstico de câncer, superioridade algorítmica, utilidade clínica ou anonimização. Os cinco níveis de malignidade radiológica são preservados na fonte, não são genes, alvos ou condicionantes iniciais. Identificadores e centroide excluídos dos genes; conservar rastreabilidade em custódia.

| Representação candidata | Atributos | Condição |
|---|---|---|
| R-GEO | Diâmetro, área superficial, volume (3 contínuos) | Primeiro piloto recomendado, **não aprovado como ordem obrigatória**; alinhamento geométrico também não confirmado. Unidades originais sem interpretação física não comprovada. |
| R-SEM | Subtlety, Sphericity, Margin, Lobulation, Spiculation, Texture (6 ordinais); Internal Structure e Calcification (2 nominais) | Validar domínios e tratar explicitamente a presença do código 5 desconhecido antes de habilitar gerador. |
| R-MIX | R-GEO + R-SEM (11 genes) | Somente após validação da interface tipada, distâncias e estratégia P002. |

Não impor esfera perfeita, conversões, inversões de escala ou limites clínicos sem base. Preservar código 5 e todas as multiplicidades no dataset; decidir se o gerador pode emitir categoria desconhecida, se será um domínio separado ou se o recorte será limitado, com justificativa e sem apagar ocorrências da fonte. Comparações entre recortes não são diretamente equivalentes.

## 2. Portões e entregas

| Portão candidato (rótulo de planejamento, não ID oficial) | Entrega / verificação | Estado |
|---|---|---|
| T0 — documentação | PR #30 encerrado; nova revisão candidata P002/P010, aprovar minutas e abrir PR se autorizado; reconciliar matriz após integração. | Minutas PR #31 preparadas |
| T1 — acadêmico | Ratificar A+C aceita pelo pesquisador (inclusive geometria) e aceites P/DC; delimitar recorte e validade das inferências. P010 não é requisito interno autônomo; preservar obrigações aplicáveis à operação. | Pendente |
| T2 — requisitos e Fundação | Aprovar revisão de contrato se necessária; avaliar CB4-19/20 a CB8-19/20; reaproveitar CF05; auditoria protegida somente mediante autorização. | Aberto |
| T3 — engenharia sem real | Inspecionar interfaces, criar adaptador tipado e controles com fixtures inventadas, testes de integração e segurança; não adaptar por estatísticas reais. Branch e PR separados se autorizados. | Proposta |
| T4 — protocolo de piloto | Pré-especificar recorte, estimando, split congelado, orçamento, seeds, objetivos, métricas, controles, política de pareamento e limiares/decisão; autorização específica de uso. | Aberto |
| T5 — piloto real de desenvolvimento | Execução exclusivamente local e protegida, treino e validação autorizados; preservar evidências privadas, nenhum holdout. | Não autorizado |
| T6 — avaliação final | Congelar método e protocolo discriminativo antes da reserva; autorização específica, avaliação final sem ajuste adaptativo; revisão de divulgação. | Não autorizado |

T3 pode ser planejado em paralelo a T1/T2, sem ativar a pipeline real. Nenhuma etapa futura decorre automaticamente desta minuta. O portão real vigente permanece até aprovação e ativação expressa da revisão candidata; recomenda-se fechar a Fundação antes de T5, sem transformar essa recomendação em aprovação de release.

## 3. Tratamento de P002: protocolo candidato de sensibilidade

**Pergunta:** as conclusões sobre fidelidade, novidade e discriminação são robustas às correspondências intranódulo não identificadas? O pesquisador aceitou A+C; a adoção na investigação real ainda exige ratificação acadêmica e ativação explícita da revisão de CB4-19. Não pressupor que listas estão realmente desalinhadas ou que permutações são igualmente prováveis.

1. Preservar fonte e localizadores. Fixar uma representação, partições agrupadas por paciente e política de ponderação antes de comparar pareamentos. Fixar as atribuições de grupos em todos os cenários; nenhuma troca entre pacientes/nódulos/partições.
2. Cenário P0: expansão posicional original; cenário Pk: manter uma lista âncora e permutar as outras, dentro de cada registro lógico de nódulo (sem mesclar chaves compostas repetidas), com algoritmo, sementes de pareamento e número de cenários pré-especificados. Preservar valores, cardinalidades e marginais por nódulo; nódulos de tamanho 1 permanecem inalterados. Se houver justificativa de bloco de atributos inseparável, aprovar bloco antes; não inferir pelo resultado. Não misturar, interpolar ou criar novas observações médicas na permutação.
3. Registrar identidade do cenário e mapa reversível sob custódia, não editar bruto; manter `semantic_alignment_confirmed=false`. Testar artificialmente invariância marginal, ausência de troca de grupos, determinismo, reversibilidade e casos com valores repetidos. Pareamentos idênticos podem surgir naturalmente.
4. Em cada cenário, ajustar escalonamento/geradores no treino do cenário e avaliar na validação correspondente, com mesmo orçamento e seeds de geração cruzadas ou emparelhadas conforme protocolo. Incluir comparação da própria referência entre cenários, para distinguir alteração das associações da alteração do comportamento do gerador. Discriminador deve separar dados de ajuste e avaliação com grupos reais disjuntos e sintéticos de gerações independentes quando pertinente; nunca compartilhar cópias sem controle. Não usar reserva final na sensibilidade de desenvolvimento.
5. Relatar marginais (invariantes na referência por construção), dependências, energia, cobertura, novidade, BA/AUC e plausibilidade por cenário e execução; reportar variação entre pareamentos e entre seeds de geração, sem tratar combinações, linhas, gerações ou replays como réplicas independentes. Se usar inferência sobre a população, respeitar agrupamento por paciente, com reamostragem em nível de paciente e desenho apropriado. Não interpretar distribuição de permutações como posterior da correspondência clínica.
6. Se os resultados forem sensíveis, restringir conclusões à referência operacional e reconsiderar representação. Estabilidade apenas evidencia robustez aos cenários testados. Não recupera a distribuição conjunta original. Se a ratificação acadêmica rejeitar ou restringir o pareamento, considerar nódulos como conjuntos/marginais ou recorte de uma anotação, com nova população-alvo e análise de seleção; não executar sem autorização e protocolo próprios.

## 4. Interface tecnológica proposta (sem implementação)

Fundação -> visão de treino autorizada com recibo e localizadores -> adaptador de representação -> transformação ajustada no treino -> geradores (NSGA-II / baselines) -> populações completas e genealogia -> avaliação de qualidade e discriminativa separada -> persistência protegida -> síntese revisada. Identificadores, localizadores, centroides e malignidade não entram em genes. Separar configuração de pareamento, parâmetros de transformação e hiperparâmetros do gerador; bloquear entrada de partição não autorizada. Não inventar nomes de módulos nem supor compatibilidade automática A3/M5. Auditar o código e escrever contrato de interface antes de implementar.

Testes candidatos: contratos de tipos e domínios, codificação nominal sem magnitude, escalonamento inversível quando aplicável (constantes e IQR zero), invariância a exclusão de metadados, contagem e ordenação, isolamento por paciente, determinismo tolerado, proteção de holdout, logs/erros sem dados sensíveis, genealogia, persistência sem sobrescrita, regressão da suíte vigente. Fixtures exclusivamente inventadas, CI sem dados ou estatísticas reais. Cada nova execução e aprovação deve ter evidência própria; nenhuma foi realizada nesta elaboração.

## 5. Primeiro piloto — esqueleto pré-especificável, ainda incompleto

| Componente | Proposta / decisão pendente |
|---|---|
| População-alvo | Peso uniforme por posição de anotação, dependência por nódulo/paciente; analisar sensibilidade a pesos por nódulo e paciente posteriormente. |
| Split | 70/15/15 por paciente; verificar SG01 exploratório, congelar atribuições e snapshot após auditoria e autorizações. EDA global histórica declarada; não chamar de externo/intocado. |
| Transformações | Robusto mediana/IQR como candidato contínuo (política de constantes, escala inversa e eventual log1p apenas pré-especificados e fundamentados); domínio ordinal original e tratamento nominal; ajustar apenas treino. |
| Hipótese | O motor pode obter novidade útil sem degradação indevida de fidelidade e discriminação perante baselines; hipótese não direcional de superioridade obrigatória; pré-especificar margens e decisão. |
| Motor | NSGA-II inicial, inicialização empírica, torneio/Pareto/crowding/elitismo; objetivos candidatos de suporte e novidade; fidelidade populacional e plausibilidade como métricas/restrições/mecanismos a deliberar. Nichos e Energy Swap em ablações separadas. |
| Operadores | Contínuos aritmético/Gaussiano; ordinais herança e passo limitado; nominais herança e categoria válida. Não copiar parâmetros artificiais automaticamente. |
| Baselines | Empírico (controle de cópia), marginais independentes, Gaussiana/GMM para R-GEO; condicional para mistos; extensão neural futura se justificada. Ajustar em mesmo treino e gerar amostras comparáveis. |
| Métricas | Marginais, energia e dependências tipadas, cobertura/diversidade, distância ao treino e coincidências exatas, novidade combinatória e genealogia, violações de domínio, BA/ROC-AUC pós-geração. Métricas multivariadas relativas ao pareamento. |
| Controles | Real–real com pacientes disjuntos (calibrar variação natural), positivo com perturbação conhecida, negativo apropriado; verificar potência/sensibilidade de classificadores; kNN/logística e avaliador alternativo a deliberar. Não usar BA≈0,5 como prova de equivalência. |
| Orçamento | Fixar tamanho da população/saída, gerações, propostas, critérios de parada, repetições independentes, seeds de pareamento/geração/discriminação, versões, hardware, tempo de ajuste/geração/avaliação; comparar custos sem assumir equivalência. |
| Inferência e decisão | Fixar margens, intervalos e regra de sucesso antes da avaliação confirmatória; usar unidades de repetição apropriadas; não selecionar subconjuntos favoráveis. Separar calibração de teste final. |
| Evidências | Commit, ambiente, configuração, vínculo à entrada/snapshot, manifesto privado, registros de execução, ledger e métricas por condição; preservar falhas, positivos, negativos e inconclusivos. |

Não há números de hiperparâmetros, número de seeds, pesos de distância, margem de equivalência ou tamanho amostral aprovados para o piloto. Defini-los em protocolo específico, antes da execução pertinente, sem derivar escolhas do holdout. A trilha artificial sugere baselines fortes e trade-offs; não demonstra superioridade do NSGA-II no real. F1–F7 continuam cientificamente `Proposta`.

## 6. Condição de liberação e regra de parada

Se A+C não estiver academicamente ratificada e contratualmente ativada no recorte, o recorte não estiver aprovado, o split não estiver congelado, a curadoria/semântica não estiverem adequadas ao recorte, os requisitos pertinentes da Fundação não estiverem satisfeitos ou não houver autorização específica e condições aplicáveis atendidas, não iniciar piloto. P010 foi dispensada como requisito interno autônomo; não exigir seu encerramento separado. A dispensa não elimina condições de uso, custódia, permissões e exigências éticas/institucionais aplicáveis: diante de impedimento ou dúvida material de autorização, interromper a operação afetada e encaminhar para esclarecimento. A reserva final permanece bloqueada até autorização própria. Falhas de identidade, grupos sobrepostos, acesso indevido, domínio não deliberado ou divergência do protocolo exigem interrupção e registro, não correção silenciosa. O primeiro piloto é exploratório de desenvolvimento, não validação científica definitiva.

Fontes: [roadmap](../governanca/ROADMAP_DO_PROJETO.md), [decisões](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md), [adendo contratual candidato](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md), [síntese F1–F7](SINTESE_TRILHA_ARTIFICIAL.md). A minuta utiliza deliberações explícitas nesta conversa; novas propostas são identificadas e aguardam aceite.

## 7. Deliberações e lacunas desta revisão

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

P002 não é mais uma escolha metodológica em aberto no âmbito do pesquisador, mas seu uso real permanece condicionado à ratificação acadêmica, à ativação contratual e ao protocolo. A+C é uma estratégia de investigação, não evidência de correspondência. O estudo de sensibilidade deverá manter partições, cardinalidades e marginais; mapear cada valor derivado para posição de origem; usar apenas treino/validação autorizados e reportar incerteza entre cenários e evoluções. Se houver blocos de atributos a preservar juntos, justificá-los antes do experimento, não selecioná-los por desempenho. Não assumir probabilidades clínicas das permutações. A redação candidata dos dez critérios consta dos cinco contratos e do adendo transversal. Hiperparâmetros, tamanho amostral, número de sementes, limiares, ordem R-GEO/R-SEM/R-MIX, definição do domínio gerativo do código 5 e implementação do adaptador não foram aprovados nesta intervenção. Nenhuma execução, teste científico, acesso ao CSV ou holdout realizado.
