# Contrato de expansão — LNG-D001

**Revisão 0.1 (minuta tecnológica) · 05/12/2026 · G-B4-01/02**

## 1. Escopo e dependências

B4.1–B4.5: contrato, transformação posicional, rastreabilidade, controles estruturais e validação artificial. Base autorizada: `f049c5a4b2cc708c74a5e4403ce2b3cfe4247359`. [Schema](schema.json), [contrato de ingestão](CONTRATO_DE_INGESTAO.md), [proveniência](PROVENIENCIA_DO_DATASET.md), [roadmap](../governanca/ROADMAP_DO_PROJETO.md) e [PP01–PP10](../governanca/POLITICA_PROTECAO_DADOS.md). DC002 determina uma anotação por amostra, sem consenso. Não implica nódulos anatômicos distintos nem independência estatística. B2 e B3 permanecem abertas; B4.6/B4.7 condicionadas. Nenhum acesso real, curadoria, EDA, split, release ou decisão de genes.

## 2. Interface

`expand_records(ingestion: IngestionResult, schema: dict, limits: ExpansionLimits | None = None) -> ExpansionResult`. Entrada é o objeto integral de B3, com 18 campos por registro (4 identificadores, 13 listas, source_record_number) e IngestionReport; o chamador fornece o schema confiável correspondente. O módulo opera somente em memória, sem descoberta, I/O, parsing textual, escrita ou autorização institucional embutida. A versão declarada não prova identidade exata da configuração ou dos bytes de origem. A entrada e o schema não devem ser alterados concorrentemente durante a operação; não há sincronização, sandbox ou garantia contra objetos Python hostis.

## 3. Transformação e rastreabilidade

Para cada registro em ordem lógica 1..N, com n >= 1 posições comuns às 13 listas, criar exatamente n amostras na ordem 0..n-1. Cada amostra preserva os quatro identificadores opacos, os 13 valores interpretados na mesma posição, source_record_number (base 1) e annotation_index (base 0). Total de 19 campos lógicos; não são genes. Centroide mantém lista ou tupla de três componentes, sem conversão de unidade. Copiar cada lista interna para não compartilhar contêineres mutáveis entre entrada e saída ou amostras. Escalares e tuplas de escalares são imutáveis. Não deduplicar nem agregar. Não inferir radiologista. Chave técnica (source_record_number, annotation_index) é única nesta ingestão; entre execuções requer identidade da entrada e da execução. Chave candidata de agrupamento: quatro identificadores; preservá-la mesmo quando repetida. Paciente é agrupador para futura deliberação DC008.

IE01–IE12: uma amostra por posição; simultaneidade; cardinalidade soma dos comprimentos; preservar quatro IDs; preservar número lógico; índice base zero; preservar ordem; preservar tipos/valores; preservar coincidências; preservar anomalias; não modificar nem compartilhar contêineres mutáveis; falhar sem saída parcial. Reagrupar por posição lógica e ordenar pelo índice recupera as listas interpretadas, não a grafia textual ou os bytes originais.

## 4. Preflight e limites

Reutilizar validate_schema, rejeitar colisões com ambos os localizadores. Exigir IngestionResult integral, registros não vazios, campos exatos, IDs strings não brancas, números lógicos consecutivos, listas externas não vazias de comprimentos iguais, tipos interpretados (inteiros estritos para códigos, inteiros/floats finitos para medidas e componentes, lista/tupla interna de comprimento três para centroide). Não revalidar domínios como filtro. Conferir versão, contagens, flags, limitações e consistência estrutural das sinalizações do relatório; não recalcular sua verdade semântica ou todas as ocorrências. O objeto congelado de B3 contém contêineres mutáveis: a validação defensiva não autentica alterações estruturalmente válidas.

ExpansionLimits.max_expanded_records: inteiro estrito, padrão 100.000, teto 200.000, mínimo 1. Validar total antes de materializar amostras; rejeitar integralmente excesso. Limite operacional candidato, não científico nem benchmark de memória. Sem teto de quatro anotações, truncamento, novas dependências ou paralelismo. Tempo O(N + M*K + W), memória adicional O(N + M*K + W), K=13 fixo, M total de anotações, W número de diagnósticos; relatório reutiliza tupla imutável e copia contagens. Pré-validação e transformação são lineares no volume válido; não é garantia de recursos para objetos arbitrários.

## 5. Relatório e erros

ExpansionResult.records e ExpansionReport (schema_version, source_record_count, expanded_record_count, field_count, warning_counts, diagnostics, global_limitations, semantic_alignment_confirmed=false, geometry_units_confirmed=false). O repr omite registros e localizadores de diagnósticos; relatórios e dados reais continuam sob custódia restrita. Frozen não torna listas/dicionários imutáveis. ING-W001–003 permanecem por ocorrência original, sem multiplicação; ING-W004–006 permanecem limitações globais. Nenhuma autenticação real nem promoção de P002.

