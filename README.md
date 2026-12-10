# Lung Nodule GA

Projeto de pesquisa de mestrado em Ciência da Computação — PPGCC/IFCE. Autor: Felipe Martins. Orientador: Prof. Dr. Saulo Anderson Freitas de Oliveira.

## Versão 0.2.0 — protótipo científico demonstrativo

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

## Fluxo demonstrativo

```text
Ingestão → expansão por anotação → curadoria → segregação por paciente
  Treino → referência R → escala robusta → NSGA-II e quatro baselines
  Validação → avaliação de qualidade e discriminação pós-geração
  Holdout → isolado
```

A avaliação discriminativa não realimenta o fitness. O recorte usa a estratégia A+C, curadoria preserve-only, peso uniforme por anotação, segregação agrupada 70:15:15 por paciente, cinco sementes principais, população de 64 indivíduos e 20 gerações do NSGA-II. A configuração científica é preservada como referência exploratória. O parecer registra novidade geométrica, mas evidência desfavorável à indistinguibilidade operacional do NSGA-II; a superioridade evolutiva não foi demonstrada. A hipótese de concentração populacional merece investigação futura, não uma alteração retrospectiva do piloto. Métricas próximas de 0,5 não demonstram indistinguibilidade geral. A demonstração não encerra automaticamente as etapas científicas do roadmap histórico.

## Ambiente e reprodução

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

## Notebook de resultados reais agregados

[Resultados do piloto real R-GEO](notebooks/Lung_Nodule_GA_Demo_Real_Agregados.ipynb): edição de consulta, com sete gráficos incorporados e tabelas de métricas agregadas já calculadas. Seis figuras preservam os pixels originais; a sétima reorganiza medianas existentes. Não é um executor do piloto nem requer acesso ao acervo privado. A autorização expressa do pesquisador de 09/12/2026 limita-se a esta edição de agregados no repositório privado e não substitui condições de uso ou exigências institucionais aplicáveis. Não há dados por observação, gráficos de dispersão de registros individuais, carregador privado ou configuração de custódia. O notebook real original, os acervos e os dados derivados permanecem protegidos. Não executar esta edição na CI. A release v0.2.0 continua congelada; os resultados são exploratórios, sem validação clínica ou superioridade geral demonstrada.

## Notebook demonstrativo artificial

[Notebook R-GEO](notebooks/Lung_Nodule_GA_Demo_Artificial.ipynb): 82 células (51 Markdown e 31 de código). A cópia versionável não contém saídas de execução. Selecionar o kernel Python 3.11.18 da `.venv` e abrir na raiz do checkout ou em `notebooks`.

**Limite de reprodução:** o notebook lê um acervo artificial específico, previamente selado, verificando a identidade do manifesto. Não gera o acervo nem reexecuta experimentos. O acervo não acompanha o candidato remoto. A variável `LUNG_NODULE_GA_NOTEBOOK_ARCHIVE` permite informar a localização de uma cópia íntegra do acervo esperado. Sem ele, o notebook exibe diagnóstico de indisponibilidade e não produz as figuras empíricas. A execução visual em checkout novo não integra a evidência da CI abaixo. Consulte o [roteiro de demonstração](docs/metodologia/DEMONSTRACAO_ARTIFICIAL_DO_PROTOTIPO.md).

## Validação tecnológica

O [candidato 65d2147](https://github.com/fmfelipemartins/lung-nodule-ga/commit/65d2147fcfa2b7742d82558d8052b0c21c3fbf17) foi validado em 09/12/2026 na branch `codex/v0.1-validation`, com [CI 48217433869](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48217433869):

| Plataforma | Testes artificiais | Tempo pytest |
|---|---:|---:|
| Ubuntu 24.04 | 1.494/1.494 | 262,43 s |
| Windows Server 2025 | 1.494/1.494 | 300,63 s |

São 1.494 casos distintos e 2.988 aprovações nas duas plataformas, não execuções científicas independentes. Localmente, 1.492 casos passaram na suíte e dois na revalidação dirigida após alinhamento de TEMP, TMP e TMPDIR, sem mudança de código. A evidência refere-se ao SHA candidato e aos runners declarados, não a qualquer ambiente ou ao desempenho científico.

## Estrutura e governança

- `lung_nodule_ga/`: implementação da preparação de dados, motores e piloto.
- `tests/`: verificações com fixtures artificiais.
- `notebooks/`: demonstração artificial e edição de consulta de resultados reais agregados, especificamente autorizada para acesso restrito.
- `docs/`: contratos, protocolos, decisões, evidências e legado.
- `.github/workflows/`: integração contínua.

Dados brutos, processados, sintéticos derivados de dados reais, configurações privadas, notebooks reais originais e acervos protegidos não integram o escopo versionável nem a CI. A edição de consulta de agregados é uma exceção documental restrita, sem acesso a dados individuais e sem ampliação automática de autorização. A política PP01–PP10 permanece aplicável; exclusão do Git não equivale a anonimização ou controle de acesso.

[Roadmap](docs/governanca/ROADMAP_DO_PROJETO.md) · [Decisões científicas](docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md) · [Contexto científico](docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md) · [Proveniência](docs/dados/PROVENIENCIA_DO_DATASET.md) · [Referências](docs/governanca/REFERENCIAS_OFICIAIS_DO_PROJETO.md) · [Política de proteção](docs/governanca/POLITICA_PROTECAO_DADOS.md) · [Reprodução](docs/REPRODUCAO_DO_AMBIENTE.md) · [Matriz experimental](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit)

Os registros anteriores do README permanecem no histórico Git.

## R-SEM9 — candidato da v0.3

O PR [#40](https://github.com/fmfelipemartins/lung-nodule-ga/pull/40) introduz R-SEM9 (sete genes ordinais, incluindo os cinco níveis de suspeita radiológica de malignidade, e dois nominais), NSGA-II e quatro baselines estatísticos. O [template demonstrativo artificial](notebooks/Lung_Nodule_GA_Demo_SEM9_Artificial.ipynb) conserva 31 células, 13 de código e nove figuras, sem saídas gravadas na fonte. O modo local `--reference-mode full` permite utilizar todo o treino, mantendo a modalidade reduzida histórica e os papéis externos. O [protocolo 09B](docs/metodologia/PROTOCOLO_SEM9_09B.md) e o [registro de consolidação](docs/governanca/REGISTRO_CONSOLIDACAO_SEM9_09B.md) descrevem o escopo.

O candidato `949e03e` passou nas duas suítes artificiais de infraestrutura (1.537 testes por plataforma) e no piloto artificial integrado. A execução real integral e o notebook local concluíram, conforme evidências do pesquisador; os resultados detalhados e a comparação A/B permanecem privados. A correção de validação do renderizador está em revalidação. Esta seção não anuncia release, merge, validação acadêmica ou publicação de resultados. As seções R-GEO e a versão 0.2.0 permanecem como referência histórica.
