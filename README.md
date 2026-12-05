# lung-nodule-ga

Projeto de mestrado em Ciência da Computação no PPGCC/IFCE sobre geração de dados tabulares sintéticos para pesquisa com metadados de nódulos pulmonares do LIDC-IDRI.

## Escopo e estado

O objeto de estudo definido é o Lung Nodule Image Metadata. A orientação registrada adota uma anotação por amostra, preservando os vínculos por paciente e nódulo. A avaliação de um método evolutivo multiobjetivo para gerar dados sintéticos é uma proposta científica em validação. A entrega atual é de infraestrutura e ainda não inclui ingestão, motor evolutivo ou resultados científicos. A fase B1 segue em andamento. [Contexto científico](docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md) · [Decisões científicas](docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md)

## Ambiente e estrutura

- **Ferramentas** · CPython 3.11.18, uv 0.13.13 e Git.
- **Dependência direta** · pandas. **Transitiva** · NumPy, via pandas. **Desenvolvimento** · pytest, no grupo `dev`. O `uv.lock` registra as versões resolvidas por plataforma.
- **Versionáveis** · `lung_nodule_ga/` contém o namespace da aplicação na raiz. `tests/` contém os testes de infraestrutura, `docs/` reúne a documentação e `.github/workflows/` contém o workflow. A configuração usa `package = false`.
- **Locais e ignorados** · `.venv/` e `data/raw/`, `data/interim/` e `data/processed/`. As pastas de artefatos e resultados também são protegidas conforme a política de dados.

## Início rápido

Em uma cópia autorizada que contenha os arquivos da infraestrutura, execute na raiz do projeto. Os comandos pressupõem que o CPython 3.11.18 gerenciado pelo uv já esteja disponível.

```text
uv --version
uv sync --locked --group dev --python 3.11.18 --managed-python --no-python-downloads --no-build
uv run --no-sync --no-python-downloads --offline python -B -m pytest tests/ -v -p no:cacheprovider
```

A sincronização acima pode obter dependências quando houver autorização de rede. O guia cobre o procedimento exclusivamente offline, a criação dos ambientes e a verificação do lock. [Guia de reprodução](docs/REPRODUCAO_DO_AMBIENTE.md)

## Testes, dados e CI

A suíte contém **oito testes de ambiente** e **39 testes de proteção**. Ela usa entradas artificiais ou caminhos hipotéticos, incluindo a conferência de nomes rastreados pelo Git. A política PP01–PP10 rege o uso dos diretórios privados e da infraestrutura de testes. [Política de proteção dos dados](docs/governanca/POLITICA_PROTECAO_DADOS.md)

O workflow Windows–Linux para pull requests destinados a `main` foi revisado estaticamente. A execução remota permanece pendente. [Workflow de CI](.github/workflows/ci.yml)

A reprodução local offline passou nas duas condições descartáveis, com 47 testes aprovados em cada uma.

## Governança

[Roadmap](docs/governanca/ROADMAP_DO_PROJETO.md) · [Referências oficiais](docs/governanca/REFERENCIAS_OFICIAIS_DO_PROJETO.md) · [Matriz de transferência do legado](docs/legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md)
