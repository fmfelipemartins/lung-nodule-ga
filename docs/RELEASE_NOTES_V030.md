# Lung Nodule GA v0.3.0 — notas da publicação

**Publicação confirmada (Etapa 10.4).** A [release v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.3.0) (ID 476630158) foi publicada em 10/12/2026 às 12:21:59 UTC (09:21:59 em Fortaleza), marcada Latest, sem draft ou pre-release e sem anexos adicionais. A tag `v0.3.0` aponta para o merge `7d234c1fb24d8720d2e4001e255ff781b92b73ed` do PR #40, com árvore `4d19a143d85f4b23237b86f27b07f00b589a78ed` idêntica à do candidato validado. A tag v0.2.0 permanece em `e7ed767f2b422e8023a2067c3be7c3902cb3b216`. A release não será retagueada por esta reconciliação documental. Este documento é um registro pós-release, não modifica o conteúdo congelado na tag.

## Funcionalidades

- R-SEM9: sete ordinais, dois nominais, embedding fixo de 17 dimensões e operadores tipados.
- NSGA-II e quatro baselines: reamostragem empírica, marginais independentes, distribuição conjunta discreta suavizada e mistura categórica.
- Modalidades reduzida e integral da referência de treinamento, com parâmetros e sementes preservados.
- Métricas de qualidade, fidelidade, novidade, cobertura, diversidade e genealogia; discriminação externa por kNN e regressão logística.
- Pré-verificação e execução real autorizada exclusivamente local, com custódia e proveniência; renderização de resultados persistidos sem repetir geração.
- Template artificial executável (31 células, 13 códigos, nove figuras), workflow próprio e validação estrutural antes do kernel local.

## Reprodutibilidade e compatibilidade

Preservados os recortes R-GEO, R-SEM e R-MIX históricos. Python 3.11.18, uv 0.13.13, grupos dev/notebook e dependências resolvidas sem alterações. Distribuição de código-fonte via GitHub, não publicação PyPI (`package = false`). O identificador interno `sem9-pilot-v0.3-candidate` permanece para preservar as sementes e a compatibilidade experimental.

A baseline anterior ao versionamento `3fe81b69b1742842a575e79c1d5b3491ec8d07ba` aprovou 1.538 casos artificiais por plataforma, Windows Server 2025 e Ubuntu 24.04, e o piloto artificial completo. [Infraestrutura](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48463286846) · [Piloto](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48463286859). Candidato `be6fef1aa0106811655f14ac5027e1e09268adb3` aprovado na [Infrastructure CI 48466704980](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704980) e no [piloto artificial 48466704990](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704990). Ubuntu 24.04: 1.538/1.538 em 180,63 s; Windows Server 2025: 1.538/1.538 em 317,16 s, um aviso ZeroMQ/Proactor não impeditivo. O piloto artificial manteve 25 condições, 50 fluxos, 3.200 indivíduos finais, 31 células/13 códigos/9 figuras, 20 diagnósticos aprovados, cinco ajustes EM convergentes e igualdade exata das 70 medianas comparadas à baseline anterior. A validação de ambiente e lock passou nas duas plataformas. São 1.538 casos distintos, 3.076 aprovações, não repetições científicas.

## Limitações e distribuição

Protótipo exploratório, não validação clínica nem conclusão acadêmica. O pareamento posicional permanece hipotético; malignidade é suspeita radiológica, não diagnóstico. Cinco sementes por método em uma segregação exploratória não demonstram generalização. BA/AUC próximas de 0,5 não demonstram indistinguibilidade geral. Novidade, fidelidade, diversidade e genealogia não são equivalentes. Nenhuma alegação de superioridade geral ou de privacidade.

A CI é artificial. Dados reais, derivados, resultados detalhados, notebook real executado R-SEM9 e comparação A/B não integram a distribuição. Em 10/12/2026, o pesquisador ratificou expressamente a distribuição pública exclusivamente da edição agregada histórica R-GEO existente, observadas as condições de uso e exigências institucionais aplicáveis, e autorizou a integração do PR #40, tag e release. A ratificação não abrange outros artefatos reais nem certifica conformidade independente. PP01–PP10 e DC013 permanecem aplicáveis; dados brutos, derivados individuais, relatórios reais protegidos, notebook real R-SEM9 e comparação A/B permanecem em custódia local. Nenhum novo artefato real incluído pela preparação de versão. O holdout continua excluído da avaliação do piloto.

[README](../README.md) · [Protocolo 09B](metodologia/PROTOCOLO_SEM9_09B.md) · [Consolidação 09B](governanca/REGISTRO_CONSOLIDACAO_SEM9_09B.md) · [Reprodução](REPRODUCAO_DO_AMBIENTE.md) · [Política de proteção](governanca/POLITICA_PROTECAO_DADOS.md)
