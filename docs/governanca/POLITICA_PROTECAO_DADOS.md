# Política operacional de proteção dos dados

**Projeto Lung Nodule GA · Revisão candidata 0.3 · 06/12/2026 — P010 dispensada como portão interno** **[MINUTA — não vigente]**

## 1. Objetivo e escopo

Esta política estabelece controles operacionais para a custódia, o processamento, o versionamento e a divulgação dos dados da pesquisa. Aplica-se aos dados brutos, intermediários, processados e sintéticos, aos artefatos derivados e às evidências que possam revelar informações de pesquisa.

## 2. Princípios de proteção

| ID | Princípio |
|---|---|
| PP01 | Manter código e documentação separados dos dados de pesquisa. |
| PP02 | Preservar integralmente o dataset bruto e realizar transformações a partir de cópias de trabalho. |
| PP03 | Registrar a relação entre entradas, transformações e saídas. |
| PP04 | Excluir preventivamente do Git os diretórios privados e os formatos de dados abrangidos pelas regras do projeto. |
| PP05 | Usar exclusivamente dados artificiais nos testes automatizados e na integração contínua. |
| PP06 | Manter os dados sintéticos derivados da pesquisa sob proteção inicial até revisão específica. |
| PP07 | Revisar o conteúdo, os metadados e o destino dos materiais antes de qualquer publicação. |
| PP08 | Registrar a proveniência, as verificações de integridade e as limitações conhecidas. |
| PP09 | Restringir o acesso às pessoas autorizadas e registrar as responsabilidades de custódia. |
| PP10 | Obter a autorização pertinente antes de divulgar dados ou artefatos da pesquisa. |

## 3. Organização dos diretórios

| Diretório | Responsabilidade |
|---|---|
| `data/raw/` | Custodiar as cópias recebidas das fontes, preservadas em sua forma original. |
| `data/interim/` | Armazenar cópias de trabalho e saídas intermediárias de transformações documentadas. |
| `data/processed/` | Armazenar conjuntos preparados para as etapas de pesquisa autorizadas, com vínculo às entradas e transformações. |
| `artifacts/` | Reservar espaço privado para artefatos gerados por execuções, como relatórios, figuras, modelos e logs que possam revelar informações dos dados. |

As regras de exclusão também abrangem `results/` e `outputs/` na raiz do projeto. Apenas `data/raw/`, `data/interim/` e `data/processed/` foram criados nesta etapa, vazios.

## 4. Preservação do dataset bruto

Nas operações autorizadas, registrar a origem, a versão ou data de obtenção e a verificação de integridade da cópia recebida. Preservar os arquivos sob `data/raw/` em sua forma original. Realizar limpeza, conversão e demais transformações sobre cópias de trabalho, com saídas em `data/interim/` ou `data/processed/`. Registrar divergências de integridade antes de usar a cópia afetada.

## 5. Proveniência e rastreabilidade

Registrar a fonte e a versão de cada entrada, as verificações de integridade aplicáveis, o código e a configuração usados, a data da execução, as saídas e as limitações conhecidas. Para dados sintéticos, vincular a saída ao método, às configurações e à origem das entradas utilizadas, mantendo as evidências detalhadas no local de custódia autorizado. Usar identificadores de referência na documentação versionável e manter identificadores sensíveis, caminhos privados e amostras em registros de acesso restrito.

## 6. Política de versionamento

Versionar código, documentação e configurações elegíveis após revisão. Manter dados brutos, intermediários, processados, sintéticos e artefatos de pesquisa em áreas privadas nesta etapa. O `.gitignore` define a exclusão preventiva dos diretórios privados na raiz e dos formatos tabulares, compactados e de imagem médica especificados pelo projeto. Antes de preparar mudanças para versionamento, revisar os caminhos envolvidos, o conteúdo e os metadados dos materiais elegíveis.

## 7. Testes automatizados e CI

Testes e integração contínua usarão dados artificiais, produzidos para a verificação, sem derivação de registros clínicos reais. Preferir entradas pequenas e determinísticas, criadas em memória quando adequado. Manter os dados de pesquisa e seus derivados fora de fixtures, logs e artefatos de CI. A implementação de testes e workflows depende de autorização própria.

