# Consolidação operacional — R-SEM9, Etapa 09B

**Registro de 10/12/2026.** Escopo exploratório do protótipo, PR [#40](https://github.com/fmfelipemartins/lung-nodule-ga/pull/40), branch `feat/v0.3-r-sem9`. O pesquisador autorizou a consolidação 09B.5, preservando o protocolo, a custódia local e a autorização separada de merge/release. O registro não ratifica as minutas de Fundação ou decisões acadêmicas.

## Evidências e estado

| Bloco | Evidência | Estado |
|---|---|---|
| 09B.1 | Orçamento analítico e referência integral, conforme protocolo pré-especificado | Concluído no escopo exploratório |
| 09B.2 | Candidato `949e03e65a0ba4f6d33bff1cb44605474de0382d`; [Infrastructure CI](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48449012327) e [piloto artificial](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48449012364) aprovados; 1.537 casos distintos por plataforma | Concluído |
| 09B.3 | Terminal local fornecido pelo pesquisador; preflight READY, execução COMPLETED, igualdade do manifesto, da validação e dos tamanhos dos papéis; integridade dos artefatos conferida | Concluído no escopo reportado |
| 09B.4.1 | Notebook real integral renderizado localmente, 31 células, 13 células de código executadas, nove figuras; validação independente nbformat e SHA-256 conferidos no terminal | Concluído tecnicamente; inspeção visual pelo pesquisador não confirmada |
| 09B.4.2 | Extração pareada A/B, controles, fidelidade, discriminação, novidade, diversidade e extremos G0/G20; síntese exploratória examinada | Concluído no escopo reportado |
| 09B.5 | Consolidação documental e correção da chamada explícita de nbformat.validate antes do kernel, com teste artificial de regressão | Candidato em revalidação; conclusão após CI e reconciliação operacional |

Os relatórios, hashes de artefatos reais, notebook executado, métricas, análise pareada e detalhes da custódia permanecem no ambiente local autorizado. Não houve inspeção independente da máquina. Não transferir resultados para GitHub, Drive ou CI sem revisão de conteúdo, metadados, destino e autorização específica. A comparação A/B não integra o notebook demonstrativo. A release v0.2.0 e a main de referência permanecem preservadas durante esta consolidação.

## Limites e agenda científica

O parecer privado preserva evidências favoráveis, desfavoráveis e inconclusivas, inclusive falhas dos controles negativos. A comparação é descritiva, pareada por cinco sementes por método, com a mesma segregação exploratória e V2 por semente; não é teste confirmatório nem generalização clínica. A alteração de R muda cardinalidade e composição. Distâncias e coincidências perante R próprio não são equivalentes a uma comparação comum. BA/AUC próximas de 0,5 não provam indistinguibilidade geral. A genealogia conta fontes fundadoras na ascendência, não contribuição alélica, pacientes ancestrais ou tamanho efetivo populacional. A hipótese de alinhamento posicional continua não confirmada; malignidade é suspeita radiológica, não diagnóstico. Não houve uso do holdout nesta etapa; reconhecer EDA global histórica.

A agenda futura, ainda proposta, inclui estudar a relação entre média das distâncias aos k vizinhos e distância ao mais próximo, examinar fronteiras de Pareto e seleção, investigar mecanismos de fidelidade e diversidade, e avaliar novidade/cobertura com referência comum se houver justificativa. Nenhuma intervenção científica nova foi autorizada nesta consolidação. Preservar os dois cenários, sem tuning retrospectivo.

## Engenharia e segurança

A linha de validação do notebook havia sido absorvida pelo comentário da adaptação. A validação local independente comprovou a estrutura do artefato já produzido; a correção restabelece a validação antes de iniciar o kernel. O teste de regressão usa envelope e template artificiais, sem iniciar kernel. Não é necessária nova geração nem sobrescrita do notebook real existente.

Avisos locais relatados: ZeroMQ/Proactor (compatibilidade Windows) e kernel Jupyter sobre TCP sem criptografia. A renderização terminou normalmente; não há evidência de incidente, mas também não há verificação independente da interface de escuta, do isolamento ou da criptografia. Manter execução restrita à máquina autorizada, sem kernel remoto, túnel ou porta exposta; revisar configuração de transporte e controle de acesso antes de futuras renderizações reais quando pertinente. Não declarar que TCP local é criptografado. Nenhuma alteração de transporte ou dependência nesta consolidação.

## Retomada da Etapa 10

Após a validação do novo candidato e o registro operacional na matriz, retomar a consolidação da release: conferir notebook visualmente em custódia local, reconciliar referências documentais essenciais, revisar metadados de versão e lock, checar escopo e integridade do PR e executar checks finais artificiais. O versionamento atual ainda declara 0.2.0; a mudança para 0.3.0 é tarefa da Etapa 10. Merge, tag e release dependem de autorização pertinente. A sincronização do checkout e dos índices de referência será feita sobre a versão efetivamente integrada; não declarar reconciliação local ou release antes de evidência. Não abrir o holdout nem encerrar Fundação/F1–F7 ou aprovações acadêmicas por inferência.

[Protocolo 09B](../metodologia/PROTOCOLO_SEM9_09B.md) · [Política de proteção](POLITICA_PROTECAO_DADOS.md) · [Roadmap](ROADMAP_DO_PROJETO.md) · [Matriz experimental](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit)

## Encerramento definitivo — evidência posterior (10/12/2026)

A CI do candidato `3fe81b69b1742842a575e79c1d5b3491ec8d07ba` concluiu com sucesso: [Infrastructure CI 48463286846](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48463286846), Ubuntu 24.04 1.538/1.538 (278,92 s), Windows Server 2025 1.538/1.538 (325,41 s, um aviso ZeroMQ/Proactor não impeditivo). O teste `test_render_validates_before_kernel` passou nas duas plataformas. [Piloto artificial 48463286859](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48463286859): 70 medianas artificiais exatamente iguais à execução anterior, contabilidade preservada, 31 células/13 códigos/9 figuras e 20 diagnósticos aprovados. São 1.538 casos distintos e 3.076 aprovações, não repetições científicas. A validação se aplica ao SHA auditado.

O encerramento 09B.1–09B.5 foi registrado no [LNG-EVT0107](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A110:L110). A 09B está concluída no escopo exploratório autorizado; a 10.1 foi concluída com ressalva de distribuição e a 10.2 prepara os metadados 0.3.0. A confirmação visual do notebook real continua local. O parecer de governança não autoriza divulgação de métricas reais, não ratifica a distribuição pública de agregados históricos e não encerra Fundação ou validação acadêmica. Manter o identificador interno de protocolo e a proveniência das execuções originais.

## Vinculação à distribuição publicada (10/12/2026)

Candidato `be6fef1aa0106811655f14ac5027e1e09268adb3` aprovado na [Infrastructure CI 48466704980](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704980) e no [piloto artificial 48466704990](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704990). Ubuntu 24.04: 1.538/1.538 em 180,63 s; Windows Server 2025: 1.538/1.538 em 317,16 s, um aviso ZeroMQ/Proactor não impeditivo. O piloto artificial manteve 25 condições, 50 fluxos, 3.200 indivíduos finais, 31 células/13 códigos/9 figuras, 20 diagnósticos aprovados, cinco ajustes EM convergentes e igualdade exata das 70 medianas comparadas à baseline anterior. A validação de ambiente e lock passou nas duas plataformas. São 1.538 casos distintos, 3.076 aprovações, não repetições científicas.

A [release v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.3.0) (ID 476630158) foi publicada em 10/12/2026 às 12:21:59 UTC (09:21:59 em Fortaleza), marcada Latest, sem draft ou pre-release e sem anexos adicionais. A tag `v0.3.0` aponta para o merge `7d234c1fb24d8720d2e4001e255ff781b92b73ed` do PR #40, com árvore `4d19a143d85f4b23237b86f27b07f00b589a78ed` idêntica à do candidato validado. A tag v0.2.0 permanece em `e7ed767f2b422e8023a2067c3be7c3902cb3b216`. A release não será retagueada por esta reconciliação documental. A 09B permanece encerrada no escopo exploratório autorizado. Em 10/12/2026, o pesquisador ratificou expressamente a distribuição pública exclusivamente da edição agregada histórica R-GEO existente, observadas as condições de uso e exigências institucionais aplicáveis, e autorizou a integração do PR #40, tag e release. A ratificação não abrange outros artefatos reais nem certifica conformidade independente. PP01–PP10 e DC013 permanecem aplicáveis; dados brutos, derivados individuais, relatórios reais protegidos, notebook real R-SEM9 e comparação A/B permanecem em custódia local. A reconciliação 10.5 não reabre a análise A/B nem altera os artefatos originais. A inspeção visual do notebook real ainda não foi confirmada; a validação técnica anterior permanece registrada.
