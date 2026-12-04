# Legado experimental do Iris GA Minimal

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.1 (minuta para revisão do pesquisador)  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Como interpretar este registro

E01–E08 concluídos nos recortes documentados. Este é um catálogo de evidência documental, não nova auditoria numérica nem reexecução. Todos os números são da Iris. A análise principal E05–E08 usa Top100, dados reais de desenvolvimento (120), G100 e 30 sementes evolutivas 42–71; a divisão 120/30 é fixa. O holdout é utilizado para avaliação discriminativa nos protocolos correspondentes, não para geração. As séries Windows e Linux têm diferenças numéricas e não são intercambiáveis. Os intervalos bootstrap históricos são descritivos, 2.000 reamostragens pareadas por seed. Não inferir generalização a outras divisões ou bases.

## 2. Catálogo de experimentos e resultados

| ID atual / antigo | Pergunta e desenho | Evidência principal | Decisão/limite |
|---|---|---|---|
| E01 / E22, E22.1 | Associação D/P no AG escalar, 30 seeds | Spearman G100 médio −0,3095; negativo 29/30 | Diagnóstico, não causalidade dos pesos |
| E02 / E23 | Frentes de Pareto pós-hoc nos mesmos indivíduos | 3.030 populações; 7,23 não dominados em média em G100 | Não altera a seleção; não é NSGA-II |
| E03 / E24 | AG escalar × NSGA-II, G0 compartilhada, 30 pares, G100 | NSGA-II menor gap BA e melhor cobertura no protocolo | Orçamentos distintos; séries Windows/Linux separadas |
| E04-A / E25-A | Coincidências reais em G100 | Windows: NSGA-II 249/4.500, AG 0; 94,47% não coincidentes | Limiar 1e−8 no espaço padronizado; não é privacidade |
| E04-B / E25-B | Genealogia das coincidências | 206 sobreviventes G0 e 43 descendentes coincidentes | Instância nova ≠ genótipo novo |
| E04-C / E25-C | Remoção pós-evolutiva dirigida × controle equiparado | Δ gap BA +0,026297; IC [0,018704; 0,033616] | Efeito parcial das coincidências; não intervenção no motor |
| E05 | Fidelidade multivariada e efeito das coincidências | Energia NSGA-II 0,428130, AG 0,926619; filtrado 0,435988 | Top100 auditado; Top10/30/50/70 secundários não executados no pacote |
| E06 | G0 A/B/C, intervenção só na inicialização, 90 evoluções | C aumenta descendentes novos, perde fidelidade | Manter A como referência histórica |
| E07 | A/C × S0/S1, 120 evoluções | A-S1 aumenta dispersão, sem melhoria conjunta robusta | S0 permanece referência; S1 não adotada |
| E08 | Gaussiana e GMM × evolutivos, tamanhos integrais/equiparados | GMM melhor fidelidade no protocolo | Não testou BA equivalente nem custo equiparado |

Fontes: [E01](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/experimento_e01.md); [E02](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/experimento_e02.md); [E03](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/experimento_e03.md); [E04](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/experimento_e04.md); [E05](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e05.md); [E06](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e06.md); [E07](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e07.md); [E08](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e08.md).

## 3. E03/E04: discriminação e novidade

O gap BA é |média(BA)−0,5|, não média dos gaps absolutos. Reportar BA bruta e ROC-AUC. NSGA-II Top10 histórico: gap ≈ 0,0431, somente 15 sintéticos. Top100 E03/E24 CI Linux: gap ≈ 0,2895; Windows E04-C original Top100 ≈ 0,285037 (índice mestre anterior, seção 2.2). Nunca misturar as séries. E04-C manteve vantagem relativa do NSGA-II filtrado ante AG de tamanho equiparado; não demonstra que o efeito seria igual sem cópias em G0.

## 4. E05: fidelidade em relação ao desenvolvimento

| Condição (Windows, médias de 30 seeds) | Energia 4D | Wasserstein médio | KS médio | Erro correlação | Cobertura |
|---|---:|---:|---:|---:|---:|
| AG original | 0,926619 | 0,725404 | 0,444819 | 0,618400 | 1,432655 |
| NSGA-II original | 0,428130 | 0,328800 | 0,220361 | 0,133205 | 0,403581 |
| NSGA-II filtrado (n médio 141,7) | 0,435988 | 0,337426 | 0,226395 | 0,134532 | 0,411188 |
| NSGA-II remoção aleatória equiparada | 0,428536 | 0,329097 | 0,220512 | 0,132894 | 0,408807 |

