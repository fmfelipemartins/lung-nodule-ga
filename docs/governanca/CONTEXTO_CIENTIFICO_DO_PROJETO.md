# Contexto científico — Lung Nodule GA

**Delimitação científica — 12/12/2026.** A [DC016](REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026) estabelece que Iris Generativa/NatGenAI e Iris GA Minimal foram exclusivamente didáticos e não são antecedentes ou fontes científicas do mestrado. A formulação candidata abaixo permanece sujeita a fundamentação independente e avaliação acadêmica. As fotografias históricas, revisões e aceites anteriores permanecem como registros de suas datas; a interpretação científica do percurso Iris é superada pela DC016, sem alteração de protocolos ou resultados.

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão candidata:** 0.8 · 06/12/2026 — referência operacional A+C **[MINUTA — não vigente]**
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Identidade e situação inicial

Projeto principal da pesquisa de mestrado no PPGCC/IFCE, sob orientação do Prof. Dr. Saulo Anderson Freitas de Oliveira. Em 04/12/2026 o pesquisador definiu a base `lung_nodule_image_metadata.csv` como objeto de estudo de agora em diante. Iris Generativa/NatGenAI e Iris GA Minimal permanecem apenas como histórico didático e tecnológico, fora do escopo científico. Não existe resultado experimental Lung Nodule GA validado nesta data. A fundação tecnológica B1–B8 está implementada preliminarmente; B1–B3 encerradas, B4–B8 formalmente abertas. G-RA-01–07 encerrada; B2.3 realizou validação protegida, reaproveitada em B3.6. Após B2/B3, houve execução protegida exploratória e auditoria CF05 aceita com ressalvas, sem encerramento de B4–B8. Esta revisão documental não executa nova validação real. F1–F7 não iniciadas.

