# Relatório da Auditoria Complementar do Legado Iris GA Minimal

**Classificação histórica — percurso exclusivamente didático (12/12/2026).** Conforme [DC016](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), os trabalhos desenvolvidos com o dataset Iris possuem natureza exclusivamente didática e formativa. Este documento é preservado para rastreabilidade histórica e tecnológica, mas não constitui fonte de fundamentação científica, trabalho relacionado, antecedente experimental, evidência metodológica, baseline ou resultado da pesquisa de mestrado. As formulações e classificações abaixo pertencem a seu contexto original; estão superadas quaisquer atribuições de relevância científica desses trabalhos ao mestrado. Métodos comuns exigem fundamentação independente na literatura pertinente e evidências próprias do Lung Nodule GA. Nenhuma alteração retroativa de resultados ou condições.

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão proposta:** 0.1 — 04/12/2026 · candidata revisada em ACL8.2  
**Natureza:** relatório técnico-documental e minuta de parecer de encerramento; não publicado, revisão cruzada técnica realizada; sujeito ao aceite explícito em ACL8.2 e formalização em ACL8.3.

## 1. Síntese executiva

A auditoria complementa o recorte original da transferência (`384821c`) com os conhecimentos científicos e tecnológicos acumulados até a release privada v1.0.0 e o marco posterior NC13. Não reabre Genesis, não reexecuta estudos Iris e não valida a aplicação Lung Nodule. A principal contribuição transferível reside na arquitetura de investigação, controles, critérios prospectivos, avaliação independente, rastreabilidade e preservação de resultados negativos. A-S0 é referência metodológica histórica por decisão prospectiva, não vencedora. No E14, GMM apresentou melhor fidelidade no desenho; indistinguibilidade operacional robusta e superioridade evolutiva global não foram demonstradas.

A transição exige novos contratos de dados, representação, segregação, controles, métricas e inferência. Uma anotação por amostra (DC002, orientação do professor comunicada pelo pesquisador) não implica independência estatística. P001–P010 continuam pendentes; DC006–DC015 continuam propostas. Não transportar regras de quatro atributos contínuos para atributos mistos, nem interpretar suspeita radiológica como diagnóstico. As 40 linhas da matriz de transferência são recomendações analíticas, não implementações ou decisões acadêmicas aprovadas.

**Parecer técnico da revisão cruzada:** favorável ao aceite documental das seis minutas candidatas, no escopo conferido e com as ressalvas registradas. Não constitui aceite do pesquisador, aprovação acadêmica, autorização de publicação ou encerramento. Permanecem 22/24 (91,67%) subatividades integralmente concluídas, com a revisão técnica da 23ª realizada; o aceite explícito levará a 23/24 (95,83%), e somente ACL8.3 concluída permitirá 24/24 (100%).

## 2. Identidades, fontes e delimitação

| Referência | Identidade | Papel |
|---|---|---|
| Iris v0.4.0 | `2382e31361b1a48e6ca54fcdf18de058da160c2d` | Protótipo histórico |
| Iris transferência original | `384821c0963eb5e5fd1fbb028d1ecfcca006b884` | Recorte do legado 0.1 |
| Iris v0.5.0 | `a94f204f22381f3e3d0d3b12ae0ff2653e8eb9b4` | Prontidão e protocolo |
| Iris v0.6.0 | `83f265e03fdd3bd3280899b759d624ea7a63560a` | AV-01/AV-02 |
| Iris v0.7.0 | `6e885eb6210d79770bf5051db9036fc624cd4c41` | E10/E11 |
| Iris v1.0.0 | `50b1b6b0c8775d626428bf16030e511c1e554ed6` | Ciência congelada, release privada 29/11 |
| Iris NC13 | `9c2757b061e06fcc9c0156a3f09bb97cb15fcd24` | Estado editorial/engenharia, 02/12 |
| Lung Nodule | `5732b518b1325a3800b60db8b63303c33205bcaa` | Base da proposta, PR #4, Genesis encerrada |

