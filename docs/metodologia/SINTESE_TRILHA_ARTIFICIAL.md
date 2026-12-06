# Síntese e parecer condicionado — percurso artificial F1–F7

06/12/2026 · PPGCC/IFCE · Felipe Martins. Aceite explícito pelo pesquisador; PR #28 integrado em ab137649dce614d46fd0d3c00d871148f233c371. A reunião e a validação acadêmica permanecem pendentes. Sem dados reais ou agregados protegidos neste documento.

## Evidência
| Marco | PR | Entrega |
|---|---|---|
| F1/F2 | 21 | Planejamento provisório |
| F3 | 22–23 | Núcleo NSGA-II contínuo, genealogia, persistência |
| F4 | 23–25 | Ablação, Energy Swap, nichos, kNN e logística |
| F5 | 26 | Motor misto tipado e replay |
| F6 | 27 | Gaussian, GMM diagonal, condicional, comparação e avaliadores mistos |
| F7 | 28 | Cinco novas seeds, sigma, diagnóstico logístico, replay, persistência adicional |

[CI F7](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47716169447), jobs 146292807228 Ubuntu 58,37 s e 146292807557 Windows 70,12 s: 605/605 cada. Candidato 176440006038357e9968f60c4fbc9e0ba9948f3f; comparação com merge sem divergências. 503 testes Fundação + 102 trilha artificial; 20.495 aprovações acumuladas, 63/65 suítes integrais (duas falhas históricas). 71 evoluções F7 por plataforma, 140.864 propostas; soma dos orçamentos nominais PR22–28 em uma plataforma por protocolo 317.440, inclui replays e reexecuções, não indivíduos independentes. [Diário](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A79:L80).

## F7: médias das cinco seeds 61,73,89,107,131, Ubuntu
Energia V ± DP amostral, novidade e BA kNN. Escalas A3/M5 distintas.
| A3 | Energia V ± DP | Novidade | BA |
|---|---:|---:|---:|
| Empírico | 0,0192 ± 0,0072 | 0 | 0,5063 |
| Marginais | 0,1256 ± 0,0158 | 0,5666 | 0,8500 |
| Gaussiana | 0,0569 ± 0,0111 | 0,1959 | 0,7016 |
| GMM diagonal | 0,0263 ± 0,0045 | 0,1660 | 0,6516 |
| NSGA-II | 0,6680 ± 0,1065 | 0,8199 | 0,8234 |
| Sem mutação | 0,4976 ± 0,0472 | 0,2623 | 0,8750 |
| Energy Swap | 0,5631 ± 0,0684 | 0,7395 | 0,8781 |
| Nichos | 0,4212 ± 0,0399 | 0,5562 | 0,8688 |

| M5 | Energia V ± DP | Novidade | BA |
|---|---:|---:|---:|
| Empírico | 0,0051 ± 0,0018 | 0 | 0,5000 |
| Marginais | 0,0350 ± 0,0024 | 0,1061 | 0,8172 |
| Condicional | 0,0040 ± 0,0026 | 0,0081 | 0,4891 |
| NSGA-II misto | 0,0797 ± 0,0201 | 0,1505 | 0,8406 |
| Sem mutação discreta | 0,0875 ± 0,0375 | 0,1209 | 0,7891 |

Condicional AUC kNN 0,4976, BA/AUC logística 0,5094/0,5023; baixa novidade. Sigma 0,15→0,075: A3 energia 0,6680→0,4814, novidade 0,8199→0,4866, 4/5 melhoram energia; M5 energia 0,0797→0,0744, novidade 0,1505→0,1415, 3/5. Controle positivo M5 logística 400→4000 passos: BA 0,7219→0,7953, AUC 0,8347→0,9076; negativo BA 0,5172 em ambos. Não selecionar retrospectivamente. Novos resultados sem diferença >1e-12 entre plataformas; replay histórico seed 1011: primeira proposta divergente ID 208 G3 (genes/custos), sobreviventes G29, progenitores G30. Causa elementar não isolada.

## Parecer e limites
F1–F7 percorridas artificialmente, sem promover estados científicos. Baselines estatísticos competitivos; não demonstrada superioridade evolutiva ou indistinguibilidade geral. Seeds novas mantêm a mesma fixture e lei análoga; sem validação externa, inferência ou equivalência de orçamento. Persistência testada em temporário inclui relatório e 11 ledgers de sensibilidade/replay, não 60 ledgers de robustez ou históricos. Notebook fonte sem outputs congelados; execução local e visual não verificadas. Fundação 47/57, P001–P010, cinco decisões provisórias e dez aceites remanescentes. Parecer favorável condicionado à reconciliação. A reunião não ocorreu nesta documentação, não há aprovação do orientador atribuída. Sem dados reais, holdout ou release.

## Reconciliação
GitHub canônico; matriz registra eventos tecnológicos, não experimentos científicos. Preservar 34 questões metodológicas acumulativas na pauta aprovada (não novos bloqueios independentes), dez P, cinco DC provisórias e dez aceites. Drive privado: preservar pacote histórico e evidências artificiais, verificar permissões e integridade. VS Code: main limpa, origem correta, fetch e fast-forward apenas após conferir SHA aprovado; sem reset, clean, execução de pipeline real. ChatGPT: substituir quatro documentos de governança por versões canônicas após merge e conferir referências. Encerramento administrativo somente após verificação; nenhum encerramento científico automático.

Protocolos: [A3 controles](PROTOCOLO_A3_CONTROLES.md), [energia e discriminação](PROTOCOLO_A3_FID_DISC.md), [nichos](PROTOCOLO_A3_NICHE_DISC.md), [M5](PROTOCOLO_M5_TYPED.md), [F6](PROTOCOLO_F6_COMPARE.md), [F7](PROTOCOLO_F7_ROBUST.md).
