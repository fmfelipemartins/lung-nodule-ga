# Minuta — revisão transversal dos contratos B4–B8 (0.2)

**06/12/2026 · Projeto Lung Nodule GA / PPGCC-IFCE · Não vigente.**

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

## 1. Escopo e interpretação

A hipótese A+C foi aceita pelo pesquisador, não pelo orientador até esta elaboração. DC002 permanece: preservar avaliações separadamente, sem consenso. Igualdade de comprimentos não comprova correspondência semântica. A linha expandida é amostra tabular de referência operacional, não avaliação individual comprovada. As marginais são preservadas; associações conjuntas dependem do pareamento. A análise de sensibilidade, planejada no [plano de transição](../metodologia/PLANO_TRANSICAO_DADOS_REAIS.md), não recupera a distribuição clínica verdadeira. Não pressupor desalinhamento efetivo, equiprobabilidade de permutações ou independência. Preservar `semantic_alignment_confirmed=false`, unidades desconhecidas e rastreabilidade.

**Vigência condicionada:** o texto abaixo é uma proposta de substituição explícita dos requisitos de aceite indicados, não dos controles estruturais, interfaces ou testes históricos. Somente passa a reger aceites após ratificação acadêmica pertinente (em especial A+C), revisão contratual aprovada e formalização explícita autorizada; merge documental isolado não satisfaz essa condição. Até então vale o contrato anterior. Preservar IDs, CB-01–18, testes, estados e evidências históricas. Para qualquer operação, verificar custódia, escopo autorizado e obrigações aplicáveis; P010 não é mais um requisito interno autônomo candidato, sem dispensar exigências externas. Nenhuma autorização de execução real decorre desta revisão.

## 2. Redações candidatas dos dez critérios

Os adendos individuais aos cinco contratos contêm as mesmas redações abaixo. Cada -19 exige evidência pertinente, cada -20 auditoria e aceite explícito. A evidência CF05 permanece histórica, não reexecutada. Não alterar denominadores.

| Critério | Estado anterior e atual | Redação candidata |
|---|---|---|
| B4.6 / CB4-19 | Condicional | Validar identidade da entrada e custódia/escopo autorizado, reaproveitando a ingestão protegida B2/B3 quando pertinente; confirmar cardinalidade, integridade estrutural, ordem, tipos, valores, localizadores e reversibilidade das listas interpretadas. Exigir ratificação acadêmica da referência posicional A+C no recorte (inclusive geometria), sem declarar correspondência clínica, manter `semantic_alignment_confirmed=false` e plano de sensibilidade pré-especificado para a investigação pertinente. Não exigir comprovação impossível da correspondência como condição deste recorte, nem tratar a hipótese como prova. Reutilizar CF05 somente após auditoria de adequação. Se a hipótese for rejeitada, redesenhar contrato/recorte antes de avançar. |
| B4.7 / CB4-20 | Pendente | Auditar CB4-19 no escopo ratificado e obter aceite explícito; revisão textual, CI ou aceite do pesquisador da hipótese não satisfazem este critério por si. |
| B5.6 / CB5-19 | Condicional | Reavaliar a curadoria preserve-only-v0.1 reportada, após requisitos pertinentes de B4, preservando cardinalidade, tipos, valores, diagnósticos, localizadores e linhagem. Ratificar P003–P005; preservar código 5 desconhecido fora do domínio clínico de referência, multiplicidades e unidades/escalas nativas. Manter AC07 como limitação semântica; sua interpretação como impedimento absoluto à referência operacional seria substituída somente após ativação da revisão de CB4-19. Domínio de geração do código 5 é decisão separada; intervenções exigem manifesto e autorização. |
| B5.7 / CB5-20 | Pendente | Auditar política aplicável, reconciliação e evidências CB5-19; obter aceite formal, sem presumir autorização do piloto. |
| B6.6 / CB6-19 | Parcial | Validar recorte e representação tipada aprovada, complementar EDA local pertinente em treino autorizado, incluindo nominais, contingências, centroide e agrupamentos quando pertinentes; distinguir marginais de associações condicionadas à referência A+C. Não inferir unidades clínicas ou usar o holdout para ajuste. Preservar papel inicial de malignidade, IDs e centroide fora dos genes. |
| B6.7 / CB6-20 | Pendente | Obter parecer acadêmico do recorte e aceite das evidências CB6-19; não promover as demais representações nem concluir robustez a pareamentos antes da investigação. |
| B7.6 / CB7-19 | Condicional | Auditar SG01 exploratório, identidade do snapshot, grupos disjuntos, atribuições fixas e proporções-alvo 70/15/15 por paciente; preservar peso uniforme por anotação e vínculos. Congelar manifesto antes de ajuste adaptativo; registrar exposição histórica da EDA global, sem declarar holdout intocado. Cenários A+C preservam atribuições de paciente e partição; não selecionar split por resultado. |
| B7.7 / CB7-20 | Pendente | Obter aceite explícito do protocolo de segregação e da evidência de congelamento, com proteção da reserva. Não implica acesso ao holdout. |
| B8.6 / CB8-19 | Parcial | Consolidar evidências das etapas pertinentes, recibos, rastreabilidade, integridade, proteção e reconciliação de versões. Verificar compatibilidade B6/B7 e controles de acesso, sem afirmar isolamento absoluto; aproveitar evidências CF05/PR30 onde adequadas. Não repetir processamento sem autorização. |
| B8.7 / CB8-20 | Pendente | Auditar requisitos e obter aceite expresso de encerramento da Fundação; decisão de release separada, podendo permanecer sem release. Não autoriza piloto ou acesso ao holdout. |

