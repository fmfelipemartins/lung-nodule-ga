# Contrato de EDA e representação — LNG-D001

**Revisão 0.1 (minuta tecnológica) · 05/12/2026 · G-B6-01/02**

## 1. Escopo e governança

Baseline autorizada: `9659398a45aaab6e0abcbe5630169ce4958e2ed4`. B6.1–B6.5 exclusivamente artificiais. [Schema](schema.json), [dicionário](DICIONARIO_DE_DADOS.md), [proveniência](PROVENIENCIA_DO_DATASET.md), [ingestão](CONTRATO_DE_INGESTAO.md), [expansão](CONTRATO_DE_EXPANSAO.md), [curadoria](CONTRATO_DE_CURADORIA.md), [roadmap](../governanca/ROADMAP_DO_PROJETO.md), [PP01–PP10](../governanca/POLITICA_PROTECAO_DADOS.md). DC002: uma anotação por amostra, sem consenso; dependências preservadas. B2–B5 formalmente abertas. P001–P010 pendentes, DC006–DC015 propostas. Nenhum acesso a dados reais, treino, split, ajustes de transformação, motor, release ou decisão definitiva de genes.

## 2. Interface e validação

`describe_records(curation: CurationResult, schema: dict) -> EDAReport` opera em memória, sem I/O. Requer schema confiável correspondente e saída integral não vazia de B5. Confere a classificação exata dos 13 atributos e quatro identificadores, reconstruindo ExpansionReport e reutilizando a interface pública de B5 para revalidar estrutura, diagnósticos, impactos e relatório integral. Não altera B2–B5, entrada, ordem, valores ou tipos. A cópia transitória de B5 é descartada. Não garante identidade criptográfica, semântica ou autorização do dataset; não protege contra mutação concorrente ou objetos Python hostis. Teto de 200.000 amostras, não benchmark. Erros EDA-E001 (schema), E002 (entrada), E003 (inconsistência), E004 (limite), E005 (resultado numérico não representável), E006 (representação) têm mensagens fixas sem dados de entrada. Sem resultados parciais.

## 3. Caracterização marginal

| Natureza | Atributos | Estatísticas |
|---|---|---|
| Contínua | Diameter, Surface Area, Volume | n, mínimo, máximo, média, mediana, desvio-padrão amostral, Q1, Q3, IQR, contagens zero e negativas |
| Ordinal | Subtlety, Sphericity, Margin, Lobulation, Spiculation, Texture, Malignancy | frequências absolutas/relativas, acumuladas, mediana ordinal, modas, códigos fora do domínio |
| Nominal | Internal Structure, Calcification | frequências absolutas/relativas, modas, cardinalidade observada, categorias ausentes, códigos fora do domínio |
| Geométrica vetorial | Centroid | contagem e dimensão, sem agregação de coordenadas |

Quantis por interpolação linear tipo 7: h=(n−1)p, interpolação convexa entre os índices floor(h) e ceil(h), base zero. Desvio amostral com n−1; n=1 retorna None. Estatísticas não representáveis em números finitos provocam erro controlado, não clipping. Não corrigir valores extremos, negativos ou zeros. Unidades do CSV não confirmadas. Medidas são descritas sem pressupor unidade física confirmada.

Frequências gerais e modas incluem todos os códigos observados; empates retornam todas as modas em ordem numérica de código (não ordem de magnitude nominal). Frequências relativas gerais têm denominador n. Distribuição acumulada ordinal utiliza apenas categorias válidas, na ordem de referência, com denominador valid_count. Mediana ordinal é a primeira categoria cuja frequência acumulada alcança 0,5 (categoria central inferior em empate); nenhuma mediana fracionária. Sem válidos: acumuladas e mediana None. Códigos fora do domínio permanecem nas marginais e na entrada; Internal Structure 5 fora do domínio, Calcification 5 válido. Cinco níveis de malignidade preservados; suspeita radiológica não é diagnóstico. Centroide preservado como vetor de três componentes na entrada, sem assumir comparabilidade entre referenciais.

## 4. Unidades e associações

EDAReport contém contagens de anotações, registros lógicos, pacientes e chaves compostas distintas (não comprovação de número de lesões anatômicas). Histogramas: anotações por paciente, anotações por registro lógico, registros lógicos por paciente; sem chaves individuais. Contagens são por anotação, sem ponderação ou inferência de independência. P007 aberta.

Spearman nos 45 pares não ordenados de três contínuos e sete ordinais: Pearson dos postos médios dos empates, com postos recalculados no subconjunto válido para cada par. Menos de dois pares ou variância nula: rho=None, distinto de zero. Nenhuma significância ou inferência. Contingências nos 36 pares dos nove categóricos: linhas e colunas do domínio de referência, incluindo células zero. Ambos os métodos excluem da associação, não da amostra, observações fora do domínio de qualquer um dos lados; total_count, used_count, excluded_count (união), out_of_domain_a/b explicitam denominadores. Sem correlação direta de códigos nominais. Pares são identificados por tuplas de nomes, não por identificadores de pacientes; objeto Python em memória, não formato de exportação JSON.

