# Contrato técnico candidato — T3.2: adaptador tipado

**Lung Nodule GA · PPGCC/IFCE · revisão 0.1-candidate · 07/12/2026**  
**Estado:** MINUTA — não vigente; implementação não autorizada por este documento.  
**Baseline:** PR #31, commit `2b9a32510ee28fd8d4115465b33eb7d6004ef50a`, árvore `79f96fb053d125b6b67269c9fb37e94af4b123b7`.  
**Origem:** parecer T3.1 aceito expressamente pelo pesquisador em conversa; autorização de planejamento T3.2. PR #32 é identificação candidata, não PR aberto.

## 1. Objetivo e limites

Construir uma fronteira tipada, pequena e testável entre a seleção já validada pela Fundação e os futuros geradores. O adaptador transforma uma seleção em referência de genes e evidência separada de proveniência; não seleciona pacientes, não reabre o CSV, não executa evolução e não avalia qualidade científica. T3.2 deverá ser implementada e testada exclusivamente com fixtures inventadas em memória ou arquivos temporários de teste, sem distribuição, escala ou parâmetros derivados do dataset clínico. A origem artificial é uma condição operacional do ambiente de teste, não uma propriedade inferível do tipo ou do hash de uma partição.

Preservar módulos, interfaces, configurações e protocolos históricos; não alterar `schema.json`, `representacao_candidata.json`, flags semânticas, estados acadêmicos ou autorização real. O novo módulo não deve ser conectado a uma CLI/notebook de dados reais. T3.3–T3.5 serão intervenções separadas. PP01–PP10 e DC013 preservadas. Nenhuma autorização de acesso, processamento real, publicação de dados ou holdout decorre do contrato.

## 2. Fronteira existente e requisitos de entrada

| Objeto | Uso |
|---|---|
| `PartitionView` | Receber somente a seleção de treino previamente preparada em custódia. |
| `PartitionReceipt` | Vincular a seleção a schema, snapshot, manifesto, conteúdo ordenado e diagnósticos. |
| `schema` | Contrato estrutural canônico; fornecido por chamada, sem leitura interna de arquivos. |
| representação candidata | Validar pelo contrato `eda.validate_representation`; selecionar um recorte explícito. |

`split.validate_partition(view, receipt, schema)` verifica consistência local, não autenticação. Recibo confiável deve vir de custódia controlada, não do mesmo agente não confiável que entrega a seleção. `PartitionView.access_control_enforced` permanece `False`. O adaptador rejeitará tipos inesperados e qualquer `partition` diferente de `train` antes de inspecionar registros ou calcular estatísticas, inclusive se o recibo corresponder. Não chamará `select_partition`, `prepare_partition`, `validate_split`, `load_records`, `describe_records` ou métodos que exigem origem integral. Não materializará validação ou reserva. A futura avaliação terá interface própria.

## 3. Representações candidatas e ordem explícita

| Ordem R-MIX | Campo canônico | Natureza | Domínio documental / situação |
|---:|---|---|---|
| 1 | Nodule Diameter | continuous | finito; unidade CSV não confirmada |
| 2 | Nodule Surface Area | continuous | finito; unidade CSV não confirmada |
| 3 | Nodule Volume | continuous | finito; unidade CSV não confirmada |
| 4 | Nodule Subtlety | ordinal | 1–5 |
| 5 | Nodule Sphericity | ordinal | 1–5 |
| 6 | Nodule Margin | ordinal | 1–5 |
| 7 | Nodule Lobulation | ordinal | 1–5 |
| 8 | Nodule Spiculation | ordinal | 1–5 |
| 9 | Nodule Texture | ordinal | 1–5 |
| 10 | Nodule Internal Structure | nominal | 1–4; código 5 desconhecido preservado na fonte |
| 11 | Nodule Calcification | nominal | 1–6 |

R-GEO = posições 1–3; R-SEM = 4–11; R-MIX = 1–11. Ordem proposta fixa e independente da ordem de chaves JSON ou dicionário. Não promover representação definitiva. Preservar exatamente uma linha projetada por posição original, inclusive duplicatas; não pressupor independência. Peso uniforme por posição é escolha de trabalho do pesquisador, não validação acadêmica. A projeção não é consenso nem reparação semântica. Excluir do genótipo Patient ID, Study UID, Series UID, Nodule ID, `source_record_number`, `annotation_index`, Nodule Centroid e Nodule Malignancy. Metadados permanecem apenas na evidência protegida de vínculo; suspeita radiológica não é diagnóstico.

### 3.1. Domínios e exceções

Distinguir tipo estrutural, domínio documental, valores observados e domínio de emissão futuramente aprovado. Inteiros ordinais/nominais estritos, sem coerção booleana, string ou float; medidas reais finitas, sem bool, sem arredondamento, clipping, imputação, filtro de outliers ou conversão de unidades. Preservar valores contínuos originais no vetor bruto; não impor [-4,4] ou limites clínicos. Os códigos nominais são inteiros opacos; nenhuma distância aritmética nominal.

