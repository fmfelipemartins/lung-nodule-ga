# Contrato de segregação — LNG-D001

**Adendo de delimitação — 12/12/2026.** Conforme [DC016](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), as referências históricas à Iris e aos identificadores TR documentam exclusivamente a origem de escolhas de engenharia, não fundamentação científica, validação metodológica ou evidência do mestrado. O corpo original deste documento é preservado como registro de sua data. Métodos e condições próprias do Lung Nodule GA requerem fundamentação independente na literatura pertinente e evidências do domínio. Nenhum parâmetro, protocolo, condição experimental, critério de aceite ou resultado é alterado por este adendo; não há autorização de reexecução, acesso ao holdout ou divulgação.

**Revisão 0.1 (minuta tecnológica) · 05/12/2026 · G-B7-01/02**

## 1. Escopo

Baseline autorizada: `aec6f416615d60b3bfffda68bd63ac9a56236ed7`, 41 arquivos e 379 casos distintos. B7.1–B7.5 exclusivamente artificiais; B7.6/B7.7 condicionadas. DC002: cada anotação é amostra; dependência preservada. DC008 (paciente como unidade de segregação) e DC007–DC009/DC014 permanecem propostas; P006/P007 abertas. Ver [schema](schema.json), [curadoria](CONTRATO_DE_CURADORIA.md), [EDA](CONTRATO_EDA_REPRESENTACAO.md), [roadmap](../governanca/ROADMAP_DO_PROJETO.md), [proteção](../governanca/POLITICA_PROTECAO_DADOS.md) e transferência TR05/08/11/12/25/38. Sem acesso real, ajuste de transformações, treinamento, motor, proporções científicas, alteração B2–B6, merge ou release.

## 2. Interfaces e configuração

- split_records(curation: CurationResult, schema: dict, config: SplitConfig) -> SplitResult.
- validate_split(curation: CurationResult, schema: dict, result: SplitResult) -> None.
- select_partition(curation: CurationResult, result: SplitResult, schema: dict, partition: str) -> PartitionView.

Operações em memória, sem I/O. CurationResult integral não vazio, schema B2 confiável, quatro identificadores canônicos, malignidade ordinal 1–5 sem papel gerativo definido ou diagnóstico clínico. Reconstituir ExpansionReport e chamar interface pública de B5 para recalcular estrutura, diagnósticos e impactos; comparar relatório integral com tipos estritos. Sem uso de EDAReport nem chamadas privadas de B6. Não autentica origem, verdade semântica ou autorização. Não é proteção contra objetos Python hostis ou mutação concorrente.

SplitConfig exige seed inteira de 0 a 2^64−1 e três pesos inteiros positivos (1 a 1.000.000), ordem train/validation/holdout; bool não é inteiro aceito. strategy=SG01-sha256-v0.1, group_by=Patient ID, config_version=0.1-candidate. max_samples inteiro 1..200.000, padrão 200.000; rejeição integral do excesso antes de copiar. Limites técnicos candidatos, sem interpretação científica, sem benchmark. Exemplo [configuração artificial](configuracao_split_artificial.json): seed 123, pesos 2:1:1, não recomendação científica. A conversão da lista JSON em tupla Python é explícita no teste, não coerção da interface. Sem seed ou proporções padrão.

## 3. SG01 — cotas e atribuições

Pacientes são agrupados por igualdade exata de Patient ID, sem normalizar espaços, caixa ou Unicode. Identidades reais ainda exigem confirmação. Seja G o número de pacientes distintos, w_i os pesos positivos e W sua soma. Para cada partição, calcular divmod(G*w_i, W), atribuir o quociente e distribuir os grupos restantes por resto decrescente; empates seguem train, validation, holdout. Se qualquer cota ficar zero, rejeitar, sem ajustar pesos ou seed. Cotas são de pacientes, não de registros/anotações. Não divide pacientes; não garante balanceamento de malignidade ou de anotações.

Ordenar pacientes pela tupla (SHA-256 da codificação canônica de ("lung-nodule-ga:SG01:v0.1", seed, Patient ID), Patient ID). Desempate por ordem lexicográfica de pontos de código Python. Atribuir fatias consecutivas dessa ordem conforme cotas, propagar por registro lógico. Hash é mecanismo determinístico, não anonimização. Não usa atributos, tamanho dos grupos, EDA ou seleção de seed por resultado. SG02 (tamanho dos grupos), SG03 (estratificação agrupada), SG04 (otimização) permanecem não implementadas; nenhum balanceamento adaptativo.

