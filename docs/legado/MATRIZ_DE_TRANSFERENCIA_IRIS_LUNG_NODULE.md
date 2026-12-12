# Matriz de transferência Iris → Lung Nodule

**Classificação histórica — percurso exclusivamente didático (12/12/2026).** Conforme [DC016](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), os trabalhos desenvolvidos com o dataset Iris possuem natureza exclusivamente didática e formativa. Este documento é preservado para rastreabilidade histórica e tecnológica, mas não constitui fonte de fundamentação científica, trabalho relacionado, antecedente experimental, evidência metodológica, baseline ou resultado da pesquisa de mestrado. As formulações e classificações abaixo pertencem a seu contexto original; estão superadas quaisquer atribuições de relevância científica desses trabalhos ao mestrado. Métodos comuns exigem fundamentação independente na literatura pertinente e evidências próprias do Lung Nodule GA. Nenhuma alteração retroativa de resultados ou condições.

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão proposta:** 0.2 — ACL7/ACL8.1, candidata revisada tecnicamente em ACL8.2, 04/12/2026 (aceite pendente)  
**Base canônica do destino:** `5732b518b1325a3800b60db8b63303c33205bcaa`; matriz 0.1, blob `215de931a1c770f4abc9dc82609898e0e2ec0f19`; roadmap 0.4, blob `6afca89715c23c5da343051aacb42954f160f6f0`.  
**Origem histórica:** Iris `384821c0963eb5e5fd1fbb028d1ecfcca006b884`; release científica `50b1b6b0c8775d626428bf16030e511c1e554ed6`; estado editorial/engenharia NC13 `9c2757b061e06fcc9c0156a3f09bb97cb15fcd24`.  
**Estado:** proposta de transferência; não publicada; nenhum item declarado implementado ou cientificamente revalidado.

**Nota de consolidação ACL8.1:** os 40 registros TR, correspondências e critérios são preservados; a nova leitura do painel e diário confirmou GEN-16 concluída e [LNG-EVT0008](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A11:M11). O estado 21/24 descrito no parecer ACL7 é a fotografia daquela etapa; a consolidação documental ACL8.1 não promove nenhum TR a implementado. Ver [relatório ACL](RELATORIO_AUDITORIA_COMPLEMENTAR_IRIS.md) e [roadmap proposto](../governanca/ROADMAP_DO_PROJETO.md).

## 1. ACL7.1 — Método e confronto de fontes

A matriz 0.1 possui 24 linhas de componentes, sem IDs próprios. As referências “Original n” abaixo são localizadores ordinais desta auditoria (contagem a partir da primeira linha de dados), não novos identificadores oficiais. A R7.4 também possui 24 decisões, C01–C16 e T17–T24, classificadas em Manter (3), Adaptar (12), Substituir (3), Investigar (6). A revisão desdobra itens que combinam preservação de princípio com substituição de implementação e consolida itens sobrepostos; não é concatenação de contagens. Os 40 IDs TR01–TR40 são provisórios e não são IDs LNG-E.

A leitura direta da matriz Lung Nodule (painel A1:H18; roadmap A4:H44) confirmou 16/16 Genesis, B1–B8 e F1–F7 propostas, 10 pendências P001–P010, zero experimentos, execuções, resultados e sínteses. A redação condicional do roadmap 0.4 está defasada quanto à formalização de Genesis; reconciliar na ACL8, sem alterar denominador ou declarar B1 concluído. Dados e orientação sobre anotação definidos por DC001/DC002; outras propostas (inclusive DC008–DC010, DC014–DC015) não recebem aprovação por esta matriz.

### 1.1. Diferenças e destino documental

| Documento do destino (0.1) | Complementação proposta na ACL8 | Limite |
|---|---|---|
| LEGADO_CIENTIFICO_IRIS_GA_MINIMAL.md | OE1–OE7, AV-01/02, E10/E11/E14, epistemologia e questões abertas | Não converter objetivos exploratórios em contribuição demonstrada |
| LEGADO_TECNICO_IRIS_GA_MINIMAL.md | P2, runners, comparadores, release, CI e NC13; acoplamentos de código | Reuso candidato não é portabilidade validada |
| LEGADO_EXPERIMENTAL_IRIS_GA_MINIMAL.md | Fichas AV-01/02, E10/11/14, decisões E09/12/13 e limites | Não misturar séries, orçamentos ou desenhos |
| MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md | Esta revisão 0.2 e correspondências | Não apagar 0.1 do histórico Git |
| ROADMAP_DO_PROJETO.md | Revisão 0.5 candidata: encerramento real da Genesis e ACL após portão | B1–B8/F1–F7 e pendências não alterados automaticamente |

### 1.2. Regras de decisão

- **Preservar:** princípio, contrato ou primitiva; código ainda exige verificação de pressupostos e testes. Não implica adoção científica formal.
- **Adaptar:** manter responsabilidade, alterar interface, representação, parâmetros ou protocolo; validar no destino.
- **Redesenhar:** substituir implementação específica, conservando a justificativa e o histórico. Corresponde em parte a “Substituir” da R7.4.
- **Investigar:** alternativa/questão que depende de diagnóstico, viabilidade, hipótese, protocolo e autorização própria; não é compromisso de execução.
- **Histórico:** conservar evidência, configuração, decisões e limites, sem reaproveitamento operacional automático.

A estratégia refere-se ao objeto nomeado na linha, não ao módulo inteiro. Exemplo: preservar a primitiva de ordenação Pareto não significa conservar o contrato Nx2; preservar a estratégia de triagem não implica integrar modOB. A classificação não mede progresso ou eficácia. Os critérios abaixo são propostas de aceitação, não protocolos congelados.

