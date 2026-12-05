# lung-nodule-ga

Projeto de mestrado em Ciência da Computação no PPGCC/IFCE sobre geração de dados tabulares sintéticos para pesquisa com metadados de nódulos pulmonares do LIDC-IDRI.

## Escopo e estado

O objeto de estudo definido é o Lung Nodule Image Metadata. A orientação registrada adota uma anotação por amostra, preservando os vínculos por paciente e nódulo. A avaliação de um método evolutivo multiobjetivo para gerar dados sintéticos é uma proposta científica em validação. Genesis (16/16) e ACL (24/24) encerradas. B1 — Ambiente foi encerrada por aceite expresso do pesquisador após G-B1-09D, com [LNG-EVT0014](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A17:L17), [ENT-B1-08](https://drive.google.com/file/d/1BcjPK81cuS4pPkLYKeOGOiYim0Ce4AqZ/view) custodiado e auditoria final aceita. O parecer anterior é condicional por sua data de emissão; o aceite posterior completou a condição. G-RD-01 confirmou a presença do parecer e o inventário de 47 arquivos privados, sem recálculo independente do hash. B2 — Proveniência e B3 — Ingestão permanecem formalmente abertas. B2.1/B2.2 foram aceitas com lacunas; B2.4–B2.6 foram aceitas e integradas preliminarmente pelo [PR #9](https://github.com/fmfelipemartins/lung-nodule-ga/pull/9); B2.3/B2.7 permanecem condicionadas. B3.1–B3.5 foram aceitas no escopo artificial e integradas pelo [PR #11](https://github.com/fmfelipemartins/lung-nodule-ga/pull/11); B3.6/B3.7 não executadas. A intervenção G-PD-01–03 suprimiu PD-OC01 da versão corrente do contexto científico pelo [PR #10](https://github.com/fmfelipemartins/lung-nodule-ga/pull/10); a referência permanece alcançável no histórico, sem reescrita. DC006–DC015 conservam o estado de propostas; P001–P010 permanecem pendentes. B4–B8 e F1–F7 não iniciadas. Nenhuma autenticação do CSV real, expansão, curadoria, experimento científico ou release decorre dessas intervenções. A Fundação de Dados está formalmente em 1/8 (12,5%); B2 e B3 têm 5/7 subatividades aceitas cada, nos respectivos escopos. v0.1.0 permanece proposta. [Contexto científico](docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md) · [Decisões científicas](docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md) · [Matriz oficial](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit)

Contratos preliminares: [proveniência](docs/dados/PROVENIENCIA_DO_DATASET.md), [schema](docs/dados/schema.json), [dicionário](docs/dados/DICIONARIO_DE_DADOS.md), [ingestão](docs/dados/CONTRATO_DE_INGESTAO.md). Implementação: `lung_nodule_ga/provenance.py` e `lung_nodule_ga/loader.py`. O loader interpreta os agrupamentos, sem expansão ou curadoria. Não existe motor evolutivo implementado. G-RD-01 foi aceito; G-RD-02A/B autoriza apenas publicação e validação documental. Merge documental, custódia das novas evidências, matriz, substituição das referências do ChatGPT e sincronização local dependem das autorizações e verificações subsequentes. A matriz permanece na fotografia administrativa de B1 durante esta preparação; não pressupor sincronia automática. A próxima deliberação, após reconciliação, poderá tratar B2.3 protegida ou planejamento artificial de B4, sem autorização implícita para dados reais ou para iniciar B4.

## Ambiente e estrutura

- **Ferramentas** · CPython 3.11.18, uv 0.13.13 e Git.
- **Dependência direta** · pandas. **Transitiva** · NumPy, via pandas. **Desenvolvimento** · pytest, no grupo `dev`. O `uv.lock` registra as versões resolvidas por plataforma.
- **Versionáveis** · `lung_nodule_ga/` contém o namespace da aplicação na raiz. `tests/` contém os testes de infraestrutura, proveniência e ingestão, `docs/` reúne a documentação e `.github/workflows/` contém o workflow. A configuração usa `package = false`.
- **Locais e ignorados** · `.venv/` e `data/raw/`, `data/interim/` e `data/processed/`. As pastas de artefatos e resultados também são protegidas conforme a política de dados.

## Início rápido

Em um checkout Git autorizado que contenha os arquivos da infraestrutura e um índice real preenchido, execute na raiz do projeto. Os comandos pressupõem que o CPython 3.11.18 gerenciado pelo uv já esteja disponível. Confira o SHA e os caminhos rastreados antes dos testes; não sobrescreva uma venv válida.

```text
uv --version
uv sync --locked --group dev --python 3.11.18 --managed-python --no-python-downloads --no-build
uv run --no-sync --no-python-downloads --offline python -B -m pytest tests/ -v -p no:cacheprovider
```

A sincronização acima pode obter dependências quando houver autorização de rede. O guia cobre o procedimento exclusivamente offline, a criação dos ambientes e a verificação do lock. [Guia de reprodução](docs/REPRODUCAO_DO_AMBIENTE.md)

## Testes, dados e CI

A suíte atual contém **172 casos de teste distintos**: oito de ambiente, 39 de proteção, 54 de proveniência e 71 de ingestão. A [baseline tecnológica de 05/12/2026](https://github.com/fmfelipemartins/lung-nodule-ga/tree/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9), commit `1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9`, árvore `0ebd03591f21b9b7550cf5f80ab8f1eb334f6d24`, 30 arquivos contém 172 casos distintos: 47 de B1, 54 de B2 e 71 de B3, aprovados em Ubuntu 24.04 e Windows Server 2025 na [CI 47558463027](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47558463027), do candidato `358f27ff0124ec4e931acc19b1497fd797e43280`. A árvore do merge é idêntica à do candidato; não houve execução adicional no SHA de merge. Todos os testes de registros usam fixtures artificiais. A política PP01–PP10 rege o uso dos diretórios privados e da infraestrutura de testes. [Política de proteção dos dados](docs/governanca/POLITICA_PROTECAO_DADOS.md)

O [workflow de CI](.github/workflows/ci.yml) para PRs destinados a `main` fixa actions por SHA e checksums do uv por plataforma. A [execução 47513785304](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304) aprovou 47/47 em Windows 2025 e 47/47 em Ubuntu 24.04 no [commit candidato](https://github.com/fmfelipemartins/lung-nodule-ga/commit/8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634); o [merge](https://github.com/fmfelipemartins/lung-nodule-ga/commit/9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8) preservou integralmente sua árvore. TD39 verifica caminhos do índice, não conteúdo ou controle de acesso; um índice vazio não constitui validação útil.

A reprodução local offline passou nas duas condições descartáveis R01/R02, com 47 testes aprovados em cada uma, usando cache existente. RC01 reportou 47/47 após o PR #6; C.4 reportou 47/47 após o PR #7. A [CI do PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47521535715) aprovou os mesmos 47 casos em cada plataforma. Até a baseline `23b2fa6`, foram registradas 14 execuções integrais, 658 aprovações acumuladas, 188 em CI; não são casos independentes ou benchmarks. A evidência final de G-B1-09D consta de ENT-B1-08 e dos registros de aceite. A sincronização local depois de B1 não foi verificada. Essas verificações são tecnológicas, não experimentos científicos.

Até o encerramento de B1: 18 execuções integrais, 846 aprovações acumuladas (564 locais, 282 remotas). Depois de B1: quatro workflows, oito jobs e 842 aprovações adicionais, total histórico de 26 execuções integrais e 1.688 aprovações (564 locais, 1.124 remotas). Cada aprovação corresponde a um caso executado em uma plataforma/execução; não são 1.688 casos distintos, evoluções independentes, benchmarks ou resultados científicos. Contagem encerrada no marco tecnológico de G-B3-02; a CI desta revisão documental ainda não é contabilizada.

## Governança

[Roadmap](docs/governanca/ROADMAP_DO_PROJETO.md) · [Registro de implementação B1](docs/governanca/REGISTRO_DE_IMPLEMENTACAO_B1.md) · [Referências oficiais](docs/governanca/REFERENCIAS_OFICIAIS_DO_PROJETO.md) · [Matriz de transferência do legado](docs/legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md)
