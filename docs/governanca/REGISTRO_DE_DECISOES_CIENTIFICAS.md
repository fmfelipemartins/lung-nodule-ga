# Registro de decisões científicas e operacionais

**Adendo de delimitação científica — 12/12/2026.** A [DC016](REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026) é decisão expressa do pesquisador; sua integração documental não implica validação pelo orientador. Os cabeçalhos de revisões anteriores e as tabelas históricas permanecem preservados. A decisão supera a interpretação científica da Iris em DC001/DC003 e nas justificativas históricas de DC010/DC014, sem revogar as escolhas próprias do domínio pulmonar.

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão candidata:** 0.6 · 06/12/2026 — P002 deliberada e P010 dispensada internamente **[MINUTA — não vigente]**
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Política

Registro vivo canônico proposto para o GitHub. IDs estáveis; incluir data, origem, status, justificativa, efeito, evidência e próxima revisão. Não sobrescrever decisões históricas: se substituídas, registrar nova decisão e vínculo. **Definida** = orientação expressa ou escolha explícita do pesquisador; **proposta** = recomendação não aprovada; **pendente** = questão em aberto; **verificada** = fato técnico confirmado. Validação acadêmica é separada de aceitação técnica e de uma decisão do pesquisador.

## 2. Decisões definidas