## 2. ACL7.2 — Matriz consolidada de transferência

Referências ACL3 M01–M24, ACL5 C01–C18 (descobertas da seção 3.1, não os IDs R7.2 homônimos), Q01–Q10 e ACL6 CT01–CT28; R7 C01–C16/T17–T24 são os IDs da R7.4, L01–L24 da R7.5. A coluna de destino identifica o primeiro conjunto de fases pertinentes e as fases de validação subsequentes, não autorização simultânea de todas. Todas as estratégias são propostas; DC002 continua uma orientação definida independentemente da classificação de sua implementação.

| ID | Estratégia | Conhecimento/componente | Origem / relação | Justificativa, pressuposto e risco | Destino no roadmap | Critério proposto de aceitação |
|---|---|---|---|---|---|---|
| TR01 | Preservar | Fundamentos e referências clássicas/NatGenAI/NSGA-II | Original 1; ACL5 C09–C10; R7 C11 | Distinguir fundamentos de hipóteses; não afirmar implementação integral CAN/MTEC nem contribuição inédita sem revisão bibliográfica. | F1 | Índice com versão, papel e referências primárias; validação acadêmica da pertinência. |
| TR02 | Investigar | Formulação científica, OE e contribuição incremental | Original 2; ACL5 OE1–OE7,Q02,Q03,Q10; R7 C03,C14; L01–L03,L24 | DC010 continua proposta; não exigir vitória evolutiva nem transferir objetivos como aprovados. | F1,F2,F7 | Pergunta, objetivos, estimandos, finalidade, critério de contribuição e deliberação acadêmica registrados. |
| TR03 | Preservar | Governança, autorização e congelamento | ACL3 M01,M02; ACL6 CT18; R7 C09,T24 | Separar aceite, autorização, freeze, prontidão e execução; evitar reutilizar autorizações consumidas. | B1,B8,F1,F2,F4,F6,F7 | Protocolo versionado com hash, registro de autorização, pré-requisitos e desvios; sem alterações retrospectivas. |
| TR04 | Preservar | Proveniência e custódia | Original 23; ACL1; ACL3 M03; ACL6 CT24,CT27; R7 C16,T24 | Hash não prova origem semântica; preservar bruto e limites de autenticação; acesso restrito. | B2,B3,B4,B5,B8 | Manifesto de origem/hash/tamanho/schema, transformações e permissões; testes de alteração e fontes faltantes. |
| TR05 | Histórico | Iris 150×4, split, G0 e parâmetros congelados | Original 3,22; ACL3 M11,M13; ACL6 CT01,CT02; R7 C01,T17,T18 | Não importar 120/30, G0 120+30, seed 42, G100, 150 indivíduos, 30 pais ou 0,70/0,30; preservar contexto. | B6,B7,F2,F3 | Identidade histórica e configuração própria do destino justificadas, sem copiar valores por conveniência. |
| TR06 | Redesenhar | Loader e schema da base | Original 4,7; ACL6 CT01; R7 C01,T17 | P001/P002/P005: origem, tipos, unidades, listas e semântica ainda requerem confirmação; não confundir código nominal com magnitude. | B2,B3 | Schema/dicionário versionado, parsing seguro, fixtures válidas/inválidas, bruto imutável e erros rastreáveis. |
| TR07 | Redesenhar | Expansão simultânea sem consenso | Original 4,6; DC002; R7 T17 | Uma anotação por amostra é decisão definida, não hipótese de independência; comprimentos iguais não provam alinhamento semântico. | B3,B4 | Confirmar alinhamento posicional na origem; 6.789 linhas esperadas antes de curadoria, 2.625 grupos de nódulos, 875 pacientes; integridade e rastreabilidade. |
| TR08 | Adaptar | Identificadores e população-alvo | Original 5; ACL3 M07,M15; ACL5 Q01,Q06; R7 T17,T18,C05 | P007: ponderar por anotação ou entidade muda alvo; índice posicional não é radiologista; IDs fora dos genes como proposta DC007. | B4,B6,B7,F1 | Chaves únicas, relações preservadas, estimando e política de peso documentados; testes de duplicação e de agrupamento. |
| TR09 | Redesenhar | Curadoria, restrições e reparo | Original 16; ACL3 M14; ACL5 C16,Q05; ACL6 CT14; R7 T19,C06 | P003–P005: investigar >4 anotações, internalStructure=5 e escalas; não impor clipping universal nem excluir arbitrariamente. | B5,F1,F3,F6 | Decisão rastreável por anomalia; distinguir regra semântica de limite empírico; manifesto de mudanças, medidas pré/pós-reparo simétricas. |
| TR10 | Redesenhar | Representação e tipos de genes | Original 7; ACL5 Q01,Q05; ACL6 CT01,CT06; R7 T17,T19 | P006: contínuos, ordinais e nominais; centroide e papel da malignidade em aberto; suspeita radiológica ≠ diagnóstico clínico. | B6,F1,F3,F5 | Contratos por tipo, representação e finalidade deliberadas; inversão quando pertinente, operadores e restrições testados. |
| TR11 | Adaptar | Transformações e escalonamento | Original 8; ACL3 M07,M10; ACL6 CT01; R7 C01,T18 | StandardScaler apenas candidato para contínuos; ajustar transformação só em dados autorizados; códigos nominais não são contínuos. | B6,B7,F2 | Pipeline fit/transform segregado; testes de vazamento, categorias desconhecidas e reversibilidade pertinente. |
| TR12 | Redesenhar | Segregação, holdout e dependência | Original 3,5,19; ACL3 M07,M17; ACL5 Q06; ACL6 CT11; R7 T18 | DC008 é proposta de agrupamento por paciente; preservar dependência entre nódulos/anotações; declarar EDA global anterior; não chamar holdout reutilizado de externo. | B7,F2,F7 | Protocolo de grupos/estratificação aprovado, interseções vazias, distribuição e política de acesso; ajuste/calibração fora do teste final. |
| TR13 | Preservar | Primitivas Pareto, crowding e torneios | Original 10,11; ACL6 CT03; ACL5 C02,C03; R7 C02 | Preservar lógica, não cópia integral: _objectives exige Nx2 maximização e sort aloca estrutura quadrática; S0 referência histórica, não vencedora. | F2,F3 | Testes de frentes, empates, direção, finitude e índices; benchmark memória/tempo e contrato de dimensões antes de adotar. |
| TR14 | Adaptar | Hipervolume e diagnóstico de seleção | ACL6 CT04; ACL5 C02; R7 C02,C15 | Hipervolume histórico 2D [0,1] ref (0,0); não confundir indicador com garantia de fidelidade; sensibilidade ao arredondamento. | F2,F3,F4 | Referência, escalas e direções justificadas; casos analíticos, empates e estabilidade; não comparar hipervolumes incompatíveis. |
| TR15 | Adaptar | Motor, orquestração e configuração | Original 9,11,14,22; ACL6 CT02,CT05,CT09; R7 C04 | Desacoplar dados/fitness/operadores; não herdar G0 fixa, milestones ou defaults; manter CLI simples e orçamento explícito. | F3 | API e parâmetros validados, execução piloto autorizada, invariantes de população/IDs e logs; PR e testes no destino. |
| TR16 | Investigar | Comparador escalar e PyGAD | Original 9; ACL6 CT07; ACL5 C03; R7 C04,T21 | E03 tem orçamento desigual; AG escalar é candidato, não requisito nem baseline aprovado. | F2,F3,F6 | Justificar pertinência, representação, função escalar e orçamento; testar viabilidade e congelar protocolo. |
| TR17 | Investigar | Inicialização e ablação A/B/C | Original 13; ACL5 C06; ACL4; R7 C01,C13,L10 | E06: mais novidade com pior energia; não assumir reamostragem ideal nem perturbação universalmente ruim. | F2,F3,F4 | Diagnóstico e hipótese isolada, G0 controlada, qualidade/novidade medidas, gates prospectivos. |
| TR18 | Redesenhar | Operadores crossover, mutação e reparo | Original 14; ACL6 CT05,CT14; R7 C04,T19 | Aritmético e ruído gaussiano podem gerar categorias inválidas; tratar ordinais e nominais segundo semântica; registrar intensidade efetiva. | F3,F5 | Testes por tipo, domínio e dependência, invariantes, RNG explícito, registro de rejeições/reparos. |
| TR19 | Redesenhar | Objetivos contextuais D/P e alinhamento global | Original 15,16; ACL5 C01,C02,C13,Q02; ACL6 CT06; R7 C03 | Distância local não garante qualidade populacional; recalcular contexto se pertinente; não pressupor tensão universal ou causalidade do fitness. | B6,F1,F2,F3,F4 | Definições e direção dos objetivos, distância justificada, casos-limite, medidas externas e hipótese controlada; holdout fora do fitness. |
| TR20 | Adaptar | Genealogia e novidade geométrica | Original 17; ACL3 M12; ACL6 CT08,CT14; ACL5 C04,Q04; R7 C05 | IDs de instância não são IDs de pacientes; coincidência categórica natural não é cópia indevida; 1e−8 não transferível. | B6,F2,F3,F6 | Rastrear pais/nascimento/sobrevivência; distinguir cópia direta, igualdade e distância; calibrar critérios por tipo. |
| TR21 | Adaptar | Fidelidade marginal, conjunta e cobertura | Original 18; ACL3 M10,M11; ACL5 C05,C12,C13,C14; ACL6 CT10; R7 C06 | Energia 4D e escalas históricas não são métricas mistas prontas; avaliar distribuições, dependências e cobertura. | B6,F2,F6 | Testar métricas em controles conhecidos e discrepâncias por tipo; declarar escala, ponderação e custo; população completa. |
| TR22 | Preservar | Requisitos simultâneos e população completa | ACL3 M05,M24; ACL5 C05,C07; R7 C06,C09 | Não compensar falha obrigatória com indicador favorável; Top10 não representa população inteira; preservação do princípio não fixa métricas. | F1,F2,F4,F6 | Critérios prospectivos, denominadores e recortes definidos; relatório de todos os braços e populações completas. |
| TR23 | Preservar | Avaliação externa ao fitness | Original 19; ACL3 M06; ACL5 C15; R7 C07 | Salvaguarda herdada DC014 ainda proposta, não autorização para novo protocolo; discriminação real×sintético distinta de malignidade. | F1,F2,F6 | Protocolo aprovado, fluxo sem realimentação adaptativa, teste final reservado e métricas predefinidas. |
| TR24 | Adaptar | Métricas discriminativas e escolha de avaliadores | Original 19; ACL3 M08,M21; ACL5 C08,C14,C15,Q07; ACL6 CT11; R7 C07,C08 | BA média/gap podem mascarar variação; árvore/logística históricas não são obrigatórias nem universalmente capazes. | F2,F6 | Primário e complementares justificados antes de observar resultado; BA/AUC brutas, dispersão, gaps e predições/escores quando autorizados. |
| TR25 | Redesenhar | Controles positivos e negativos | ACL3 M17,M18; ACL6 CT15; ACL5 C08; R7 C08,T18 | Real×real e permutação devem respeitar grupos e intercambiabilidade; deslocamento 3 DP é insuficiente como único controle em dados mistos. | B7,F2 | Controles negativos/positivos com marginais, dependências e categorias, magnitudes relevantes; segregação e critérios prévios. |
| TR26 | Adaptar | Calibração e capacidade H1/I1/AV-02 | ACL3 M19,M20; ACL6 CT16; ACL5 C08; R7 C08 | Limiar e regra D09 não universais; separar calibração de validação e uso de teste final; registrar indeterminação e falhas. | F2,F6 | Famílias artificiais representativas, regra congelada, validação independente e ledger; controles atendidos antes de interpretar comparação. |
| TR27 | Adaptar | Inferência por blocos e critérios conjuntos | ACL3 M09,M15,M16; ACL6 CT17; ACL5 C07; R7 C09 | 30 pares, 1.800 fits e margens P2 são históricos; considerar variabilidade de pacientes, splits e seeds; não inflar n. | F2,F4,F6,F7 | Estimando, unidades, tamanho, margens, pressupostos e multiplicidade justificados; análise por bloco; distinção não inferioridade/equivalência. |
| TR28 | Histórico | Valores de margens, thresholds e regras P2 | ACL3 M11,M13; ACL4 AV-01/02; ACL6 CT12,CT14; R7 C09 | −0,05, +0,01, −1/150, tolerâncias e 34 fontes congeladas pertencem ao protocolo Iris; não importar resultados ou autorizações. | F2 | Referenciar P2-v1.0 e recalibrar critérios do destino de modo prospectivo; manter recibos antigos. |
| TR29 | Adaptar | Runners, ledgers e auditoria independente | ACL3 M22; ACL6 CT13,CT23,CT24; R7 C14,C16 | Separar política de execução de parâmetros Iris; todos os estados de tentativas; preservar partições e previsões quando permitido. | B8,F2,F3,F4,F6,F7 | Gate de autorização, saída exclusiva, metadados e hashes, contagens válidas/inválidas e evidência de auditoria; não reexecutar estudos históricos. |
| TR30 | Adaptar | Baselines estatísticos e modelos mistos | Original 20; ACL3 M24; ACL5 C12,Q03; ACL6 CT19; R7 C10 | GMM melhor fidelidade E08/E14 no desenho; Gaussiana/GMM contínuos não representam categorias automaticamente; não fixar K ou ranking. | F2,F6 | Geradores candidatos adequados ao schema; fit só no desenvolvimento, ajuste de complexidade e custo explícitos; comparação comum. |
| TR31 | Investigar | SMOTE, CVAE, CEVAE e outros comparadores | Original 21; ACL5 Q03; R7 C10,T23 | Antecedentes 2024 com consenso e protocolo distinto; não comparar diretamente métricas sem equivalência; métodos neurais dependem de finalidade e recursos. | F2,F5,F6 | Justificar baseline e viabilidade, delimitar tarefa de geração/oversampling, protocolo comum e revisão das fontes originais. |
| TR32 | Investigar | Composição probabilística e triagem | ACL4 E10/E11/E12; ACL5 C09,C10,C11; ACL6 CT20,CT21,CT22; R7 C11,C12 | Equivalência diagonal condicionada, baixa sobreposição e falha C01; 245/1.500 aplicações por candidato; E12 zero evoluções. | F4,F5 | Diagnóstico e hipótese novos; testes analíticos e triagem sem evolução, intensidade e fallback registrados; gate antes de integrar. |
| TR33 | Investigar | Sobrevivência alternativa, IN-01/02 e diagnóstico residual | Original 12; ACL4 AV-01,E13; ACL5 C07; R7 C13 | A-S1 não satisfez IUT, não prova inferioridade; E13 dispensado, não há efeito medido de mutação correlacionada/seleção de conjunto. | F4 | Diagnóstico suficiente, intervenção isolada e autorização; critério conjunto predefinido e comparação com controle pertinente. |
| TR34 | Adaptar | Comparação de geradores e orçamento | ACL3 M23,M24; ACL4 E14; ACL5 C17,Q08; ACL6 CT23; R7 C14,T21 | E14 custos não equiparados; repetições aninhadas; contabilizar fit, amostragem, evolução, hardware e memória conforme finalidade. | F2,F3,F6,F7 | Política de comparabilidade prospectiva, logs de custo por fase, desvios e incerteza; sem pressupor vencedor. |
| TR35 | Investigar | Robustez, validade externa e sensibilidade | ACL4 E09; ACL5 Q06,Q10; R7 T20 | E09 adiado, não reabrir automaticamente; novo domínio não é demonstração de generalização por si só. | F2,F7 | Plano prospectivo de variabilidade por split/seed e eventual base externa autorizada; relatar limites e recursos. |
| TR36 | Investigar | Privacidade e risco de divulgação | ACL3 M12; ACL5 Q09; R7 T22,L17,L23 | P010 condicionante; ausência de quase cópias não garante anonimato; obrigação de governança não depende da adoção do estudo de privacidade. | B2,B5,B8,F1,F7 | Condições de uso/acesso e deliberação competente antes de divulgação; modelo de ameaça e avaliação própria se pertinente; nenhum dado privado no CI. |
| TR37 | Investigar | Utilidade downstream e geração condicional | ACL5 Q01,Q09; R7 T23; roadmap F5 | Malignidade ordinal é suspeita radiológica; não é diagnóstico; geração condicional e utilidade são condicionais à finalidade. | F1,F2,F5,F7 | Tarefa, alvo, comparadores e teste real protegido definidos; métricas por classe/subgrupo quando pertinente; sem promessa de eficácia clínica. |
| TR38 | Preservar | Ambientes, testes, regressões e CI | Original 23; ACL3 M04,M23; ACL6 CT26; R7 T24 | GEN16 não conclui B1; locks separados; CI NC13 não sana release exata; nenhuma execução científica histórica por gatilho implícito. | B1,B3,B4,B5,B7,B8,F3 | Ambiente versionado, fixtures artificiais, testes negativos e determinísticos, CI no commit correto; não misturar plataformas sem análise. |
| TR39 | Adaptar | Notebooks, apresentação e autenticação modular | ACL6 CT25,CT27,CT28; R7 C15,C16,T24 | Separar fonte, edição executada, evidência congelada e demonstração; schema/paths e checksums Iris específicos; evitar complexidade prematura. | B6,B8,F6,F7 | Notebook de EDA/relato com módulos testáveis quando necessários; manifesto, leitura autenticada, teste estrutural e revisão visual; nenhum fit editorial implícito. |
| TR40 | Histórico | Acervo E01–E14, AV, P2, releases e NC | Original 24; ACL1; ACL2; ACL4; ACL5 C18; ACL6 CT12,CT21; R7 C15,T24 | Preservar resultados favoráveis/adversos/mistos e dispensas; E09/E12/E13 não executados; não criar registros LNG-E fictícios; CI/NBFormat/NC01 e direitos pendentes históricos. | B8,F1,F2,F4,F6,F7 | Links/commits/artefatos e limites auditáveis; declarar lacunas; não reabrir Iris nem modificar tags, notebooks ou evidências. |