Para T3.2, ocorrência fora do domínio documental em atributo projetado (incluindo Internal Structure=5) deve ser preservada na referência bruta de inspeção com diagnóstico e estado não habilitado para consumo gerativo, sem exclusão de linha ou alteração do original. Um erro estrutural interrompe toda a operação sem resultado parcial; uma exceção de domínio conhecida não é erro de parsing. Não emitir matriz gerativa pronta quando houver domínio não deliberado. A referência bruta de inspeção não deve ser exposta ao motor. O código 5 em campo não projetado não invalida automaticamente R-GEO; manter diagnóstico e limitação no vínculo protegido. A futura decisão de emissão é externa a T3.2. Mesmo quando todos os códigos observados pertencem ao domínio documental, o resultado é apenas referência artificial preparada, não autorização real ou aprovação de plausibilidade.

## 4. Interface proposta (nomes não implementados)

Um único módulo candidato `lung_nodule_ga/integration.py`. Preferir dataclasses congeladas, tuplas imutáveis e type hints; `repr=False` em objetos com valores, localizadores ou hashes protegidos. Nomes e assinaturas abaixo são propostas, não código existente:

| Objeto | Responsabilidade |
|---|---|
| `GeneSpec` | Nome, natureza, domínio de referência, regra de validação; domínio de emissão não presumido. |
| `RepresentationSpec` | Identificador R-GEO/R-SEM/R-MIX, versão e sequência ordenada de GeneSpec. |
| `TrainingReference` | Tuplas brutas projetadas e especificação; estado de prontidão artificial explícito. Sem identificadores e sem `PartitionView` integral. |
| `ReferenceEvidence` | Metadados de vinculação: partição, versão, hashes do recibo, mapa índice de referência → localizador (source_record_number, annotation_index) em custódia; flags e diagnósticos; separado de genes. |
| `ContinuousTransform` | Parâmetros ajustados exclusivamente à referência de treino; somente posições contínuas. |
| `prepare_reference(view, receipt, schema, representation, recorte)` | Validar seleção e contrato, copiar valores e devolver referência bruta e evidência separada. |
| `fit_transform(reference)` | Ajustar transformação candidata sobre referência artificial válida; não recebe origem, validação ou holdout. |
| `transform` / `inverse` | Aplicar parâmetros congelados e verificar formas, tipos, finitude e reversibilidade. |

Não confundir `TrainingReference` com uma matriz já escalonada, nem usar flags autoatribuídas como prova de autorização. A evidência não faz parte da entrada do núcleo evolutivo. A genealogia futura poderá referenciar índice interno de G0, resolvido somente em custódia. Nada persiste automaticamente. Não serializar objetos completos com `asdict` em logs. Não publicar hashes de dados reais ou localizadores. Erros com códigos fixos e mensagens sem valores, identificadores, caminhos ou exceções encadeadas que divulguem conteúdo. Não retornar resultados parciais em caso de falha estrutural.

## 5. Transformação candidata para testes de engenharia

Para contínuos, usar mediana e IQR (quantil linear tipo 7), fallback 1,0 quando IQR = 0; registrar o indicador de degeneração. Transformação z=(x-mediana)/largura e inversa x=z*largura+mediana. Validar finitude dos parâmetros e resultados, largura positiva, dimensões e tolerância de round-trip proposta de `rel_tol=1e-12, abs_tol=1e-12` em casos artificiais representáveis; rejeitar overflow/entradas incompatíveis de forma controlada. Não ajustar sobre validação ou holdout. Ordinais e nominais permanecem inteiros intactos nessa camada; R-SEM não ajusta escala contínua (identidade explícita). One-hot, pesos, distâncias e tratamento de categorias raras serão escolhas separadas, não ajuste implícito. Não supor que diferenças ordinais representam intervalos clínicos equivalentes.

O proprietário da transformação deverá ser único no fluxo futuro. T3.2 entrega genótipos brutos e transformação candidata separada, não chama `evolve()`, que já ajusta sua própria `Scale`. T3.3 deverá escolher e testar contrato de transformação única, sem reaplicar ajuste ou escala; os resultados históricos de A3 não são alterados. Não afirmar que limites ou tolerâncias aqui escolhidos constituem parâmetros científicos aprovados.

## 6. Proteção de escopo e imutabilidade