## 4. Manifesto e identidade

SplitManifest: manifest_version, dataset_id e schema_version declarados, schema_sha256, snapshot_sha256, policy_version, config, patient_quotas, assignments (mapa source_record_number original -> partição), global_limitations, flags de confirmação falsas. SplitResult reúne manifesto e SplitReport, que contém contagens totais, resumos por partição, contagens de interseções por pares e complete_coverage. Manifesto não é manifesto de proveniência B2 nem hash do CSV bruto.

Codificação canônica v0.1: objeto tipado em arrays JSON. None=["null"]; bool=["bool", valor]; int=["int", hex(valor)] com sinal/prefixo Python; float=["float", float.hex()] distingue precisão binária e zero negativo; str=["str", bytes UTF-8 com surrogatepass em hexadecimal minúsculo] preserva pontos de código; list/tuple=[nome do tipo, sequência de objetos tipados]; dict=["dict", pares de chave/valor tipados, ordenados pela serialização ASCII da chave tipada]. JSON ensure_ascii=True, separators=(",",":"), allow_nan=False; bytes ASCII. Schema: SHA-256 da codificação canônica do objeto inteiro. Snapshot: SHA-256 do prefixo ASCII lung-nodule-ga:snapshot:v0.1 seguido de LF, depois cada registro canônico em ordem original seguido de LF. Campos de cada mapa são ordenados canonicamente, mas ordem de registros e vetores é preservada. Hash do manifesto para PartitionView: SHA-256 da codificação de dataclasses.asdict(manifest). Nenhum hash de identificador individual ou chave de ordenação sai da função. Impressões e atribuições são protegidas.

validate_split recalcula resultado completo a partir da entrada e configuração declarada; compara tipos, valores e estruturas, não confia em flags ou contagens recebidas. Detecta divergência de snapshot, schema, atribuição, cotas, relatório e flags; não verifica assinatura, autorização ou aprovação da configuração. Alterações coerentes de entrada/configuração e manifesto recomputado podem passar: custódia, congelamento externo e comparação com evidência aprovada continuam necessários. Frozen impede reatribuição, não torna mapas/listas profundamente imutáveis. Sem persistência automática.

## 5. Distribuições e invariantes

IS01–IS12: atribuição única; pacientes disjuntos; registros indivisos; cobertura de localizadores sem perdas/duplicações; tipos, valores, IDs e índices preservados; ordem relativa; determinismo; partições não vazias; rastreabilidade; integridade; erros sem dados. Auditar interseções de pacientes, registros e pares (source_record_number, annotation_index) para os três pares de partições. União deve coincidir com a origem. Nenhuma deduplicação por valor. Repetição de chave de origem não comprova identidade anatômica.

Por partição: pacientes, registros e anotações, frações em relação aos totais da respectiva unidade. Frequências de malignidade por anotação para 1..5, com zeros para níveis ausentes, e todos os códigos observados fora do domínio; proporções denominadas pelo total de anotações da partição. Contagem de pacientes por código inclui inválidos; categorias não mutuamente exclusivas porque um paciente pode ter várias anotações. Reportar níveis ausentes e códigos fora do domínio sem corrigir/excluir. Não é diagnóstico clínico, estratificação ou inferência estatística.

## 6. Seleção e proteção do holdout

PartitionView preserva ordem, localizadores, valores e tipos, copiando dicionários e listas internas; vincula snapshot, schema e manifesto por impressões. Não é CurationResult integral. B5 exige localizadores consecutivos 1..N; B6 revalida B5. Não passar diretamente uma partição a describe_records nem reconstruir relatório global artificialmente; sem renumerar. Teste demonstra rejeição pelo contrato atual. Compatibilização futura exige autorização, depende de B6.6/B7.6. Nenhum arquivo B2–B6 é alterado.

