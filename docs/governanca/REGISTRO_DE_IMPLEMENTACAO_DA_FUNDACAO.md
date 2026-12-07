# Registro de implementação da Fundação de Dados

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Revisão candidata:** 0.7 · 06/12/2026 — requisitos após P002/P010 **[MINUTA — não vigente]**
**Escopo:** registrar evidências operacionais e auditoria CF05; nenhum novo processamento, aceite de subatividade, divulgação ou release nesta revisão.

## 1. Estado

Fundação de Dados: 8/8 blocos com implementação tecnológica integrada, 3/8 formalmente encerrados (37,5%); 47/57 subatividades aceitas nos respectivos escopos (82,46%): B1 8/8, B2 e B3 7/7 cada, B4–B8 5/7 cada. Esses denominadores não medem progresso científico. F1–F7: 0/7. v0.1.0 permanece proposta.

A [baseline tecnológica B8](https://github.com/fmfelipemartins/lung-nodule-ga/tree/93052c13dd66e26f8892dc129e9c68131898ebd1) de 05/12/2026 possui commit `93052c13dd66e26f8892dc129e9c68131898ebd1`, árvore `29b80f0ad789814b7e21587f64a1e1593b61835b`, 47 blobs (699.896 bytes). A suíte nessa fotografia contém 503 casos distintos; a [CI definitiva](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47579962227) aprovou 503/503 em Windows e Ubuntu no candidato `036b8152ddeda3fc98bfe22f83e2ae47553d9cf8`, cuja árvore é idêntica à do merge. Não houve execução adicional no SHA de merge.

B1 permanece encerrada conforme [registro específico](REGISTRO_DE_IMPLEMENTACAO_B1.md). B2/B3 encerradas nos escopos descritos no [roadmap](ROADMAP_DO_PROJETO.md). O acervo histórico B2/B3 contém 17 objetos; PA01 resolvida por adendo preservando o parecer original, com aceite G-RA-07.

| Bloco | Implementação e teste artificial | Estado formal |
|---|---|---|
| B4 | Expansão simultânea, localizadores e preservação dos vínculos; [PR #13](https://github.com/fmfelipemartins/lung-nodule-ga/pull/13), 244 casos | 5/7; B4.6–B4.7 pendentes |
| B5 | Curadoria não destrutiva, diagnósticos e reconciliação; [PR #14](https://github.com/fmfelipemartins/lung-nodule-ga/pull/14), 323 casos | 5/7; B5.6–B5.7 pendentes |
| B6 | EDA e representação candidata; [PR #15](https://github.com/fmfelipemartins/lung-nodule-ga/pull/15), 379 casos | 5/7; B6.6–B6.7 pendentes |
| B7 | Split agrupado artificial, manifesto e validação; [PR #16](https://github.com/fmfelipemartins/lung-nodule-ga/pull/16), 443 casos | 5/7; B7.6–B7.7 pendentes |
| B8 | Consolidação transversal e recibos de partição; [PR #17](https://github.com/fmfelipemartins/lung-nodule-ga/pull/17), 503 casos | 5/7; B8.6–B8.7 pendentes |

## 2. Evidências de B4–B8

| Bloco | PR | CI (Windows / Ubuntu) | Merge |
|---|---|---|---|
| B4 | [#13](https://github.com/fmfelipemartins/lung-nodule-ga/pull/13) | [47569397717](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47569397717): 244/244 em cada | `d9f51c12a37e02b2b21af1103ea7ed9af64efc19` |
| B5 | [#14](https://github.com/fmfelipemartins/lung-nodule-ga/pull/14) | [47571259294](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47571259294): 323/323 em cada | `9659398a45aaab6e0abcbe5630169ce4958e2ed4` |
| B6 | [#15](https://github.com/fmfelipemartins/lung-nodule-ga/pull/15) | [47574819288](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47574819288): 379/379 em cada | `aec6f416615d60b3bfffda68bd63ac9a56236ed7` |
| B7 | [#16](https://github.com/fmfelipemartins/lung-nodule-ga/pull/16) | [47577107659](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47577107659): 443/443 em cada | `8312a669c18dab55b3760a093d9ac17e8c544a29` |
| B8 | [#17](https://github.com/fmfelipemartins/lung-nodule-ga/pull/17) | [47579866645](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47579866645): 502/503 em cada; [47579962227](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47579962227): 503/503 em cada | `93052c13dd66e26f8892dc129e9c68131898ebd1` |

A execução inicial de B8 falhou nos dois sistemas em `test_contract[diagnostics]` por ausência da expressão “sem renumerar” no contrato de consolidação. A correção documental está no candidato definitivo. Preservam-se ambos os resultados. As CIs avaliaram candidatos de PR, cujas árvores foram preservadas nos merges; não são execuções adicionais no SHA dos merges. Os resultados são validação de engenharia com fixtures artificiais, não resultados científicos.

Contagem histórica até B8 (antes da CI de G-RA-03): 40 execuções de suíte por plataforma, das quais 38 integralmente aprovadas e duas com uma falha cada; 6.820 aprovações acumuladas (564 locais e 6.256 remotas), não casos distintos, evoluções independentes, benchmarks ou resultados científicos. À fotografia G-RD-02 (28 execuções, 2.032 aprovações) somam-se 12 execuções, 4.788 aprovações e duas falhas históricas de B4–B8.

## 3. Contratos e limites

- B4: uma anotação por amostra, expansão simultânea, quatro identificadores de origem e localizadores. Comprimentos compatíveis não comprovam alinhamento semântico.
- B5: política preliminar não destrutiva, sem correção, exclusão ou imputação arbitrária. Diagnósticos e limitações preservados.
- B6: estatísticas por natureza de atributo, dependências e representação candidata de 11 genes; papel da malignidade e centroide ainda em discussão. Notebook artificial não equivale à execução em kernel Jupyter ou à EDA protegida.
- B7: segregação artificial por paciente, algoritmo determinístico e configuração explícita, com manifesto e validação. Não há partições reais aprovadas.
- B8: preparação e validação de visões/recibos de partição e EDA restrita ao treino. Hashes não são assinatura, autenticação ou controle de acesso; validação local isolada não comprova completude global. O custodiante deve validar o conjunto integral.

Consulte os contratos em [docs/dados](../dados/) e a política [PP01–PP10](POLITICA_PROTECAO_DADOS.md). Não há motor evolutivo, experimentos Lung Nodule, evidência de indistinguibilidade ou release.

## 4. Encerramento administrativo G-RA-02B — fotografia histórica

G-RA-02B foi aceito pelo pesquisador em 06/12/2026. PA08–PA12 encerradas: 25/25 objetos no [acervo privado B4–B8](https://drive.google.com/drive/folders/1ITUA9FyQmSEXRfRP8yAiZ4y6jhxxRUsO), 882.273 bytes, hashes e tamanhos integralmente conferidos após recuperação independente do Drive; inventário SHA-256 `ecc105145b10ae05a5f42a68326b669514f40db5b76904d75ccaf79df9d8d541`. Permissões privadas verificadas; triagem por seis padrões sem sinalizações, sem certificação de ausência de informações sensíveis. Restavam 43 pendências (7 administrativas, 16 tecnológicas, 10 científicas P001–P010 e 10 propostas DC006–DC015). Naquela fotografia, a matriz, o clone local e as referências ChatGPT ainda exigiam reconciliação; PA01–PA07 permaneciam abertas. Nenhuma autorização de uso do CSV real, mudança científica, merge ou release decorre da atualização documental.

| Objeto | Quantidade |
|---|---:|
| Registros de integração PR13–PR17 | 5 |
| Registros estruturados CI | 6 |
| Logs Windows e Ubuntu | 12 |
| Manifesto tecnológico | 1 |
| Inventário | 1 |
| Total | 25 |

[Inventário preservado](https://drive.google.com/file/d/1E-Mni4xz7A7yNTlpIxCUq6gK-Gy6fqxA/view). [Manifesto tecnológico](https://drive.google.com/file/d/1jCZcosBU-Tktw6ER7UtY6lLEMsya0ytk/view). O inventário original mantém seu estado textual de pré-transferência para preservar o hash; o aceite posterior é registrado aqui, não por reescrita do inventário. Os 24 objetos e o próprio inventário foram verificados por leitura independente das cópias recuperadas do Drive. A coleta local reportou zero divergências em relação aos 12 hashes anteriores. Permissões verificadas: proprietário exclusivamente, sem compartilhamento. Triagem de padrões e inspeção contextual não certificam anonimização. Nenhum dado clínico real foi acessado nesta reconciliação.

PA08 (B4), PA09 (B5), PA10 (B6), PA11 (B7), PA12 (B8): encerradas por aceite expresso do pesquisador em 06/12/2026. O aceite administrativo, isoladamente, não encerrava B2–B8; B2 e B3 foram encerradas posteriormente pelos respectivos aceites.

## 5. Inventário histórico após G-RA-02B (43)

| ID | Descrição |
|---|---|
| PA01 | Atualizar parecer parcial histórico B2/B3 (RD-PAR-01) |
| PA02 | Substituir referências desatualizadas no ChatGPT |
| PA03 | Adicionar referências de componentes da Fundação |
| PA04 | Auditar referências e inventário |
| PA05 | Sincronizar clone local |
| PA06 | Executar e verificar suíte local |
| PA07 | Reconciliação agrupada e registros finais |

16 tecnológicas: B2.3A (identidade criptográfica), B2.3B (estrutura protegida), B2.3C (manifesto real), B2.7; B3.6 e B3.7; B4.6 e B4.7; B5.6 e B5.7; B6.6 e B6.7; B7.6 e B7.7; B8.6 e B8.7. Preservar dependências, escopos e autorizações. Nenhuma execução protegida implícita.

10 científicas P001–P010 e 10 propostas DC006–DC015: conteúdo e estado preservados integralmente no [registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md). Não renumerar ou alterar por reconciliação.

## 6. Continuidade — fotografia G-RA-03

Na fotografia G-RA-03, a revisão documental estava em branch dedicada, sem merge antecipado, e PA01 permanecia aberta. G-RA-04: matriz; G-RA-05: sincronização e suíte local; G-RA-06: referências ChatGPT; G-RA-07: verificação administrativa final. Evitar duplicação de controles e concentrar registros necessários à pesquisa. F1 e operações reais dependem de deliberação própria.


## 7. Fotografia histórica após encerramento de B3 (anterior à CF)

G-RA-01–07 encerrada por aceite ([LNG-EVT0036](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A39:L39)); PA01–PA12 resolvidas, 17 objetos históricos B2/B3 e 25 B4–B8 preservados. G-RA-05 ([LNG-EVT0032](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A35:L35)) registra a sincronização local aceita em 06/12/2026 para `542bbb57bd322a26573547f6b7b60c0d788b9b70`, 48 caminhos e 503/503 testes em 22,46 s, conforme terminal fornecido, sem acesso direto à máquina. Em 06/12/2026: B2.3A confirmou identidade binária; B2.3B confirmou compatibilidade estrutural; B2.3C produziu manifesto protegido, mantido localmente, sem transferência; B2.7 encerrou B2 com ressalvas. B3.6 reutilizou a evidência de B2.3B sem repetir ingestão; B3.7 encerrou B3. O aceite está registrado em [LNG-EVT0042](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A45:L45) e [LNG-EVT0046](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A49:L49). A revisão não autoriza novo processamento, expansão, divulgação, merge ou release. Fotografia antes da CI desta revisão: 503 casos distintos, 8.329 aprovações acumuladas em 43 execuções de suíte por plataforma (41 integrais aprovadas, duas falhas históricas; 1.067 aprovações locais e 7.262 remotas). Nenhuma operação protegida é caso de teste automatizado ou experimento científico.

| Grupo | Pendências |
|---|---:|
| Administrativas | 0 |
| Tecnológicas | 10 |
| Científicas P001–P010 | 10 |
| Propostas DC006–DC015 | 10 |
| Total | 30 |

Tecnológicas: B4.6/B4.7, B5.6/B5.7, B6.6/B6.7, B7.6/B7.7, B8.6/B8.7. P001: código de extração indisponível segundo premissa provisória do pesquisador; P002: alinhamento posicional informado provisoriamente, não comprovado pelo loader; P010: consulta institucional adiada, sem dispensa ética formal. Condições de custódia e uso declaradas pelo pesquisador para B2.3, sem auditoria independente; licença específica do derivado não integralmente verificada. P001–P010 permanecem pendentes; DC006–DC015 permanecem propostas. A próxima etapa é a deliberação de B4.6 após revisão documental, sem autorização automática para expansão, curadoria, EDA ou split.

## 8. CF05 — evidências operacionais reconhecidas, com ressalvas

Baseline local reportada e main reconferida em CF06: `f872f55f73568a17dd80833ed86789c5ebd7059a`; árvore local reportada `aae417cc572107c24c42743f11b9a2fa4d94f880`; CPython 3.11.18. Em 06/12/2026, o pesquisador aceitou o parecer CF05 no escopo auditado, com todas as ressalvas, e autorizou a elaboração de minutas CF06. Esse aceite reconhece evidências, não encerra subatividades B4.6–B8.7 nem aprova decisões científicas. A análise baseou-se nos contratos canônicos e em saídas de terminal fornecidas pelo pesquisador; não houve acesso independente à máquina ou aos artefatos privados.

### 8.1. Sequência e evidências

| Etapa | Evidência de terminal | Limite |
|---|---|---|
| Validação artificial integrada | CONSOLIDACAO_OPERACIONAL_CONDICIONAL | Fixture; não nova suíte pytest |
| Validação protegida | CONSOLIDACAO_OPERACIONAL_CONDICIONAL | Execução exploratória; alinhamento assumido, não comprovado; permissão local declarada |
| Regularização da custódia | ACLs e proprietários apresentados; exclusão do Git | Não certifica acesso externo, criptografia ou isolamento independente |
| Auditoria de persistência | INTEGRIDADE_PERSISTIDA_VERIFICADA | Consistência local dos inventários e marcador, não autenticidade independente |
| Resumo EDA | RESUMO_CANDIDATO_REVISAO_LOCAL | Somente treino; divulgação não aprovada; parte das distribuições retida |
| CF05 | Parecer aceito pelo pesquisador | Aceite do parecer, não das subatividades nem de ciência |

A execução local protegida, exploratória e condicional reportou expansão posicional, curadoria não destrutiva, segregação agrupada por paciente, materialização e revalidação do treino e EDA restrita ao treino. A auditoria posterior, somente de leitura, reportou consistência dos inventários e do marcador de conclusão. As ACLs e a propriedade apresentadas foram revisadas após regularização; não há certificação de isolamento independente, criptografia ou ausência de sincronização externa. O processamento não constitui experimento científico, nova suíte de testes ou validação acadêmica.

### 8.2. Critérios pendentes (sem rebaixamento)

| Critério | Avaliação | Evidência / condição restante |
|---|---|---|
| CB4-19 / B4.6 | Condicional | Estrutura e rastreabilidade reportadas; P002/P010 não satisfeitas integralmente |
| CB4-20 / B4.7 | Pendente | Deliberação explícita e requisitos B4.6 |
| CB5-19 / B5.6 | Condicional | preserve-only-v0.1 executada; P003–P005, P002/P010 e B4 condicionam aceite |
| CB5-20 / B5.7 | Pendente | Auditoria e aceite após requisitos |
| CB6-19 / B6.6 | Parcial | EDA de treino reportada; complementação local e condições de uso |
| CB6-20 / B6.7 | Pendente | Deliberação e aceite no escopo científico pertinente |
| CB7-19 / B7.6 | Condicional | Manifesto exploratório persistido; protocolo, distribuição autorizada e congelamento pendentes |
| CB7-20 / B7.7 | Pendente | Deliberação e aceite |
| CB8-19 / B8.6 | Parcial | Persistência e auditoria reportadas; reconciliação documental não efetivada |
| CB8-20 / B8.7 | Pendente | Auditoria final, decisão explícita de encerramento e release |

P001–P010 permanecem pendentes e DC006–DC015 permanecem propostas. P002 e P010 não estão comprovadas; unidades e escalas continuam não confirmadas, e a política de curadoria é provisória. A identidade de atribuições com o split exploratório anterior não foi demonstrada. O holdout não está cientificamente congelado nem é historicamente intocado. O relatório EDA não tem divulgação aprovada; interpretação nominal, contingências, centroide e agrupamentos permanecem a complementar localmente. Nenhuma nova estatística protegida, identificador individual, hash de artefato privado, caminho de custódia real, manifesto ou registro de treino é incluído nesta revisão. As condições e critérios dos contratos permanecem inalterados.

Progresso formal inalterado: Genesis 16/16; ACL 24/24; Fundação 47/57 (82,46%), B1–B3 encerradas (3/8), B4–B8 5/7 cada. F1–F7 não iniciadas; zero experimentos, execuções científicas e resultados experimentais. Versão 0.1.0.dev0 preservada; v0.1.0 proposta, sem release.

LNG-EVT0053 é o último evento oficial verificado antes desta minuta. Os totais históricos reconciliados nesse evento são 503 casos distintos, 10.341 aprovações acumuladas em 47 execuções por plataforma (45 integrais aprovadas e duas falhas históricas). As execuções CF não alteram tais totais. A atualização da matriz depende de autorização e verificação posteriores.

## 9. Próximo marco

CF06: preparar revisão documental agrupada em branch dedicada apenas após autorização; revisar novos conteúdos por PP07, preservar estados formais, realizar CI artificial, auditar diff, solicitar merge separado e reconciliar matriz/Drive/referências após operações confirmadas. Complementar a EDA localmente sem consultar holdout. CF07 e F1–F7 permanecem condicionadas. Não executar novamente o CSV para repetir evidências já reportadas.


## Adendo de transição — CF07, 06/12/2026

CF06 encerrada administrativamente por aceite expresso do pesquisador, com reconciliação dos cinco ambientes registrada em [LNG-EVT0062](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A65:L65). PR #20 integrado; HEAD local reportado `1af6c6aad44cee7431680304a887d1499417db27`, árvore `7050e8e6f54371d2186e7c49b4ad013903c7afac`, 48 caminhos, Git limpo; quatro documentos ratificados no projeto ChatGPT. A validação local utiliza evidência fornecida pelo pesquisador, sem acesso direto à máquina. Contagem histórica após CI do PR #20: 503 casos distintos, 11.347 aprovações acumuladas em 49 suítes por plataforma (47 integrais e duas falhas históricas); não experimentos.

CF07.1–3 aceitas. DC006, DC007, DC011, DC012 e DC013 aprovadas expressamente pelo pesquisador; DC008, DC009, DC010, DC014 e DC015 são escolhas de trabalho provisórias aceitas para planejamento, sem validação acadêmica. CF07.4 consolidada provisoriamente e CF07.5 com parecer condicionado aceito nesta conversa; não equivale a encerramento formal da Fundação. A reunião e as deliberações acadêmicas permanecem pendentes. A autorização de apresentação privada de agregados selecionados é específica à reunião; não é estendida a esta documentação, CI, execução real ou redistribuição. P001–P010 abertas. Nenhuma nova estatística protegida é incluída.

Fundação: 47/57 subatividades aceitas (82,46%); B1–B3 encerradas (3/8), B4–B8 5/7 cada, 8/8 implementadas preliminarmente. F1/F2: planejamento candidato, sem aceite científico; F3–F7 sem execução científica. Zero experimentos e resultados científicos. Versão 0.1.0.dev0 preservada, sem release. Os estados de versões anteriores são fotografias históricas; este adendo registra o estado posterior sem alterar critérios dos contratos.

Ver [Plano integrado CF07–F1/F2](PLANO_CF07_F1_F2.md) e [Registro de decisões](REGISTRO_DE_DECISOES_CIENTIFICAS.md).

O parecer condicionado mantém CB4-19/20 a CB8-19/20 sem aceite adicional. B8.6 possui agora evidência de reconciliação CF06, mas isso não satisfaz integralmente seu contrato. Nenhuma alteração nos contratos de dados.

## Adendo — percurso artificial F1–F7, 06/12/2026

O pesquisador aceitou expressamente a implementação, CI, resultados e parecer condicionado F7 e autorizou o merge do PR #28 e a consolidação dos cinco ambientes. [PR #28](https://github.com/fmfelipemartins/lung-nodule-ga/pull/28) integrado em `ab137649dce614d46fd0d3c00d871148f233c371`; comparação candidato/merge sem divergências. [CI 47716169447](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47716169447): 605/605 em Ubuntu e Windows; fotografia pós-PR28: 20.495 aprovações acumuladas, 63/65 suítes integralmente aprovadas, duas falhas históricas. Matriz LNG-EVT0076–0077 conferida. Ver [síntese e parecer](../metodologia/SINTESE_TRILHA_ARTIFICIAL.md).

F1/F2 planejamento provisório; F3 motor contínuo e persistência inicial; F4 ablações, Energy Swap e nichos; F5 representação mista; F6 comparação de 13 braços; F7 robustez, sensibilidade, avaliação e replay. Todo o percurso é exclusivamente artificial, com escolhas de engenharia provisórias; nenhum experimento científico real ou acesso a holdout. Resultados negativos preservados: não demonstrada superioridade evolutiva; novidade não garante fidelidade nem indistinguibilidade. GMM e condicional são baselines competitivos. Divergência histórica de nichos localizada na primeira proposta G3 ID 208, sobreviventes G29, progenitores G30; causa elementar pendente. Não se afirma equivalência binária.

Fundação 47/57 aceites, B1–B3 encerradas, B4–B8 abertas; dez subatividades remanescentes. P001–P010 e DC008/009/010/014/015 permanecem abertas/provisórias; DC001–007 e DC011–013 preservadas. Nenhum critério de aceite ou decisão científica é alterado. F1–F7 científicos permanecem propostas. O parecer de percurso artificial é favorável condicionado; fechamento administrativo depende de reconciliação verificada. Drive e referências locais/ChatGPT não se presumem sincronizados; confirmar custódia, HEAD e cópias. Versão 0.1.0.dev0 preservada; sem release. Não se amplia autorização restrita da EDA nem se autoriza execução real.

## Adendo candidato — revisão de prontidão da Fundação, 06/12/2026

Minuta não vigente; base PR #29 e LNG-EVT0082. Encerramento administrativo da trilha artificial confirmado no diário, sem avanço científico. Fundação permanece 47/57 (82,46%), B1–B3 encerradas, B4–B8 5/7 cada. Evidências CF05 preservadas, baseadas em relatos de execução e auditoria do pesquisador, não nova leitura independente. Não declarar B4.6–B8.7 concluídas por aceites de princípios.

P001 aceita fonte de trabalho; P003–P005 ratificam curadoria preserve-only; P006–P009 estabelecem representação, split, novidade e metodologia candidatos com aceite do pesquisador. P002 esclarecida como ausência de garantia de alinhamento intranódulo, não identificação de médico por posição; P010 aceita política mas exige confirmação das condições de uso/ética. O contrato B4 ainda exige confirmação semântica. Revisão proposta não pode ser confundida com comprovação. Adotar o pareamento posicional como hipótese mais sensibilidade apenas mediante deliberação acadêmica e revisão formal. O [adendo contratual candidato](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md) especifica individualmente CB4-19/20 a CB8-19/20, critérios vigentes, evidências e próximos requisitos; nenhum critério substituído nesta etapa. B8.6 tem evidência de reconciliação administrativa, mas não satisfaz todos os requisitos. Split exploratório não congelado, holdout historicamente exposto a EDA global. Nenhum novo dado, artefato privado ou processamento acessado; nenhuma nova suíte, release, alteração de versão ou execução real.

## Adendo candidato — reavaliação dos dez critérios

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

Todos os critérios CB4-19/20 a CB8-19/20 continuam sem aceite. A+C dá uma solução proposta pelo pesquisador à lacuna semântica, não uma comprovação. A evidência CF05 continua histórica, condicionada, fornecida pelo pesquisador. A nova redação CB4-19 propõe validar integridade e reversibilidade da referência operacional ratificada, manter a flag semântica falsa e exigir um plano de sensibilidade pré-especificado. A execução dessa sensibilidade será estudo posterior autorizado; não é necessário executá-la para aceitar a preparação estrutural, mas conclusões de robustez só podem ser feitas após avaliação. CB5-19: preserve-only, diagnósticos e integridade; CB6-19: EDA autorizada, tipagem e recorte, associações condicionais; CB7-19: auditar grupos, congelar manifesto, proteger reserva; CB8-19: evidência integrada e custódia. Critérios -20 requerem auditoria e aceite explícitos. P010 não é portão de encerramento autônomo; obrigações aplicáveis continuam no controle de cada operação. [Adendo transversal](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md) detalha redação candidata e precedência. Nenhuma repetição de operação real autorizada; 47/57 permanece.