As verificações foram realizadas nas ACL1–7 por consultas ao GitHub, Drive, matrizes nativas, leitura de documentos e código focalizado, comparação de identidades e logs. ACL8.1 releu os seis relatórios de trabalho e a matriz ACL7, confrontou três legados locais com os blobs canônicos identificados na ACL7, releu o roadmap vigente, o registro de decisões e consultou novamente o painel, roadmap e diário Lung Nodule. A hierarquia das fontes respeita orientações acadêmicas/institucionais e decisões do pesquisador, código/evidências versionados, matriz e fontes técnicas. O relatório é síntese; os detalhes rastreáveis e limites encontram-se nos relatórios de trabalho. As fontes primárias privadas permanecem imutáveis.

### 2.1. Natureza das verificações

| Nível (ACL1) | Definição | Evidência confirmada no escopo |
|---|---|---|
| M | SHA-256 retornado pelo Drive confrontado com referência | 97/97 objetos externos (65 R4 + 32 posteriores), 89/89 tamanhos com referência |
| B | Identidade blob retornada pelo GitHub confrontada com manifesto | 23/23 fontes repository_file do manifesto NC10 na tag científica |
| R | SHA-256 recalculado dos bytes recebidos | Inventário R4, 63.799 bytes, `7f96ba8a5a763c16858abfb59a94f9584234d9dec5b8de4b8a88ff37c6eb0559`; separado dos 97 objetos |
| L | Localização/metadados/listagem/consulta delimitada | Pastas, matrizes, versões e acervo selecionado |
| H | Evidência histórica de validação/resultado | Relatórios, recibos, manifests, auditorias originais; não reexecução pela ACL |

M não equivale a R; hash não prova procedência semântica, autenticidade temporal de toda a cadeia, autorização ou validade científica. Não foram recalculados os hashes de todos os membros internos dos pacotes, todos os arquivos do repositório ou resultados inferenciais. A ACL1 contém localizadores candidatos que devem ser confrontados com caminhos reais antes do uso; esta consolidação utiliza os links consultados nas ACL posteriores. A cobertura de R4 e dos objetos posteriores selecionados não é inventário recursivo exaustivo do acervo corrente.

## 3. Balanço por etapa

| Etapa | Subatividades | Entregável/resultado no escopo documental | Estado no fechamento da revisão ACL8.2 |
|---|---|---|---|
| ACL1 | 1.1 marcos, 1.2 inventário, 1.3 autenticidade | Identidades e custódia: 97 M, 23 B, 1 R separado; lacunas registradas | 3/3 |
| ACL2 | 2.1 cronologia, 2.2 encadeamento, 2.3 estados | 335 commits em duas comparações; sequência real E08 antes de E06/07 e P4 antes de P3; NC13.7 reconciliada | 3/3 |
| ACL3 | 3.1 P0–P4, 3.2 D03–09, 3.3 classificação | 24 conhecimentos M01–M24; protocolo congelado, controles, margens e unidade inferencial | 3/3 |
| ACL4 | 4.1 AVs, 4.2 E10/E11/decisões, 4.3 E14 | Cinco estudos executados e três decisões sem execução; nove achados | 3/3 |
| ACL5 | 5.1 objetivos, 5.2 descobertas, 5.3 epistemologia | OE1–OE7, 18 conhecimentos, 28 registros R7.2, 24 limitações R7.5, 10 questões candidatas | 3/3 |
| ACL6 | 6.1 arquitetura, 6.2 engenharia, 6.3 NC | 28 componentes, 12 achados, CI e NC13; acoplamentos e limites de portabilidade | 3/3 |
| ACL7 | 7.1 confronto, 7.2 estratégias, 7.3 fases | 40 TR, correspondências e critérios para B1–B8/F1–F7 | 3/3 |
| ACL8.1 | Elaboração | Seis minutas e manifesto local de integridade; sem publicação | 1/1 técnico, aceita para continuidade |
| ACL8.2 | Revisão cruzada e aceite | Revisão técnica, correções e parecer favorável; falta aceite | Aceite explícito pendente |
| ACL8.3 | Publicação e reconciliação | Autorizações próprias, PR/merge, readback e auditoria final | Pendente |

O contador ACL é documental. A passagem de etapa sinaliza aceite de continuidade, não aprovação acadêmica ou autorização automática de publicação. A revisão técnica ACL8.2 foi executada nesta etapa; o aceite da versão revisada depende de manifestação explícita do pesquisador.

## 4. Síntese científica e experimental