Infraestrutura: [GitHub](https://github.com/fmfelipemartins/lung-nodule-ga), [pasta Drive](https://drive.google.com/drive/folders/1Swbyr6A10-B50b641zj7eRZBNKTmAgun), [matriz experimental](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit). O pesquisador informou criação do projeto ChatGPT e anexação de oito arquivos (CSV, dois relatórios de 2024 e cinco textos clássicos); a captura de tela confirma a lista. O GitHub é canônico para código e documentos; a matriz é canônica para acompanhamento, vinculando evidências. Ver [referências oficiais](REFERENCIAS_OFICIAIS_DO_PROJETO.md).

## 2. Diretrizes efetivamente estabelecidas

1. Dataset principal: Lung Nodule Image Metadata (decisão do pesquisador).
2. Orientação do professor Saulo, comunicada pelo pesquisador: “Quando tiver um nódulo com mais de uma anotação, considerar nódulos diferentes”. Interpretação operacional: cada anotação constitui um indivíduo amostral; expandir simultaneamente as listas, sem consenso. Não declarar que se trata de lesões anatômicas independentes.

A orientação substitui a necessidade de consenso na nova representação, não as decisões históricas de 2024. Não autoriza automaticamente remover classe 3, usar apenas semânticos, escolher tipo de gerador ou fazer split por linha.

## 3. Base de dados: verificação histórica de 04/12/2026 e reconciliação parcial em 06/12/2026

Leitura computacional integral do arquivo local: CSV UTF-8, vírgula, 1.440.812 bytes, SHA-256 `742f927821230fced1459ed19795ed38da093e9d8c921c58a8de606dcc37c7dc`. 2.625 linhas, 17 colunas, 875 pacientes, 2.625 chaves Patient ID + Nodule ID distintas, zero células vazias e zero linhas integrais repetidas. As 13 listas foram interpretadas com `ast.literal_eval`; seus comprimentos coincidem em cada linha. A soma é 6.789 anotações antes de curadoria; alinhamento semântico por posição ainda depende de confirmação da extração.

| Anotações por registro | Registros |
|---:|---:|
| 1 | 764 |
| 2 | 482 |
| 3 | 479 |
| 4 | 887 |
| 5 | 7 |
| 6 | 2 |
| 7 | 3 |
| 8 | 1 |

13 registros têm mais de quatro anotações; não excluir sem investigar. Um valor 5 em `Nodule Internal Structure` corresponde a uma anomalia compatível com a documentação da TCIA. A rastreabilidade individual da ocorrência deverá permanecer exclusivamente em evidências sob custódia autorizada. Não corrigir arbitrariamente.

| Grupo | Campos originais | Natureza / status |
|---|---|---|
| Identificação | Patient ID, Study UID, Series UID, Nodule ID | Preservar para rastreabilidade e agrupamento; excluir do espaço gerativo como proposta |
| Geometria | Nodule Centroid, Nodule Diameter, Nodule Surface Area, Nodule Volume | Centroide 3D; demais contínuos. Unidades e algoritmo de extração a confirmar |
| Ordinais | Nodule Subtlety, Nodule Sphericity, Nodule Margin, Nodule Lobulation, Nodule Spiculation, Nodule Texture | Códigos 1–5, sem pressupor intervalos métricos iguais |
| Nominais | Nodule Internal Structure, Nodule Calcification | Domínios esperados 1–4 e 1–6, respectivamente; não calcular médias dos códigos |
| Suspeita radiológica | Nodule Malignancy | Ordinal 1–5, não diagnóstico confirmado |

| Malignidade | Anotações | % aproximado |
|---:|---:|---:|
| 1 | 1.017 | 14,98 |
| 2 | 1.569 | 23,11 |
| 3 | 2.569 | 37,84 |
| 4 | 953 | 14,04 |
| 5 | 681 | 10,03 |

Preservar cinco classes na versão bruta/expandida; eventual representação binária ou exclusão da classe intermediária requer hipótese própria. Não confundir quantidade de anotações com número de pacientes ou lesões independentes. Manter o ID do grupo, a posição da anotação e os identificadores de origem fora dos genes. Ponderação por anotação altera a população-alvo: nódulos com mais avaliações têm mais peso. A unidade de inferência, amostragem e split deve ser definida separadamente da representação evolutiva.

**Reconciliação protegida histórica em 06/12/2026 (B2.3, anterior à CF):** Baseline da execução protegida: `542bbb57bd322a26573547f6b7b60c0d788b9b70`; schema `0.1-draft`; limites padrão. A validação real foi executada localmente pelo pesquisador; a auditoria documental utilizou saída agregada de terminal, sem acesso independente ao computador. 2.625 registros, 875 pacientes, 17 campos e 6.789 anotações candidatas; ING-W001=1, ING-W002=13, ING-W003=0; limitações ING-W004–006 preservadas. Nenhuma expansão ou curadoria. A correspondência de cardinalidades não comprova alinhamento semântico, e unidades/escala não foram confirmadas. Tamanho e SHA-256 iguais à referência histórica. A distribuição por quantidade de anotações e a distribuição de malignidade acima permanecem históricas, não recalculadas nesta intervenção; zero avisos de chave composta de quatro identificadores não é nova verificação das chaves de dois campos históricas. P001: código de extração indisponível segundo premissa provisória do pesquisador; P002: alinhamento posicional informado provisoriamente, não comprovado pelo loader; P010: consulta institucional adiada, sem dispensa ética formal. Condições de custódia e uso declaradas pelo pesquisador para B2.3, sem auditoria independente; licença específica do derivado não integralmente verificada. P001–P010 permanecem pendentes; DC006–DC015 permanecem propostas.

**Adendo CF05 (06/12/2026):** A execução local protegida, exploratória e condicional reportou expansão posicional, curadoria não destrutiva, segregação agrupada por paciente, materialização e revalidação do treino e EDA restrita ao treino. A auditoria posterior, somente de leitura, reportou consistência dos inventários e do marcador de conclusão. As ACLs e a propriedade apresentadas foram revisadas após regularização; não há certificação de isolamento independente, criptografia ou ausência de sincronização externa. O processamento não constitui experimento científico, nova suíte de testes ou validação acadêmica. P001–P010 permanecem pendentes e DC006–DC015 permanecem propostas. P002 e P010 não estão comprovadas; unidades e escalas continuam não confirmadas, e a política de curadoria é provisória. A identidade de atribuições com o split exploratório anterior não foi demonstrada. O holdout não está cientificamente congelado nem é historicamente intocado. O relatório EDA não tem divulgação aprovada; interpretação nominal, contingências, centroide e agrupamentos permanecem a complementar localmente. Nenhuma nova estatística protegida, identificador individual, hash de artefato privado, caminho de custódia real, manifesto ou registro de treino é incluído nesta revisão. As condições e critérios dos contratos permanecem inalterados.

A representação geométrica, semântica ou mista permanece uma alternativa a deliberar. Investigar, como hipóteses e não decisões, transformação de escalas, fidelidade conjunta, operadores por tipo e novidade em suporte discreto. A caracterização empírica específica do treino fica em custódia local até aprovação de divulgação; esta minuta não incorpora seus valores ou conclusões quantitativas. A avaliação é por anotação, sem pressupor independência por paciente ou nódulo.

## 4. Formulação de pesquisa — candidata à revisão científica independente

**Problema candidato:** como desenvolver e avaliar um método evolutivo para geração de metadados tabulares sintéticos de nódulos pulmonares, tornando populações sintéticas difíceis de distinguir de observações reais sob avaliação independente, preservando fidelidade estatística, novidade e plausibilidade diante de atributos heterogêneos e dependência entre anotações?

**Objetivo geral candidato:** desenvolver, aperfeiçoar e avaliar experimentalmente um método evolutivo multiobjetivo para geração tabular sintética no domínio Lung Nodule, visando indistinguibilidade operacional demonstrável, preservando fidelidade, novidade e plausibilidade. Esta formulação candidata requer fundamentação independente na literatura pertinente, nas propriedades do domínio pulmonar e nas evidências próprias do projeto, além de validação acadêmica.

| Objetivo específico candidato | Evidência esperada |
|---|---|
| OE-L1 — Caracterizar e preparar dados | Proveniência, schema, expansão validada, divisão e dicionário |
| OE-L2 — Definir representação e critérios | Domínios, restrições, fitness, métricas e novidade por tipo |
| OE-L3 — Construir e validar gerador | Implementação modular, testes, protocolo reprodutível |
| OE-L4 — Avaliar e aperfeiçoar | Comparações controladas de variantes e baselines |
| OE-L5 — Avaliar qualidade e robustez | Populações completas, avaliadores independentes, incerteza e limites |

Os códigos OE-L são rótulos provisórios desta minuta do Lung Nodule GA; não são objetivos definitivamente aprovados. Hipóteses, métricas primárias e tamanho amostral precisam ser pré-especificados para cada estudo. Não existe expectativa obrigatória de superioridade evolutiva.

## 5. Antecedentes científicos relevantes

Os relatórios de 26/06/2024 e 22/07/2024 estudaram consenso, classificação, SMOTE, CVAE e CEVAE. O primeiro reportou melhor BA com anotação mais provável em determinados cenários; o segundo reportou dificuldades de fidelidade e discriminação (p. 9: 100% do discriminador no cenário agregado). São antecedentes úteis, não comparações equivalentes à representação expandida. Consultar as fontes originais pertinentes ao domínio e explicitar as limitações; o acervo didático Iris não constitui evidência científica.

## 6. Metodologia candidata e salvaguardas

- Arquivo bruto imutável, parsing seguro, expansão alinhada, registro de origem, curadoria documentada; verificar extração e condições de uso.
- Definir representação: geométrica (3 medidas), semântica (8 atributos preditores), ou mista (11) sem centroide; uso da malignidade como alvo, condicionante ou variável gerada fica aberto.
- Propor split agrupado por paciente, com controle da distribuição das classes, treino/validação para escolha do método e holdout final reservado. Estatísticas ajustadas apenas nos conjuntos autorizados. A EDA global já realizada deve ser declarada; não usar o futuro holdout em ajuste adaptativo. Se viável, avaliar em dados externos realmente independentes.
- Desenvolver e avaliar o núcleo de AG/NSGA-II conforme contratos de dados; distinguir tipos e restrições. Considerar distâncias e operadores específicos e baselines apropriados, com justificativa própria e sem importar parâmetros didáticos.
- Avaliar fidelidade marginal/conjunta, novidade e plausibilidade; BA, ROC-AUC e incerteza no teste real × sintético; utilidade downstream e privacidade apenas se estudadas separadamente. Avaliação discriminativa pós-geração, sem integração automática ao fitness, conforme deliberação própria DC014; eventual mudança requer justificativa e protocolo explícito.

## 7. Próximo marco e pendências

`v0.1.0` é proposta de versão de dados/engenharia, não release criada. Antes de implementar motores: reconhecer as evidências operacionais de B4–B8, complementar a revisão local da EDA, formalizar lacunas de origem e deliberar critérios de aceite e decisões científicas, com autorizações específicas. Os módulos possuem validação artificial e evidências locais protegidas condicionais, não validação semântica integral. Consultar o [registro consolidado da Fundação](REGISTRO_DE_IMPLEMENTACAO_DA_FUNDACAO.md). Tratamento do código inválido, escopo das categorias, anotações acima de quatro, split e representação estão abertos. Ver [registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md) e [roadmap](ROADMAP_DO_PROJETO.md). As condições de uso de dados, termos de redistribuição e exigências éticas/institucionais devem ser confirmadas nas instâncias competentes antes de disponibilização externa. Não há finalidade de diagnóstico clínico nesta proposta.


## Adendo de transição — CF07, 06/12/2026

CF06 encerrada administrativamente por aceite expresso do pesquisador, com reconciliação dos cinco ambientes registrada em [LNG-EVT0062](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A65:L65). PR #20 integrado; HEAD local reportado `1af6c6aad44cee7431680304a887d1499417db27`, árvore `7050e8e6f54371d2186e7c49b4ad013903c7afac`, 48 caminhos, Git limpo; quatro documentos ratificados no projeto ChatGPT. A validação local utiliza evidência fornecida pelo pesquisador, sem acesso direto à máquina. Contagem histórica após CI do PR #20: 503 casos distintos, 11.347 aprovações acumuladas em 49 suítes por plataforma (47 integrais e duas falhas históricas); não experimentos.

CF07.1–3 aceitas. DC006, DC007, DC011, DC012 e DC013 aprovadas expressamente pelo pesquisador; DC008, DC009, DC010, DC014 e DC015 são escolhas de trabalho provisórias aceitas para planejamento, sem validação acadêmica. CF07.4 consolidada provisoriamente e CF07.5 com parecer condicionado aceito nesta conversa; não equivale a encerramento formal da Fundação. A reunião e as deliberações acadêmicas permanecem pendentes. A autorização de apresentação privada de agregados selecionados é específica à reunião; não é estendida a esta documentação, CI, execução real ou redistribuição. P001–P010 abertas. Nenhuma nova estatística protegida é incluída.

Fundação: 47/57 subatividades aceitas (82,46%); B1–B3 encerradas (3/8), B4–B8 5/7 cada, 8/8 implementadas preliminarmente. F1/F2: planejamento candidato, sem aceite científico; F3–F7 sem execução científica. Zero experimentos e resultados científicos. Versão 0.1.0.dev0 preservada, sem release. Os estados de versões anteriores são fotografias históricas; este adendo registra o estado posterior sem alterar critérios dos contratos.

Ver [Plano integrado CF07–F1/F2](PLANO_CF07_F1_F2.md) e [Registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md).

## Adendo — percurso artificial F1–F7, 06/12/2026

O pesquisador aceitou expressamente a implementação, CI, resultados e parecer condicionado F7 e autorizou o merge do PR #28 e a consolidação dos cinco ambientes. [PR #28](https://github.com/fmfelipemartins/lung-nodule-ga/pull/28) integrado em `ab137649dce614d46fd0d3c00d871148f233c371`; comparação candidato/merge sem divergências. [CI 47716169447](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47716169447): 605/605 em Ubuntu e Windows; fotografia pós-PR28: 20.495 aprovações acumuladas, 63/65 suítes integralmente aprovadas, duas falhas históricas. Matriz LNG-EVT0076–0077 conferida. Ver [síntese e parecer](../metodologia/SINTESE_TRILHA_ARTIFICIAL.md).

F1/F2 planejamento provisório; F3 motor contínuo e persistência inicial; F4 ablações, Energy Swap e nichos; F5 representação mista; F6 comparação de 13 braços; F7 robustez, sensibilidade, avaliação e replay. Todo o percurso é exclusivamente artificial, com escolhas de engenharia provisórias; nenhum experimento científico real ou acesso a holdout. Resultados negativos preservados: não demonstrada superioridade evolutiva; novidade não garante fidelidade nem indistinguibilidade. GMM e condicional são baselines competitivos. Divergência histórica de nichos localizada na primeira proposta G3 ID 208, sobreviventes G29, progenitores G30; causa elementar pendente. Não se afirma equivalência binária.

Fundação 47/57 aceites, B1–B3 encerradas, B4–B8 abertas; dez subatividades remanescentes. P001–P010 e DC008/009/010/014/015 permanecem abertas/provisórias; DC001–007 e DC011–013 preservadas. Nenhum critério de aceite ou decisão científica é alterado. F1–F7 científicos permanecem propostas. O parecer de percurso artificial é favorável condicionado; fechamento administrativo depende de reconciliação verificada. Drive e referências locais/ChatGPT não se presumem sincronizados; confirmar custódia, HEAD e cópias. Versão 0.1.0.dev0 preservada; sem release. Não se amplia autorização restrita da EDA nem se autoriza execução real.

## Adendo candidato — contexto após deliberações P001–P010, 06/12/2026

Minuta não vigente. O pesquisador aceita o CSV como fonte oficial de trabalho, sem certificação da extração. Não há garantia de identificação dos avaliadores nem de correspondência posicional entre atributos dentro de um mesmo caso. Igualdade estrutural de comprimentos não equivale a alinhamento semântico. As linhas expandidas são amostras tabulares candidatas, não perfis médicos demonstrados; preservam marginais, mas suas dependências multivariadas podem ser artefatos do pareamento. DC002 permanece, sem consenso; a estratégia A+C (referência posicional hipotética e análise de sensibilidade) é recomendação a validar com Saulo, não deliberação efetivada. A ausência de garantia não comprova desalinhamento de fato. Geometria também depende de P002.

Aceites do pesquisador: manter todas as multiplicidades, código 5 nominal desconhecido, unidades e escalas originais; R-GEO (3 contínuos), R-SEM (6 ordinais e 2 nominais), R-MIX (11 genes) candidatos; excluir IDs/centroide e inicialmente malignidade dos genes, manter cinco níveis radiológicos na origem; split por paciente 70/15/15, peso uniforme por posição de anotação, sem independência presumida; transformações ajustadas somente no treino; novidade geométrica/combinatória/genealógica. P009 aprova princípios: NSGA-II inicial, objetivos e restrições a protocolar, baselines adequados, avaliação discriminativa pós-evolutiva, qualidade conjunta e reprodutibilidade. Não transferir parâmetros artificiais automaticamente. Preservar negativos; nenhum resultado real ou diagnóstico clínico alegado. P010 aceita política de proteção, não dispensa confirmação ética/institucional e condições de uso. Oito P deliberadas, duas condicionadas; cinco DC aceitas pelo pesquisador, todas sujeitas à validação acadêmica. Ver [registro](REGISTRO_DE_DECISOES_CIENTIFICAS.md).

F1–F7 encerradas administrativamente no escopo artificial, conforme LNG-EVT0082 e baseline PR #29; científicas Proposta. Fundação 47/57; B4–B8 abertas. Nenhum novo processamento, EDA, treino, split, holdout ou experimento real. A exposição histórica da EDA global é reconhecida, e a reserva será protegida prospectivamente. As fotografias anteriores deste documento permanecem históricas. A [transição candidata](../metodologia/PLANO_TRANSICAO_DADOS_REAIS.md) depende de autorização própria.

## Adendo candidato — referência operacional A+C

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

A expansão posicional conserva as marginais empíricas e os valores de cada lista. A distribuição conjunta utilizada é a do pareamento operacional, não uma distribuição de avaliações médicas individuais identificadas. Em cenários alternativos, manter o paciente e o registro lógico de origem fixos (não apenas chave composta possivelmente repetida); permutar valores somente dentro do mesmo registro e atributo, preservando seus tipos e cardinalidades. Análise de sensibilidade avalia robustez aos cenários especificados, não identifica a correspondência original. R-GEO também depende dessa hipótese. Preservar o dataset, as escolhas P003–P009, o papel inicial da malignidade, os limites de inferência por agrupamento e as limitações de unidades/escalas. A recomendação de iniciar por R-GEO continua candidata. Não declarar validação acadêmica, resultados reais ou adequação clínica. As seções anteriores documentam estados históricos; ver [decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md) e [plano](../metodologia/PLANO_TRANSICAO_DADOS_REAIS.md).


## Adendo factual — T3.5 integrada, reconciliação pendente (07/12/2026)

Registro tecnológico autorizado em G-T3.5-E, após aceite expresso CT3.5-01–14 e merge controlado do PR #35. Não promove as minutas científicas anteriores, não altera contratos aceitos ou encerra T3.5/T3. Fonte: [registro de reconciliação](REGISTRO_RECONCILIACAO_T3_5.md), [LNG-EVT0098](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A101:L101).

Infraestrutura integrada artificial R-GEO/R-SEM/R-MIX (13 caminhos gerativos), preservação quantitativa CI35×37, 33 evoluções de engenharia por plataforma (inclui replays e escala), não repetições científicas independentes. NSGA-II não obteve menor energia V externa média em nenhum recorte; divergência kNN/logística preservada, sem superioridade geral demonstrada. P0/Pk mantêm marginais e alteram associação no oráculo artificial (rho 1→−0,5, W1=0), não ratificam alinhamento clínico. Preparo até 8192 linhas; ajustes completos e NSGA-II até 2048 (N16/G1); qualidade até 1024; discriminação executada até 64/24/16 por classe GEO/SEM/MIX; limites analíticos 250/24/17. Sem extrapolação ao dataset real ou alegação de privacidade. Fundação e estados científicos anteriores preservados.

## Adendo factual — protótipo exploratório R-SEM9 (10/12/2026)

R-SEM9 é o recorte operacional do candidato v0.3: seis ordinais semânticos anteriores e malignidade ordinal, mais dois nominais; sem geometria, identificadores ou interpretação diagnóstica. NSGA-II e quatro baselines, comparação discriminativa pós-geração e métricas tipadas. A análise exploratória das modalidades reduzida e integral foi realizada internamente, preservando achados negativos e inconclusivos, sem divulgação de métricas nesta documentação. Limitações e agenda de investigação constam no [registro 09B](REGISTRO_CONSOLIDACAO_SEM9_09B.md). A+C continua hipótese operacional, não comprovação do pareamento clínico. O adendo não altera formalmente Fundação, fases científicas ou aprovação acadêmica.

## Marco factual — R-SEM9 v0.3.0 publicada (10/12/2026)

A [release v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.3.0) é a versão oficial mais recente do protótipo exploratório. R-SEM9 permanece seu recorte operacional principal, sem substituição definitiva dos recortes históricos. A versão preserva o protocolo, a avaliação pós-geração e a análise interna das duas referências. Nenhuma alegação de superioridade evolutiva, validação clínica, anonimização ou aprovação acadêmica. [Notas e limites](../RELEASE_NOTES_V030.md) e [registro de consolidação](REGISTRO_CONSOLIDACAO_SEM9_09B.md). Os resultados numéricos reais R-SEM9 continuam privados. A distribuição pública específica da edição agregada histórica R-GEO foi ratificada em 10/12/2026, conforme registro de decisões; não estende autorizações aos demais artefatos.
