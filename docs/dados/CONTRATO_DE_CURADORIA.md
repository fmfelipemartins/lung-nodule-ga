# Contrato de curadoria — LNG-D001

**Revisão 0.1 (minuta tecnológica) · 05/12/2026 · G-B5-01/02**

## 1. Escopo

B5.1–B5.5: contrato, diagnóstico, reconciliação, preservação e validação artificial. Baseline autorizada `d9f51c12a37e02b2b21af1103ea7ed9af64efc19`. [Schema](schema.json), [dicionário](DICIONARIO_DE_DADOS.md), [proveniência](PROVENIENCIA_DO_DATASET.md), [ingestão](CONTRATO_DE_INGESTAO.md), [expansão](CONTRATO_DE_EXPANSAO.md), [roadmap](../governanca/ROADMAP_DO_PROJETO.md), [PP01–PP10](../governanca/POLITICA_PROTECAO_DADOS.md). DC002 mantém uma anotação por amostra e os vínculos de origem, sem pressupor independência estatística. B2/B3/B4 abertas; B5.6/B5.7 condicionadas. P001–P010 pendentes e DC006–DC015 propostas. Nenhum acesso real, imputação, correção, exclusão, EDA, split ou release.

## 2. Interface e política

`curate_records(expansion: ExpansionResult, schema: dict) -> CurationResult`. Recebe resultado integral de B4 e schema confiável correspondente; não abre arquivos, faz parsing, escreve saídas ou autoriza operações institucionais. Política fixa `preserve-only-v0.1`: preservar cardinalidade, os 19 campos, ordem, valores, tipos e localizadores; não deduplicar, corrigir, imputar, converter unidades ou acrescentar campos. Copiar cada vetor interno mutável e cada dicionário de amostra; tuplas de escalares e strings são imutáveis. Não modificar entrada durante operação; sem proteção contra mutação concorrente ou objetos Python hostis. O resultado congelado contém contêineres mutáveis; não alegar imutabilidade profunda.

AC01: código fora do domínio de referência, sinalizar; AC02: grupo >4, sinalizar; AC03: chave composta repetida entre registros, sinalizar; AC04: coincidência de valores entre anotações, preservar sem deduplicação (não criar busca adicional de coincidências); AC05: escalas de lobulação/espiculação desconhecidas, limitação; AC06: unidades e referencial não confirmados, limitação; AC07: alinhamento semântico não confirmado, limitação impeditiva da expansão real validada; AC08: inconsistência estrutural, interromper. Código 5 de Internal Structure está fora do domínio de referência; código 5 de Calcification é válido. Domínios não são diagnósticos clínicos. Não há novos códigos de aviso redundantes.

## 3. Validação defensiva e reconciliação

Verificar schema por validate_schema, colisões de localizadores, ExpansionResult integral e não vazio, campos exatos, strings opacas não brancas, tipos interpretados estritos e finitude, vetores lista/tupla de três componentes. Exigir grupos consecutivos 1..N e índices 0..n-1 em ordem; os quatro IDs devem ser constantes dentro de cada grupo. Não renumerar, ordenar ou normalizar entrada.

Recalcular ING-W001 por atributo categórico e posição, ING-W002 uma vez por registro com n>4, ING-W003 uma vez por registro cuja chave composta de quatro IDs já ocorreu em um registro anterior. A repetição natural dos IDs entre posições do mesmo registro não é W003. Primeiro registro da chave repetida não recebe W003, conforme B3. Conferir contagens do relatório de B4, versão declarada, tipos dos diagnósticos/localizadores, agregação dos códigos e multiplicidades. Comparar multiconjuntos de diagnósticos herdados e recalculados, sem exigir ordem de enumeração; preservar a ordem herdada no resultado. Divergência interrompe operação, sem substituição de evidência. Não comprova autenticidade criptográfica, alinhamento semântico ou verdade clínica; alterações coerentes de dados e relatório podem permanecer indetectáveis.

## 4. Relatório e unidades

