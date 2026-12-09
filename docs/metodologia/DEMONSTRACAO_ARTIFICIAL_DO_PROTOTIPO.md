# Demonstração artificial do protótipo Lung Nodule GA

## 06.7 — Evidência para a auditoria

O acervo artificial de ENT-06.4.6 foi reaberto em modo de leitura com `open_archive`, sem recalcular métricas. O recibo `COMPLETED` confirmou cinco arquivos de evidência, 50 fluxos (cinco métodos, cinco sementes e duas finalidades), 25 relatórios de qualidade, 35 condições discriminativas e dez cenários C-E. As populações finais registradas somam 3.200 linhas artificiais. O manifesto verificou os bytes do acervo e o perfil confirmou a origem artificial.

O roteiro para o piloto real prevê a conferência do recibo terminal, do manifesto, do vínculo ao código, da configuração, do selo SG01 e dos recibos de treino e validação, seguida da revisão da cobertura da agenda e das ocorrências. A auditoria real aplicou esse roteiro ao acervo concluído de 06.6. [Estado da etapa 06](../governanca/ROADMAP_DO_PROJETO.md#encerramento-da-etapa-06--piloto-experimental-real-08122026)

## 06.8 — Integridade e parecer tecnológico

| Evidência | SHA-256 conferido |
|---|---|
| Notebook artificial validado | `0ca0aa25b5f5c30c3652ed208e3e7548145a97f05458ccc5970d0a5c3f25eda5` |
| Manifesto do acervo artificial ENT-06.4.6 | `a73bbab766d0ac24c43915c723408b02d906eb303dd5ea9edf62f4e0c0af7d1a` |
| Identidade da execução artificial no recibo | `79b1aec7a9164a420ed99efe78bc642210533fa51921a02dc491058b2d9f263b` |

Os bytes do notebook validado e o índice Git foram preservados. O notebook armazena zero saídas de células. A leitura do acervo selado na `.venv` com CPython 3.11.18 foi bem-sucedida. A validação anterior das fronteiras operacionais permanece em 130 aprovações e um teste integrado artificial ignorado por exigir destino explícito. Nenhuma suíte ou fluxo foi repetido. O conjunto está pronto para a demonstração tecnológica local com a fixture artificial.

## 07 — Interpretação para a demonstração

Medianas das cinco sementes registradas no acervo artificial. Para cada avaliador, mostram-se a acurácia balanceada e a AUROC da discriminação entre as amostras comparadas.

| Método | k-NN ac. bal. | k-NN AUROC | Logística ac. bal. | Logística AUROC |
|---|---:|---:|---:|---:|
| NSGA-II | 0,8516 | 0,9094 | 0,8047 | 0,8565 |
| Reamostragem empírica conjunta | 0,9493 | 0,9924 | 0,6875 | 0,8220 |
| Marginais independentes | 0,5000 | 0,5108 | 0,5895 | 0,5634 |
| Gaussiana multivariada | 0,8359 | 0,8812 | 0,7500 | 0,8596 |
| GMM diagonal | 0,8890 | 0,9344 | 0,7537 | 0,7649 |

Os controles positivo e negativo atenderam aos respectivos diagnósticos em 10 de 10 resultados de avaliador em cada controle. Os avaliadores distinguiram as amostras no braço NSGA-II nessa fixture. Uma métrica discriminativa próxima de 0,5 por si só é insuficiente para demonstrar fidelidade, cobertura ou plausibilidade. A leitura conjunta das métricas e dos cenários C-E é descritiva e limitada à fixture inventada. Superioridade gerativa, validade clínica e desempenho no dataset permanecem sem demonstração.

## 08 — Apresentação local e continuidade

1. Abra [Lung_Nodule_GA_Demo_Artificial.ipynb](../../notebooks/Lung_Nodule_GA_Demo_Artificial.ipynb) no VS Code, com o diretório de trabalho na raiz do checkout ou em `notebooks/`. Selecione o kernel CPython 3.11.18 da `.venv` do projeto.
2. Aponte para o acervo artificial já selado. Por padrão, o notebook procura `lung-nodule-ga-artificial-runs/pilot-artificial-ENT-06-4-6-20261208` no diretório irmão do checkout. Para outra localização desse mesmo acervo, use a variável `LUNG_NODULE_GA_NOTEBOOK_ARCHIVE`. Confira `COMPLETED` e o SHA-256 do manifesto na abertura.
3. Mostre o NSGA-II e a população final nas seções 09–10, a qualidade gerativa nas seções 13–14 e os papéis e controles discriminativos nas seções 15–16. Use as seções 17–18 para discutir a sensibilidade, as limitações e a evidência ainda necessária. As visualizações leem o acervo existente.

O piloto real seguiu o [perfil local do adendo](../dados/ADENDO_CONTRATUAL_TRANSICAO_REAL.md#perfil-local-do-protótipo-066-08122026) e foi auditado em 06.7–06.8. Para a apresentação do piloto real, use o notebook privado aprovado, que lê o acervo concluído. Este roteiro continua sendo a referência para a demonstração artificial.