| Código | Significado |
|---|---|
| EXP-E001 | Contrato de expansão ou schema incompatível |
| EXP-E002 | Resultado de ingestão ausente ou inválido |
| EXP-E003 | Campos do registro incompatíveis |
| EXP-E004 | Localizador inválido, duplicado ou fora de ordem |
| EXP-E005 | Listas vazias ou comprimentos incompatíveis |
| EXP-E006 | Tipo ou representação incompatível |
| EXP-E007 | Relatório de ingestão inconsistente |
| EXP-E008 | Limite inválido ou excedido |

Mensagens fixas e posição lógica interna quando pertinente; sem identificadores, valores ou caminhos. Não retornar resultados parciais.

## 6. Validação artificial

FTB4-01: três registros fictícios de dois pacientes, comprimentos 1, 2, 5, oito amostras. Valores distintos por atributo e posição, sem derivação clínica. Variantes para coincidências, anomalias, chaves repetidas, vetores alternativos, entradas alteradas, relatórios incompatíveis e limites. Testes TB4-01–10: cardinalidade (4), posição (5), rastreabilidade (5), tipos (4), sinais (5), estrutura inválida (6 mínimos), relatório (4 mínimos), limites (4 mínimos), preservação (5), integração/sigilo (4 mínimos). 46 comportamentos mínimos, complementados por parametrização. O número coletado e resultados dependem da CI. Não declarar cobertura ou sucesso antes da evidência. Regressão integral dos 172 testes anteriores nas duas plataformas.

CB4-01–18: contrato, compatibilidade B2/B3, posição, cardinalidade, IDs, rastreabilidade, tipos, centroide, coincidências, sinais, independência de contêineres, determinismo/reversibilidade, erros, limites, integração artificial, regressão e proteção. Aceite condicionado à auditoria do candidato. CB4-19/20: validação real e encerramento permanecem pendentes. B4.6 exige identidade, condições de uso/custódia, validação protegida de ingestão e confirmação semântica P002; B4.7 depende de aceite. P001–P010 e DC006–DC015 mantêm seus estados. As 6.789 anotações históricas são expectativa condicional, não constante da implementação.

## 7. Governança

Somente três novos arquivos no candidato G-B4-02, sem mudanças em B2/B3, workflow, dependências ou main; sem merge nesta intervenção. PA01–PA07 permanecem postergadas; B2.3A/B/C, B2.7, B3.6/B3.7, B4.6/B4.7 condicionadas. Inventário cumulativo de 35 itens aprovado (7 administrativos, 8 tecnológicos condicionados, 10 pendências e 10 propostas DC; não são bloqueios independentes). Atualizações administrativas agrupadas em marco posterior.

## Adendo candidato 0.2 — revisão de aceite B4 após P002/P010

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

**Vigência condicionada:** o texto abaixo é uma proposta de substituição explícita dos requisitos de aceite indicados, não dos controles estruturais, interfaces ou testes históricos. Somente passa a reger aceites após ratificação acadêmica pertinente (em especial A+C), revisão contratual aprovada e formalização explícita autorizada; merge documental isolado não satisfaz essa condição. Até então vale o contrato anterior. Preservar IDs, CB-01–18, testes, estados e evidências históricas. Para qualquer operação, verificar custódia, escopo autorizado e obrigações aplicáveis; P010 não é mais um requisito interno autônomo candidato, sem dispensar exigências externas. Nenhuma autorização de execução real decorre desta revisão.

### CB4-19 / B4.6 — redação candidata

Validar identidade da entrada e custódia/escopo autorizado, reaproveitando a ingestão protegida B2/B3 quando pertinente; confirmar cardinalidade, integridade estrutural, ordem, tipos, valores, localizadores e reversibilidade das listas interpretadas. Exigir ratificação acadêmica da referência posicional A+C no recorte (inclusive geometria), sem declarar correspondência clínica, manter `semantic_alignment_confirmed=false` e plano de sensibilidade pré-especificado para a investigação pertinente. Não exigir comprovação impossível da correspondência como condição deste recorte, nem tratar a hipótese como prova. Reutilizar CF05 somente após auditoria de adequação. Se a hipótese for rejeitada, redesenhar contrato/recorte antes de avançar.

### CB4-20 / B4.7 — redação candidata

Auditar CB4-19 no escopo ratificado e obter aceite explícito; revisão textual, CI ou aceite do pesquisador da hipótese não satisfazem este critério por si.

O índice `annotation_index` continua localizador base zero da posição original; `source_record_number` identifica o registro lógico. Não usar índice como ID de médico. Nenhum campo, flag ou comportamento de `expand_records` é alterado. Cenários de sensibilidade são visões derivadas versionadas, não modificações do resultado canônico de expansão.

Ver [adendo transversal](ADENDO_CONTRATUAL_TRANSICAO_REAL.md) para dependências, critérios e regra de ativação. Estado formal inalterado: 5/7 do bloco, ambos os critérios acima permanecem abertos.
