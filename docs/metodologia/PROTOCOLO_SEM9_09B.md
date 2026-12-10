# Etapa 09B — Referência integral R-SEM9

Protocolo exploratório autorizado pelo pesquisador em 09/12/2026, sem aprovação acadêmica definitiva. A implementação e CI usam somente fixtures artificiais. A execução real, merge e release não estão autorizados por 09B.2.

- A: prefixo agrupado histórico, alvo 512 e teto 607; preservar relatório original. B: partição de treino integral, recibo nativo; não usar validação ou holdout no ajuste.
- Mesma representação, distância, métodos M01–M05, população 64, G20, crossover 0,9, mutação 1/9, k=5, split e sementes 101,203,307,409,503. Preservar VERSION e derivações. Mistura categórica inalterada. Cinco condições por seed, dois fluxos por condição. 
- Hipóteses exploratórias: fidelidade e separabilidade podem melhorar com referência ampliada; novidade e cobertura podem mudar; efeitos podem diferir por método; o compromisso desfavorável do NSGA-II pode persistir. Nenhum resultado favorável é condição de aceite.
- Comparação interna descritiva pareada por seed: energia V contra o mesmo V2, BA/AUC brutas e gaps absolutos ao acaso, métricas externas marginais e de dependência, diversidade interna. Métricas relativas a R próprio não são comparações em referência comum. Preservar falhas de controles e todas as seeds. Eventual replay de A para novidade perante treino integral é complementar, não obrigatório.
- Teto lógico de qualidade 25 milhões explicitamente no modo integral; padrão 10 milhões preservado. Fitness e demais limites inalterados. Termo interno de R na energia V calculado uma vez por execução integral, usando os mesmos pares ordenados e multiplicidades; contagem efetiva por avaliação e custo único separados. Nenhuma aproximação.
- Notebook demonstrativo mantém a estrutura existente e mostra somente a execução selecionada; B será o demonstrativo real principal, A permanece referência interna. Nenhuma comparação A × B no notebook. Artefatos reais permanecem sob custódia local.
- Antes do piloto real: CI artificial aprovada e autorização específica. Confirmar preflight, identidade do split, referência integral, papéis de validação e domínios. Relatórios e notebook originais não são sobrescritos. Avaliação pós-geração não realimenta fitness.

## Registro posterior de execução (10/12/2026)

A autorização específica da execução real foi concedida posteriormente pelo pesquisador na 09B.3; o piloto integral e a leitura comparativa foram concluídos no escopo local reportado. O protocolo acima é preservado como pré-especificação, não reescrito à luz dos resultados. O [registro operacional de consolidação](../governanca/REGISTRO_CONSOLIDACAO_SEM9_09B.md) documenta o estado e as limitações; resultados científicos e notebook executado permanecem locais. Sem autorização implícita de divulgação, merge, release ou holdout.