A exploração global histórica já ocorreu; não alegar holdout externo ou historicamente intocado. Antes de EDA real adaptativa: autorizações e curadoria protegida fundamentada na fonte (P001/P002/P010), deliberar P006/P007, política de grupos/proporções/seed/acesso, congelar a atribuição em custódia, disponibilizar somente partições autorizadas para desenvolvimento, compatibilizar EDA. Ajuste de geradores e transformações apenas em treino; validação para escolhas previstas em protocolo; holdout final fora de ajuste e seleção, protocolo discriminativo em F2. Não iniciar B8 ou F1–F7. Não alterar numeração do roadmap.

select_partition reaudita o conjunto completo (inclusive resumos do holdout) e deve operar somente em custódia autorizada, nunca dentro de um processo de modelagem que não pode acessar a reserva. Entregar somente a visão autorizada; manifestos, relatórios completos, identificadores, hashes, atribuições e agregados reais permanecem protegidos (PP01–PP10). repr não apresenta registros, atribuições, hashes ou resumos; isso não é controle de acesso, anonimização ou garantia contra serialização/logging deliberado. access_control_enforced=False. Nenhum processamento real autorizado por esta função ou contrato.

## 7. Erros e recursos

SPL-E001 schema; E002 entrada; E003 configuração; E004 inconsistência de curadoria; E005 limite; E006 cotas inviáveis; E007 manifesto/relatório inconsistente; E008 partição desconhecida; E009 serialização canônica incompatível. Mensagens fixas; sem saída parcial. Custo para M anotações e G pacientes: validação e cópia transitória B5, hash por registro e contagens lineares em M para número fixo de campos, ordenação de G chaves O(G log G), memória O(M+G) além da representação de valores, códigos e diagnósticos; seleção reexecuta auditoria e copia a partição. Não é garantia de desempenho no teto.

## 8. Validação e aceite

FTB7-01–08: integração B2–B5/B7; grupos homogêneos e desbalanceados; malignidade heterogênea; cotas inviáveis; chaves repetidas/anomalias; adulterações; partições com lacunas. TB7-01–10: 6+6+8+7+6+8+7+6+5+5=64 casos mínimos planejados; comparar coleta e regressão dos 379 casos anteriores em Ubuntu 24.04 e Windows 2025. CB7-01–18 candidatos a aceite tecnológico; CB7-19/20 condicionados. Não confundir evidência artificial com validação científica. Quatro novos arquivos, sem alteração dos 41 blobs, dependências ou workflow. Merge separado.

Inventário aceito de 44 itens: PA01–PA10 (10), B2.3A–C/B2.7/B3.6–7/B4.6–7/B5.6–7/B6.6–7/B7.6–7 (14), P001–P010 (10), DC006–DC015 (10). Compatibilização B6/B7 pertence a B6.6/B7.6. Não reconciliar administração nesta intervenção.

## Adendo candidato 0.2 — revisão de aceite B7 após P002/P010

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

**Vigência condicionada:** o texto abaixo é uma proposta de substituição explícita dos requisitos de aceite indicados, não dos controles estruturais, interfaces ou testes históricos. Somente passa a reger aceites após ratificação acadêmica pertinente (em especial A+C), revisão contratual aprovada e formalização explícita autorizada; merge documental isolado não satisfaz essa condição. Até então vale o contrato anterior. Preservar IDs, CB-01–18, testes, estados e evidências históricas. Para qualquer operação, verificar custódia, escopo autorizado e obrigações aplicáveis; P010 não é mais um requisito interno autônomo candidato, sem dispensar exigências externas. Nenhuma autorização de execução real decorre desta revisão.

### CB7-19 / B7.6 — redação candidata

Auditar SG01 exploratório, identidade do snapshot, grupos disjuntos, atribuições fixas e proporções-alvo 70/15/15 por paciente; preservar peso uniforme por anotação e vínculos. Congelar manifesto antes de ajuste adaptativo; registrar exposição histórica da EDA global, sem declarar holdout intocado. Cenários A+C preservam atribuições de paciente e partição; não selecionar split por resultado.

### CB7-20 / B7.7 — redação candidata

Obter aceite explícito do protocolo de segregação e da evidência de congelamento, com proteção da reserva. Não implica acesso ao holdout.

Ver [adendo transversal](ADENDO_CONTRATUAL_TRANSICAO_REAL.md) para dependências, critérios e regra de ativação. Estado formal inalterado: 5/7 do bloco, ambos os critérios acima permanecem abertos.
