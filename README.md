# lung-nodule-ga

Projeto de mestrado em Ciência da Computação no PPGCC/IFCE sobre geração de dados tabulares sintéticos para pesquisa com metadados de nódulos pulmonares do LIDC-IDRI.

## Escopo e estado

O objeto de estudo definido é o Lung Nodule Image Metadata. A orientação registrada adota uma anotação por amostra, preservando os vínculos por paciente e nódulo. A avaliação de um método evolutivo multiobjetivo para gerar dados sintéticos é uma proposta científica em validação. Genesis (16/16) e ACL (24/24) encerradas. B1 — Ambiente foi encerrada por aceite expresso do pesquisador após G-B1-09D, com [LNG-EVT0014](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A17:L17), [ENT-B1-08](https://drive.google.com/file/d/1BcjPK81cuS4pPkLYKeOGOiYim0Ce4AqZ/view) custodiado e auditoria final aceita. O parecer anterior é condicional por sua data de emissão; o aceite posterior completou a condição. G-RD-01 confirmou a presença do parecer e o inventário de 47 arquivos privados, sem recálculo independente do hash. B2 — Proveniência e B3 — Ingestão permanecem formalmente abertas. B2.1/B2.2 foram aceitas com lacunas; B2.4–B2.6 foram aceitas e integradas preliminarmente pelo [PR #9](https://github.com/fmfelipemartins/lung-nodule-ga/pull/9); B2.3/B2.7 permanecem condicionadas. B3.1–B3.5 foram aceitas no escopo artificial e integradas pelo [PR #11](https://github.com/fmfelipemartins/lung-nodule-ga/pull/11); B3.6/B3.7 não executadas. A intervenção G-PD-01–03 suprimiu PD-OC01 da versão corrente do contexto científico pelo [PR #10](https://github.com/fmfelipemartins/lung-nodule-ga/pull/10); a referência permanece alcançável no histórico, sem reescrita. DC006–DC015 conservam o estado de propostas; P001–P010 permanecem pendentes. B4–B8 foram implementadas e integradas preliminarmente, com validação exclusivamente artificial; B2–B8 permanecem formalmente abertas. F1–F7 não iniciadas. Não houve nova autenticação, processamento ou curadoria do CSV real, execução científica ou release nesta trilha. Fundação de Dados: 8/8 blocos com implementação tecnológica integrada, 1/8 formalmente encerrado (12,5%); 43/57 subatividades aceitas nos respectivos escopos (75,44%): B1 8/8 e B2–B8 5/7 cada. Esses denominadores não medem progresso científico. F1–F7: 0/7. v0.1.0 permanece proposta. [Contexto científico](docs/governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md) · [Decisões científicas](docs/governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md) · [Matriz oficial](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit)

Contratos preliminares: [proveniência](docs/dados/PROVENIENCIA_DO_DATASET.md), [schema](docs/dados/schema.json), [dicionário](docs/dados/DICIONARIO_DE_DADOS.md), [ingestão](docs/dados/CONTRATO_DE_INGESTAO.md), [expansão](docs/dados/CONTRATO_DE_EXPANSAO.md), [curadoria](docs/dados/CONTRATO_DE_CURADORIA.md), [EDA e representação](docs/dados/CONTRATO_EDA_REPRESENTACAO.md), [segregação](docs/dados/CONTRATO_DE_SEGREGACAO.md), [consolidação](docs/dados/CONTRATO_DE_CONSOLIDACAO.md). Implementação preliminar em `lung_nodule_ga/`: proveniência, ingestão, expansão, curadoria, EDA e split/recibos de partição. Não existe motor evolutivo implementado.

G-RA-02B foi aceito pelo pesquisador em 06/12/2026. PA08–PA12 encerradas: 25/25 objetos no [acervo privado B4–B8](https://drive.google.com/drive/folders/1ITUA9FyQmSEXRfRP8yAiZ4y6jhxxRUsO), 882.273 bytes, hashes e tamanhos integralmente conferidos após recuperação independente do Drive; inventário SHA-256 `ecc105145b10ae05a5f42a68326b669514f40db5b76904d75ccaf79df9d8d541`. Permissões privadas verificadas; triagem por seis padrões sem sinalizações, sem certificação de ausência de informações sensíveis. Restam 43 pendências (7 administrativas, 16 tecnológicas, 10 científicas P001–P010 e 10 propostas DC006–DC015). A matriz, o clone local e as referências ChatGPT ainda exigem reconciliação; PA01–PA07 permanecem abertas. Nenhuma autorização de uso do CSV real, mudança científica, merge ou release decorre da atualização documental.

## Ambiente e estrutura

- **Ferramentas** · CPython 3.11.18, uv 0.13.13 e Git.
- **Dependência direta** · pandas. **Transitiva** · NumPy, via pandas. **Desenvolvimento** · pytest, no grupo `dev`. O `uv.lock` registra as versões resolvidas por plataforma.
- **Versionáveis** · `lung_nodule_ga/` contém o namespace da aplicação na raiz. `tests/` contém os testes de infraestrutura e da fundação B2–B8, `docs/` reúne a documentação e `.github/workflows/` contém o workflow. A configuração usa `package = false`.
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

A [baseline tecnológica B8](https://github.com/fmfelipemartins/lung-nodule-ga/tree/93052c13dd66e26f8892dc129e9c68131898ebd1) de 05/12/2026 possui commit `93052c13dd66e26f8892dc129e9c68131898ebd1`, árvore `29b80f0ad789814b7e21587f64a1e1593b61835b`, 47 blobs (699.896 bytes). A suíte nessa fotografia contém 503 casos distintos; a [CI definitiva](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47579962227) aprovou 503/503 em Windows e Ubuntu no candidato `036b8152ddeda3fc98bfe22f83e2ae47553d9cf8`, cuja árvore é idêntica à do merge. Não houve execução adicional no SHA de merge. Distribuição incremental B1–B8: 47 + 54 + 71 + 72 + 79 + 56 + 64 + 60. A política PP01–PP10 rege os testes com registros artificiais. [Política de proteção dos dados](docs/governanca/POLITICA_PROTECAO_DADOS.md).

O [workflow de CI](.github/workflows/ci.yml) para PRs destinados a `main` fixa actions por SHA e checksums do uv por plataforma. A [execução 47513785304](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304) aprovou 47/47 em Windows 2025 e 47/47 em Ubuntu 24.04 no [commit candidato](https://github.com/fmfelipemartins/lung-nodule-ga/commit/8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634); o [merge](https://github.com/fmfelipemartins/lung-nodule-ga/commit/9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8) preservou integralmente sua árvore. TD39 verifica caminhos do índice, não conteúdo ou controle de acesso; um índice vazio não constitui validação útil.

A reprodução local offline passou nas duas condições descartáveis R01/R02, com 47 testes aprovados em cada uma, usando cache existente. RC01 reportou 47/47 após o PR #6; C.4 reportou 47/47 após o PR #7. A [CI do PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47521535715) aprovou os mesmos 47 casos em cada plataforma. Até a baseline `23b2fa6`, foram registradas 14 execuções integrais, 658 aprovações acumuladas, 188 em CI; não são casos independentes ou benchmarks. A evidência final de G-B1-09D consta de ENT-B1-08 e dos registros de aceite. A sincronização local depois de B1 não foi verificada. Essas verificações são tecnológicas, não experimentos científicos.

Contagem histórica até B8 (antes da CI de G-RA-03): 40 execuções de suíte por plataforma, das quais 38 integralmente aprovadas e duas com uma falha cada; 6.820 aprovações acumuladas (564 locais e 6.256 remotas), não casos distintos, evoluções independentes, benchmarks ou resultados científicos. À fotografia G-RD-02 (28 execuções, 2.032 aprovações) somam-se 12 execuções, 4.788 aprovações e duas falhas históricas de B4–B8.

## Governança

[Roadmap](docs/governanca/ROADMAP_DO_PROJETO.md) · [Registro de implementação B1](docs/governanca/REGISTRO_DE_IMPLEMENTACAO_B1.md) · [Registro consolidado da Fundação](docs/governanca/REGISTRO_DE_IMPLEMENTACAO_DA_FUNDACAO.md) · [Referências oficiais](docs/governanca/REFERENCIAS_OFICIAIS_DO_PROJETO.md) · [Matriz de transferência do legado](docs/legado/MATRIZ_DE_TRANSFERENCIA_IRIS_LUNG_NODULE.md)
