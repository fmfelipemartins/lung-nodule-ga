# F7-ROBUST-v0.1 — robustez e síntese artificial

Baseline PR #27 integrado: 74b1b2bdeb260c06bba6b47086e7e75cd3410015. Autorização do pesquisador em 06/12/2026. Protocolo pré-especificado antes de CI. Sem dados reais ou holdout.

## Robustez e sensibilidade
Repetir F6 sem alteração de métodos, com cinco novas seeds 61,73,89,107,131. 85 condições, 60 evoluções, 119.040 propostas evolutivas por plataforma. Reportar média, desvio-padrão amostral, mínimo/máximo por braço e espaço; n=5 blocos, não inferência, não equivalência ou validação externa. Sensibilidade isolada: sigma 0,15→0,075 nos motores originais A3 e M5, mesmas seeds, demais parâmetros fixos; comparar energia e novidade à condição original de F6. Dez evoluções adicionais, 19.840 propostas. Sigma opera em escala robusta A3 e bruta M5; não comparar magnitudes. Não escolher configuração retrospectivamente.

## Avaliadores e estabilidade
Controle negativo e positivo M5 do F6 nas novas seeds, comparar 400 e 4000 passos da logística, mesmos atributos, taxa, L2 e dados. kNN inalterado. Não usar teste para escolher configuração; diagnóstico de sensibilidade, sem certificar convergência. Reexecutar treino nichos seed 1011, registrar propostas de cada geração, hashes por campo, sobreviventes e hashes individuais truncados a 16 hex para localização (não prova identidade criptográfica integral). 1 evolução adicional, 1.984 propostas. Total nominal F7 71 evoluções e 140.864 propostas por plataforma, excluindo regressões. Diferenças de hash não provam causa elementar; preservar protocolo histórico.

## Persistência
CLI python -B -m lung_nodule_ga.artificial_robustness --run-name f7-piloto-01. Saída exclusiva em outputs/f7_artificial/ (ignorada), checkout rastreado limpo. Relatório inclui resultados e custos F6 das novas seeds, resumo, pares de sensibilidade, ledger integral das dez evoluções de sensibilidade e replay, diagnóstico de avaliador; não recupera ledgers históricos nem inclui ledger integral das 60 evoluções F6. Inventário SHA-256, marcador e falha testados. Não certifica atomicidade, autenticidade externa ou proteção contra adulteração. Notebook fonte sem outputs. Sem nova dependência.

## Parecer e reconciliação
F7 artificial pode ser considerada percorrida após aceite de CI e resultados, integração autorizada e conferência dos ambientes. Não equivale a encerramento formal F1–F7, Fundação (47/57), P001–P010, aprovação acadêmica ou execução real. Preservar evidências e resultados negativos. GitHub canônico; matriz registra eventos tecnológicos e estados científicos inalterados; Drive privado para síntese autorizada; clone local somente fast-forward após verificar limpeza e identidade; referências ChatGPT substituídas pelo pesquisador após conferir versões. Consolidar inventário de decisões acadêmicas separadamente.
