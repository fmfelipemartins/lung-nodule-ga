# Lung Nodule GA

**Delimitação científica — 12/12/2026.** Conforme [DC016](docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), a pesquisa de mestrado tem como objeto o Lung Nodule GA. Os trabalhos com o dataset Iris são exclusivamente didáticos e formativos: não integram a fundamentação, os antecedentes científicos, os resultados, os baselines ou as contribuições do mestrado. O acervo histórico de aprendizagem e engenharia permanece segregado. Métodos comuns exigem fundamentação independente na literatura pertinente e evidências próprias do Lung Nodule GA.

Projeto de pesquisa de mestrado em Ciência da Computação — PPGCC/IFCE. Autor: Felipe Martins. Orientador: Prof. Dr. Saulo Anderson Freitas de Oliveira.

## Versão 0.3.0 — R-SEM9

**Estado:** [release v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.3.0) publicada em 10/12/2026 (Latest). O [PR #40](https://github.com/fmfelipemartins/lung-nodule-ga/pull/40) foi integrado em `7d234c1fb24d8720d2e4001e255ff781b92b73ed`; a tag aponta para esse commit, cuja árvore é idêntica à do candidato aprovado `be6fef1aa0106811655f14ac5027e1e09268adb3`. A release v0.2.0 permanece histórica e intacta. A documentação corrente em main pode receber adendos posteriores; para reproduzir a distribuição congelada, usar a tag v0.3.0.

O projeto investiga a geração tabular sintética por computação evolutiva (NatGenAI), com metadados derivados do LIDC-IDRI. O recorte exploratório R-SEM9 usa sete ordinais (incluindo a suspeita radiológica de malignidade) e dois nominais, em embedding fixo de 17 dimensões, sem identificadores ou atributos geométricos. Cada anotação é uma amostra, com vínculo por paciente/nódulo e hipótese de pareamento posicional A+C; observações relacionadas não são independentes. Malignidade radiológica não é diagnóstico clínico.

| Método | Gerador R-SEM9 |
|---|---|
| M01 | NSGA-II |
| M02 | Reamostragem empírica conjunta |
| M03 | Marginais independentes |
| M04 | Distribuição conjunta discreta suavizada no suporte observado |
| M05 | Mistura categórica |

```text
Ingestão → expansão por anotação → curadoria preserve-only → split por paciente
  Treino → referência reduzida ou integral → embedding tipado
         → NSGA-II e quatro baselines
  Validação → qualidade, diversidade, genealogia e discriminação pós-geração
  Holdout → excluído da avaliação
```

O protocolo preserva população 64, 20 gerações, cinco sementes, alocação externa por grupos e avaliação discriminativa pós-geração. As métricas incluem fidelidade marginal e multivariada, energia V, novidade, cobertura, diversidade e genealogia. BA/AUC próximas de 0,5 não demonstram indistinguibilidade geral. O protótipo não comprova superioridade evolutiva, anonimização ou adequação clínica.

### Demonstração R-SEM9

**[Notebook real integral — edição de agregados renderizada](notebooks/Lung_Nodule_GA_Demo_SEM9_Real_Agregados.ipynb).** Edição de consulta do piloto com referência integral de treinamento (4.817 anotações), 31 células, 16 tabelas e nove figuras experimentais incorporadas, além de dois diagramas didáticos estáticos, incluindo V08 (frequências reais e sintéticas) e V11 (avaliação discriminativa dos cinco métodos). Não executar as células: o notebook não contém o executor nem requer o acervo privado para visualização. As figuras preservam os pixels da execução original; os resultados são exploratórios. Distribuição pública desta edição específica ratificada pelo pesquisador em 10/12/2026, observadas as condições de uso e exigências institucionais aplicáveis. Publicação documental posterior à tag v0.3.0, sem alteração da implementação científica. [Registro de consolidação e auditoria](docs/governanca/REGISTRO_CONSOLIDACAO_SEM9_09B.md).


O [template artificial](notebooks/Lung_Nodule_GA_Demo_SEM9_Artificial.ipynb) tem 31 células, 13 de código, nove visualizações experimentais produzidas na execução e dois diagramas didáticos estáticos em Markdown, sem saídas de código gravadas. O [workflow artificial](.github/workflows/semantic-pilot.yml) produz seu próprio relatório e executa o notebook com fixtures inventadas, sem CSV real. Para reprodução, utilizar o [guia do ambiente](docs/REPRODUCAO_DO_AMBIENTE.md) e as instruções do workflow, em diretório temporário dedicado e novo. O módulo `semantic_local` oferece pré-verificação por padrão e exige `--execute` para a execução autorizada; `--reference-mode full` utiliza todo o treino. O módulo `semantic_local_notebook` renderiza a partir do relatório local concluído e de seu SHA-256, sem repetir a geração. As duas operações reais exigem custódia local autorizada. A análise A/B permanece interna, fora do notebook.

Os dois notebooks R-SEM9 compartilham os diagramas de [pipeline completa](notebooks/figuras/sem9_pipeline.svg) e [cromossomo](notebooks/figuras/sem9_cromossomo.svg), referenciados nas células Markdown por URLs públicas fixadas no commit dos SVGs, com links locais de consulta, e a descrição vertical dos operadores e mecanismos evolutivos. São refinamentos documentais posteriores à tag, sem nova execução real ou alteração das saídas históricas.

### Evidência tecnológica e governança

O candidato final `be6fef1aa0106811655f14ac5027e1e09268adb3` foi aprovado na [Infrastructure CI 48466704980](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704980) (1.538 casos artificiais por plataforma) e no [piloto artificial 48466704990](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704990), com igualdade das 70 medianas artificiais em relação à execução anterior. O conteúdo integrado é idêntico ao validado. A Etapa 09B foi encerrada; o [registro operacional](docs/governanca/REGISTRO_CONSOLIDACAO_SEM9_09B.md) e o [protocolo](docs/metodologia/PROTOCOLO_SEM9_09B.md) preservam evidências e limites. A reconciliação dos ambientes (10.5) está em andamento, sem nova execução científica.

A visibilidade pública do repositório é deliberada pelo pesquisador. Ela não amplia as autorizações de distribuição de artefatos reais. Dados brutos, derivados individuais, relatórios protegidos, notebook real R-SEM9 original e comparação A/B permanecem em custódia local. A edição agregada R-SEM9 especificamente ratificada é uma exceção documental adicional à edição histórica R-GEO. A autorização inicialmente privada da edição agregada histórica R-GEO foi ratificada pelo pesquisador para distribuição pública em 10/12/2026, exclusivamente para a edição existente, observadas as condições aplicáveis (PP07/PP10). Não presumir autorização para outros artefatos, conformidade ética ou anonimização.

[Notas e evidências da v0.3.0](docs/RELEASE_NOTES_V030.md) · [Política de proteção](docs/governanca/POLITICA_PROTECAO_DADOS.md)

## Histórico — versão 0.2.0 (R-GEO)


O projeto investiga geração tabular sintética por computação evolutiva, na perspectiva de Natural Generative AI (NatGenAI), com metadados de nódulos pulmonares derivados do LIDC-IDRI. Cada anotação constitui uma amostra; os vínculos por paciente e nódulo são preservados. Anotações relacionadas não são observações estatisticamente independentes. Suspeita radiológica de malignidade não é diagnóstico clínico. A expansão posicional é uma hipótese operacional; alinhamento semântico e unidades geométricas permanecem não confirmados.

O recorte R-GEO utiliza diâmetro, área de superfície e volume. O NSGA-II investiga o compromisso entre suporte empírico e novidade geométrica; a avaliação pós-geração examina fidelidade, cobertura, diversidade, plausibilidade e discriminação.

| Método | Gerador |
|---|---|
| M01 | NSGA-II |
| M02 | Reamostragem empírica conjunta |
| M03 | Marginais independentes |
| M04 | Gaussiana multivariada |
| M05 | Mistura de gaussianas diagonal |

O piloto experimental real e sua auditoria foram encerrados no escopo exploratório. A validação tecnológica final também foi encerrada. A implementação demonstrativa foi integrada pelo [PR #37](https://github.com/fmfelipemartins/lung-nodule-ga/pull/37), com conteúdo idêntico ao candidato aprovado na [CI 48221473249](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48221473249): 1.494 testes artificiais por plataforma. A versão 0.2.0 identifica este marco de distribuição, sem alterar a baseline científica demonstrativa 0.1. Não constitui validação clínica nem conclusão acadêmica. O acervo e os resultados detalhados reais permanecem sob custódia privada; a reserva final (holdout) não participou do piloto.

### Fluxo demonstrativo histórico

```text
Ingestão → expansão por anotação → curadoria → segregação por paciente
  Treino → referência R → escala robusta → NSGA-II e quatro baselines
  Validação → avaliação de qualidade e discriminação pós-geração
  Holdout → isolado
```

A avaliação discriminativa não realimenta o fitness. O recorte usa a estratégia A+C, curadoria preserve-only, peso uniforme por anotação, segregação agrupada 70:15:15 por paciente, cinco sementes principais, população de 64 indivíduos e 20 gerações do NSGA-II. A configuração científica é preservada como referência exploratória. O parecer registra novidade geométrica, mas evidência desfavorável à indistinguibilidade operacional do NSGA-II; a superioridade evolutiva não foi demonstrada. A hipótese de concentração populacional merece investigação futura, não uma alteração retrospectiva do piloto. Métricas próximas de 0,5 não demonstram indistinguibilidade geral. A demonstração não encerra automaticamente as etapas científicas do roadmap histórico.

### Ambiente e reprodução

- Git, CPython 3.11.18 gerenciado pelo uv e uv 0.13.13.
- pandas como dependência direta, NumPy transitivo; pytest no grupo `dev`.
- O grupo `notebook` contém matplotlib, IPython, ipykernel, nbformat e nbclient. As versões resolvidas estão em `uv.lock`.
- Layout plano, `package = false`.

Em um checkout autorizado, a partir da raiz e com o interpretador gerenciado disponível:

```text
uv --version
uv sync --locked --group dev --group notebook --python 3.11.18 --managed-python --no-python-downloads --no-build
uv lock --check --offline
uv pip check --offline
uv sync --locked --check --offline --group dev --group notebook
```

A sincronização pode obter dependências quando houver autorização de rede. Não sobrescrever ambientes ou acervos existentes. Para executar os testes artificiais, seguir as condições de custódia temporária do [guia de reprodução](docs/REPRODUCAO_DO_AMBIENTE.md#reprodução-do-candidato-demonstrativo) e do [workflow](.github/workflows/ci.yml).

### Edição agregada histórica — autorização específica

A [edição histórica agregada do piloto R-GEO](https://github.com/fmfelipemartins/lung-nodule-ga/blob/v0.3.0/notebooks/Lung_Nodule_GA_Demo_Real_Agregados.ipynb) é uma edição de consulta, com sete gráficos incorporados e tabelas de métricas agregadas já calculadas. Seis figuras preservam os pixels originais; a sétima reorganiza medianas existentes. Não é um executor do piloto nem requer acesso ao acervo privado. A autorização de 09/12/2026, inicialmente restrita ao repositório privado, foi ratificada para distribuição pública desta edição existente em 10/12/2026. Não substitui condições de uso ou exigências institucionais aplicáveis. Não há dados por observação, gráficos de dispersão de registros individuais, carregador privado ou configuração de custódia. O notebook real original, os acervos e os dados derivados permanecem protegidos. Não executar esta edição na CI. A release v0.2.0 continua congelada; os resultados são exploratórios, sem validação clínica ou superioridade geral demonstrada.

### Notebook demonstrativo artificial R-GEO

[Notebook R-GEO](notebooks/Lung_Nodule_GA_Demo_Artificial.ipynb): 82 células (51 Markdown e 31 de código). A cópia versionável não contém saídas de execução. Selecionar o kernel Python 3.11.18 da `.venv` e abrir na raiz do checkout ou em `notebooks`.

**Limite de reprodução:** o notebook lê um acervo artificial específico, previamente selado, verificando a identidade do manifesto. Não gera o acervo nem reexecuta experimentos. O acervo não acompanha o candidato remoto. A variável `LUNG_NODULE_GA_NOTEBOOK_ARCHIVE` permite informar a localização de uma cópia íntegra do acervo esperado. Sem ele, o notebook exibe diagnóstico de indisponibilidade e não produz as figuras empíricas. A execução visual em checkout novo não integra a evidência da CI abaixo. Consulte o [roteiro de demonstração](docs/metodologia/DEMONSTRACAO_ARTIFICIAL_DO_PROTOTIPO.md).

### Validação tecnológica histórica

O [candidato 65d2147](https://github.com/fmfelipemartins/lung-nodule-ga/commit/65d2147fcfa2b7742d82558d8052b0c21c3fbf17) foi validado em 09/12/2026 na branch `codex/v0.1-validation`, com [CI 48217433869](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48217433869):

| Plataforma | Testes artificiais | Tempo pytest |
|---|---:|---:|
| Ubuntu 24.04 | 1.494/1.494 | 262,43 s |
| Windows Server 2025 | 1.494/1.494 | 300,63 s |

São 1.494 casos distintos e 2.988 aprovações nas duas plataformas, não execuções científicas independentes. Localmente, 1.492 casos passaram na suíte e dois na revalidação dirigida após alinhamento de TEMP, TMP e TMPDIR, sem mudança de código. A evidência refere-se ao SHA candidato e aos runners declarados, não a qualquer ambiente ou ao desempenho científico.

### Estrutura e governança

- `lung_nodule_ga/`: implementação da preparação de dados, motores e piloto.
- `tests/`: verificações com fixtures artificiais.
- `notebooks/`: demonstração artificial e edição de consulta de resultados reais agregados, com autorização específica de distribuição, limitada às duas edições agregadas especificamente ratificadas.
- `docs/`: contratos, protocolos, decisões e evidências do Lung Nodule GA; `docs/legado/` preserva exclusivamente o histórico didático e tecnológico da Iris, sem função de fonte científica do mestrado.
- `.github/workflows/`: integração contínua.

Dados brutos, processados, sintéticos derivados de dados reais, configurações privadas, notebooks reais originais e acervos protegidos não integram o escopo versionável nem a CI. As edições de consulta de agregados são exceções documentais restritas, sem acesso a dados individuais e sem ampliação automática de autorização. A política PP01–PP10 permanece aplicável; exclusão do Git não equivale a anonimização ou controle de acesso.

[Roadmap](docs/governanca/ROADMAP_DO_PROJETO.md) · [Decisões científicas](docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md) · [Contexto científico](docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md) · [Proveniência](docs/dados/PROVENIENCIA_DO_DATASET.md) · [Referências](docs/governanca/REFERENCIAS_OFICIAIS_DO_PROJETO.md) · [Política de proteção](docs/governanca/POLITICA_PROTECAO_DADOS.md) · [Reprodução](docs/REPRODUCAO_DO_AMBIENTE.md) · [Matriz experimental](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit)

Os registros anteriores do README permanecem no histórico Git.
