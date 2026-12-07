# Plano de implementação candidato — T3.2

**Lung Nodule GA · revisão 0.1-candidate · 07/12/2026 · MINUTA — não vigente**

Baseline PR #31 integrado: `2b9a32510ee28fd8d4115465b33eb7d6004ef50a`. T3.1: parecer tecnológico favorável condicionado, aceito pelo pesquisador. T3.2: planejamento autorizado, implementação/publicação não autorizadas nesta intervenção. Ver [contrato candidato](CONTRATO_T3_2_ADAPTADOR_TIPADO.md). PR #32 é candidato, não número reservado ou PR criado.

## 1. Escopo proposto

Adicionar somente os dois documentos candidatos, um módulo `lung_nodule_ga/integration.py` e um arquivo `tests/test_integration.py` (nomes propostos). Se surgir necessidade de alteração em código preexistente, interromper e justificar antes de ampliar o escopo. Sem nova dependência inicialmente; biblioteca padrão, pytest existente, Python 3.11 e comentários explicativos na mesma linha quando sintaticamente possível. Preservar workflow, lockfile, protocolos F1–F7, representação candidata, schema e contratos vigentes. Nenhuma CLI ou notebook para dados reais. Não atualizar roadmap oficial com novos IDs sem autorização; T3.x e CT3.2 são rótulos candidatos.

## 2. Sequência de execução, condicionada a aprovação

| Passo | Intervenção | Entrega / critério |
|---|---|---|
| T3.2a | Aprovar minutas, escopo, ordem e decisões provisórias | CT3.2-01; autorização específica para implementação e branch |
| T3.2b | Conferir baseline, criar branch dedicada candidata `feat/t3-2-adaptador-tipado` | Comparação limpa, sem alteração da main |
| T3.2c | Definir especificação e fronteira de treino | CT3.2-02/03 |
| T3.2d | Implementar projeção imutável, evidência separada e exceções | CT3.2-04/05/08 |
| T3.2e | Implementar transformação candidata separada | CT3.2-06 |
| T3.2f | Fixtures de integração e testes negativos | CT3.2-02–08 |
| T3.2g | Testes artificiais novos, regressão e CI do candidato | CT3.2-09, números observados, não projetados |
| T3.2h | Revisão tecnológica e parecer | CT3.2-10; eventual merge separado |

Usar fixtures inventadas com pacientes e nódulos fictícios, múltiplas anotações, valores repetidos, medidas fora de [-4,4], constantes, IQR zero sem coluna constante, categoria desconhecida e variações artificiais de partições. Gerar recibos via funções existentes apenas no harness de teste, não dentro do adaptador; escolher cotas que permitam três partições não vazias. Sem usar valores, distribuições ou tamanhos observados do dataset real para configurar fixtures. Incluir teste de dados externos fictícios que mudam a identidade do snapshot sem afetar o conteúdo da seleção de treino.

## 3. Matriz de testes candidatos

| Família | Casos a planejar | Resultado esperado | Critério |
|---|---|---|---|
| TI01 | Recibo válido; hashes, contagens, ordem e diagnósticos adulterados; troca de recibo | Válido aceita; inconsistências rejeitadas | 02 |
| TI02 | validation, holdout fictício, partição desconhecida, entrada integral; mock de chamadas proibidas | Falha antes de projetar/ajustar; sem origem integral | 02,08 |
| TI03 | R-GEO, R-SEM, R-MIX; ordem de chaves embaralhada; recorte inválido | 3/8/11 genes na ordem declarada; erro controlado | 03 |
| TI04 | Variações fictícias de IDs, centroide, malignidade; recibos reemitidos validamente | Genes e transformação iguais, evidência pode mudar | 03,07 |
| TI05 | Anotações repetidas e múltiplas, localizadores não consecutivos entre fontes | Cardinalidade, ordem, duplicatas e localizadores preservados | 04 |
| TI06 | bool, float nominal, string, NaN, infinito; valores contínuos grandes finitos; domínio desconhecido | Rejeição estrutural; preservação sem prontidão em exceções de domínio; sem limites A3 | 05 |
| TI07 | Quantis calculáveis manualmente; parâmetros congelados; inversa; formas incompatíveis, overflow | Round-trip tolerado; erro controlado | 06 |
| TI08 | Constantes, IQR zero não constante, R-SEM sem contínuos | Fallback explícito e máscara de degeneração; identidade | 06 |
| TI09 | Alterar somente validação ou reserva artificial, reemitir manifesto | Projeção/transformação iguais; vínculo global pode mudar | 07 |
| TI10 | Mutar entrada após retorno; tentar mutar saída; repr/erros; códigos e flags | Saída independente, sem exposição, limitações preservadas | 04,08 |
| TI11 | Consumidor artificial mínimo que recebe apenas genótipos/spec; prova de contrato | Interface suficiente para próximo PR; não executar motor incompatível nem alegar integração plena | 03,04 |
| TI12 | Executar suíte histórica completa e verificar diff dos arquivos preservados | Nenhuma regressão; contagem e evidências reais | 01,09,10 |