Δ energia dirigida − aleatória = +0,007452. A auditoria relatou 1.950 conjuntos avaliados, 60/60 hashes Top100 E03 e 21/21 resumos bootstrap reconstruídos. O resultado caracteriza fidelidade sobre desenvolvimento, não teste externo.

## 5. E06/E07: intervenções no gerador

E06: A = 120 reais + 30 reamostragens; B = 120 intactos + 30 perturbados; C = 150 âncoras perturbadas. Ruído gaussiano padronizado sigma 0,07640486721597708, derivado da mediana de distância real leave-one-out; reflexão nos limites. O mecanismo foi mantido fixo e não é parâmetro para Lung Nodule.

| E06 | Descendentes novos não coincidentes | Energia 4D |
|---|---:|---:|
| A | 94,47% | 0,428130 |
| B | 94,07% | 0,484655 |
| C | 99,93% | 1,029881 |

C piorou energia nas 30 sementes. Perdeu dispersão ao longo da evolução; não foi isolada causalmente a responsabilidade de seleção ou sobrevivência.

E07: S0 = Pareto/crowding; S1 = maximin 4D apenas no truncamento da última frente. Desfechos primários separados: energia e fração de indivíduos nascidos após G0 e não coincidentes.

| E07 | Descendentes novos | Energia | Distância média entre pares |
|---|---:|---:|---:|
| A-S0 | 0,944667 | 0,428130 | 1,786663 |
| A-S1 | 0,941556 | 0,399825 | 1,914100 |
| C-S0 | 0,999333 | 1,029881 | 0,983007 |
| C-S1 | 0,999556 | 0,969631 | 1,111922 |

A-S1 − A-S0: Δ novidade −0,003111, IC [−0,010444; 0,003561]; Δ energia −0,028306, IC [−0,089418; 0,038591]; dispersão +0,127437, IC [0,025970; 0,227424]. Apenas 6/30 seeds apresentaram aumento estrito de novidade com energia não maior. A auditoria não reconstruiu todas as decisões de sobrevivência desde os 300 candidatos, não exportados. Não promover S1 a configuração padrão.

## 6. E08: baselines estatísticos

| Condição | Energia 4D | Novidade geométrica |
|---|---:|---:|
| AG escalar | 0,926619 | 100% |
| NSGA-II original | 0,428130 | 94,47% |
| NSGA-II filtrado | 0,435988 | 100% |
| Gaussiana integral | 0,263528 | 100% |
| GMM integral | 0,151316 | 100% |
| GMM equiparado | 0,155491 | 100% |

GMM: covariância completa, `reg_covar=1e-6`, `n_init=10`, `random_state=42`; BIC selecionou dois componentes entre 1–4, só no desenvolvimento. Contraste primário NSGA-II filtrado − GMM equiparado: +0,280496, IC [0,240905; 0,323804], positivo em 30/30. GMM original: 274/4.500 (6,09%) fora de limites empíricos, 21/4.500 não positivos. NSGA-II não apresentou essas violações no protocolo restrito. Limites empíricos não garantem validade geral, e comparar um gerador restrito a outro não restrito exige cautela. Auditoria relatou 210/210 populações e 60/60 CSVs dos baselines reproduzidos. Não há resultado BA equivalente.

## 7. Consolidação e pendências

A-S0 é referência operacional, A-S1 variante; AG escalar controle. G100/seed42 na consolidação local Windows/Python 3.14.7: A-S0 BA 0,750556/ROC-AUC 0,760148; A-S1 BA 0,741111/ROC-AUC 0,767019 (índice mestre anterior). Uma seed e métricas discordantes não comprovam superioridade de S1. A comparação discriminativa integrada em 30 seeds pareadas permanece prospectiva; E09 condicional para robustez, restrições/equidade de custos/variação de dados. Não renumerar automaticamente o estudo nem executar a Iris como pré-requisito obrigatório ao Lung Nodule.

## 8. Registro de origem e limites

- [docs/avaliacao_discriminativa_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/avaliacao_discriminativa_v04.md), [docs/arquitetura_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/arquitetura_v04.md), [docs/relatorio_regressao_historica_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_regressao_historica_v04.md).
- [Notebook científico](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/notebooks/resultados_cientificos_v04.ipynb) apresenta snapshot versionado, não reexecuta 150 evoluções.
- [Matriz histórica Iris v0.3](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit#gid=1467817284), referenciada pelo índice de 21/11; não foi reaberta nesta auditoria.
- Os artefatos RAR brutos de E05–E08 não foram acessados nesta elaboração; as cifras provêm dos relatórios auditados versionados. Não declarar auditoria independente nova. Preservar os arquivos e IDs históricos sem importar os valores como evidência do Lung Nodule.