- Não aceitar paths, CSV, `CurationResult` integral ou `SplitResult` integral como entrada. Não fazer I/O, chamada de rede ou materialização de partições dentro do adaptador.
- Validação do par view/receipt antes de projeção; snapshot, schema e manifesto identificados; hashes não são assinaturas ou controle de acesso. Cópia imutável de genes e localizadores para evitar aliasing; conferir ausência de mutação da origem e rejeitar inconsistência de contagens/ordem.
- Não usar hashes globais, diagnósticos externos, identificadores, número de pacientes ou malignidade para ajustar escala, selecionar genes ou definir RNG. Mudanças artificiais fora do treino podem alterar o vínculo global, mas não devem alterar projeção e parâmetros de treino.
- Preservar `semantic_alignment_confirmed=false`, `geometry_units_confirmed=false`, não afirmar independência. Não implementar permutações A+C neste PR; planejar identidade de cenário e mapeamento por registro lógico posteriormente. O manifesto original vincula o snapshot original; cenários derivados exigirão evidência própria, preservando atribuições, não falsificar recibo original.
- Não modificar critérios B4–B8 nem o estado `real_data_authorized=false`; verificação de escopo externo permanece obrigatória. Em caso de dúvida material, interromper operação real. T3.2 não dá permissão para realizá-la.

## 7. Critérios candidatos de aceite T3.2 (CT3.2)

| ID | Condição verificável |
|---|---|
| CT3.2-01 | Escopo e diff limitados ao novo adaptador, testes artificiais e documentação autorizada; código histórico e fixtures F1–F7 intactos. |
| CT3.2-02 | `PartitionView`/`PartitionReceipt` validados; rejeição precoce de validação, holdout, partição desconhecida e tipos integrais; ausência de I/O. |
| CT3.2-03 | Três recortes com 3/8/11 genes e ordem explícita, tipos corretos, oito campos excluídos; sem seleção implícita de recorte. |
| CT3.2-04 | Valores e cardinalidades preservados, duplicatas mantidas, cópia independente e mapa índice-localizador fora do genótipo. |
| CT3.2-05 | Exceções de domínio explícitas, sem descarte ou coerção; ocorrência desconhecida não habilita gerador; erros estruturais controlados. |
| CT3.2-06 | Transformação contínua treinada apenas em referência de treino artificial, inversa, IQR zero, constantes, limites numéricos e R-SEM identidade testados. |
| CT3.2-07 | Invariância da projeção e parâmetros a mudanças em campos excluídos e a dados artificiais externos ao treino, respeitadas validação/diagnósticos; hashes globais podem mudar. |
| CT3.2-08 | Erros, repr e saída padrão não expõem valores/localizadores/hashes; flags e limitações preservadas; sem alegação de autorização/autenticação. |
| CT3.2-09 | Testes novos e regressão integral da suíte histórica aprovados em Windows e Ubuntu no SHA candidato; relatório real de quantidades, tempos, falhas e divergências. |
| CT3.2-10 | Revisão do contrato e do diff, aceite expresso do pesquisador no escopo artificial; eventual merge e reconciliação mediante autorização própria. |

Critérios novos exclusivos de engenharia, não substituem CB4-19/20 a CB8-19/20 nem constituem aceite científico. Integração real com motores e baselines, benchmarks e generalização do NSGA-II não são critérios de T3.2; seguem T3.3–T3.5. Não marcar testes como aprovados antes da execução.

## 8. Fontes canônicas auditadas

Baseline fixa `2b9a32510ee28fd8d4115465b33eb7d6004ef50a`:
- [split.py](../../lung_nodule_ga/split.py), linhas 105–112, 303–317 e 379–412; blob `2b8f35bcd7bff1bf252400ad4dea9bfac6606015`.
- [eda.py](../../lung_nodule_ga/eda.py), linhas 233–258; blob `ff483ecd47e104be38646603d67deb75d24b56d2`.
- [evolution.py](../../lung_nodule_ga/evolution.py), linhas 25–96, 227–272; blob `83f95ea7282b83fd70e64cbe112f2e210b2fa2ef`.
- [artificial_mixed.py](../../lung_nodule_ga/artificial_mixed.py), linhas 12–106; blob `4e2fca6e8245fc09ad2c6929fc0279c7ec2b6332`.
- [representação candidata](../dados/representacao_candidata.json), blob `40afb9be5d82fcfc81f5655e0c629ec70ce907f3`; [schema](../dados/schema.json).
- [Plano de transição](PLANO_TRANSICAO_DADOS_REAIS.md), blob `147de0f05adff232ca46f4b4caf012745e11f93e`; [adendo contratual](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md), blob `3d00db0b3cf59166fb613a32a7aac2ccbbe5024`.
- [Testes da Fundação](../../tests/test_foundation.py), em particular isolamento linhas 237–263; [testes do motor](../../tests/test_evolution.py), [testes mistos](../../tests/test_artificial_mixed.py).

Todas as referências relativas se destinam à futura posição canônica do documento. Nenhum arquivo existente foi alterado nesta minuta.