### 2.1. Distribuição e verificações

| Estratégia | Itens |
|---|---:|
| Preservar | 7 |
| Adaptar | 13 |
| Redesenhar | 8 |
| Investigar | 9 |
| Histórico | 3 |
| Total | 40 |

A contagem é editorial. Foram conferidas as referências explícitas dos 24 localizadores da matriz 0.1, dos 24 IDs R7.4, dos 24 M da ACL3 e dos 28 CT da ACL6. A correspondência é muitos-para-muitos; presença de um ID não demonstra equivalência semântica integral. Na ACL8.2, as cinco tabelas inversas (118 localizadores no total: 24+24+24+28+18) e os 15 índices de fase foram reconciliados programaticamente com as referências das linhas TR, sem divergências. A conferência é de correspondência documental, não validação de portabilidade. O quadro inverso abaixo facilita revisão.


#### Matriz 0.1 (ordinal) → TR

| Origem | Destino |
|---|---|
| 1 | TR01 |
| 2 | TR02 |
| 3 | TR05, TR12 |
| 4 | TR06, TR07 |
| 5 | TR08, TR12 |
| 6 | TR07 |
| 7 | TR06, TR10 |
| 8 | TR11 |
| 9 | TR15, TR16 |
| 10 | TR13 |
| 11 | TR13, TR15 |
| 12 | TR33 |
| 13 | TR17 |
| 14 | TR15, TR18 |
| 15 | TR19 |
| 16 | TR09, TR19 |
| 17 | TR20 |
| 18 | TR21 |
| 19 | TR12, TR23, TR24 |
| 20 | TR30 |
| 21 | TR31 |
| 22 | TR05, TR15 |
| 23 | TR04, TR38 |
| 24 | TR40 |

