# Contrato de ingestão — LNG-D001

**Revisão 0.3 (encerramento tecnológico B3; candidata documental) · 06/12/2026**

## 1. Escopo e dependências

B3.1–B3.5: contrato, leitura física, parsing, validação lógica e testes artificiais. Baseline 5cfb7467da705f3371307739aa7ad3219c5e73ea. [Roadmap](../governanca/ROADMAP_DO_PROJETO.md), [schema](schema.json), [dicionário](DICIONARIO_DE_DADOS.md), [proveniência](PROVENIENCIA_DO_DATASET.md), [PP01–PP10](../governanca/POLITICA_PROTECAO_DADOS.md). B2 e B3 encerradas nos escopos aceitos; B4.6/B4.7 pendentes. P001–P010 permanecem pendentes. A compatibilidade estrutural com o CSV real autenticado foi demonstrada em B2.3B e reaproveitada em B3.6. Não houve expansão, curadoria, EDA, split ou decisão sobre genes. Contrato próprio preliminar, sem alteração da gramática ou dos limites.

## 2. Interface e entrada

lung_nodule_ga.loader.load_records(path: Path, schema: dict, limits: IngestionLimits | None = None) -> IngestionResult. O chamador fornece explicitamente o caminho e o schema validado de B2; não existe descoberta automática, CLI, escrita, import com processamento ou validação de autorização institucional pelo software. A política de acesso é externa ao módulo. Entrada regular local sob custódia autorizada; somente fixtures artificiais em CI. Abre em rb, lê no máximo limite + 1, decodifica UTF-8 estrito, sem remoção automática de BOM, NUL, normalização de nomes ou alteração de bytes.

csv.reader com delimitador vírgula, quotechar padrão, strict=True e newline preservado. Adota a gramática efetiva do leitor CSV do Python, não um validador RFC 4180 exaustivo; aspas em campos não delimitados podem ser interpretadas como caracteres literais pelo leitor. Rejeita cabeçalhos duplicados, ausentes, extras, capitalização/espaços divergentes, largura de registros incorreta, linhas vazias e entrada sem registros. A ordem física pode variar; mapeia pelo nome. Os nomes e tipos provêm do schema, não de uma segunda lista de produção. O schema é entrada confiável de configuração, não dado de origem. A validação declarativa existente não prova identidade nem integridade semântica da especificação.

## 3. Gramática candidata e tipos

Identificadores escalares: strings opacas, sem remoção de zeros, espaços externos ou coerção; rejeitar vazios ou somente brancos. Treze campos de anotação: lista externa obrigatória, não vazia. Para medidas reais, inteiros e floats finitos; para categorias ordinais/nominais, somente inteiros. Centroides são listas de vetores internos de três componentes; admite listas ou tuplas internas, preservando o tipo. Preserva sequência e tipo interpretado de cada número. Não preserva a grafia textual de literais numéricos no objeto interpretado; essa informação permanece no arquivo original. Floats usam a representação binária nativa do Python, sujeita a arredondamento; rejeita subfluxo de literal não nulo para zero, valores não finitos e magnitudes incompatíveis. Nenhuma unidade ou limite clínico inferido. Decimal científico, sinais simples e vírgula final são permitidos; não são permitidos nomes, strings, booleanos, None, expressões aritméticas, chamadas, dicionários, literais hexadecimais ou com sublinhados. Códigos 3.0 não são convertidos em 3.

parse_annotation_list emprega guarda lexical e de delimitadores antes de ast.parse, com leitura explícita de nós List, Tuple (somente vetor interno), Constant numérico e UnaryOp simples. Não usa eval, exec ou literal_eval. mode="eval" é exclusivamente modo de análise sintática, sem avaliação. Tokens fora da gramática geram E007; contêiner escalar incompatível e código não inteiro geram E009; centroide incompleto gera E010; infinito numérico gera E011. Limites impedem entradas excessivas, mas não constituem sandbox para arquivos hostis, garantia de memória ou política de autorização.

## 4. Limites operacionais candidatos

| Limite | Padrão | Máximo configurável nesta revisão |
|---|---:|---:|
| max_file_bytes | 8 MiB | 16 MiB |
| max_cell_chars | 8192 | 32768 |
| max_depth | 2 | 2 |
| max_tokens | 4096 | 8192 |
| max_records | 10000 | 20000 |