| Evidência | Conhecimento preservado | Fronteira |
|---|---|---|
| E01–E05 | Conflito D/P, Pareto, genealogia e fidelidade multidimensional | E02 foi diagnóstico; E03 orçamento desigual; nascimento não equivale a novidade |
| E06/E07 | Perturbação e dispersão não garantem qualidade global | Resultados delimitados ao protocolo |
| E08/E14 | GMM menor energia nos respectivos desenhos | Sem ranking universal, custos iguais ou validação externa |
| AV-02 | Árvore e logística CAPAZ nos controles D09, 180/180 válidas | Capacidade condicional, não sensibilidade universal |
| AV-01 | 1.800/1.800, n=30 pares, 0/3 IUT; C0 não satisfeito | Não demonstra inferioridade universal de S1; manter A-S0 |
| E10 | 54 condições principais + 33 diagnósticas, 870.000 amostras, 33/33 momentos | Equivalência gaussiana condicionada, não efeito evolutivo |
| E11 | 50 condições, 7.500 filhos; IN-03/04 não elegíveis | 245/1.500 composições efetivas por candidato, sem evolução |
| E09/E12/E13 | Adiado/dispensados | Sem execuções ou efeitos empíricos medidos |
| E14 | 10 evoluções, 20 lotes, 30 populações, 4.500 vetores, 660/660 avaliações | GMM melhor fidelidade, IC descritivos primários incluem zero; não equivalência |

O IUT AV-01 exigia, em limites unilaterais 95%, U gap < −0,05, U energia < +0,01, L novidade > −1/150. Observados −0,005185, +0,029787, −0,009462. São critérios históricos, não limiares a importar. O holdout histórico foi reutilizado. O E14 não empregou o IUT de P2; seus controles operacionais e margens são distintos. As métricas de energia, G0, tamanho, seeds e parâmetros não podem ser transportados. Ausência de demonstração não é demonstração de ausência. Ver [legado experimental](LEGADO_EXPERIMENTAL_IRIS_GA_MINIMAL.md) e [legado científico](LEGADO_CIENTIFICO_IRIS_GA_MINIMAL.md).

## 5. Síntese tecnológica e custódia

- Diferença original→v1.0.0: 307 commits/190 caminhos; v1.0.0→NC13: 28/38. 34 novos módulos iris_ga/ no primeiro intervalo, sem alterações no pacote no segundo. Não interpretar soma de caminhos como únicos nem crescimento como benefício científico.
- R6.7 registra 46/46 execuções finais de checks (27 distintos), 334/334 comparações G2/seed42, 73/73 controles artificiais, 20/20 execuções notebook, 760 aprovados+1 skip canônicos e 574 aprovados independentes por sistema. Validação local excepcionalmente aceita para release privada; não CI retroativa.
- CI original `46295566269` falhou antes de runners segundo R6.7. CI pós-NC13 `46942877119`/`46942877110` aprovada, 5/5 jobs; 919/1 skip Windows, 916/4 skips Linux, 156/3 skips focalizados. Logs conferidos na ACL6. A tree da tag original e o ZIP R6.3 não recebem aprovação retroativa.
- P2 protege 34 fontes; a regressão do PR #60 detectou alteração em `requirements-dev.txt`, corrigida pela restauração do blob e criação de `requirements-notebook.txt`. Preserve congelamento e separe dependências; não copiar locks de forma indiscriminada. `requirements-p2-operational.txt` tem 15 pins; esta é a correção registrada na ACL6.
- Núcleo NSGA-II exige Nx2/maximização, hipervolume 2D [0,1]^2, comparações quadráticas; loader e G0 dependem de Iris 120/30, quatro atributos e seed 42. Modularidade não demonstra generalidade. Adaptação e testes no destino indispensáveis.
- NC13: 75 células (36 Markdown/39 Python), 129 outputs, 33 PNG (32 históricos preservados), 47 HTML (46 tabelas científicas/didáticas remanescentes preservadas); nenhuma nova execução científica. NC13.7 reconciliada na matriz; NC01 sem recibo individual, inspeção integral e sincronização pendentes. [Legado técnico](LEGADO_TECNICO_IRIS_GA_MINIMAL.md) contém contratos e referências.

## 6. Transferência e riscos prioritários