## 5. Representação candidata

[representacao_candidata.json](representacao_candidata.json) é contrato declarativo separado do schema estrutural. validate_representation verifica compatibilidade e salvaguardas, não constrói cromossomo. Hipótese tecnológica: 11 atributos (3 contínuos, 6 ordinais, 2 nominais). Malignidade e centroide sob P006; os 13 atributos continuam descritos/preservados. Quatro identificadores e dois localizadores excluídos do espaço candidato. Nenhuma quantidade definitiva de genes, escalonador ajustado, codificação definitiva, distância mista, objetivo, fitness ou regra de novidade. DC007–DC009 e P006–P009 permanecem abertas. Avaliar geração conjunta, condicional e sem malignidade em deliberação posterior.

## 6. Proteção do holdout e limites

A exploração global histórica já ocorreu; não alegar reserva interna historicamente intocada. Antes de EDA real adaptativa: validação protegida e curadoria fundamentada na fonte; deliberar antecipadamente política de acesso e reserva agrupada por paciente; restringir EDA e ajuste a conjuntos autorizados; consolidar manifesto em B7; avaliar holdout sem ajuste adaptativo. Não altera ordem oficial do roadmap nem inicia B7. P001/P002/P010 e autorizações aplicáveis condicionam uso real. A função não implementa autorização, segregação ou anonimização. Relatórios agregados, inclusive extremos e grupos pequenos, continuam sujeitos a custódia e revisão de divulgação. Limitações ING-W004–006 herdadas; alinhamento semântico e unidades não confirmados.

## 7. Validação artificial e aceitação

FTB6-01 a FTB6-06: integração B2–B6, marginais conhecidas, categorias conhecidas, constantes/limites, associações e exclusões/grupos desbalanceados. tests/test_eda.py implementa famílias TB6-01–10 (56 cenários planejados, coleta efetiva a verificar). Notebook artificial sem saídas persistidas; CI testa estrutura, ausência de outputs, sintaxe, salvaguardas e execução sequencial de células em Python puro. Não constitui execução integral via kernel Jupyter nem revisão visual. Regressão dos 323 casos anteriores em Ubuntu/Windows; nenhuma nova dependência ou mudança de workflow. CB6-01–18 candidatos a aceite tecnológico após evidências; CB6-19/20 condicionados.

Complexidade: para M amostras e número fixo de atributos/pares, marginais e Spearman exigem ordenações O(M log M), agrupamentos e contingências usam contagens; memória adicional O(M) para colunas, cópia transitória, postos e grupos, além das distribuições e tabelas agregadas. Não é garantia de desempenho no teto nem contra entradas arbitrárias. Nenhum benchmark, teste real ou experimento científico.

## 8. Pendências e autorização

Inventário aceito de 41 itens: PA01–PA09 (9), B2.3A–C/B2.7/B3.6–7/B4.6–7/B5.6–7/B6.6–7 (12), P001–P010 (10), DC006–DC015 (10). B6.6 e B6.7 permanecem condicionadas. G-B6-02 autoriza branch, cinco arquivos, PR e CI; merge exige autorização separada. Nenhuma alteração de main, release ou reconciliação administrativa.

## Adendo candidato 0.2 — revisão de aceite B6 após P002/P010

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

**Vigência condicionada:** o texto abaixo é uma proposta de substituição explícita dos requisitos de aceite indicados, não dos controles estruturais, interfaces ou testes históricos. Somente passa a reger aceites após ratificação acadêmica pertinente (em especial A+C), revisão contratual aprovada e formalização explícita autorizada; merge documental isolado não satisfaz essa condição. Até então vale o contrato anterior. Preservar IDs, CB-01–18, testes, estados e evidências históricas. Para qualquer operação, verificar custódia, escopo autorizado e obrigações aplicáveis; P010 não é mais um requisito interno autônomo candidato, sem dispensar exigências externas. Nenhuma autorização de execução real decorre desta revisão.

### CB6-19 / B6.6 — redação candidata

Validar recorte e representação tipada aprovada, complementar EDA local pertinente em treino autorizado, incluindo nominais, contingências, centroide e agrupamentos quando pertinentes; distinguir marginais de associações condicionadas à referência A+C. Não inferir unidades clínicas ou usar o holdout para ajuste. Preservar papel inicial de malignidade, IDs e centroide fora dos genes.

### CB6-20 / B6.7 — redação candidata

Obter parecer acadêmico do recorte e aceite das evidências CB6-19; não promover as demais representações nem concluir robustez a pareamentos antes da investigação.

Ver [adendo transversal](ADENDO_CONTRATUAL_TRANSICAO_REAL.md) para dependências, critérios e regra de ativação. Estado formal inalterado: 5/7 do bloco, ambos os critérios acima permanecem abertos.
