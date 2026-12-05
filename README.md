# lung-nodule-ga

Projeto de mestrado em Ciência da Computação no PPGCC/IFCE sobre geração de dados tabulares sintéticos para pesquisa com metadados de nódulos pulmonares do LIDC-IDRI.

## Escopo e estado

O objeto de estudo definido é o Lung Nodule Image Metadata. A orientação registrada adota uma anotação por amostra, preservando os vínculos por paciente e nódulo. A avaliação de um método evolutivo multiobjetivo para gerar dados sintéticos é uma proposta científica em validação. A entrega atual é de infraestrutura e ainda não inclui ingestão, motor evolutivo ou resultados científicos. A infraestrutura de B1 está integrada e validada no [PR #6](https://github.com/fmfelipemartins/lung-nodule-ga/pull/6); a documentação foi reconciliada pelo [PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/pull/7). Na baseline de 05/12/2026, B1.1–B1.7 e B1.8.1–B1.8.7 estavam aceitas e B1.8.8 aguardava formalização. O encerramento de B1 somente se torna efetivo após aceite expresso do pesquisador, publicação e integração documental auditadas, reconciliação final e cumprimento de G-B1-09D, comprovados conjuntamente por LNG-EVT0014 na matriz e ENT-B1-08 custodiado no acervo privado. A presença desta revisão no Git não basta para declarar B1 encerrada. Nenhum resultado futuro é antecipado. Consultar [matriz oficial](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit) e [acervo privado de B1](https://drive.google.com/drive/folders/1COWSwlzuqo3KRjJ_Aq562qa7zjpFHk4r). [Contexto científico](docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md) · [Decisões científicas](docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md)

## Ambiente e estrutura

- **Ferramentas** · CPython 3.11.18, uv 0.13.13 e Git.
- **Dependência direta** · pandas. **Transitiva** · NumPy, via pandas. **Desenvolvimento** · pytest, no grupo `dev`. O `uv.lock` registra as versões resolvidas por plataforma.
- **Versionáveis** · `lung_nodule_ga/` contém o namespace da aplicação na raiz. `tests/` contém os testes de infraestrutura, `docs/` reúne a documentação e `.github/workflows/` contém o workflow. A configuração usa `package = false`.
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

A suíte contém **oito testes de ambiente** e **39 testes de proteção**. Ela usa entradas artificiais ou caminhos hipotéticos, incluindo a conferência de nomes rastreados pelo Git. A política PP01–PP10 rege o uso dos diretórios privados e da infraestrutura de testes. [Política de proteção dos dados](docs/governanca/POLITICA_PROTECAO_DADOS.md)

O [workflow de CI](.github/workflows/ci.yml) para PRs destinados a `main` fixa actions por SHA e checksums do uv por plataforma. A [execução 47513785304](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304) aprovou 47/47 em Windows 2025 e 47/47 em Ubuntu 24.04 no [commit candidato](https://github.com/fmfelipemartins/lung-nodule-ga/commit/8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634); o [merge](https://github.com/fmfelipemartins/lung-nodule-ga/commit/9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8) preservou integralmente sua árvore. TD39 verifica caminhos do índice, não conteúdo ou controle de acesso; um índice vazio não constitui validação útil.

A reprodução local offline passou nas duas condições descartáveis R01/R02, com 47 testes aprovados em cada uma, usando cache existente. RC01 reportou 47/47 após o PR #6; C.4 reportou 47/47 após o PR #7. A [CI do PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47521535715) aprovou os mesmos 47 casos em cada plataforma. Até a baseline `23b2fa6`, foram registradas 14 execuções integrais, 658 aprovações acumuladas, 188 em CI; não são casos independentes ou benchmarks. A evidência final de G-B1-09 será registrada em ENT-B1-08. Essas verificações são tecnológicas, não experimentos científicos.

## Governança

[Roadmap](docs/governanca/ROADMAP_DO_PROJETO.md) · [Registro de implementação B1](docs/governanca/REGISTRO_DE_IMPLEMENTACAO_B1.md) · [Referências oficiais](docs/governanca/REFERENCIAS_OFICIAIS_DO_PROJETO.md) · [Matriz de transferência do legado](docs/legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md)