#### R7.4 → TR

| Origem | Destino |
|---|---|
| C01 | TR05, TR06, TR11, TR17 |
| C02 | TR13, TR14 |
| C03 | TR02, TR19 |
| C04 | TR15, TR16, TR18 |
| C05 | TR08, TR20 |
| C06 | TR09, TR21, TR22 |
| C07 | TR23, TR24 |
| C08 | TR24, TR25, TR26 |
| C09 | TR03, TR22, TR27, TR28 |
| C10 | TR30, TR31 |
| C11 | TR01, TR32 |
| C12 | TR32 |
| C13 | TR17, TR33 |
| C14 | TR02, TR29, TR34 |
| C15 | TR14, TR39, TR40 |
| C16 | TR04, TR29, TR39 |
| T17 | TR05, TR06, TR07, TR08, TR10 |
| T18 | TR05, TR08, TR11, TR12, TR25 |
| T19 | TR09, TR10, TR18 |
| T20 | TR35 |
| T21 | TR16, TR34 |
| T22 | TR36 |
| T23 | TR31, TR37 |
| T24 | TR03, TR04, TR38, TR39, TR40 |

#### ACL3 → TR

| Origem | Destino |
|---|---|
| M01 | TR03 |
| M02 | TR03 |
| M03 | TR04 |
| M04 | TR38 |
| M05 | TR22 |
| M06 | TR23 |
| M07 | TR08, TR11, TR12 |
| M08 | TR24 |
| M09 | TR27 |
| M10 | TR11, TR21 |
| M11 | TR05, TR21, TR28 |
| M12 | TR20, TR36 |
| M13 | TR05, TR28 |
| M14 | TR09 |
| M15 | TR08, TR27 |
| M16 | TR27 |
| M17 | TR12, TR25 |
| M18 | TR25 |
| M19 | TR26 |
| M20 | TR26 |
| M21 | TR24 |
| M22 | TR29 |
| M23 | TR34, TR38 |
| M24 | TR22, TR30, TR34 |

