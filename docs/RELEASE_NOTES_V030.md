# Lung Nodule GA v0.3.0 — notas preparatórias

**Minuta de distribuição (Etapa 10.2).** Não é uma release publicada. A publicação depende da validação tecnológica do candidato final, da revisão do escopo de distribuição e da autorização do pesquisador.

## Funcionalidades

- R-SEM9: sete ordinais, dois nominais, embedding fixo de 17 dimensões e operadores tipados.
- NSGA-II e quatro baselines: reamostragem empírica, marginais independentes, distribuição conjunta discreta suavizada e mistura categórica.
- Modalidades reduzida e integral da referência de treinamento, com parâmetros e sementes preservados.
- Métricas de qualidade, fidelidade, novidade, cobertura, diversidade e genealogia; discriminação externa por kNN e regressão logística.
- Pré-verificação e execução real autorizada exclusivamente local, com custódia e proveniência; renderização de resultados persistidos sem repetir geração.
- Template artificial executável (31 células, 13 códigos, nove figuras), workflow próprio e validação estrutural antes do kernel local.

## Reprodutibilidade e compatibilidade

Preservados os recortes R-GEO, R-SEM e R-MIX históricos. Python 3.11.18, uv 0.13.13, grupos dev/notebook e dependências resolvidas sem alterações. Distribuição de código-fonte via GitHub, não publicação PyPI (`package = false`). O identificador interno `sem9-pilot-v0.3-candidate` permanece para preservar as sementes e a compatibilidade experimental.

A baseline anterior ao versionamento `3fe81b69b1742842a575e79c1d5b3491ec8d07ba` aprovou 1.538 casos artificiais por plataforma, Windows Server 2025 e Ubuntu 24.04, e o piloto artificial completo. [Infraestrutura](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48463286846) · [Piloto](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48463286859). Evidência final do SHA de distribuição a acrescentar após a 10.3; não declarar a aprovação antecipadamente.

## Limitações e distribuição

Protótipo exploratório, não validação clínica nem conclusão acadêmica. O pareamento posicional permanece hipotético; malignidade é suspeita radiológica, não diagnóstico. Cinco sementes por método em uma segregação exploratória não demonstram generalização. BA/AUC próximas de 0,5 não demonstram indistinguibilidade geral. Novidade, fidelidade, diversidade e genealogia não são equivalentes. Nenhuma alegação de superioridade geral ou de privacidade.

A CI é artificial. Dados reais, derivados, resultados detalhados, notebook real executado R-SEM9 e comparação A/B não integram a distribuição. A autorização histórica para a edição agregada R-GEO foi restrita ao destino privado; resolver sua elegibilidade para distribuição pública antes de publicar esta release. Nenhum novo artefato real incluído pela preparação de versão. O holdout continua excluído da avaliação do piloto.

[README](../README.md) · [Protocolo 09B](metodologia/PROTOCOLO_SEM9_09B.md) · [Consolidação 09B](governanca/REGISTRO_CONSOLIDACAO_SEM9_09B.md) · [Reprodução](REPRODUCAO_DO_AMBIENTE.md) · [Política de proteção](governanca/POLITICA_PROTECAO_DADOS.md)