A [matriz revisada](MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md) contém 40 TR: 7 preservar, 13 adaptar, 8 redesenhar, 9 investigar, 3 histórico. Os 24 localizadores da matriz original, 24 R7.4, 24 M, 18 conhecimentos científicos e 28 CT estão relacionados a TR; o mapeamento é muitos-para-muitos e a presença de localizador não prova equivalência semântica. B1–B8 e F1–F7 contemplados; nenhuma fase iniciada. As relações inversas dos 118 localizadores e as 15 fases foram confrontadas programaticamente com as linhas TR na ACL8.2, sem divergências documentais.

| Risco | Tratamento/condição proposta | Destino |
|---|---|---|
| Pseudorrepetição e vazamento | Unidade anotação não independente; definir estimando/peso e proteção por paciente antes de análises adaptativas | B4/B6/B7, F2/F7 |
| Semântica e proveniência | Confirmar alinhamento posicional, >4 anotações, internalStructure=5, unidades/escalas, licenças | B2–B5 |
| Genes de tipos mistos | Separar nominal, ordinal, contínuo; nenhum clipping numérico universal | B6, F1/F3/F5 |
| Alinhamento fitness–qualidade | Avaliar populações completas, marginais, dependências, cobertura e novidade | F1/F2/F4/F6 |
| Avaliação discriminativa | Controles negativos/positivos, calibração e avaliadores próprios; holdout final protegido | F2/F6 |
| Comparação enviesada | Baselines competitivos, orçamento, reparo e unidade inferencial comuns quando pertinentes | F2/F6/F7 |
| Divulgação indevida | Custódia privada, permissões e revisão competente; novidade ≠ anonimização | B2/B8/F7 |
| Engenharia prematura | Aproveitar GEN-16 em B1; não iniciar motor antes dos contratos e deliberação | B1–B8/F1–F3 |

## 7. Pendências, ressalvas e reconciliação documental

As pendências históricas da Iris permanecem em trilha independente: CI original da release/ZIP, NBFormat 4.4 com IDs no notebook histórico (4.5 do consolidado é distinto), recibo NC01 não localizado, sincronização local pós-NC13, inspeção visual integral NC13, infográficos e titularidade/anuências/licenças. A CI posterior não encerra a original. MC01/MC02 do Handoff podem remeter a NC12; NC13 é edição de leitura vigente no recorte consultado. O recibo NC13.7 anterior à reconciliação descrevia pendência, mas a matriz atual a registra concluída. Não reescrever os originais para eliminar diferenças temporais. Os identificadores D09 e G0 devem ser contextualizados pelo namespace/protocolo; não confundir portão G0 com população inicial. Escolha da base futura pendente na Iris é estado histórico: DC001 do Lung Nodule define a base, sem aprovar acesso/representação/pergunta. A redação 0.4 do roadmap é anterior à reconciliação de GEN-16; ACL8.1 confirmou o diário LNG-EVT0008 e 16/16 no painel.

Não foi realizada revisão sistemática independente da literatura, reprodução científica, revisão linha a linha de todo o código, testes de portabilidade, inspeção integral de originais/visualização, auditoria completa da planilha ou do computador. As autorizações históricas não são transferidas. A ACL8.1 não modifica os três documentos de governança fora do escopo (contexto, referências, registro de decisões); propõe apenas avaliação separada de eventuais harmonizações, em especial os estados históricos da infraestrutura e referências aos novos estudos, sem atualizar DC ou fechar P. Nenhum arquivo do dataset foi modificado. O status acadêmico, ético, de uso e redistribuição depende de deliberação competente.

## 8. Proposta documental ACL8.1

| Caminho de destino | Revisão | Natureza da atualização |
|---|---|---|
| `docs/legado/LEGADO_CIENTIFICO_IRIS_GA_MINIMAL.md` | 0.2 | Formulação histórica, OE, evidências posteriores, limites e salvaguardas |
| `docs/legado/LEGADO_TECNICO_IRIS_GA_MINIMAL.md` | 0.2 | Contratos, módulos, dependências, CI, NC, preservação da engenharia original |
| `docs/legado/LEGADO_EXPERIMENTAL_IRIS_GA_MINIMAL.md` | 0.2 | Cinco fichas, três decisões, preservação E01–E08 e fontes |
| `docs/legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md` | 0.2 | Matriz ACL7 completa, 40 TR, correspondências e portões |
| `docs/legado/RELATORIO_AUDITORIA_COMPLEMENTAR_IRIS.md` | 0.1 | Este relatório, minuta de parecer e evidências |
| `docs/governanca/ROADMAP_DO_PROJETO.md` | 0.5 | Reconciliação Genesis, trilha ACL, estado-alvo e próxima etapa condicionada |