| ID | Data / origem | Decisão | Efeito e evidência |
|---|---|---|---|
| DC001 | 04/12/2026, pesquisador | Lung Nodule Image Metadata como objeto principal do mestrado | Substitui Iris como base de estudo principal; conserva Iris como legado. Comunicação no projeto. |
| DC002 | Comunicada em 04/12/2026, Prof. Saulo via pesquisador | “Quando tiver um nódulo com mais de uma anotação, considerar nódulos diferentes” | Uma anotação por amostra; expansão simultânea sem consenso. Preservar dependência por paciente/nódulo e confirmar alinhamento posicional. Data da orientação original não informada. |
| DC003 | 04/12/2026, pesquisador | Repositório e projeto ChatGPT independentes `lung-nodule-ga` | Preservação dos projetos Iris. Repositório privado main e captura da lista de anexos; ambiente local ainda não validado. |
| DC004 | 04/12/2026, pesquisador | Pasta Drive e matriz de experimentos integram configuração base | [Pasta](https://drive.google.com/drive/folders/1Swbyr6A10-B50b641zj7eRZBNKTmAgun) e [matriz](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit); acesso e pertencimento verificados. |
| DC005 | 04/12/2026, pesquisador | Referenciar NatGenAI e NSGA-II por links, não exigir PDFs | Índice mestre com versão e DOI. Orientação organizacional; obter originais legítimos para leitura. |
| DC016 | 12/12/2026, pesquisador; definida | Exclusão integral do percurso didático com a Iris do escopo científico do mestrado | Ver [delimitação, efeitos e limites](#dc016--delimitação-científica-do-mestrado-12122026); validação acadêmica das formulações do Lung Nodule GA permanece distinta. |

## 3. Propostas e deliberações (histórico preservado)

| ID | Status | Proposta | Justificativa / critério de adoção |
|---|---|---|---|
| DC006 | Definida pelo pesquisador (06/12/2026; adendo) | CSV bruto imutável; hash e versão | Reproduzir transformação sem perda; aprovar contrato de dados |
| DC007 | Definida pelo pesquisador (06/12/2026; adendo) | Identificadores originais e índice de anotação para proveniência, fora dos genes | Impedir vazamento e permitir rastreabilidade; definir chave completa |
| DC008 | Proposta; escolha de trabalho aceita provisoriamente | Particionamento agrupado por paciente | Evitar contaminação entre observações dependentes; comprovar interseções vazias e distribuição adequada |
| DC009 | Proposta; escolha de trabalho aceita provisoriamente | Preservar cinco níveis de malignidade inicialmente | Não excluir incerteza sem hipótese; validar rótulo e finalidade |
| DC010 | Proposta; escolha de trabalho aceita provisoriamente | Indistinguibilidade operacional como meta, qualidade como requisitos simultâneos | Herança de 21/11; requer discussão com Saulo e definição de avaliadores/limiares |
| DC011 | Definida pelo pesquisador (06/12/2026; adendo) | Iniciar pela engenharia de dados, `v0.1.0` | Evitar alterações algorítmicas antes de definir representação; validar roadmap |
| DC012 | Definida pelo pesquisador (06/12/2026; adendo) | GitHub canônico, matriz para acompanhamento, ChatGPT cópias de referência | Evitar versões concorrentes; aprovar organização e publicar por PR |
| DC013 | Definida pelo pesquisador (06/12/2026; adendo) | Dados brutos/processados excluídos do Git até verificação de uso/redistribuição | Evitar exposição; revisar exigências institucionais e configurações de acesso |
| DC014 | Proposta; escolha de trabalho aceita provisoriamente | Avaliação discriminativa pós-geração, sem uso adaptativo de holdout | Salvaguarda herdada; pré-especificar protocolo |
| DC015 | Proposta; escolha de trabalho aceita provisoriamente | Comparação de baselines, incluindo métodos estatísticos e eventualmente neurais | Não pressupor superioridade da evolução; igualar condições pertinentes |

## 4. Pendências científicas e técnicas

| ID | Questão | Evidência / ação necessária |
|---|---|---|
| P001 | Qual script, biblioteca, versão e filtro deram origem ao CSV? | Consultar responsável pela extração; recuperar documentação e condições de uso |
| P002 | As posições das 13 listas identificam a mesma anotação? | Comprimentos verificados; confirmar ordenação da origem antes de assumir correspondência |
| P003 | Por que há 13 nódulos com mais de quatro anotações? | Investigar agrupamento e IDs; não presumir 5–8 radiologistas distintos |
| P004 | Como tratar internalStructure=5? | TCIA documenta ocorrência; decidir curadoria sem imputação arbitrária |
| P005 | Escalas lobulação/espiculação foram corrigidas? | Conferir origem, XML e documentação TCIA |
| P006 | Qual representação e papel da malignidade? | Definir contínuos/ordinais/nominais, condicionamento e alvo |
| P007 | Qual desenho de split e peso das anotações? | Definir população-alvo, grupos, prevalência, protocolo de inferência |
| P008 | Como definir novidade em suporte discreto? | Distinguir coincidências naturais, cópias e genealogia |
| P009 | Quais objetivos, operadores, métricas, baselines e orçamentos? | Pré-especificar após EDA e decisão acadêmica |
| P010 | Quais exigências éticas, de acesso e redistribuição são aplicáveis? | Conferir TCIA, derivado, orientação e normas vigentes |

## 5. Registro técnico verificado (não decisões científicas)

04/12/2026: SHA-256 do CSV `742f927821230fced1459ed19795ed38da093e9d8c921c58a8de606dcc37c7dc`; 2.625 linhas, 17 colunas, 875 pacientes, 13 listas alinháveis por comprimento, 6.789 anotações esperadas. Não foi gerado ou gravado dataset expandido nesta elaboração. Links do GitHub, Drive e matriz confirmados anteriormente. Nenhum código ou experimento novo executado.

### 5.1. Evidências técnicas associadas às propostas (CF05)

Em 06/12/2026, o pesquisador aceitou o parecer CF05 no escopo auditado, com todas as ressalvas, e autorizou a elaboração de minutas CF06. Esse aceite reconhece evidências, não encerra subatividades B4.6–B8.7 nem aprova decisões científicas. A análise baseou-se nos contratos canônicos e em saídas de terminal fornecidas pelo pesquisador; não houve acesso independente à máquina ou aos artefatos privados.

| ID | Evidência operacional reportada / limite |
|---|---|
| DC006 | Impressão de entrada preservada; não aprova contrato científico |
| DC007 | Rastreabilidade preservada; representação candidata exclui identificadores |
| DC008 | Segregação agrupada exploratória; não congela split |
| DC009 | Cinco níveis mantidos; não define finalidade de malignidade |
| DC010 | Nenhuma avaliação de indistinguibilidade executada |
| DC011 | Módulos B1–B8 implementados; sem release |
| DC012 | Baseline e evidências reconciliáveis; CF06 é minuta |
| DC013 | Exclusão do Git e regularização de ACLs reportadas; não equivale a anonimização ou autorização institucional |
| DC014 | EDA restrita ao treino; discriminador não implementado |
| DC015 | Baselines permanecem candidatas; nenhuma comparação executada |

As entradas DC001–DC005, DC006–DC015 e P001–P010 permanecem integralmente preservadas nas tabelas originais. Não atribuir aprovação ao orientador. Ver [registro da Fundação](REGISTRO_DE_IMPLEMENTACAO_DA_FUNDACAO.md).

## 6. Modelo de entrada futura

```text
ID: DCxxx
Data e fonte:
Status: proposta | definida | substituída | rejeitada
Decisão:
Justificativa e alternativas:
Escopo e impacto:
Evidência (ata/link/commit/artefato):
Validação acadêmica (quando aplicável):
Próxima revisão / decisão substituída:
```

Relacionar mudanças ao [contexto](CONTEXTO_CIENTIFICO_DO_PROJETO.md), [roadmap](ROADMAP_DO_PROJETO.md) e matriz experimental. Não registrar aprovação do orientador sem evidência explícita.


## Adendo de transição — CF07, 06/12/2026

CF06 encerrada administrativamente por aceite expresso do pesquisador, com reconciliação dos cinco ambientes registrada em [LNG-EVT0062](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A65:L65). PR #20 integrado; HEAD local reportado `1af6c6aad44cee7431680304a887d1499417db27`, árvore `7050e8e6f54371d2186e7c49b4ad013903c7afac`, 48 caminhos, Git limpo; quatro documentos ratificados no projeto ChatGPT. A validação local utiliza evidência fornecida pelo pesquisador, sem acesso direto à máquina. Contagem histórica após CI do PR #20: 503 casos distintos, 11.347 aprovações acumuladas em 49 suítes por plataforma (47 integrais e duas falhas históricas); não experimentos.

CF07.1–3 aceitas. DC006, DC007, DC011, DC012 e DC013 aprovadas expressamente pelo pesquisador; DC008, DC009, DC010, DC014 e DC015 são escolhas de trabalho provisórias aceitas para planejamento, sem validação acadêmica. CF07.4 consolidada provisoriamente e CF07.5 com parecer condicionado aceito nesta conversa; não equivale a encerramento formal da Fundação. A reunião e as deliberações acadêmicas permanecem pendentes. A autorização de apresentação privada de agregados selecionados é específica à reunião; não é estendida a esta documentação, CI, execução real ou redistribuição. P001–P010 abertas. Nenhuma nova estatística protegida é incluída.

Fundação: 47/57 subatividades aceitas (82,46%); B1–B3 encerradas (3/8), B4–B8 5/7 cada, 8/8 implementadas preliminarmente. F1/F2: planejamento candidato, sem aceite científico; F3–F7 sem execução científica. Zero experimentos e resultados científicos. Versão 0.1.0.dev0 preservada, sem release. Os estados de versões anteriores são fotografias históricas; este adendo registra o estado posterior sem alterar critérios dos contratos.

Ver [Plano integrado CF07–F1/F2](PLANO_CF07_F1_F2.md) e [Registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md).

### Redações aprovadas expressamente (CF07.2)

| ID | Redação aprovada | Limite |
|---|---|---|
| DC006 | O dataset bruto deverá permanecer imutável. Sua identidade será registrada por hash criptográfico, e todas as transformações deverão produzir estruturas derivadas, com proveniência e rastreabilidade documentadas. | Não certifica proveniência, licença ou validade semântica. |
| DC007 | Os identificadores originais e os localizadores das anotações serão preservados para rastreabilidade e agrupamento, mas não integrarão o espaço de atributos gerativos. | Não define genes definitivos, malignidade ou centroide. |
| DC011 | O desenvolvimento seguirá a estratégia incremental estabelecida no roadmap, priorizando a Fundação de Dados e seus requisitos pertinentes antes da implementação do motor evolutivo. | Adendo prospectivo permite exclusivamente prototipação artificial após integração; não encerra B4–B8 nem aprova release. |
| DC012 | O GitHub será a fonte canônica do código e da documentação versionada. A matriz experimental será a referência de acompanhamento das investigações, execuções, resultados e decisões. O Drive será utilizado para custódia autorizada de materiais acadêmicos e evidências, o VS Code para desenvolvimento local e o ChatGPT para apoio científico e tecnológico. | Não presume sincronização automática. |
| DC013 | Dados brutos, dados processados e artefatos protegidos não serão versionados no Git nem transferidos para ambientes externos sem avaliação e autorização específicas. O versionamento utilizará preferencialmente fixtures artificiais, código, configurações e documentação autorizada. | Não certifica anonimização ou conformidade institucional; P010 permanece aberta. |

As cinco propostas restantes não são promovidas a decisões acadêmicas definitivas. A redação original das propostas permanece preservada na tabela da seção 3 e no Git. A afirmação de estados preservados em 5.1 refere-se à fotografia CF05.

## Adendo — percurso artificial F1–F7, 06/12/2026

O pesquisador aceitou expressamente a implementação, CI, resultados e parecer condicionado F7 e autorizou o merge do PR #28 e a consolidação dos cinco ambientes. [PR #28](https://github.com/fmfelipemartins/lung-nodule-ga/pull/28) integrado em `ab137649dce614d46fd0d3c00d871148f233c371`; comparação candidato/merge sem divergências. [CI 47716169447](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47716169447): 605/605 em Ubuntu e Windows; fotografia pós-PR28: 20.495 aprovações acumuladas, 63/65 suítes integralmente aprovadas, duas falhas históricas. Matriz LNG-EVT0076–0077 conferida. Ver [síntese e parecer](../metodologia/SINTESE_TRILHA_ARTIFICIAL.md).

F1/F2 planejamento provisório; F3 motor contínuo e persistência inicial; F4 ablações, Energy Swap e nichos; F5 representação mista; F6 comparação de 13 braços; F7 robustez, sensibilidade, avaliação e replay. Todo o percurso é exclusivamente artificial, com escolhas de engenharia provisórias; nenhum experimento científico real ou acesso a holdout. Resultados negativos preservados: não demonstrada superioridade evolutiva; novidade não garante fidelidade nem indistinguibilidade. GMM e condicional são baselines competitivos. Divergência histórica de nichos localizada na primeira proposta G3 ID 208, sobreviventes G29, progenitores G30; causa elementar pendente. Não se afirma equivalência binária.

Fundação 47/57 aceites, B1–B3 encerradas, B4–B8 abertas; dez subatividades remanescentes. P001–P010 e DC008/009/010/014/015 permanecem abertas/provisórias; DC001–007 e DC011–013 preservadas. Nenhum critério de aceite ou decisão científica é alterado. F1–F7 científicos permanecem propostas. O parecer de percurso artificial é favorável condicionado; fechamento administrativo depende de reconciliação verificada. Drive e referências locais/ChatGPT não se presumem sincronizados; confirmar custódia, HEAD e cópias. Versão 0.1.0.dev0 preservada; sem release. Não se amplia autorização restrita da EDA nem se autoriza execução real.

## Adendo candidato — deliberações do pesquisador P001–P010, 06/12/2026

**Minuta, não vigente.** Origem: aceites expressos do pesquisador nesta conversa, posteriores à reconciliação F7 (LNG-EVT0082). Os registros anteriores são fotografias históricas. Não atribuir aprovação ao orientador. A aceitação de princípios não comprova fatos não verificados, não encerra critérios CB nem autoriza execução. Status propostos para formalização: oito pendências deliberadas no escopo do pesquisador, duas condicionadas.

| ID | Deliberação expressa | Limite / próxima ação |
|---|---|---|
| P001 | Aceitar `lung_nodule_image_metadata.csv` como fonte oficial de trabalho; dispensar recuperação da extração original como bloqueio autônomo; preservar bruto e rastreabilidade. | Não certifica proveniência, autoria ou licença; P010 permanece. |
| P002 | Cada lista contém avaliações do mesmo caso; pesquisador declara que não consegue garantir identidade do médico entre casos nem correspondência das posições dentro do mesmo caso. | **Condicionada.** Comprimentos compatíveis não comprovam semântica; índice posicional não identifica médico. Decidir com Saulo se referência posicional + sensibilidade é admissível; rever CB4-19 explicitamente se aprovada. Não afirmar que listas estão necessariamente desalinhadas. |
| P003 | Preservar todas as quantidades observadas, inclusive mais de quatro; não excluir por multiplicidade. | Não inferir número de médicos distintos; rastrear valores e posições. |
| P004 | Preservar código 5 de Internal Structure como categoria nominal de significado desconhecido; não imputar, corrigir ou excluir. | Não validar significado clínico; domínio gerativo ainda a deliberar. |
| P005 | Preservar unidades e escalas de origem, sem conversão ou inversão não fundamentadas; lobulação/espiculação ordinais; escalonamento matemático ajustado apenas no treino. | Não afirmar unidades físicas ou direção clínica não verificadas; restringir plausibilidade a evidências disponíveis. |
| P006 | R-GEO: três contínuos (diâmetro, área, volume); R-SEM: seis ordinais e dois nominais; R-MIX: onze genes; IDs/centroide fora dos genes; cinco níveis de malignidade preservados mas fora do gerador inicial. | Representações candidatas; uso multivariado condicionado a P002. Não escolher ordem obrigatória, domínio do código 5 ou uso futuro de malignidade sem deliberação. |
| P007 | Split por paciente 70/15/15 (proporções-alvo), peso uniforme por anotação, preservar vínculos, transformações só treino, sensibilidade posterior a pesos por nódulo/paciente. | Auditar e congelar manifesto; reconhecer EDA global histórica, impedir ajuste adaptativo pelo holdout; não declarar independência de linhas. |
| P008 | Distinguir novidade geométrica, combinatória e genealógica; distâncias tipadas, coincidências integrais, não penalizar coincidências categóricas naturais indiscriminadamente. | Avaliar com fidelidade/plausibilidade/indistinguibilidade; não confundir novidade com privacidade; pesos/limiares em protocolo. |
| P009 | Indistinguibilidade operacional, fidelidade, novidade e plausibilidade; NSGA-II inicial, inicialização empírica e operadores tipados; baselines apropriados; discriminador pós-geração; desenho controlado, populações completas, resultados negativos preservados. | Pré-especificar objetivos, restrições, mecanismos, métricas, orçamento, repetições e limiares por protocolo. Não copiar hiperparâmetros artificiais; avaliação multivariada depende de P002. |
| P010 | Uso restrito à pesquisa autorizada; custódia protegida; não publicar bruto/processado; excluir IDs dos genes; divulgação agregada sujeita a revisão; sintéticos não automaticamente anônimos. | **Condicionada.** Confirmar condições de uso da fonte e do derivado, exigências éticas e institucionais com Saulo/instâncias pertinentes; publicação sintética requer análise e autorização próprias. Nenhuma dispensa presumida. |

### Atualização candidata das cinco decisões provisórias

| ID | Estado proposto | Escopo e condição |
|---|---|---|
| DC008 | Definida pelo pesquisador; validação acadêmica pendente | P007: paciente, 70/15/15, peso por anotação; congelamento depende de auditoria. |
| DC009 | Definida pelo pesquisador; validação acadêmica pendente | P006: cinco níveis preservados, fora do processo gerativo inicial; suspeita radiológica não é diagnóstico. |
| DC010 | Definida pelo pesquisador; validação acadêmica pendente | P008/P009: indistinguibilidade operacional e qualidade; BA próxima de 0,5 não é prova geral. |
| DC014 | Definida pelo pesquisador; validação acadêmica pendente | P009: avaliação discriminativa pós-geração, sem integração automática ao fitness e sem ajuste no holdout. |
| DC015 | Definida pelo pesquisador; validação acadêmica pendente | P009: baselines empírico, marginal, estatísticos adequados ao tipo e eventual neural; sem superioridade presumida. |

DC001–007 e DC011–013 preservadas, particularmente DC002 (orientação de Saulo). A mudança de interpretação operacional da expansão requer deliberação própria; não se reinterpreta a orientação como autorização de inventar pares. F1–F7 científicos continuam Proposta. Fundação 47/57; nenhum aceite CB novo. Ver [adendo contratual candidato](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md), [plano candidato](../metodologia/PLANO_TRANSICAO_DADOS_REAIS.md) e pauta acadêmica de apoio. Nenhuma aprovação externa, alteração de split, execução real, merge ou release nesta elaboração.

## Adendo candidato — nova deliberação P002/P010

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

| ID | Decisão expressa do pesquisador | Limite e próxima ação |
|---|---|---|
| P002 | Adotar expansão simultânea por posição como referência operacional; preservar todas as avaliações, sem consenso, com rastreabilidade paciente/nódulo/posição; analisar sensibilidade a pareamentos alternativos intranódulo. | Identidade de médico e correspondência intranódulo não comprovadas, inclusive geometria. `semantic_alignment_confirmed=false` permanece. Não pressupor independência ou distribuição conjunta clínica verdadeira. Ratificar com Saulo; aprovar redação contratual; pré-especificar sensibilidade. |
| P010 | Dispensar como requisito interno autônomo de transição e retirar da lista ativa de deliberações. | Não apagar ID/histórico, não declarar regularidade, dispensa ética, licença ou autorização. Condições externas aplicáveis continuam obrigatórias no escopo de cada operação; em caso de dúvida material sobre autorização, não executar a operação afetada. |

Esta seção candidata atualiza a interpretação dos estados da seção anterior; as demais entradas P e DC permanecem. DC002 não é alterada. Pareamento hipotético não autoriza inventar perfis de médicos, nem implica que os dados realmente estejam desalinhados. Os 9/9 aceites do pesquisador não encerram as pendências formais acadêmicas. Revisão dos critérios em [adendo](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md) e plano em [transição](../metodologia/PLANO_TRANSICAO_DADOS_REAIS.md).


## Adendo factual — T3.5 integrada, reconciliação pendente (07/12/2026)

Registro tecnológico autorizado em G-T3.5-E, após aceite expresso CT3.5-01–14 e merge controlado do PR #35. Não promove as minutas científicas anteriores, não altera contratos aceitos ou encerra T3.5/T3. Fonte: [registro de reconciliação](REGISTRO_RECONCILIACAO_T3_5.md), [LNG-EVT0098](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A101:L101).

Aceite operacional expresso do pesquisador: CT3.5-01–14, ressalvas AT3.5-01 (preparo anterior à recusa tardia), reserva sem ledger integral, equivalência de agregados, persistência por recibos e oráculos, memória não medida e tempos observacionais. Condição CT3.5-01 satisfeita por 93/93 blobs históricos e duas minutas preservadas; merge PR #35 confirmado. CT3.5-15 permanece pendente. Nenhuma nova DC científica, aprovação acadêmica ou alteração de P001–P010/CB. P002 A+C segue referência operacional hipotética, não confirmação semântica; P010 permanece dispensa interna sem afastar obrigações aplicáveis. Sem autorização de processamento real, holdout, release ou T4–T6.

## Deliberação do pesquisador — ENT-06.5-FINAL

Para o protótipo exploratório, o pesquisador responsável ratificou A+C, R-GEO, expansão de uma amostra por anotação, curadoria `preserve-only`, segregação 70:15:15 por paciente, preservação do holdout e o protocolo experimental implementado. A apresentação ao orientador e a discussão acadêmica definitiva foram programadas para depois da etapa 08. Este registro atribui as decisões exclusivamente ao pesquisador.

A+C permanece hipótese operacional, com `semantic_alignment_confirmed = false`, incerteza sobre unidades geométricas e histórico de EDA global preservados. A investigação aprofundada de licenciamento fica fora das entregas do protótipo. As condições obrigatórias de uso, ética e autorização devem ser verificadas para a operação pretendida. O [adendo do protótipo](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md#adendo-local-ent-065-final--recorte-exploratório-do-protótipo) registra a regra interna condicional e as evidências que ainda bloqueiam a execução real.

## Deliberação operacional — perfil local de 06.6 (08/12/2026)

O pesquisador dispensou contas adicionais, separação de autoridades por conta e provisionamento obrigatório em HKLM para o protótipo. A execução exploratória local exige autorização expressa para a operação, comprovação das condições obrigatórias aplicáveis e custódia privada. Esta decisão preserva os critérios científicos e as aprovações externas exigíveis. O procedimento e os limites de acesso constam no [adendo de 06.6](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md#perfil-local-do-protótipo-066-08122026).

Por deliberação posterior, o pesquisador retirou da preparação, da execução e da leitura do perfil local a exigência tecnológica de comprovação documental do enquadramento ético. O enquadramento do CSV permanece não determinado, no âmbito documental e acadêmico externo à aplicação. Esta revisão registra a remoção do bloqueio interno e preserva as obrigações éticas, legais e institucionais efetivamente aplicáveis. A autorização expressa do pesquisador, o protocolo científico congelado e os controles de integridade, segregação e custódia permanecem em vigor.

### Revisão da alocação discriminativa de 06.6

A primeira execução concluiu 50 fluxos e persistiu 3.200 indivíduos finais. A avaliação parou em `EVAL-ROLE-SIZE` porque V3, na semente 101, atingiu 86 anotações com grupos completos. O recibo `FAILED` e o teto original de 80 permanecem registrados no acervo da primeira tentativa.

O pesquisador autorizou substituir o teto fixo pelo limite de 63 mais o tamanho do maior grupo de paciente ainda elegível no início do papel. Preservam-se o alvo de 64, a ordem por semente, o primeiro prefixo de grupos completos, a disjunção V1–V4 e a ausência de reamostragem. Os limites de trabalho da avaliação são calculados antes das métricas com os tamanhos efetivos das alocações nas cinco sementes. A revisão mantém SG01, o holdout e o protocolo gerativo. A retomada em destino distinto pode reutilizar a geração somente após conferir o manifesto original, as evidências de geração, o código gerativo, o selo de entrada e a equivalência da agenda.

Em 06.7–06.8, a auditoria confirmou a reutilização integral da geração, a separação dos acervos e a completude da avaliação revisada. A etapa 06 foi encerrada como piloto exploratório após o aceite de 06.6 pelo pesquisador. O parecer privado registra a novidade observada, a evidência desfavorável à indistinguibilidade operacional de M01 no painel ensaiado e os limites da inferência e de C-E. A hipótese A+C, as ressalvas sobre unidades e a proteção do holdout permanecem registradas. [Encerramento no roadmap](ROADMAP_DO_PROJETO.md#encerramento-da-etapa-06--piloto-experimental-real-08122026)

## Deliberação operacional — R-SEM9 e consolidação 09B (10/12/2026)

O pesquisador autorizou a modalidade integral e a execução exploratória protegida, preservando a representação R-SEM9, os cinco métodos, sementes, papéis de validação, métricas e avaliação pós-geração. Autorizou preservar o mesmo notebook demonstrativo e manter a comparação A/B exclusivamente interna. O [protocolo prévio](../metodologia/PROTOCOLO_SEM9_09B.md) permanece inalterado. O [registro 09B](REGISTRO_CONSOLIDACAO_SEM9_09B.md) distingue evidência tecnológica, análise privada e propostas futuras. Consolidação 09B.5 autorizada sem nova intervenção científica, divulgação de resultados, merge ou release. Nenhuma alteração de P001–P010, DC anteriores, critérios CB ou ratificação acadêmica implícita; R-SEM9 é recorte exploratório, não substituição definitiva dos recortes históricos.

## Deliberação de distribuição — Etapa 10 (10/12/2026)

O pesquisador confirmou que manter o repositório público é uma decisão intencional e autorizou preparar os metadados da versão 0.3.0. Esta deliberação se limita à visibilidade e preparação tecnológica. A autorização histórica de distribuição da edição agregada R-GEO foi restrita ao repositório privado; sua extensão ao público e inclusão na nova release exigem revisão e autorização específica, sem presumir atendimento a condições de uso ou exigências institucionais. PP01–PP10 e DC013 permanecem inalteradas. Nenhuma autorização de divulgação de dados ou artefatos reais, merge ou release decorre da 10.2. Preservar o protocolo interno de sementes e os resultados privados, sem nova intervenção científica.

## Ratificação específica e publicação — Etapa 10.4 (10/12/2026)

Em 10/12/2026, o pesquisador ratificou expressamente a distribuição pública exclusivamente da edição agregada histórica R-GEO existente, observadas as condições de uso e exigências institucionais aplicáveis, e autorizou a integração do PR #40, tag e release. A ratificação não abrange outros artefatos reais nem certifica conformidade independente. PP01–PP10 e DC013 permanecem aplicáveis; dados brutos, derivados individuais, relatórios reais protegidos, notebook real R-SEM9 e comparação A/B permanecem em custódia local.

A [release v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.3.0) (ID 476630158) foi publicada em 10/12/2026 às 12:21:59 UTC (09:21:59 em Fortaleza), marcada Latest, sem draft ou pre-release e sem anexos adicionais. A tag `v0.3.0` aponta para o merge `7d234c1fb24d8720d2e4001e255ff781b92b73ed` do PR #40, com árvore `4d19a143d85f4b23237b86f27b07f00b589a78ed` idêntica à do candidato validado. A tag v0.2.0 permanece em `e7ed767f2b422e8023a2067c3be7c3902cb3b216`. A release não será retagueada por esta reconciliação documental. A decisão de distribuição e o marco tecnológico não ratificam hipóteses, resultados, licenças ou aprovações acadêmicas. Preservar as limitações de A+C, malignidade radiológica e holdout. Nenhuma mudança de algoritmo, fitness, sementes ou protocolo; nenhuma autorização geral de publicação de agregados.

## Ratificação específica — edição agregada real integral R-SEM9 (10/12/2026)

O pesquisador ratificou expressamente a distribuição pública da edição agregada auditada do notebook real integral R-SEM9 e autorizou criação de branch dedicada e Pull Request, preservando as tags, a implementação científica e os demais artefatos protegidos. A autorização precedeu o push do [commit 6a6a215](https://github.com/fmfelipemartins/lung-nodule-ga/commit/6a6a215a9ca59a41c3000f4f3ca7b5bac1003e6e), após revisão humana 9/9 e auditoria do recibo local 16/16 reportadas pelo pesquisador. Não autoriza merge automaticamente. Ver [edição agregada R-SEM9](../../notebooks/Lung_Nodule_GA_Demo_SEM9_Real_Agregados.ipynb) e [registro 09B](REGISTRO_CONSOLIDACAO_SEM9_09B.md). A ratificação é específica à edição agregada auditada, observadas as condições de uso e exigências institucionais aplicáveis; não constitui certificação independente de conformidade, anonimização ou validação clínica. PP01–PP10 e DC013 permanecem aplicáveis. CSV, derivados individuais, notebook original, relatórios privados, recibo local e comparação A/B permanecem protegidos. Nenhuma nova geração, alteração de fitness, protocolo, dependências, holdout ou tag.

## DC016 — Delimitação científica do mestrado (12/12/2026)

**Origem e estado:** decisão expressa do pesquisador em 12/12/2026, com formalização documental autorizada; definida no âmbito da condução da pesquisa. Não se atribui esta deliberação ao orientador. A integração do candidato depende de autorização própria; este registro não declara merge ou aprovação acadêmica.

**Decisão:** todas as atividades desenvolvidas com o dataset Iris, incluindo os projetos Iris Generativa/NatGenAI e Iris GA Minimal, implementações, experimentos, avaliações, resultados, relatórios, matrizes e formulações, têm natureza exclusivamente didática e formativa. Não integram a investigação científica do mestrado. Não utilizar esses trabalhos como referências bibliográficas, trabalhos relacionados, antecedentes científicos ou experimentais, resultados preliminares, evidências de mérito ou validade metodológica, baselines, hipóteses confirmadas ou contribuições da qualificação, dissertação e publicações decorrentes.

**Efeitos:** a pesquisa tem identidade própria no domínio Lung Nodule. A formulação, a pertinência de métodos e as escolhas metodológicas devem ser fundamentadas diretamente na literatura científica pertinente, nas propriedades dos dados e nas evidências próprias do Lung Nodule GA, observados seus escopos e limitações. Referências primárias estudadas também no percurso didático continuam candidatas por mérito próprio. Preservar aprendizagem e rastreabilidade de engenharia, sem transferir conclusões. Os cenários artificiais do próprio Lung Nodule GA não são excluídos por esta decisão; distinguir validação tecnológica, exploração e avaliação científica.

**Reconciliação:** DC001 conserva a escolha do dataset pulmonar, mas sua caracterização histórica da Iris não tem vigência científica; DC003 conserva a independência dos projetos e o histórico didático. DC010, DC014 e DC015 mantêm as deliberações próprias do Lung Nodule GA, com fundamentação independente e avaliação acadêmica pendentes; esta decisão não aprova retrospectivamente problema, objetivos, hipóteses ou métodos. DC002 e demais decisões, PP01–PP10/DC013 e limites de P002/P010 permanecem preservados. O acervo em `docs/legado/` deixa de integrar o conjunto de fontes científicas admissíveis. Referências históricas a TR e ACL nos contratos documentam engenharia, não evidência científica.

**Limites e próxima revisão:** nenhum protocolo, algoritmo, parâmetro, split, configuração, teste, notebook, resultado, dado, tag ou release é alterado; não há reexecução ou nova validação. Preservar resultados próprios, inclusive negativos e inconclusivos, sem presumir superioridade evolutiva, anonimização, validade clínica ou reserva historicamente intocada. A adequação acadêmica, a reconciliação administrativa e a fundamentação independente da identidade científica seguem intervenções próprias. Nenhuma ampliação de autorização de acesso, transferência ou divulgação decorre desta decisão.