#### ACL6 → TR

| Origem | Destino |
|---|---|
| CT01 | TR05, TR06, TR10, TR11 |
| CT02 | TR05, TR15 |
| CT03 | TR13 |
| CT04 | TR14 |
| CT05 | TR15, TR18 |
| CT06 | TR10, TR19 |
| CT07 | TR16 |
| CT08 | TR20 |
| CT09 | TR15 |
| CT10 | TR21 |
| CT11 | TR12, TR24 |
| CT12 | TR28, TR40 |
| CT13 | TR29 |
| CT14 | TR09, TR18, TR20, TR28 |
| CT15 | TR25 |
| CT16 | TR26 |
| CT17 | TR27 |
| CT18 | TR03 |
| CT19 | TR30 |
| CT20 | TR32 |
| CT21 | TR32, TR40 |
| CT22 | TR32 |
| CT23 | TR29, TR34 |
| CT24 | TR04, TR29 |
| CT25 | TR39 |
| CT26 | TR38 |
| CT27 | TR04, TR39 |
| CT28 | TR39 |

#### ACL5 descobertas → TR

| Origem | Destino |
|---|---|
| C01 | TR19 |
| C02 | TR13, TR14, TR19 |
| C03 | TR13, TR16 |
| C04 | TR20 |
| C05 | TR21, TR22 |
| C06 | TR17 |
| C07 | TR22, TR27, TR33 |
| C08 | TR24, TR25, TR26 |
| C09 | TR01, TR32 |
| C10 | TR01, TR32 |
| C11 | TR32 |
| C12 | TR21, TR30 |
| C13 | TR19, TR21 |
| C14 | TR21, TR24 |
| C15 | TR23, TR24 |
| C16 | TR09 |
| C17 | TR34 |
| C18 | TR40 |