A elaboração preservou os legados originais em histórico Git, incorporou as fichas e contratos ACL4/ACL6 para rastreabilidade e condensou editorialmente o roadmap 0.4 sem mudar o inventário, critérios centrais B/F, IDs e regras de registro. A redação da proteção da avaliação antes de EDA adaptativa é proposta para revisão, sem antecipar split oficial. As classificações, agrupamentos e escolha de nível de detalhe são opções desta auditoria. Os seis documentos são minutas completas, não novas versões de software, e não substituem o índice oficial ou o registro de decisões. O manifesto de entrega e os relatórios ACL1–ACL6 são apoio local de revisão, não arquivos adicionais autorizados para commit. Sua custódia privada deverá ser deliberada em ACL8.3.

## 9. Portões de revisão e encerramento

### ACL8.2 — revisão cruzada técnica realizada; aceite pendente

A revisão ACL8.2 confrontou o pacote ACL8.1 (14/14 hashes), documentos originais, cinco relatórios experimentais canônicos e o protocolo P2, parecer E14-I7, registros NC13/NC11 e matriz de transferência. Os 16 caminhos do recorte histórico foram localizados e quatro referências relativas de governança foram confirmadas no commit-base. Foram corrigidas referências móveis à main, hierarquia de títulos e explicitadas definições D06-N/D07, critérios D09/D08, limites de pré-registro e estado de aceite. Nenhuma classificação TR, parâmetro histórico, decisão DC ou pendência P foi promovida. A checagem de links externos e de todos os hashes de fontes externas não é exaustiva; um lote de consultas GitHub excedeu o limite operacional. O recibo de revisão e o manifesto das minutas candidatas estão no acervo privado ACL8.2, fora dos seis caminhos de publicação. Falta o aceite explícito do pesquisador sobre textos e ressalvas, sem inferir ratificação acadêmica. Somente então registrar ACL8.2 concluída.

### ACL8.3 — publicação e reconciliação (pendente)

1. Após aceite e autorização específica de publicação, confirmar base remota, criar branch dedicada (sugestão `docs/acl-legado-iris`) e PR limitado aos seis caminhos aprovados. Conferir diff, integridade e escopo; não incluir arquivos privados de evidência ou dataset no Git por implicação.
2. Obter autorização específica de merge; confirmar merge, árvore, conteúdos e identidade dos blobs. Não criar tag, release, alterar configuração, executar experimentos ou atualizar matrizes por autorização de publicação isolada.
3. Mediante autorização de reconciliação, registrar evento administrativo real no diário e atualizar metadados/próxima ação do painel; não renumerar 41 IDs existentes, alterar fórmulas/denominador Genesis, encerrar P001–P010 ou inventar registros experimentais. Custodiar evidências de trabalho e reconciliar cópias ChatGPT/checkout local conforme autorização e disponibilidade, sem presumir sincronização.
4. Registrar data, PR, commit, evento, conferências e limites efetivos no parecer de encerramento ou registro administrativo vinculado, conforme autorização; conferir 16/16 Genesis, zero registros científicos novos, seis documentos aprovados e reconciliação. Somente após gate atendido declarar 24/24. Se houver divergência, manter ACL8.3 pendente, corrigir com autorização, preservar o histórico.

**Próxima ação após encerramento formal:** B1 da fundação de dados (escopo a deliberar). Não iniciar motor. Pendências Iris não bloqueiam automaticamente a engenharia de dados, mas condições institucionais/semânticas do novo dataset são próprias.

## 10. Fontes e acervo de trabalho

