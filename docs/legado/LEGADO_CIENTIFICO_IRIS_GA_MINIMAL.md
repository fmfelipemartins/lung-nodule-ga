# Legado científico do Iris GA Minimal

**Classificação histórica — percurso exclusivamente didático (12/12/2026).** Conforme [DC016](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), os trabalhos desenvolvidos com o dataset Iris possuem natureza exclusivamente didática e formativa. Este documento é preservado para rastreabilidade histórica e tecnológica, mas não constitui fonte de fundamentação científica, trabalho relacionado, antecedente experimental, evidência metodológica, baseline ou resultado da pesquisa de mestrado. As formulações e classificações abaixo pertencem a seu contexto original; estão superadas quaisquer atribuições de relevância científica desses trabalhos ao mestrado. Métodos comuns exigem fundamentação independente na literatura pertinente e evidências próprias do Lung Nodule GA. Nenhuma alteração retroativa de resultados ou condições.

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão proposta:** 04/12/2026 · 0.2 — candidata revisada em ACL8.2; minuta não publicada  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

**Base canônica do destino:** [`5732b51`](https://github.com/fmfelipemartins/lung-nodule-ga/commit/5732b518b1325a3800b60db8b63303c33205bcaa); blob anterior `c8a42be1619fbf0ac662ee749f0edc3021f8d5e1`.  
**Complementação:** [release científica v1.0.0](https://github.com/fmfelipemartins/iris-ga-minimal/tree/50b1b6b0c8775d626428bf16030e511c1e554ed6); [edição tecnológica/editorial NC13](https://github.com/fmfelipemartins/iris-ga-minimal/tree/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24).  
**Estado:** revisão cruzada técnica realizada em ACL8.2; aceite explícito do pesquisador e publicação autorizada ACL8.3 pendentes; nenhuma adoção científica ou implementação no destino.

## 1. Finalidade e escopo

Transferir conhecimento científico, não resultados como se fossem do novo domínio. A Iris foi um protótipo de geração tabular de quatro atributos contínuos. O projeto Lung Nodule GA tem como objeto principal o CSV de metadados de nódulos pulmonares, por decisão do pesquisador em 04/12/2026. O legado não constitui validação médica nem demonstração de generalização. A linha exploratória [Iris Generativa/NatGenAI](https://github.com/fmfelipemartins/iris-generativa-natgenai), com marco histórico v2.5, é distinta da linha Iris GA Minimal; não combinar seus resultados.

## 2. Formulação científica herdada

No dia 21/11/2026 o pesquisador adotou, prospectivamente, a indistinguibilidade operacional como desfecho final pretendido, condicionada a fidelidade, novidade e plausibilidade. No recorte original, a formulação ainda aguardava validação acadêmica; as ratificações históricas de P0 e P2 foram comunicadas pelo pesquisador, sem parecer direto do orientador recuperado na ACL. Para o Lung Nodule, DC010 continua proposta; a adoção do novo dataset e a orientação sobre anotações não equivalem à aprovação dessa pergunta de pesquisa. A pergunta histórica é: como desenvolver e aperfeiçoar um método evolutivo de geração tabular sintética capaz de produzir populações progressivamente mais difíceis de distinguir de dados reais, preservando esses requisitos e demonstrando o resultado em avaliação independente e reproduzível?

| Conceito | Significado operacional | O que não permite concluir |
|---|---|---|
| Fidelidade | Preservação das marginais, dependências e distribuição conjunta | Proximidade local não garante fidelidade global |
| Diversidade | Dispersão/cobertura da população; pode depender do contexto | Maior espalhamento não é necessariamente melhor |
| Novidade | Distância a reais e genealogia, com definição explícita | Nascimento novo não implica genótipo novo; não garante privacidade |
| Plausibilidade | Compatibilidade com restrições e relações justificadas | Limites observados não são leis universais |
| Indistinguibilidade | Dificuldade de discriminar real × sintético sob protocolo específico | BA próxima de 0,5 não comprova indistinguibilidade universal |
| Utilidade | Desempenho em tarefa externa em dados reais reservados | Não é sinônimo de fidelidade ou privacidade |

O método evolutivo é meio de pesquisa, não uma superioridade pressuposta. Preservar resultados favoráveis, desfavoráveis e inconclusivos. Não buscar apenas maximizar a falha de uma árvore de decisão.

## 3. Evolução do raciocínio científico — recorte original E01–E08

1. **Protótipo escalar:** o fitness F = 0,70D + 0,30P agregava diversidade local e plausibilidade por proximidade aos reais de desenvolvimento.
2. **E01:** associação negativa frequente dos objetivos (Spearman médio −0,3095 em G100; 29/30 sementes negativas). Evidência de compromisso no protocolo, não de conflito universal ou causalidade dos pesos.
3. **E02:** diagnóstico Pareto em populações já produzidas; 3.030 populações e média 7,23 não dominados em G100. Não era evolução NSGA-II.
4. **E03:** seleção multiobjetivo apresentou menor distância da BA ao acaso e melhor cobertura do que AG escalar nas condições avaliadas; orçamentos de avaliações e descendentes diferentes impedem isolar causalmente o algoritmo.
5. **E04:** 249 coincidências NSGA-II em 4.500 registros finais; 206 instâncias de G0 sobreviventes e 43 descendentes coincidentes. Uma ablação pós-evolução piorou o gap BA relativamente ao controle equiparado (+0,026297); não equivale a uma evolução sem cópias desde G0.
6. **E05:** ampliar as métricas de fidelidade para energia multivariada, Wasserstein, KS, correlações e cobertura. Embaralhamento independente das colunas demonstrou por que marginais sozinhas são insuficientes.
7. **E06:** perturbar toda G0 elevou descendentes novos não coincidentes (99,93% versus 94,47%), mas degradou energia 4D (1,029881 versus 0,428130). Renovação e fidelidade não são intercambiáveis.
8. **E07:** maximin tabular S1 aumentou dispersão em A, sem evidência de melhoria conjunta robusta; manteve-se A-S0 como referência histórica.
9. **E08 (executado antes de E06/E07):** GMM apresentou menor energia multivariada no protocolo Iris; energia 0,151316 versus 0,428130 do NSGA-II original. Houve violações de limites empíricos no GMM não restrito; não houve comparação discriminativa equivalente nem de custos equiparados. Não ocultar essa evidência.

Números E04–E08 acima correspondem à série local Windows e à população completa, salvo indicação explícita; E01–E03 remetem aos protocolos históricos. Os detalhes e limites estão no [legado experimental](LEGADO_EXPERIMENTAL_IRIS_GA_MINIMAL.md).

### 3.1. Complementação posterior ao recorte original

A governança P0–P2 formalizou o desfecho, as margens, os controles e a análise por pares, com autorização separada do congelamento. P2 foi prospectivo para AV-01, mas não cego a E07: a divisão histórica e uma avaliação da seed 42 já eram conhecidas. Não constitui confirmação independente em dados inéditos. A ordem operacional foi P0 → P1 → P2 → P4 (AV-02) → P3 (AV-01). AV-02 sustentou a capacidade operacional da árvore e da logística sob os controles especificados (180/180 tentativas válidas). AV-01, reutilizando 60 populações E07, obteve redução descritiva do gap BA, mas não demonstrou nenhum dos três componentes do IUT (0/3), nem satisfez a salvaguarda descritiva de não aumento de quase cópias. A-S0 foi preservada; isso não demonstra inferioridade universal de A-S1.

E10 verificou propriedades matemáticas condicionadas de seis mecanismos probabilísticos em cenários artificiais 2D; 33/33 verificações de momentos foram satisfeitas. Equivalência do modOB-Scan com produto gaussiano exige as condições diagonais e de independência parental estudadas; a média geométrica normalizada de pesos iguais conserva a média do produto e duplica sua covariância. Correção matemática não assegura fidelidade à referência. E11 isolou a composição em dados Iris 4D, sem evolução: IN-03 e IN-04 falharam no critério primário de energia, embora satisfizessem C02–C05. A aplicação efetiva foi 245/1.500 por candidato; não se identificou causalmente a razão da falha nem se testou o efeito dentro do NSGA-II. E12 foi dispensado. E09 foi adiado e E13 dispensado; não são resultados experimentais adversos.

E14 comparou A-S0, Gaussiana multivariada e GMM em dez blocos de sementes, com 30 populações completas e 660 avaliações classificatórias válidas (600 principais e 60 controles). GMM apresentou a menor energia (0,144657 versus 0,471703 de A-S0 e 0,267136 da Gaussiana), melhor cobertura e melhores marginais no painel. A-S0 apresentou menor distância sintético→real, porém pior cobertura real→sintético: proximidade individual não implica qualidade global. Os gaps BA médios de árvore foram 0,274/0,253/0,272 e os de logística 0,073/0,038/0,018. Os intervalos descritivos do avaliador primário incluíram zero, o que não demonstra equivalência. O resultado não estabelece superioridade evolutiva global ou indistinguibilidade robusta. A-S0 foi mantida por decisão prospectiva RC8/R1, não por escolha do vencedor. Os resultados E08/E14 apontam na mesma direção qualitativa de fidelidade, mas não são réplicas externas nem séries diretamente comparáveis.

A release privada v1.0.0 concluiu o ciclo exploratório no escopo estabelecido; NC01–NC13 consolidaram leitura, engenharia e apresentação, sem nova evidência científica; a lacuna de recibo individual NC01 permanece registrada. O objetivo culminante permanece não demonstrado.

### 3.2. Balanço dos objetivos históricos OE1–OE7

Os rótulos abaixo resumem os sete objetivos da fonte canônica, e o alcance segue o parecer E14-I7. São categorias qualitativas: OE1/OE3/OE7 têm evidência exploratória, OE4 foi investigado sem aperfeiçoamento global demonstrado e OE2/OE5/OE6 permanecem parcialmente atendidos. Não compor percentual de sucesso científico.

| OE | Evidência | Alcance sustentado | Lacuna/limite |
|---|---|---|---|
| OE1 — Fundamentação e protocolo | E01–E04, P0–P2 | Evidência exploratória; representação contínua, dados de referência, mecanismos, segregação e protocolo | Nova representação, domínios e split protegido são necessários no destino. |
| OE2 — Qualidade gerativa | E04–E08, E11, E14 | Parcial; diagnóstico de marginais, dependências, energia, cobertura, genealogia, coincidências e restrições | Não demonstrada qualidade conjunta superior; plausibilidade semântica e privacidade não verificadas. |
| OE3 — Comparadores | E03, E08, E14 | Evidência exploratória; comparações com escalar, Gaussiana e GMM | Orçamento e reparo assimétricos, domínio fixo, ausência de validação externa. |
| OE4 — Aperfeiçoamento | E06/E07, AV-01, E10/E11 | Investigado; não demonstrado ganho global | Nenhum candidato promovido. E12/E13 não executados. Não inferir ausência universal de benefício. |
| OE5 — Indistinguibilidade | AV-02, AV-01, E14 | Parcial; avaliação de populações completas e capacidade operacional dos avaliadores | Meta de indistinguibilidade robusta não demonstrada. Holdout reutilizado e diferenças entre avaliadores. |
| OE6 — Robustez | P2, AV-01, E14; E09 adiado | Parcial; incerteza, sensibilidade, cópias e contrastes por bloco | Novos splits, validade externa, custo comparável e dimensões/tipos mistos não demonstrados. |
| OE7 — Consolidação | Release v1.0.0, R7 | Sustentado no escopo documental privado e exploratório | Não equivale à aprovação da dissertação, à publicação externa ou à resolução de toda pendência técnica. |

Classificação coerente com E14-I7 §5 (link nas fontes da complementação). Não representa percentual de cumprimento do objetivo científico, pois os OEs não são unidades homogêneas. OE4 mede investigação e não exige que toda intervenção seja favorável; o ganho global não foi demonstrado. OE5 mede também realização de avaliações, distinta de demonstrar sua finalidade culminante.

### 3.3. Força das evidências e limites da contribuição

A taxonomia complementar ACL5 distingue demonstração matemática condicionada (DC), evidência delimitada (EE), resultado adverso (RA), não demonstrado (ND) e questão aberta (QA). A matriz R7.2 contém 28 registros de natureza heterogênea, não 28 hipóteses independentes. As classificações originais permanecem 9 sustentadas, 4 contrariadas, 3 mistas, 6 critérios não satisfeitos, 3 inconclusivas, 2 dispensas e 1 adiamento. A leitura ACL5 (2 DC, 9 EE, 8 RA, 6 ND, 3 QA) é complementar, não substitui a original nem mede sucesso científico.

A contribuição sustentada é a construção de um protótipo e de uma infraestrutura experimental que permitiu diagnosticar compromissos, investigar alternativas e reconhecer critérios não satisfeitos. Não se pode afirmar que A-S0 venceu, que os mecanismos probabilísticos falharam dentro do motor, que o método generaliza a dados médicos, que os sintéticos são anônimos ou que melhoram tarefas clínicas. O holdout Iris foi reutilizado, os custos não foram equalizados e os reparos não foram simetricamente observados. A utilidade downstream e a privacidade não foram demonstradas. A validação técnica não ratifica o alcance científico.

## 4. Salvaguardas que devem sobreviver à migração

- Definir a unidade de análise e a população de referência antes da geração. Separar dados de ajuste, validação e avaliação final; ajustar transformações somente onde permitido. Não fazer seleção adaptativa com o holdout final.
- Usar populações completas como análise primária. O Top10 histórico avaliou apenas 15 sintéticos; seu gap ≈ 0,0431 não caracteriza a população de 150. No Top100, série CI Linux, gap ≈ 0,2895. Não unir séries Windows e Linux.
- No protocolo histórico, reportar BA bruta, gap |média(BA) − 0,5|, ROC-AUC, média dos gaps, dispersão e qualidade gerativa conjuntamente; no destino, justificar prospectivamente desfechos e agregações. Repetições do discriminador de uma mesma população devem ser agregadas por semente evolutiva; gerações, indivíduos e repetições aninhadas não são execuções independentes.
- Pré-especificar hipóteses, contrastes, métricas primárias, regras de decisão, tamanhos, orçamentos e avaliadores. Comparar baselines sob condições comparáveis, com custo e restrições explícitos. Evitar mudança retrospectiva de critérios.
- Distinguir coincidência geométrica, cópia direta, descendente coincidente e privacidade. Para dados discretos, coincidência natural é possível; não aplicar mecanicamente o limiar contínuo Iris a códigos semânticos.

- Calibrar a capacidade dos avaliadores com controles negativos e positivos representativos, em dados permitidos; não interpretar falha de um avaliador como equivalência. Fixar primário e critérios de decisão antes dos resultados.
- Distinguir margem de melhoria, não inferioridade, equivalência e ausência de demonstração. Definir critérios não compensáveis e verificar o estimando/unidade de inferência; os limiares P2 são históricos.
- Investigar a contribuição incremental da evolução diante de baselines apropriados, registrar reparo pré/pós e contabilizar orçamento completo. A triagem de operadores antecede qualquer integração, caso justificada.
- Separar privacidade, utilidade, plausibilidade e fidelidade; governança institucional e acesso são condicionantes independentemente da adoção de um estudo de privacidade.

## 5. Transferência para dados de nódulos

A orientação expressa de Saulo é considerar diferentes anotações de um nódulo como amostras diferentes. Operacionalmente isso significa desagregar listas de maneira alinhada, sem consenso. A dependência anatômica e por paciente permanece. A representação mista (contínua, ordinal e nominal), a suspeita radiológica de malignidade e o desbalanceamento requerem novas decisões; não estão solucionados pela Iris. Propõe-se split agrupado por paciente, inicialmente preservar cinco escores e estabelecer a semântica de atributos antes dos operadores. A decisão sobre geração condicional, quais genes e uso de atributos geométricos está aberta.

A discrepância entre criatividade/OOD e fidelidade à população real merece formulação explícita: o artigo NatGenAI motiva exploração, mas gerar fora da distribuição não é automaticamente desejável para síntese de dados médicos. O resultado pretendido deve ser compatível com o propósito e com restrições do domínio.

## 6. Questões ainda abertas

- Qual contribuição científica será priorizada pelo orientador: indistinguibilidade, fidelidade sob restrições, geração condicional ou outra formulação?
- Quais tipos de atributos entrarão no primeiro experimento? O que constituirá novidade defensável em dados discretos?
- Qual método e critério de avaliação independente e qual estratégia de agrupamento/estratificação serão adotados?
- Qual comparação será viável com baselines estatísticos e neurais, e qual orçamento será justo?

### 6.1. Questões candidatas recuperadas pela ACL5

| ID de trabalho | Questão | Destino proposto |
|---|---|---|
| Q01 | Qual população-alvo: anotações, nódulos ponderados ou pacientes ponderados? Qual papel da malignidade radiológica? | P001–P007, B2–B7, F1 |
| Q02 | Quais objetivos internos são informativos sobre a qualidade populacional e quais geram trade-offs indesejáveis? | B6, F1/F2, F3/F4 |
| Q03 | Sob quais condições a evolução acrescenta benefício mensurável frente a baselines adequados ao esquema misto? | F2–F6; nenhuma superioridade pressuposta |
| Q04 | Como definir novidade defensável com suporte discreto sem penalizar coincidências naturais? | P008, B6, F2 |
| Q05 | Quais restrições e reparos são justificáveis e como registrar violação pré/pós? | P001–P006, B5, F1/F3 |
| Q06 | Como evitar vazamento entre pacientes e proteger o teste final; como separar variabilidade de sementes e amostragem real? | P007, B7/F2/F7 |
| Q07 | Quais discriminadores e controles têm capacidade diante de alterações de marginais, dependências, ordinais/nominais e grupos? | F2/F6; calibrar sem teste final |
| Q08 | Quais limites práticos de melhoria, não inferioridade e orçamento são cientificamente relevantes? | P009, F2; não importar margens Iris |
| Q09 | Se a finalidade justificar, como medir privacidade e utilidade downstream separadamente? | P010, F2/F7, decisão acadêmica e institucional |
| Q10 | Qual escopo de robustez e generalização é viável e qual contribuição pode ser defendida mesmo com resultado desfavorável? | F1/F7 e orientação acadêmica |

As questões não são novos experimentos nem decisões acadêmicas aprovadas. A escolha da base (DC001) e uma anotação por amostra (DC002) estão definidas; DC006–DC015 e P001–P010 mantêm seus estados.

## 7. Fontes primárias de transferência

- [README Iris GA Minimal](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/README.md) — trajetória, números, salvaguardas.
- [Problema e objetivos OE1–OE7](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/problema_e_objetivos_pesquisa.md) — formulação histórica e seu status.
- [Protocolo discriminativo](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/avaliacao_discriminativa_v04.md) — limites de inferência.
- [E05](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e05.md), [E06](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e06.md), [E07](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e07.md), [E08](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e08.md) — evidências auditadas em seus escopos.
- Índice local `REFERENCIAS_OFICIAIS_DO_PROJETO_ATUALIZADO.md`, revisão 21/11/2026 — governança de fontes. A auditoria desta minuta é documental, não reexecução dos experimentos.

### Fontes da complementação ACL

- [Revisão 0.1 preservada](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/legado/LEGADO_CIENTIFICO_IRIS_GA_MINIMAL.md).
- [Problema e objetivos da release](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/problema_e_objetivos_pesquisa.md); [estudos](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/estudos_experimentais.md); [P2 congelado](https://github.com/fmfelipemartins/iris-ga-minimal/blob/7a2f83f87ce390753132c439170595c6c07053cc/docs/p2_protocolo_v1.md).
- [AV-01](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/relatorio_auditoria_av01.md); [AV-02](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/relatorio_auditoria_av02.md); [E10](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/experimento_e10.md); [E11](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/experimento_e11.md); [E14-I6](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/e14_sintese_i6.md); [E14-I7](https://github.com/fmfelipemartins/iris-ga-minimal/blob/50b1b6b0c8775d626428bf16030e511c1e554ed6/docs/e14_encerramento_i7.md).
- [R7.1](https://drive.google.com/file/d/1fXKSY93B_9tfd8qMy80Ag3ceYxTzxKFz/view); [R7.2](https://docs.google.com/spreadsheets/d/1mGeRYvh3yir2ho0cRyX-t_qaBVb9EYMhdM9NAvE56YY/edit); [R7.5](https://drive.google.com/file/d/1dVfm00tmDUhOv1iRmQPeyEJ9U5RIJD9a/view); [R7.6](https://drive.google.com/file/d/1vLjLNGnpYGySr19OeT6kNGnmRNhP5f9O/view).
- [Relatório da auditoria complementar](RELATORIO_AUDITORIA_COMPLEMENTAR_IRIS.md) — inventário de evidências de trabalho, método, ressalvas e portão de formalização.
- [Matriz de transferência 0.2 proposta](MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md); [roadmap 0.5 proposto](../governanca/ROADMAP_DO_PROJETO.md).

## Histórico de revisões

| Revisão | Escopo | Estado |
|---|---|---|
| 0.1 | Transferência original, recorte 384821c | Preservada no Git |
| 0.2 | Complementação ACL até v1.0.0 e NC13 | Minuta ACL8.1 revisada tecnicamente na ACL8.2; aceite pendente, não publicada |