## 3. ACL7.3 — Encaminhamento ao roadmap e portões

Não substituir as fases vigentes pelos antigos P0–P4 da matriz 0.1 nem pelos G0–G5 da R7.4; estes são antecedentes de planejamento, com correspondência aproximada. G0 (escopo/governança) → B2/B6/F1; G1 (contratos/split) → B3–B7; G2 (protocolo) → F2; G3 (piloto/engenharia) → B8 e F3, em escopos distintos; G4 (deliberação de estudo) → F4/F5/F6; G5 (avaliação/custódia) → F6/F7. B1 é pré-requisito transversal e não se confunde com Genesis. A fundação não autoriza motor. F5 é condicional; mesmo que a representação inicial já seja mista, não criar uma fase adicional sem deliberação.

| Bloco | Entrega / pré-requisito | Portão e limite |
|---|---|---|
| B1 | Evidências GEN16 + dependências, .gitignore e documentação de ambiente | Imports e testes básicos, Git limpo e dados não expostos; não instalar todo legado por padrão |
| B2 | Bruto autenticado, origem, acesso e dicionário; P001/P005/P010 | Registrar lacunas/condições de uso; não inferir unidades e nem autorizar divulgação |
| B3 | Loader seguro e fixtures, schema de B2 | Validação de listas, tipos e entradas inválidas; arquivo bruto imutável |
| B4 | Expansão simultânea e rastreabilidade; DC002, P002 | Confirmar correspondência semântica, contagens e chaves; não assumir observações independentes |
| B5 | Curadoria, P003–P005, política registrada | Auditoria de cada alteração, sem imputar/remover arbitrariamente; guardar bruto e expandido antes de curadoria |
| B6 | EDA e representação candidata, P006/P007/P008 | Caracterizar distribuição e tipos, explicitar população-alvo; declarar EDA global anterior; planejar proteção da avaliação antes de EDA adaptativa, sem definir antecipadamente o split; não ajustar pelo futuro teste |
| B7 | Split próprio, P007, proposta DC008 | Grupos disjuntos, estratos e pesos justificados, política de acesso; transformação somente em partições permitidas |
| B8 | Integração, testes e documentação, revisão de B1–B7 | Evidências de regressão e aceite específico; v0.1.0 só mediante autorização; nenhuma validação do motor |
| F1 | Formulação e escopo acadêmico após perfil dos dados | Representação, papel da malignidade, restrições, finalidade e contribuição deliberados; DC010 não aprovada pela ACL |
| F2 | Protocolo prospectivo, baselines, capacidade, métricas e orçamento | Congelar estimando, contraste, margens, unidades, controles e comparabilidade; calibração sem teste final |
| F3 | Motor mínimo somente após contratos e protocolo | Testes de operadores, objetivos e genealogia; piloto técnico autorizado, não inferência científica integral |
| F4 | Intervenções isoladas mediante diagnóstico | Hipótese, condição de controle, autorização, orçamento e critério conjunto; resultados desfavoráveis preservados |
| F5 | Geração mista/condicional se adotada | Justificativa científica, testes por tipo/classe, controle de dependências; não assumir aplicação de todos os operadores |
| F6 | Comparação de populações completas e baselines | Protocolo congelado e execução autorizada; qualidade e discriminação independentes, incerteza, reparo e custo |
| F7 | Robustez e síntese conforme escopo e recursos | Limites, validação externa quando viável, custódia, auditoria e redação; não certificar privacidade ou utilidade sem estudo |

### 3.1. Índice de implementação por fase (muitos-para-muitos)