- [Iris — recorte original](https://github.com/fmfelipemartins/iris-ga-minimal/tree/384821c0963eb5e5fd1fbb028d1ecfcca006b884), [release científica](https://github.com/fmfelipemartins/iris-ga-minimal/tree/50b1b6b0c8775d626428bf16030e511c1e554ed6), [NC13](https://github.com/fmfelipemartins/iris-ga-minimal/tree/9c2757b061e06fcc9c0156a3f09bb97cb15fcd24), [P2 congelado](https://github.com/fmfelipemartins/iris-ga-minimal/blob/7a2f83f87ce390753132c439170595c6c07053cc/docs/p2_protocolo_v1.md).
- [Inventário R4](https://drive.google.com/file/d/1ltyv0TD1anX-VfB0e-HH1aEWt6F9pf5m/view), [R6.7](https://drive.google.com/file/d/1i9KlOPEH_vFyH2dc8ahRSzdT27dXuesu/view), [R7.1](https://drive.google.com/file/d/1fXKSY93B_9tfd8qMy80Ag3ceYxTzxKFz/view), [R7.2](https://docs.google.com/spreadsheets/d/1mGeRYvh3yir2ho0cRyX-t_qaBVb9EYMhdM9NAvE56YY/edit), [R7.3](https://drive.google.com/file/d/1t0RR3_bX3UZ3KULo7j1N-LwIyodOC29_/view), [R7.4](https://docs.google.com/spreadsheets/d/1nLSbX802RdoQmLsvQfdEnmoTvAKnz73McYockKS9tHU/edit), [R7.5](https://drive.google.com/file/d/1dVfm00tmDUhOv1iRmQPeyEJ9U5RIJD9a/view), [R7.6](https://drive.google.com/file/d/1vLjLNGnpYGySr19OeT6kNGnmRNhP5f9O/view).
- [CI original](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46295566269), [engenharia NC13](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46942877119), [focalizada NC13](https://github.com/fmfelipemartins/iris-ga-minimal/actions/runs/46942877110), [NC13.7](https://drive.google.com/file/d/1YuSNoFxvMLTux8hTbY6puxSEJM7I2iqE/view), [matriz histórica Iris](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit).
- [Lung Nodule base](https://github.com/fmfelipemartins/lung-nodule-ga/tree/5732b518b1325a3800b60db8b63303c33205bcaa), [decisões](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md), [roadmap 0.4](https://github.com/fmfelipemartins/lung-nodule-ga/blob/5732b518b1325a3800b60db8b63303c33205bcaa/docs/governanca/ROADMAP_DO_PROJETO.md), [painel](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=0), [roadmap matriz](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1501), [LNG-EVT0008](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A11:M11).

### Inventário das cópias de trabalho utilizadas

Os hashes abaixo identificam os bytes das cópias locais desta sessão; não são assinatura de autoria ou prova independente da origem histórica. As fontes primárias e o acervo privado permanecem externos. Não se presume que o conjunto de apoio tenha sido publicado ou anexado ao GitHub.

| Arquivo | Bytes | SHA-256 |
|---|---:|---|
| `ACL1_INVENTARIO_E_AUTENTICIDADE_DAS_FONTES.md` | 41011 | `3a74fc72d91ce4ac220888e9090e62e88c3d41adbd1f26d4671b8279dd216e40` |
| `ACL2_RECONSTRUCAO_HISTORICA_DO_LEGADO.md` | 23223 | `ca00c1aee989adb2640f5366b87666e92a530564e68311003cdb155ca64ab33b` |
| `ACL3_CATALOGO_DE_CONHECIMENTOS_METODOLOGICOS.md` | 28738 | `fb8851cd648b49d7a4065870ccfa0bb7b14ad95141668308fc94034cbcbfdd86` |
| `ACL4_CATALOGO_DE_EVIDENCIAS_EXPERIMENTAIS.md` | 30497 | `114e6ee85e3f931fae579d67139ae51d53c663761d9d992b37cf19ab28284832` |
| `ACL5_SINTESE_CIENTIFICA_E_EPISTEMOLOGICA.md` | 31497 | `951c1a304848122ac4ad90f22e75bc10e3ba85caf1a6e74dafbe43be882dd652` |
| `ACL6_CATALOGO_DE_CONHECIMENTOS_TECNOLOGICOS.md` | 39592 | `c8ee154afc865e0575a9925ae03cbb4cfa6bc35ad29c1d7264c5d2067c82982c` |
| `ACL7/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md` | 37440 | `076c7629aa6f497b1c1ed0d4c116c526238dd2eb5d0cdc9f96c92bb3de55f4c0` |

**Estado final desta minuta:** revisão cruzada técnica favorável, 22/24 integralmente concluídas; aceite explícito, publicação e reconciliação pendentes. Nenhum ato externo de escrita realizado.
