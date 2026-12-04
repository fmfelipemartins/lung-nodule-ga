# Registro de decisões científicas e operacionais

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.1 (minuta para revisão do pesquisador)  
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

## 3. Propostas para validação

| ID | Status | Proposta | Justificativa / critério de adoção |
|---|---|---|---|
| DC006 | Proposta | CSV bruto imutável; hash e versão | Reproduzir transformação sem perda; aprovar contrato de dados |
| DC007 | Proposta | Identificadores originais e índice de anotação para proveniência, fora dos genes | Impedir vazamento e permitir rastreabilidade; definir chave completa |
| DC008 | Proposta | Particionamento agrupado por paciente | Evitar contaminação entre observações dependentes; comprovar interseções vazias e distribuição adequada |
| DC009 | Proposta | Preservar cinco níveis de malignidade inicialmente | Não excluir incerteza sem hipótese; validar rótulo e finalidade |
| DC010 | Proposta | Indistinguibilidade operacional como meta, qualidade como requisitos simultâneos | Herança de 21/11; requer discussão com Saulo e definição de avaliadores/limiares |
| DC011 | Proposta | Iniciar pela engenharia de dados, `v0.1.0` | Evitar alterações algorítmicas antes de definir representação; validar roadmap |
| DC012 | Proposta | GitHub canônico, matriz para acompanhamento, ChatGPT cópias de referência | Evitar versões concorrentes; aprovar organização e publicar por PR |
| DC013 | Proposta | Dados brutos/processados excluídos do Git até verificação de uso/redistribuição | Evitar exposição; revisar exigências institucionais e configurações de acesso |
| DC014 | Proposta | Avaliação discriminativa pós-geração, sem uso adaptativo de holdout | Salvaguarda herdada; pré-especificar protocolo |
| DC015 | Proposta | Comparação de baselines, incluindo métodos estatísticos e eventualmente neurais | Não pressupor superioridade da evolução; igualar condições pertinentes |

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