## 3. Dependências e ativação

1. A aprovação de A+C pelo pesquisador não substitui ratificação acadêmica. Se Saulo rejeitar ou restringir a hipótese, revisar o recorte e contrato; sem consenso automático.
2. Ativar revisão semântica de CB4-19 explicitamente, não por inferência a partir de aprovação documental. A alteração correspondente de AC07 em B5 é condicional à ativação de CB4-19; não suprimir diagnóstico/flag nem mudar curadoria ou dados. B4–B8 5/7 cada, 47/57 no total.
3. P010 dispensada como item autônomo; controles de uso/custódia, condições externas aplicáveis, PP01–PP10 e DC013 preservados. Não exigir um novo encerramento formal de P010, não dispensar permissões. A autorização e a elegibilidade do tratamento/divulgação são verificações do escopo da operação; se houver impedimento ou incerteza material, interromper a operação e encaminhar para esclarecimento.
4. Coordenar B6/B7: nenhuma EDA nova orientando ajuste fora de treino autorizado; auditoria/congelamento do split sem usar a reserva como ajuste. Não exigir circularmente EDA adaptativa para congelar o split. Não repetir operações históricas para produzir novo recibo sem necessidade e autorização.
5. Portão real candidato: identidade/proveniência adequadas ao recorte, hipótese operacional e escopo semântico ratificados, curadoria e critérios pertinentes, proteção e condições aplicáveis, protocolo pré-especificado, split congelado, autorização específica. Recomenda-se fechar Fundação antes do piloto; nenhuma exceção autorizada. Sensibilidade integra protocolo de investigação, não comprovação de correspondência nem pré-requisito de execução circular.
6. Se revisão não for ratificada e formalmente ativada, critérios anteriores continuam aplicáveis. Nenhuma aprovação de Saulo, alteração de código, teste, processamento de dados reais ou holdout nesta elaboração.

## 4. Referências canônicas da baseline PR #30

| Contrato | Blob original |
|---|---|
| [CONTRATO_DE_EXPANSAO.md](CONTRATO_DE_EXPANSAO.md) | `5469aae20acc08fd923bfbedc3d6d78af4fe6c4f` |
| [CONTRATO_DE_CURADORIA.md](CONTRATO_DE_CURADORIA.md) | `20153990deae3db8e37d04ff6d0e9574bb65915a` |
| [CONTRATO_EDA_REPRESENTACAO.md](CONTRATO_EDA_REPRESENTACAO.md) | `27aaa1d3f19b9cbcf02173a5c2d56d52f76effee` |
| [CONTRATO_DE_SEGREGACAO.md](CONTRATO_DE_SEGREGACAO.md) | `8a9903b95fee6778c5497e6b7961d49c9ffe0d0c` |
| [CONTRATO_DE_CONSOLIDACAO.md](CONTRATO_DE_CONSOLIDACAO.md) | `8f32e71c321dd29ef4ca22d14e0e7b44c4d9c08b` |

A versão anterior deste adendo é preservada no commit `31725ecfda9c45b0ca9ebd253393757144c7c3a5`. Ver [decisões](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md), [roadmap](../governanca/ROADMAP_DO_PROJETO.md) e [política](../governanca/POLITICA_PROTECAO_DADOS.md).