CurationResult.records e CurationReport: schema_version, source_record_count, input_sample_count, preserved_sample_count, field_count, warning_counts, affected_source_records_by_code, affected_samples_by_code, affected_source_record_count, affected_sample_count, diagnostics, policy_version, diagnostics_reconciled, excluded_count, corrected_count, imputed_count, global_limitations, semantic_alignment_confirmed=false, geometry_units_confirmed=false. As três intervenções permanecem zero. Os dicionários de contagem são independentes da entrada; diagnósticos congelados e tuplas imutáveis podem ser reutilizados.

Contagens de ocorrências mantêm a unidade de B3. Impacto W001 conta posições distintas com um ou mais atributos sinalizados; W002/W003 contam todas as amostras dos respectivos registros sinalizados. Contagens por código incluem zero quando não há registros associados; warning_counts preserva o formato esparso de B3. Totais de afetados são uniões de registros/posições, não somas de categorias; não representam invalidade clínica ou exclusão. W003 afeta os registros posteriores sinalizados, não todos os membros da chave repetida. ING-W004–006 são limitações globais e não ocorrências por registro. Representações padrão omitem amostras e diagnósticos individuais; relatórios reais continuariam protegidos.

## 5. Invariantes, erros e limites

IC01–IC12: cardinalidade, 19 campos, valores/tipos, IDs/localizadores, ordem, ausência de deduplicação, ausência de correção/imputação, unidades de contagem, consistência dos diagnósticos, independência dos contêineres mutáveis, determinismo/ausência de efeitos colaterais e falha sem saída parcial.

| Código | Significado |
|---|---|
| CUR-E001 | Schema incompatível |
| CUR-E002 | Resultado de expansão inválido ou vazio |
| CUR-E003 | Campos incompatíveis |
| CUR-E004 | Localizadores, ordem ou agrupamentos inconsistentes |
| CUR-E005 | Valores ou tipos estruturalmente inválidos |
| CUR-E006 | Relatório de expansão inconsistente |
| CUR-E007 | Divergência entre diagnósticos herdados e recalculados |
| CUR-E008 | Limite computacional excedido |

Mensagens fixas sem IDs, valores, campos desconhecidos ou caminhos. Teto de 200.000 amostras antes de materializar a saída; limite adicional de ocorrências possíveis derivado dos 13 atributos e dois avisos por registro. Não cria outra classe de limites. Tempo e memória adicional O(M*K+W), K=13 fixo, W ocorrências, sob contrato válido e operações usuais de dicionário. Não é benchmark de memória nem garantia contra entradas arbitrárias. Sem dependências novas ou comparações quadráticas.

## 6. Validação artificial

FTB5-01: dois pacientes fictícios, quatro registros com 1,2,5,2 anotações; dez amostras. R2 tem um código 5 de estrutura interna; R3 tem cinco anotações; R4 repete chave de R3. Calcificação 5 é válida. Esperados: W001=1, W002=1, W003=1; três registros e oito posições associadas na união, dez preservadas; intervenções zero. Variações artificiais exercitam sobreposição de ocorrências, domínio, coincidências, chaves, tipos, divergências de relatório, limites e proteção. TB5-01–10: 50 comportamentos mínimos, complementados por parametrização; contagem coletada depende da CI. Testar fronteira operacional com teto temporariamente reduzido, não benchmark de 200 mil amostras. Regressão integral dos 244 casos anteriores em Ubuntu e Windows. CB5-01–18 sujeitos à auditoria/aceite; CB5-19/20 condicionados.

## 7. Intervenções futuras e governança

B5.6 depende de autorização protegida, validações aplicáveis de B2/B3/B4, P002, P010 e deliberações P003–P005. Não aplicar regras adaptativas com holdout reservado; separar regras fundamentadas na fonte das inferidas empiricamente. Eventuais manifestos de intervenção registrarão identificador, política, identidade de entrada/saída, localizador, atributo, operação, valores anterior/posterior, justificativa, autorização e commit; nenhuma instância ou motor de intervenção é implementado. B5.7 depende de auditoria e aceite. Somente três arquivos novos em G-B5-02; merge separado. PA01–PA08 postergadas; inventário aceito de 38 itens (8 administrativos, 10 tecnológicos condicionados, 10 pendências P, 10 propostas DC). Atualizações administrativas agrupadas.
