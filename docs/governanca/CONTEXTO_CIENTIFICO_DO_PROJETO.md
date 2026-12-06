# Contexto científico — Lung Nodule GA

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 06/12/2026 · 0.3 — encerramentos B2/B3; formulação científica preservada  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Identidade e situação inicial

Projeto principal da pesquisa de mestrado no PPGCC/IFCE, sob orientação do Prof. Dr. Saulo Anderson Freitas de Oliveira. Em 04/12/2026 o pesquisador definiu a base `lung_nodule_image_metadata.csv` como objeto de estudo de agora em diante. Iris Generativa/NatGenAI e Iris GA Minimal permanecem antecedentes exploratórios e de prototipação. Não existe resultado experimental Lung Nodule GA validado nesta data. A fundação tecnológica B1–B8 está implementada preliminarmente; B1–B3 encerradas, B4–B8 formalmente abertas. G-RA-01–07 encerrada; B2.3 realizou validação protegida, reaproveitada em B3.6. Esta revisão documental não executa nova validação real. F1–F7 não iniciadas.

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

**Reconciliação protegida em 06/12/2026:** Baseline da execução protegida: `542bbb57bd322a26573547f6b7b60c0d788b9b70`; schema `0.1-draft`; limites padrão. A validação real foi executada localmente pelo pesquisador; a auditoria documental utilizou saída agregada de terminal, sem acesso independente ao computador. 2.625 registros, 875 pacientes, 17 campos e 6.789 anotações candidatas; ING-W001=1, ING-W002=13, ING-W003=0; limitações ING-W004–006 preservadas. Nenhuma expansão ou curadoria. A correspondência de cardinalidades não comprova alinhamento semântico, e unidades/escala não foram confirmadas. Tamanho e SHA-256 iguais à referência histórica. A distribuição por quantidade de anotações e a distribuição de malignidade acima permanecem históricas, não recalculadas nesta intervenção; zero avisos de chave composta de quatro identificadores não é nova verificação das chaves de dois campos históricas. P001: código de extração indisponível segundo premissa provisória do pesquisador; P002: alinhamento posicional informado provisoriamente, não comprovado pelo loader; P010: consulta institucional adiada, sem dispensa ética formal. Condições de custódia e uso declaradas pelo pesquisador para B2.3, sem auditoria independente; licença específica do derivado não integralmente verificada. P001–P010 permanecem pendentes; DC006–DC015 permanecem propostas.

## 4. Formulação de pesquisa — proposta herdada, não aprovada nesta etapa

**Problema candidato:** como desenvolver e avaliar um método evolutivo para geração de metadados tabulares sintéticos de nódulos pulmonares, tornando populações sintéticas difíceis de distinguir de observações reais sob avaliação independente, preservando fidelidade estatística, novidade e plausibilidade diante de atributos heterogêneos e dependência entre anotações?

**Objetivo geral candidato:** desenvolver, aperfeiçoar e avaliar experimentalmente um método evolutivo multiobjetivo para geração tabular sintética no domínio Lung Nodule, visando indistinguibilidade operacional demonstrável, preservando fidelidade, novidade e plausibilidade. A formulação de 21/11 da Iris orienta esta proposta; falta validação acadêmica específica.

| Objetivo específico candidato | Evidência esperada |
|---|---|
| OE-L1 — Caracterizar e preparar dados | Proveniência, schema, expansão validada, divisão e dicionário |
| OE-L2 — Definir representação e critérios | Domínios, restrições, fitness, métricas e novidade por tipo |
| OE-L3 — Construir e validar gerador | Implementação modular, testes, protocolo reprodutível |
| OE-L4 — Avaliar e aperfeiçoar | Comparações controladas de variantes e baselines |
| OE-L5 — Avaliar qualidade e robustez | Populações completas, avaliadores independentes, incerteza e limites |

Os códigos OE-L são rótulos provisórios desta minuta, não substituem OE1–OE7 históricos. Hipóteses, métricas primárias e tamanho amostral precisam ser pré-especificados para cada estudo. Não existe expectativa obrigatória de superioridade evolutiva.

## 5. Antecedentes científicos relevantes

Os relatórios de 26/06/2024 e 22/07/2024 estudaram consenso, classificação, SMOTE, CVAE e CEVAE. O primeiro reportou melhor BA com anotação mais provável em determinados cenários; o segundo reportou dificuldades de fidelidade e discriminação (p. 9: 100% do discriminador no cenário agregado). São antecedentes úteis, não comparações equivalentes à representação expandida. O legado Iris mostra trade-offs entre novidade e fidelidade e vantagem de GMM em energia 4D no protocolo E08. Ver arquivos de legado e fontes originais.

## 6. Metodologia candidata e salvaguardas

- Arquivo bruto imutável, parsing seguro, expansão alinhada, registro de origem, curadoria documentada; verificar extração e condições de uso.
- Definir representação: geométrica (3 medidas), semântica (8 atributos preditores), ou mista (11) sem centroide; uso da malignidade como alvo, condicionante ou variável gerada fica aberto.
- Propor split agrupado por paciente, com controle da distribuição das classes, treino/validação para escolha do método e holdout final reservado. Estatísticas ajustadas apenas nos conjuntos autorizados. A EDA global já realizada deve ser declarada; não usar o futuro holdout em ajuste adaptativo. Se viável, avaliar em dados externos realmente independentes.
- Portar núcleo de AG/NSGA-II apenas após definição de contratos de dados; distinguir tipos e restrições. Considerar distâncias e operadores específicos e baselines apropriados. Não importar hiperparâmetros da Iris.
- Avaliar fidelidade marginal/conjunta, novidade e plausibilidade; BA, ROC-AUC e incerteza no teste real × sintético; utilidade downstream e privacidade apenas se estudadas separadamente. Discriminador não integra fitness por padrão herdado; eventual mudança requer protocolo explícito.

## 7. Próximo marco e pendências

`v0.1.0` é proposta de versão de dados/engenharia, não release criada. Antes de implementar motores: a reconciliação administrativa e B2/B3 foram encerradas; restam validação protegida de B4–B8, formalização das lacunas de origem e decisões científicas, com autorizações específicas. Os módulos de proveniência, ingestão, expansão, curadoria, EDA e segregação foram validados com fixtures artificiais; não equivalem a um dataset expandido real validado. Consultar o [registro consolidado da Fundação](REGISTRO_DE_IMPLEMENTACAO_DA_FUNDACAO.md). Tratamento do código inválido, escopo das categorias, anotações acima de quatro, split e representação estão abertos. Ver [registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md) e [roadmap](ROADMAP_DO_PROJETO.md). A aprovação de uso de dados médicos, termos de redistribuição e exigências éticas/institucionais deve ser confirmada antes de disponibilização externa. Não há finalidade de diagnóstico clínico nesta proposta.