## 8. Custódia, acesso e divulgação

Identificar o responsável pela custódia, os locais de armazenamento e as pessoas autorizadas, limitando o acesso ao necessário para cada atividade. Antes de divulgar materiais, revisar conteúdo e metadados, avaliar possíveis vínculos com registros individuais e verificar o público, o destino e as condições aplicáveis. Registrar a revisão e a autorização pertinente antes de transferir ou publicar dados, inclusive sintéticos, e artefatos derivados.

## 9. Limitações dos mecanismos de proteção

| Mecanismo | Finalidade |
|---|---|
| Exclusão do versionamento | Orienta o Git a omitir, nas operações usuais, caminhos não rastreados que correspondam aos padrões. |
| Controle de acesso | Define quem pode ler, modificar ou transferir arquivos e registros nos ambientes de custódia. |
| Anonimização | Trata identificadores diretos e indiretos para reduzir o risco de identificação, considerando o contexto e as possibilidades de vinculação. |
| Criptografia | Restringe a leitura por quem não possui as chaves apropriadas, conforme a proteção aplicada no armazenamento ou no transporte. |

Uma inclusão forçada com `git add -f` pode contornar a exclusão. Arquivos anteriormente rastreados continuam sujeitos ao versionamento. A avaliação do `.gitignore` é feita por caminhos e padrões, sem inspeção do conteúdo. Dados sensíveis em formatos não contemplados, fora dos diretórios privados, podem continuar versionáveis.

## 10. Pendências e histórico de revisão

DC013 permanece como proposta. P010 permanece pendente quanto às exigências éticas, de acesso e de redistribuição aplicáveis à fonte e aos derivados. A confirmação das condições de uso, licenças e eventuais autorizações éticas ou institucionais depende das fontes e instâncias competentes. Esta revisão registra a política operacional local de B1.5.

| Revisão | Data | Registro |
|---|---|---|
| 0.1 | 05/12/2026 | Registro inicial de PP01–PP10, da organização dos diretórios e dos controles preventivos de versionamento. |

## Adendo candidato — P010, 06/12/2026

Minuta não vigente. O pesquisador aceita PP01–PP10 e restringe utilização ao contexto autorizado da pesquisa. DC013 definida pelo pesquisador desde CF07; a seção 10 original é histórica. P010 permanece condicionada: confirmar licença/condições de acesso e uso do derivado e fonte, escopo, responsável pela custódia, exigências éticas e institucionais junto a Saulo e instâncias competentes. Não presumir dispensa, conformidade ou permissão de redistribuição. Dados brutos, processados e sintéticos derivados permanecem protegidos; nenhum envio ao GitHub/CI. Identificadores fora dos genes, não confundir isso com anonimização. Resultados agregados também passam por revisão de conteúdo, metadados, destino e autorização. Autorizações de uso interno, divulgação acadêmica e redistribuição são distintas. Preservar reserva final contra ajuste adaptativo; nenhuma autorização de execução, transferência ou publicação decorre deste adendo. A divulgação privada anteriormente autorizada é específica à reunião, sem extensão automática. Nenhuma consulta institucional foi realizada nesta minuta.

## Adendo candidato — alcance da dispensa de P010

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

Os princípios PP01–PP10 e DC013 permanecem integralmente preservados. A dispensa refere-se exclusivamente à lista de requisitos internos de transição; não é parecer de conformidade, dispensa ética, licença ou permissão institucional. Cada operação (uso interno, análise, transferência, divulgação ou redistribuição) requer verificação de escopo e das autorizações pertinentes, quando aplicáveis, sem presunção de regularidade. Na presença de obrigação não atendida ou incerteza material de autorização, suspender a operação afetada e encaminhar à instância competente. Não exigir a conclusão administrativa de P010 como condição adicional se a operação estiver devidamente autorizada. Manter dados brutos, intermediários, processados e sintéticos sob proteção, excluir dados reais da CI/Git, preservar controle de acesso, revisão de conteúdo e finalidade. Nenhum novo uso foi autorizado.