Os IDs TI01–TI12 são famílias de testes, não 12 casos individuais. Quantidade de casos, comandos finais e resultados serão registrados após implementação. TI11 foi restringida ao contrato de fronteira; integração efetiva de motores/baselines fica em T3.3–T3.5. Se resultado divergir, preservar falha e investigar sem relaxar teste para obter aprovação. Não afirmar equivalência numérica entre plataformas com base apenas em CI verde.

## 4. Dependências e etapas posteriores

- T3.3: R-GEO, domínio parametrizado, responsabilidade única da transformação, limite de referência e orçamento, baselines contínuos, avaliação separada; verificar sem truncamento automático. A3 atual exige 5–4096 linhas, três genes, [-4,4]; não contornar por clipping ou amostragem oportunista.
- T3.4: R-SEM/R-MIX, dimensões e domínios por gene, nominal sem magnitude, operadores discretos e contínuos, tratamento de categorias desconhecidas, distância e baselines; M5 atual constrói fixture interna e fixa 5 genes; preservar protocolos antigos.
- T3.5: integração ponta a ponta artificial, segurança informacional, custos com referências de tamanhos hipotéticos, reprodutibilidade e avaliação de regressão. Avaliar custos de ordenação de distâncias e memória antes de propor otimizações; não inferir desempenho real.
- T1/T2: validação acadêmica e ativação contratual, dez aceites B4–B8 permanecem abertos. T4: protocolo, partições congeladas e autorização. Nenhuma promoção científica ou acesso à reserva por conclusão tecnológica.

## 5. Decisões candidatas sujeitas ao pesquisador

1. Módulo único, sem refatorar os motores agora; referência bruta e evidência separadas.
2. Ordem de atributos conforme contrato; não torna a representação cientificamente definitiva.
3. Transformação mediana/IQR, fallback 1,0 e tolerância proposta para engenharia; futuro proprietário único da transformação.
4. Preservar exceção nominal na projeção de inspeção, bloquear prontidão artificial do recorte afetado até política explícita; não confundir com autorização real.
5. Não incorporar avaliação, permutações A+C, algoritmos de distância, novos operadores ou benchmarks a T3.2. Não definir domínio de emissão definitivo, margem de equivalência ou parâmetros experimentais.

## 6. Entrega, revisão e condições de parada

Após autorização, branch dedicada; verificar diff exclusivamente de quatro caminhos candidatos (ou alteração de escopo explicitamente autorizada), executar testes novos e regressão integral exclusivamente artificial, abrir PR, confirmar SHA exato em CI, auditar logs por plataforma, solicitar aceite e merge separados. Reconciliar GitHub, matriz, Drive, VS Code e referências do ChatGPT conforme aplicável; respeitar limite de anexos, não presumir sincronização automática. Registrar cada execução confirmada. Nenhuma nova evolução ou teste nesta elaboração. A matriz deverá registrar T3.1 como aceite tecnológico no Diário de pesquisa; não inserir T3.x em colunas validadas de ID oficial sem formalização. Não mexer nos contadores de experimentos ou aceites científicos.

Interromper se baseline mudar, escopo extrapolar, falhar contrato, aparecer entrada real, houver tentativa de acesso à reserva, recibo inconsistente ou saída sensível. Sem merge, release, ativação contratual de B4–B8, alteração de dados reais ou aprovação acadêmica implícita.
