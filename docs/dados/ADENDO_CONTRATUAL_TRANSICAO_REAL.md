# Minuta — revisão transversal dos contratos B4–B8

**Data:** 06/12/2026 · **Estado:** proposta documental, não vigente · **Projeto:** Lung Nodule GA / PPGCC-IFCE

**Base canônica:** `54d15196118d27c275b4ed6b375bcfbbde9b3501` (PR #29). Os contratos vigentes, inclusive CB4-19/20 a CB8-19/20, não são substituídos por esta minuta. Sua eventual mudança exige deliberação acadêmica pertinente, revisão de contrato, autorização do pesquisador, PR e aceite de evidência. Esta é uma revisão de requisitos, não uma aprovação ou execução real. Preservar os aceites B1–B3 e B4.1–B8.5.

## 1. Alteração crítica — P002 e unidade amostral

A explicação do pesquisador estabelece que cada lista contém avaliações do mesmo caso; não há garantia de identidade do avaliador entre casos nem de correspondência entre posições das listas dentro do caso. Igualdade de comprimentos é uma propriedade estrutural, não semântica. As 13 listas não podem ser interpretadas como vetores de um mesmo médico por posição sem evidência adicional. Nem as medidas geométricas estão isentas dessa incerteza.

A orientação DC002 de Saulo (preservar anotações separadamente, sem consenso) permanece. O índice de anotação é localizador posicional, não identificador de médico. Uma linha da expansão existente é uma **amostra tabular candidata de pareamento posicional não confirmado**. Não se pode declarar que a linha seja uma anotação médica verdadeira. Preserve ordem original, cardinalidade, identificadores e mapeamento reversível para os valores da fonte. Não mude silenciosamente os campos ou o sentido de `semantic_alignment_confirmed=false`. Não afirme correspondência semântica pela simples igualdade de comprimentos.

**Proposta ainda não aprovada para P002:** caso Saulo e o pesquisador aceitem, usar o pareamento posicional como referência operacional e comparar pareamentos alternativos por permutações intranódulo, sem mudar marginais, cardinalidade ou vínculos. A avaliação multivariada passa a ser relativa à referência operacional, não à distribuição conjunta médica verdadeira. Permutar não reconstrói a verdade; estabilidade não identifica os pareamentos. Se a hipótese não for aceita, reconsiderar representação por conjuntos/marginais, ou estudo separado de casos com uma anotação (avaliar viés de seleção e mudança da população-alvo). Não usar consenso sem revisão explícita da orientação. O planejamento detalhado consta em [transição](../metodologia/PLANO_TRANSICAO_DADOS_REAIS.md).

## 2. Revisão de critérios — proposta para aprovação

As referências são contratos lidos no commit base, não novos IDs. O objetivo é conservar o rigor e tornar as condições executáveis. A coluna de critérios candidatos **não reduz nem substitui** os critérios vigentes até integração expressamente aprovada. Todos os dez itens permanecem abertos.

| Item / critério | Estado e evidência anterior | Condição candidata e evidência exigida |
|---|---|---|
| B4.6 / CB4-19 | Condicional; expansão protegida CF05 reportada, alinhamento não comprovado. O contrato exige confirmação semântica e condições de uso. | Identidade e custódia comprovadas no escopo autorizado, reaproveitar B2/B3; P010 confirmada para o recorte; P002 decidida academicamente. Se adoção de hipótese posicional, alterar explicitamente o requisito semântico para validação de referência operacional, sem falsa confirmação, com parecer e teste estrutural/reversibilidade/contagem. Se rejeitada, redesenhar contrato antes de usar representação. |
| B4.7 / CB4-20 | Pendente | Auditoria dos requisitos B4.6 no escopo aceito e deliberação expressa; nenhum aceite por mera alteração textual. |
| B5.6 / CB5-19 | Condicional; preserve-only-v0.1 reportada | Ratificar P003–P005 (preservar multiplicidades, código 5 desconhecido, escalas originais); verificar diagnósticos e conservação de valores/linhagem e zero intervenção não autorizada; B4 e P010 satisfeitos. Qualquer intervenção requer manifesto e autorização; domínio gerativo do código 5 não decidido pela curadoria. |
| B5.7 / CB5-20 | Pendente | Auditoria de reconciliação, política aplicável e aceite formal depois de B5.6. |
| B6.6 / CB6-19 | Parcial; EDA de treino reportada, sem divulgação aprovada | Validar representação e tipos aprovados, complementar localmente análise nominal/frequências/contingências, centroide e agrupamentos em escopo pertinente; limitar dependências à hipótese de pareamento, distinguir informação marginal e conjunta; verificar invariantes e autorização P010. Proibido adaptar pelo holdout. |
| B6.7 / CB6-20 | Pendente | Parecer acadêmico do recorte/representação e aceite das evidências B6.6; não implica validação de todos os espaços candidatos. |
| B7.6 / CB7-19 | Condicional; split SG01 exploratório persistido, interseções reportadas vazias | Validar snapshot/manifesto, identidade de grupos e atribuições, proporções-alvo por paciente 70/15/15, política uniforme por anotação, distribuição em escopo autorizado, ausência de interseções; registrar exposição global histórica, congelar antes de ajuste adaptativo futuro. Não alterar split para obter melhores resultados. Custódia e acesso separados. |
| B7.7 / CB7-20 | Pendente | Aceite explícito do protocolo e do congelamento efetivamente verificado, não apenas decisão de proporções. |
| B8.6 / CB8-19 | Parcial; persistência/auditoria CF05 reportadas, reconciliação F7 encerrada administrativamente | Consolidar os recibos e evidências das condições anteriores, provar consistência e rastreabilidade, proteção e reconciliação de versões. Não repetir processamento desnecessário. Validar proteção do holdout e limites da compatibilidade B6/B7; revisão de divulgação; sem declaração de isolamento absoluto. |
| B8.7 / CB8-20 | Pendente | Auditoria final de todos os aceites e decisão expressa de encerramento; decisão sobre release separada (pode permanecer sem release). Nenhum merge ou tag automático. |

## 3. Dependências e mudança de contrato

- B4 é o primeiro portão semântico. Não declarar CB4-19 satisfeito enquanto o requisito original de confirmação persistir. Eventual aprovação de hipótese operacional é revisão de contrato, não prova do alinhamento.
- P001 aceita a fonte de trabalho, não autentica extração ou licença. P010 exige confirmação de permissões/ética aplicáveis ao uso pretendido. Mantêm-se PP01–PP10 e DC013. Não processar real para fechar os critérios sem autorização específica.
- B5 preserva a fonte independentemente do domínio gerativo. B6 e B7 devem coordenar a EDA e o congelamento antes de novos ajustes: cumprir o contrato de proteção, sem impor uma sequência circular. Evidência de EDA anterior é histórica, não novo acesso.
- CB4–CB8-01–18 e seus testes/registros históricos permanecem. Não renumerar critérios, não mudar denominadores ou registrar nova execução.
- A conclusão B4–B8 é distinta de autorização de piloto, validação científica e release. O portão real vigente permanece: proveniência e semântica adequadas ao recorte, condições de uso, curadoria, protocolo pré-especificado, split congelado e autorização específica. Recomenda-se encerrar a Fundação antes do piloto; qualquer exceção requer decisão explícita e revisão do portão, não está autorizada.

## 4. Fontes verificadas

Todos os arquivos abaixo em `docs/dados/`, no commit base (SHA Git do blob):

| Contrato | Blob |
|---|---|
| CONTRATO_DE_EXPANSAO.md | `5469aae20acc08fd923bfbedc3d6d78af4fe6c4f` |
| CONTRATO_DE_CURADORIA.md | `20153990deae3db8e37d04ff6d0e9574bb65915a` |
| CONTRATO_EDA_REPRESENTACAO.md | `27aaa1d3f19b9cbcf02173a5c2d56d52f76effee` |
| CONTRATO_DE_SEGREGACAO.md | `8a9903b95fee6778c5497e6b7961d49c9ffe0d0c` |
| CONTRATO_DE_CONSOLIDACAO.md | `8f32e71c321dd29ef4ca22d14e0e7b44c4d9c08b` |

[Registro da Fundação](../governanca/REGISTRO_DE_IMPLEMENTACAO_DA_FUNDACAO.md), [decisões](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md), [política](../governanca/POLITICA_PROTECAO_DADOS.md). Sem leitura do CSV, artefatos privados, treino ou holdout nesta elaboração.