- **B1:** TR03, TR38.
- **B2:** TR04, TR06, TR36.
- **B3:** TR04, TR06, TR07, TR38.
- **B4:** TR04, TR07, TR08, TR38.
- **B5:** TR04, TR09, TR36, TR38.
- **B6:** TR05, TR08, TR10, TR11, TR19, TR20, TR21, TR39.
- **B7:** TR05, TR08, TR11, TR12, TR25, TR38.
- **B8:** TR03, TR04, TR29, TR36, TR38, TR39, TR40.
- **F1:** TR01, TR02, TR03, TR08, TR09, TR10, TR19, TR22, TR23, TR36, TR37, TR40.
- **F2:** TR02, TR03, TR05, TR11, TR12, TR13, TR14, TR16, TR17, TR19, TR20, TR21, TR22, TR23, TR24, TR25, TR26, TR27, TR28, TR29, TR30, TR31, TR34, TR35, TR37, TR40.
- **F3:** TR05, TR09, TR10, TR13, TR14, TR15, TR16, TR17, TR18, TR19, TR20, TR29, TR34, TR38.
- **F4:** TR03, TR14, TR17, TR19, TR22, TR27, TR29, TR32, TR33, TR40.
- **F5:** TR10, TR18, TR31, TR32, TR37.
- **F6:** TR03, TR09, TR16, TR20, TR21, TR22, TR23, TR24, TR26, TR27, TR29, TR30, TR31, TR34, TR39, TR40.
- **F7:** TR02, TR03, TR12, TR27, TR29, TR34, TR35, TR36, TR37, TR39, TR40.

### 3.2. Pendências oficiais preservadas (não encerradas)

| ID | Encaminhamento principal | TR relacionados |
|---|---|---|
| P001 | Origem e extração | TR04, TR06 |
| P002 | Alinhamento semântico das listas | TR06, TR07 |
| P003 | Registros com mais de quatro anotações | TR07, TR09 |
| P004 | Código nominal fora do domínio esperado | TR09 |
| P005 | Escalas e unidades na origem | TR06, TR09, TR10 |
| P006 | Representação e malignidade | TR10, TR19, TR37 |
| P007 | Agrupamento, peso e população-alvo | TR08, TR12, TR27 |
| P008 | Novidade em suporte discreto | TR20 |
| P009 | Objetivos, operadores, métricas, baselines e orçamento | TR13–TR19, TR21–TR35 |
| P010 | Uso, ética e divulgação | TR04, TR36 |

### 3.3. Limitações R7.5 → destino proposto

| L | Limite | Encaminhamento |
|---|---|---|
| L01 | Indistinguibilidade não demonstrada | TR02,TR24–TR27; F2/F6 |
| L02 | Superioridade evolutiva não demonstrada | TR02,TR30,TR34; F2/F6 |
| L03 | Objetivos locais e qualidade global | TR19,TR21,TR22; F1/F2/F4 |
| L04 | Validade externa E09 | TR35; F7 condicional |
| L05 | Reserva reutilizada | TR12; B7/F2 |
| L06 | Unidades/inferência | TR08,TR27; B6/F2 |
| L07 | Capacidade | TR24–TR26; F2 |
| L08 | Novidade/cópias | TR20; B6/F2 |
| L09 | Reparo assimétrico | TR09,TR18,TR34; B5/F3/F6 |
| L10 | Perturbação inicial | TR17; F4 condicional |
| L11 | A-S1 não promovida | TR33; F4 condicional |
| L12 | Composição condicionada | TR32; F4/F5 condicional |
| L13 | E11/E12 | TR32,TR40; sem retomada automática |
| L14 | E13 diagnóstico insuficiente | TR33,TR40; sem retomada automática |
| L15 | Orçamento | TR34; F2/F6 |
| L16 | Representação | TR06,TR10,TR18; B2/B6/F3 |
| L17 | Privacidade | TR36; condicionante de divulgação |
| L18 | Utilidade | TR37; condicional |
| L19 | Equivalência restrita | TR38; B1/B8/F3 |
| L20 | CI original | TR40; trilha Iris separada, não gate B1 |
| L21 | NBFormat e dependências | TR38–TR40; manutenção Iris separada |
| L22 | Autenticação parcial | TR04,TR29,TR40; não substituir recibo por prova direta |
| L23 | Titularidade/licenças | TR04,TR36,TR40; antes de divulgação pertinente |
| L24 | Seleção da base e aprovação acadêmica | DC001 resolve escolha pelo pesquisador; TR02,TR06,TR36; aprovação acadêmica e uso ainda próprios |

## 4. Condições comuns de aceitação e governança

Para adotar qualquer TR: registrar origem e versão, natureza (engenharia ou ciência), pressupostos, dependências, justificativa, risco e critério de aceitação; se envolver código, branch, testes pertinentes, revisão, autorização de merge e readback; se envolver estudo, hipótese e protocolo aprovados/congelados, execução autorizada, ledger, artefatos, auditoria e decisão. Uma decisão de adoção pode ser rejeitar, adiar ou adaptar. A publicação da minuta não implementa itens. Não criar registros LNG-E ou resultados em branco preenchidos por extrapolação. Usar a arquitetura de 13 abas existente e IDs próprios somente quando a atividade real o justificar. Não cadastrar ACL como 17ª tarefa Genesis nem modificar o denominador de Genesis.

O principal risco na transição é confundir **amostra anotação** com independência por entidade. A expansão preserva identidade e dependência; o estimando pode depender da ponderação. O split por paciente permanece proposta a formalizar. A escolha de representação, distância, fitness e operadores deve ocorrer depois do contrato de dados e não pela conveniência do código Iris. A garantia de plausibilidade precisa de regras justificadas; clipping a extremos observados não basta. A discriminação posterior não é classificação de malignidade; a validade de controles é condicional. O resultado final pode ser desfavorável ao evolutivo sem invalidar a investigação.

## 5. Parecer ACL7

