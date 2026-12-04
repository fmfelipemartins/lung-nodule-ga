# Legado científico do Iris GA Minimal

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.1 (minuta para revisão do pesquisador)  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Finalidade e escopo

Transferir conhecimento científico, não resultados como se fossem do novo domínio. A Iris foi um protótipo de geração tabular de quatro atributos contínuos. O projeto Lung Nodule GA tem como objeto principal o CSV de metadados de nódulos pulmonares, por decisão do pesquisador em 04/12/2026. O legado não constitui validação médica nem demonstração de generalização. A linha exploratória [Iris Generativa/NatGenAI](https://github.com/fmfelipemartins/iris-generativa-natgenai), com marco histórico v2.5, é distinta da linha Iris GA Minimal; não combinar seus resultados.

## 2. Formulação científica herdada

No dia 21/11/2026 o pesquisador adotou, prospectivamente, a indistinguibilidade operacional como desfecho final pretendido, condicionada a fidelidade, novidade e plausibilidade. A formulação ainda aguardava validação acadêmica; a adoção do novo dataset e a orientação sobre anotações não equivalem à aprovação dessa pergunta de pesquisa. A pergunta histórica é: como desenvolver e aperfeiçoar um método evolutivo de geração tabular sintética capaz de produzir populações progressivamente mais difíceis de distinguir de dados reais, preservando esses requisitos e demonstrando o resultado em avaliação independente e reproduzível?

| Conceito | Significado operacional | O que não permite concluir |
|---|---|---|
| Fidelidade | Preservação das marginais, dependências e distribuição conjunta | Proximidade local não garante fidelidade global |
| Diversidade | Dispersão/cobertura da população; pode depender do contexto | Maior espalhamento não é necessariamente melhor |
| Novidade | Distância a reais e genealogia, com definição explícita | Nascimento novo não implica genótipo novo; não garante privacidade |
| Plausibilidade | Compatibilidade com restrições e relações justificadas | Limites observados não são leis universais |
| Indistinguibilidade | Dificuldade de discriminar real × sintético sob protocolo específico | BA próxima de 0,5 não comprova indistinguibilidade universal |
| Utilidade | Desempenho em tarefa externa em dados reais reservados | Não é sinônimo de fidelidade ou privacidade |

O método evolutivo é meio de pesquisa, não uma superioridade pressuposta. Preservar resultados favoráveis, desfavoráveis e inconclusivos. Não buscar apenas maximizar a falha de uma árvore de decisão.

## 3. Evolução do raciocínio científico

1. **Protótipo escalar:** o fitness F = 0,70D + 0,30P agregava diversidade local e plausibilidade por proximidade aos reais de desenvolvimento.
2. **E01:** associação negativa frequente dos objetivos (Spearman médio −0,3095 em G100; 29/30 sementes negativas). Evidência de compromisso no protocolo, não de conflito universal ou causalidade dos pesos.
3. **E02:** diagnóstico Pareto em populações já produzidas; 3.030 populações e média 7,23 não dominados em G100. Não era evolução NSGA-II.
4. **E03:** seleção multiobjetivo apresentou menor distância da BA ao acaso e melhor cobertura do que AG escalar nas condições avaliadas; orçamentos de avaliações e descendentes diferentes impedem isolar causalmente o algoritmo.
5. **E04:** 249 coincidências NSGA-II em 4.500 registros finais; 206 instâncias de G0 sobreviventes e 43 descendentes coincidentes. Uma ablação pós-evolução piorou o gap BA relativamente ao controle equiparado (+0,026297); não equivale a uma evolução sem cópias desde G0.
6. **E05:** ampliar as métricas de fidelidade para energia multivariada, Wasserstein, KS, correlações e cobertura. Embaralhamento independente das colunas demonstrou por que marginais sozinhas são insuficientes.
7. **E06:** perturbar toda G0 elevou descendentes novos não coincidentes (99,93% versus 94,47%), mas degradou energia 4D (1,029881 versus 0,428130). Renovação e fidelidade não são intercambiáveis.
8. **E07:** maximin tabular S1 aumentou dispersão em A, sem evidência de melhoria conjunta robusta; manteve-se A-S0 como referência histórica.
9. **E08:** GMM venceu em fidelidade multivariada no protocolo Iris; energia 0,151316 versus 0,428130 do NSGA-II original. Houve violações de limites empíricos no GMM não restrito; não houve comparação discriminativa equivalente nem de custos equiparados. Não ocultar essa evidência.

Números E04–E08 acima correspondem à série local Windows e à população completa, salvo indicação explícita; E01–E03 remetem aos protocolos históricos. Os detalhes e limites estão no [legado experimental](LEGADO_EXPERIMENTAL_IRIS_GA_MINIMAL.md).

## 4. Salvaguardas que devem sobreviver à migração

- Definir a unidade de análise e a população de referência antes da geração. Separar dados de ajuste, validação e avaliação final; ajustar transformações somente onde permitido. Não fazer seleção adaptativa com o holdout final.
- Usar populações completas como análise primária. O Top10 histórico avaliou apenas 15 sintéticos; seu gap ≈ 0,0431 não caracteriza a população de 150. No Top100, série CI Linux, gap ≈ 0,2895. Não unir séries Windows e Linux.
- Reportar BA bruta, gap |média(BA) − 0,5|, ROC-AUC, incerteza e qualidade gerativa conjuntamente. Repetições do discriminador de uma mesma população devem ser agregadas por semente evolutiva; gerações, indivíduos e repetições aninhadas não são execuções independentes.
- Pré-especificar hipóteses, contrastes, métricas primárias, regras de decisão, tamanhos, orçamentos e avaliadores. Comparar baselines sob condições comparáveis, com custo e restrições explícitos. Evitar mudança retrospectiva de critérios.
- Distinguir coincidência geométrica, cópia direta, descendente coincidente e privacidade. Para dados discretos, coincidência natural é possível; não aplicar mecanicamente o limiar contínuo Iris a códigos semânticos.

## 5. Transferência para dados de nódulos

A orientação expressa de Saulo é considerar diferentes anotações de um nódulo como amostras diferentes. Operacionalmente isso significa desagregar listas de maneira alinhada, sem consenso. A dependência anatômica e por paciente permanece. A representação mista (contínua, ordinal e nominal), a suspeita radiológica de malignidade e o desbalanceamento requerem novas decisões; não estão solucionados pela Iris. Propõe-se split agrupado por paciente, inicialmente preservar cinco escores e estabelecer a semântica de atributos antes dos operadores. A decisão sobre geração condicional, quais genes e uso de atributos geométricos está aberta.

A discrepância entre criatividade/OOD e fidelidade à população real merece formulação explícita: o artigo NatGenAI motiva exploração, mas gerar fora da distribuição não é automaticamente desejável para síntese de dados médicos. O resultado pretendido deve ser compatível com o propósito e com restrições do domínio.

## 6. Questões ainda abertas

- Qual contribuição científica será priorizada pelo orientador: indistinguibilidade, fidelidade sob restrições, geração condicional ou outra formulação?
- Quais tipos de atributos entrarão no primeiro experimento? O que constituirá novidade defensável em dados discretos?
- Qual método e critério de avaliação independente e qual estratégia de agrupamento/estratificação serão adotados?
- Qual comparação será viável com baselines estatísticos e neurais, e qual orçamento será justo?

## 7. Fontes primárias de transferência

- [README Iris GA Minimal](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/README.md) — trajetória, números, salvaguardas.
- [Problema e objetivos OE1–OE7](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/problema_e_objetivos_pesquisa.md) — formulação histórica e seu status.
- [Protocolo discriminativo](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/avaliacao_discriminativa_v04.md) — limites de inferência.
- [E05](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e05.md), [E06](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e06.md), [E07](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e07.md), [E08](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e08.md) — evidências auditadas em seus escopos.
- Índice local `REFERENCIAS_OFICIAIS_DO_PROJETO_ATUALIZADO.md`, revisão 21/11/2026 — governança de fontes. A auditoria desta minuta é documental, não reexecução dos experimentos.