Todos os parâmetros são inteiros positivos, sem booleanos. Há também teto fixo de 128 caracteres por token numérico. Tais limites são escolhas defensivas para a minuta, não filtros de nódulos, radiologistas ou valores físicos. Não impõem máximo científico de quatro anotações. O leitor CSV conserva seu limite interno de campo; se o limite interno for menor que o configurado, poderá rejeitar antes da verificação por célula. Não altera configuração global de csv.field_size_limit. Limites aplicados antes do AST, ao tamanho efetivamente lido, às células, cabeçalho e registros. Avaliar desempenho e calibrar limites apenas após acesso protegido autorizado, sem truncamento de entrada.

## 5. Validação e saída

Todas as 13 listas devem ter o mesmo comprimento n >= 1. Igualdade dos comprimentos não prova alinhamento semântico (P002). Não expande registros. Preserva ordem lógica do CSV, ordem das listas, valores interpretados e identificadores. source_record_number é metadado de rastreabilidade, posição lógica após o cabeçalho, começando em 1; não é linha física nem gene. Chave candidata composta pelos quatro identificadores na ordem declarada; repetição sinalizada sem deduplicar. Não verifica a identidade anatômica, radiologista ou unicidade de origem.

IngestionResult contém records (lista de dicionários; 17 campos mais localizador) e report (versão do schema, contagens de registros/campos/anotações candidatas, warning_counts, diagnostics e limitações globais). Diagnósticos locais possuem código, posição lógica, atributo confiável e, quando pertinente, índice de anotação iniciado em zero. Contagens não provam validade clínica. Nenhuma gravação, emissão automática em stdout/stderr ou divulgação. O repr do resultado omite registros e localizadores; dados e relatórios reais ainda exigem custódia restrita. Falha estrutural interrompe a operação por IngestionError, sem resultado parcial. Exceções de origem são encapsuladas sem reproduzir células, cabeçalhos desconhecidos ou caminhos.

## 6. Catálogo de diagnósticos

| Código | Significado |
|---|---|
| ING-E001 | Arquivo indisponível ou ilegível |
| ING-E002 | Codificação incompatível |
| ING-E003 | Estrutura CSV inválida |
| ING-E004 | Cabeçalho incompatível |
| ING-E005 | Quantidade de células incompatível |
| ING-E006 | Identificador vazio |
| ING-E007 | Literal ilegível ou fora da gramática |
| ING-E008 | Lista vazia |
| ING-E009 | Tipo/representação numérica incompatível |
| ING-E010 | Centroide inválido |
| ING-E011 | Número não finito ou fora da representação |
| ING-E012 | Comprimentos incompatíveis |
| ING-E013 | Limite computacional inválido/excedido |
| ING-E014 | Schema incompatível |
| ING-E015 | Ausência de registros |
| ING-W001 | Código categórico fora do domínio de referência; preservar |
| ING-W002 | Mais de quatro anotações; preservar |
| ING-W003 | Repetição da chave composta; preservar |
| ING-W004 | Limitação global: unidades não confirmadas |
| ING-W005 | Limitação global: alinhamento não confirmado |
| ING-W006 | Limitação global: escalas de lobulação/espiculação não confirmadas |

Sinalizações não são decisões de curadoria. Código 5 de Internal Structure é preservado e sinalizado, código 5 de Calcification permanece válido no domínio de referência. Malignidade não é diagnóstico clínico. As limitações globais não são contabilizadas por registro. Diagnósticos e contagens não autorizam divulgação.

## 7. Validação artificial e evidências

FTB3-01: dois pacientes fictícios, três registros, comprimentos 1, 2, 5, total de oito anotações candidatas; geração em memória e arquivo temporário. Nenhum registro ou distribuição clínica usado. Casos TB3-01 a TB3-10: leitura CSV; cabeçalhos; IDs; gramática; tipos; vetores e comprimentos; sinalizações; ordem e origem; limites/sigilo; integração e imutabilidade. A matriz de planejamento enumerava 43 cenários mínimos (não 42 como indicado no total inicial); testes parametrizados e complementares cobrem esses comportamentos, inclusive fronteiras e configurações inválidas. A CI do candidato confirmou 71 casos novos e regressão dos 101 anteriores em cada plataforma. Sem alterar workflow, dependências, schema ou B2.