ACL7.1: confronto documental concluído. ACL7.2: classificação e correspondências propostas concluídas. ACL7.3: mapeamento e critérios de aceitação propostos concluídos. Parecer favorável ao encerramento técnico-documental, sujeito ao aceite do pesquisador. 21/24 subatividades da ACL concluídas nesse escopo (87,5%); a ACL8 permanece pendente de revisão, aprovação e formalização. Nenhuma alteração externa realizada, nenhum experimento ou novo teste executado, nenhum dataset expandido, nenhuma atividade B ou F iniciada.

Limites: não houve revisão linha a linha de todo o código, nova revisão sistemática da literatura, reautenticação integral dos originais ou novos recálculos experimentais. Os catálogos anteriores foram utilizados como sínteses de trabalho e não substituem suas fontes primárias. A classificação TR01–TR40, agrupamento, condições e correspondência entre portões são decisões analíticas provisórias. O cruzamento de IDs verifica cobertura explícita, não aprovação, implementação ou correção científica. A CI original da release, a ressalva NBFormat histórica, o recibo individual NC01, sincronização local e inspeção integral NC13, custódia dos infográficos, direitos e aprovação acadêmica continuam separados. A matriz vigente foi lida em ranges delimitados, não auditada integralmente. A ACL8 deve revisar e reconciliar os quatro documentos, o relatório e o roadmap, com autorização específica antes de publicação, merge e atualização de matriz.

## 6. Fontes rastreáveis

- [Matriz original 0.1](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md); [legado científico](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/legado/LEGADO_CIENTIFICO_IRIS_GA_MINIMAL.md), [técnico](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/legado/LEGADO_TECNICO_IRIS_GA_MINIMAL.md), [experimental](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/legado/LEGADO_EXPERIMENTAL_IRIS_GA_MINIMAL.md).
- [Roadmap 0.4](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/ROADMAP_DO_PROJETO.md); [decisões](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md); [contexto](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md).
- [Matriz Lung Nodule — painel](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=0); [roadmap](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1501).
- [R7.1](https://drive.google.com/file/d/1fXKSY93B_9tfd8qMy80Ag3ceYxTzxKFz/view); [R7.2](https://docs.google.com/spreadsheets/d/1mGeRYvh3yir2ho0cRyX-t_qaBVb9EYMhdM9NAvE56YY/edit) (consultada na ACL5); [R7.3](https://drive.google.com/file/d/1t0RR3_bX3UZ3KULo7j1N-LwIyodOC29_/view); [R7.4](https://docs.google.com/spreadsheets/d/1nLSbX802RdoQmLsvQfdEnmoTvAKnz73McYockKS9tHU/edit#gid=1392382598) (Transferibilidade A4:I28, Legenda A4:C15, Sequência A4:D14); [R7.5](https://drive.google.com/file/d/1dVfm00tmDUhOv1iRmQPeyEJ9U5RIJD9a/view); [R7.6](https://drive.google.com/file/d/1vLjLNGnpYGySr19OeT6kNGnmRNhP5f9O/view).
- [Objetivos Iris](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/problema_e_objetivos_pesquisa.md); [estudos](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/estudos_experimentais.md); [P2 congelado](https://github.com/fmfelipemartins/iris-ga-minimal/blob/7a2f83f87ce390753132c439170595c6c07053cc/docs/p2_protocolo_v1.md); [E14-I7](https://github.com/fmfelipemartins/iris-ga-minimal/blob/v1.0.0/docs/e14_encerramento_i7.md).
- [R6.7](https://drive.google.com/file/d/1i9KlOPEH_vFyH2dc8ahRSzdT27dXuesu/view); [NC13](https://github.com/fmfelipemartins/iris-ga-minimal/blob/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24/docs/notebook_consolidado/nc13.json); [CI pós-NC13](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46942877119); [CI original](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46295566269).

### Documentos de trabalho antecedentes, conferidos no ambiente local (identidade desta cópia, não autenticação histórica)

- `ACL1_INVENTARIO_E_AUTENTICIDADE_DAS_FONTES.md` — 41011 bytes; SHA-256 `3a74fc72d91ce4ac220888e9090e62e88c3d41adbd1f26d4671b8279dd216e40`.
- `ACL2_RECONSTRUCAO_HISTORICA_DO_LEGADO.md` — 23223 bytes; SHA-256 `ca00c1aee989adb2640f5366b87666e92a530564e68311003cdb155ca64ab33b`.
- `ACL3_CATALOGO_DE_CONHECIMENTOS_METODOLOGICOS.md` — 28738 bytes; SHA-256 `fb8851cd648b49d7a4065870ccfa0bb7b14ad95141668308fc94034cbcbfdd86`.
- `ACL4_CATALOGO_DE_EVIDENCIAS_EXPERIMENTAIS.md` — 30497 bytes; SHA-256 `114e6ee85e3f931fae579d67139ae51d53c663761d9d992b37cf19ab28284832`.
- `ACL5_SINTESE_CIENTIFICA_E_EPISTEMOLOGICA.md` — 31497 bytes; SHA-256 `951c1a304848122ac4ad90f22e75bc10e3ba85caf1a6e74dafbe43be882dd652`.
- `ACL6_CATALOGO_DE_CONHECIMENTOS_TECNOLOGICOS.md` — 39592 bytes; SHA-256 `c8ee154afc865e0575a9925ae03cbb4cfa6bc35ad29c1d7264c5d2067c82982c`.

## 7. Histórico de revisões

| Revisão | Natureza | Estado |
|---|---|---|
| 0.1 | Recorte original 384821c | Canônica no commit do destino indicado |
| 0.2 | ACL7, 40 itens, correspondências e portões propostos | Minuta local; revisar e aprovar na ACL8 antes de publicar |