CB3-01–18: critérios tecnológicos aplicáveis à execução artificial, auditados e aceitos no escopo preliminar; não comprovam comportamento no CSV real. CB3-19 foi aceito por reaproveitamento da execução protegida de B2.3B; CB3-20 foi aceito no encerramento de B3. Autenticação B2.3A e manifesto B2.3C permanecem separados. Antes de qualquer aplicação real, verificar custódia e condições aplicáveis, autenticar a cópia autorizada, congelar contrato/limites/commit e definir evidências privadas; divergências interrompem o avanço. B4 exige deliberação própria e confirmação de alinhamento. Não alterar decisões científicas; a reconciliação administrativa da matriz depende de autorização própria.

## 8. Integração tecnológica e estado

G-B3-01: candidato `358f27ff0124ec4e931acc19b1497fd797e43280` no PR #11; [CI 47558463027](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47558463027), 172/172 em Ubuntu 24.04 e Windows Server 2025 (47 B1 + 54 B2 + 71 B3). FTB3-01: três registros artificiais, dois pacientes fictícios e oito anotações candidatas, sem expansão; imutabilidade da fixture verificada. Não houve medição de cobertura de código, validação clínica ou inspeção do CSV real.

G-B3-02: aceite expresso do candidato e [merge do PR #11](https://github.com/fmfelipemartins/lung-nodule-ga/pull/11) em `1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9`, árvore `0ebd03591f21b9b7550cf5f80ab8f1eb334f6d24`, idêntica à do candidato validado. Nenhuma nova CI no SHA de merge. B3.1–B3.5 aceitas no escopo artificial e integradas; na fotografia G-B3-02, B2.3/B2.7, B3.6/B3.7 e B4 ainda não haviam sido executadas. As regras, gramática, limites e tipos das seções 2–6 não foram alterados por esta revisão. P001–P010 permaneciam pendentes e não havia autorização de acesso real ou release naquela fotografia; a autorização posterior foi específica a B2.3.

G-RD-01/02 e G-RA-01–07 são marcos históricos; a matriz registra os aceites posteriores. Nenhuma autorização implícita para B4.

## 9. Validação real protegida e encerramento

Baseline da execução protegida: `542bbb57bd322a26573547f6b7b60c0d788b9b70`; schema `0.1-draft`; limites padrão. A validação real foi executada localmente pelo pesquisador; a auditoria documental utilizou saída agregada de terminal, sem acesso independente ao computador. 2.625 registros, 875 pacientes, 17 campos e 6.789 anotações candidatas; ING-W001=1, ING-W002=13, ING-W003=0; limitações ING-W004–006 preservadas. Nenhuma expansão ou curadoria. A correspondência de cardinalidades não comprova alinhamento semântico, e unidades/escala não foram confirmadas.

A ingestão usou `load_records` e a configuração padrão, retornou sucesso integral, contagens históricas reconciliadas e flags de alinhamento e unidades falsas. Hash inicial/final preservado; Git limpo. [LNG-EVT0039](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A42:L42) é a evidência única, reaproveitada em [LNG-EVT0043](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A46:L46) e aceita em [LNG-EVT0044](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A47:L47); não contabilizar como segunda ingestão. A auditoria [LNG-EVT0045](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A48:L48) confirmou os quatro blobs essenciais (loader.py, provenance.py, test_loader.py e schema.json) idênticos entre o merge PR #11 e a baseline protegida, e a CI original concluída com sucesso. [LNG-EVT0046](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A49:L49) registra aceite CB3-20: B3.1–B3.7 e CB3-01–20 aceitos nos respectivos escopos.

P001: código de extração indisponível segundo premissa provisória do pesquisador; P002: alinhamento posicional informado provisoriamente, não comprovado pelo loader; P010: consulta institucional adiada, sem dispensa ética formal. Condições de custódia e uso declaradas pelo pesquisador para B2.3, sem auditoria independente; licença específica do derivado não integralmente verificada. P001–P010 permanecem pendentes; DC006–DC015 permanecem propostas. A autorização de B4 exige deliberação própria. Sem novo processamento real nesta revisão, sem alteração das seções 2–6, sem nova prova de validade semântica.
