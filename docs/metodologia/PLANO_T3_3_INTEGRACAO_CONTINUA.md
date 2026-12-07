# Plano de implementação candidato — T3.3: integração contínua R-GEO

**Lung Nodule GA · PPGCC/IFCE · revisão 0.1-candidate · 07/12/2026**  
**Estado:** MINUTA — não vigente. Planejamento preliminar aprovado; contrato detalhado, parâmetros, arquivos e execução ainda sujeitos a autorização própria.  
**Baseline:** `5b6a935d68ae522e9a50a616d2ceb697f1c90fc7` (PR #32), T3.2 encerrada em [LNG-EVT0093](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A96:L96).  
**Contrato associado:** [Contrato T3.3](CONTRATO_T3_3_INTEGRACAO_CONTINUA.md).  
**Denominadores históricos:** T3 2/5; Fundação 47/57; 659 casos distintos na CI anterior; 0 experimentos científicos cadastrados. Não criar IDs científicos a partir destes rótulos.

## 1. Escopo e governança de implementação

O planejamento é tecnológico e exclusivamente artificial. Não processar o CSV real nem abrir a reserva real. Manter T1/T2/T4 e B4–B8 nos estados vigentes; F1–F7 científicas continuam propostas. Não alterar P002 A+C, DC, PP, schema, representação, protocolos ou release. T3.4 e T3.5 não iniciadas. Reutilizar somente mecanismos compatíveis, preservar limitações e resultados negativos de A3/M5. Não instalar dependências novas; Python 3.11 e ambiente bloqueado existente, comentários na mesma linha do código Python quando sintaticamente possível. Sem CLI ou notebook de dados reais. Usar fixture em memória ou `tmp_path` exclusivamente inventado; documentação canônica pode ser lida. Testes com paths fictícios não autorizam descoberta de arquivos reais.

Escopo candidato: seis adições descritas no contrato e, se necessário, extração interna mínima de ajuste numérico em `artificial_baselines.py` como única modificação histórica previamente proposta. Preservar wrappers e matemática histórica; adaptar apenas a fronteira, mantendo condições originais. Se a reutilização de `vary`/`Proposal` exigir modificar `evolution.py` ou outro arquivo protegido, interromper e obter autorização de ampliação. Branch candidata `feat/t3-3-integracao-continua`; não reservar número de PR, não criar branch agora. Um PR focalizado proposto; se escopo crescer, subdividir após deliberação e sem merge antecipado.

## 2. Sequência de subatividades (rótulos candidatos)

| Passo | Entrega | Critérios associados |
|---|---|---|
| T3.3.1 | Aceitar minutas, escolhas DT, orçamento, escopo, fixture e critérios; autorização específica de implementação | 01,12 |
| T3.3.2 | Reconfirmar HEAD canônico, blobs protegidos, criar branch dedicada, registrar ambiente e baseline | 01,10 |
| T3.3.3 | Domínio, configuração, orçamento e erros controlados; testes analíticos de fronteira | 03,09 |
| T3.3.4 | Consumir view/receipt por T3.2, contexto imutável e transformação única | 02,04,09 |
| T3.3.5 | Orquestração NSGA-II, custos, geração, seleção, ledger e replay | 05,06 |
| T3.3.6 | Empírico, marginais, normal e GMM; adaptação mínima compartilhada, testes de ajuste e emissão | 07,10 |
| T3.3.7 | Descritor de qualidade e discriminação externa; testes analíticos e controles | 08,09 |
| T3.3.8 | Testes ponta a ponta, proteção, invariância e limites; sem benchmarks científicos | 01–10 |
| T3.3.9 | Regressão integral, CI no candidato, auditoria de diff/contadores/logs | 10,11 |
| T3.3.10 | Parecer, aceite expresso, merge autorizado, reconciliação e diário | 12 |

Ordem incremental, com revisão após T3.3.4, T3.3.6 e T3.3.8. Testes de unidade podem ser escritos junto a cada componente. Não iniciar nova subatividade se houver falha impeditiva. Não alterar testes históricos para obter aprovação.

## 3. Desenho artificial pré-especificado (proposta de engenharia)

### 3.1 Fixture nominal RGEO-ENG-v0.1

Construir 64 pacientes fictícios `FAKE-P001`…`FAKE-P064`, um registro por paciente, duas anotações simultâneas por registro, IDs fictícios com chave composta válida e listas compatíveis com schema. Campos excluídos inventados (centroide [1,2,3], malignidade 1 e demais códigos documentais válidos, alternando 1 e 2); nenhum valor provém do CSV clínico. Para cada anotação, gerar três latentes `u,v,w` uniformes independentes em [-1,1] por `random.Random(701)`, percorrendo pacientes em ordem crescente e anotações em ordem posicional, com três sorteios consecutivos por linha. Definir:

- diâmetro fictício = 12 + 2u;
- área fictícia = 60 + 10u + 4v;
- volume fictício = 250 + 50u + 15v + 5w.

São coordenadas puramente matemáticas, não unidades ou relações anatômicas calibradas. Domínio bruto candidato fechado: (6,18), (30,90), (120,380). A lei de referência está contida nele, mas os geradores paramétricos podem propor valores fora. Os valores >4 são intencionais para detectar reuso indevido de A3. Não criar equação de esfera ou regra clínica.

Harness: repetir a cadeia de teste da Fundação existente (`load_records` → `expand_records` → `curate_records` → `split_records` → `prepare_partition`), arquivo temporário fictício, `SplitConfig(712,(2,1,1))`. Atribuição por paciente e cotas inteiras: 32/16/16 pacientes; 64/32/32 anotações candidatas se contrato operar como esperado. Verificar contagens e agrupamentos, não presumir sucesso. Somente `train` é entregue a T3.3. A reserva fictícia não será usada em geração/avaliação nominal; testes negativos podem construir objetos falsos isolados. Não materializar reserva real. A referência de avaliação externa virá da mesma lei matemática, com RNG próprio, não da partição da Fundação. Caso o harness não corresponda às cotas esperadas, investigar antes de mudar o desenho.

### 3.2 Ensaio nominal de interface

| Parâmetro | Valor candidato (somente RGEO-ENG-v0.1) |
|---|---|
| Referência de ajuste | m=64 linhas esperadas, integral |
| População N | 16 por método e papel |
| Gerações G | 4 |
| k fitness | 5 |
| crossover / mutação / sigma | 0,9 / 1/3 / 0,15 em z |
| Seeds base | 17 e 31 |
| Métodos | NSGA-II puro, empirical, independent_marginals, gaussian, gmm_diagonal |
| Amostragem paramétrica | máximo 1600 tentativas por método/população |
| Discriminador | kNN k=5 e logística quadrática fixa conforme contrato |
| Regularização / EM | 0,01 em z; GMM diagonal 3 componentes e 50 atualizações; diagnóstico final |

Parâmetros evolutivos reutilizam a lógica A3 em um ensaio curto; não são escolhidos por desempenho nem transferidos ao piloto clínico. N e G menores são decisões de engenharia para manter regressão viável. Duas seeds não sustentam inferência.

Para cada seed base s e índice de método j=0…4 na ordem da tabela: RNG de geração de teste = `100000+100*s+j`; de treino discriminativo = `200000+100*s+j`; referência externa de treino = `300000+s`; referência externa de teste = `400000+s`. Cada referência externa contém N=16 linhas geradas pela mesma lei, com RNG separado. Contexto e ajuste paramétrico únicos para toda fixture nominal; nenhum ajuste de escala por seed ou papel. Não usar hashes/IDs como sementes. Gerações de treino e teste distintas são repetições de geração sobre a mesma fonte, não amostras clínicas independentes. Referências externas têm fluxos distintos, não distribuição empírica idêntica nem garantia de ausência de coincidência. Não misturar conjuntos de treino/teste discriminativo por conveniência.

Avaliar qualidade da população gerada de teste de cada método contra o treino e a referência externa de teste; novidade/cópias/cobertura sempre relativas ao treino. Comparar as duas populações geradas completas na discriminação com referências externas correspondentes. Controles: (i) negativo, outra referência artificial independente da mesma lei (seeds `500000+s` para treino e `600000+s` para teste, rotulada como classe 1); (ii) positivo, amostras de classe 1 dessas mesmas duas referências deslocadas em +8 larguras congeladas da primeira coordenada em bruto, apenas diagnóstico, podendo exceder domínio de emissão. Controles não contam como evoluções. Não exigir BA específica dos métodos ou dos controles estocásticos curtos; preservar valores obtidos. Testes analíticos abaixo verificam valores exatos em casos construídos, não selecionados após observar o ensaio.

### 3.3 Contabilidade nominal (planejada, não executada)

- Por evolução: P=16×(4+1)=80 propostas; D_gen≤80×64=5120 distâncias de fitness; pares de dominância conservadores ≤4×(120+496)=2464.
- Quatro evoluções nominais por plataforma (2 seeds × 2 papéis): 320 propostas e até 20480 distâncias de fitness. O replay e os testes isolados são execuções adicionais de engenharia, não aumentam o n científico.
- Vinte populações de métodos (2 seeds × 2 papéis × 5 métodos): 4 evolutivas e 16 de baselines; 8 populações paramétricas, até 12800 tentativas no conjunto, e 8 empírico/marginais, 128 tuplas; saídas 320 linhas no total, não observações independentes. GMM ajustado uma vez: 3×51×64=9792 avaliações componente-linha.
- Dez relatórios de qualidade (2×5), cada um com r=64 e r=16, N=16, energia V em ambas mais novidade/cobertura ao treino: `(4096+256+1024)+(256+256+256)+2048=8192` distâncias por relatório, até 81920 no conjunto. Se adicionar diagnóstico de distância, declarar e contar antes da execução.
- Quatorze avaliações discriminativas (2×(5+2 controles)), duas classes de 16 em treino e teste: 1024 distâncias kNN por avaliação, 128000 contribuições de gradiente da logística, 256 pares de AUC por avaliador. Totais planejados: 14336 distâncias, 1792000 contribuições de gradiente, 7168 pares de AUC para os dois avaliadores.

O agregado acima refere-se ao ensaio nominal, uma passagem, por plataforma; não inclui unitários, replay, outros testes, transformações, ordenação, I/O temporário ou operações auxiliares. Antes de autorizar execução, listar explicitamente os testes que fazem evoluções adicionais e seu orçamento nominal. Medir tempos e contadores observados; não apresentar estes cálculos como resultados. Não exigir equivalência de custo entre baselines e evolução.

## 4. Matriz de testes candidatos

As famílias TG01–TG16 são rótulos de planejamento, não quantidade de casos nem novos IDs da matriz experimental.

| Família | Casos mínimos e oráculo pré-especificado | CT3.3 |
|---|---|---|
| TG01 — cadeia/recorte | Fixture nominal, recibo trocado/adulterado, schema/spec incompatível, view validation/holdout fictícios, entrada integral e tipos falsos. Rejeitar antes do consumo quando escopo inválido; referência inteira 3D, ordem e localizadores fora do motor | 01,02,09 |
| TG02 — domínio | Limites inferiores/superiores inclusivos, valores imediatamente externos, intervalos invertidos/iguais, bool, string, NaN, infinito, dimensão errada. Referência inteira fora do domínio aborta antes do fit; proposta finita inválida rejeitada sem clipping | 03,09 |
| TG03 — escala única | Instrumentar `fit_transform`: exatamente uma chamada por contexto; proibir `fit_scale` no novo fluxo; spies na escala de avaliação; parâmetros medianas/IQR calculáveis, constantes e IQR zero não constante; round-trip 1e-12; rejeitar overflow e contexto incompatível | 04,09 |
| TG04 — custos/Pareto | Distâncias analíticas em z: referência (0,0,0),(1,0,0),(3,0,0), candidato (2,0,0), k=2 ⇒ (1,−1); teste direto da primitiva, não fixture completa. Incluir duplicatas, empate e f2=0; confrontar frentes/crowding com oráculos históricos | 05,10 |
| TG05 — evolução/ledger | G=0, G>0, mutação/crossover zero, todos filhos rejeitados, seed fixa. P=N(G+1); N finais; contadores e IDs; pais pertencem à geração anterior de sobreviventes; índices G0 válidos; preservar cópia bruta; rejeições sem custo | 05,06 |
| TG06 — orçamento/preflight | Casos exatos no limite e imediatamente acima (sem executar máximos); bool e cardinalidades inválidos; k>m; ref >8192; P, P*m, Pareto, GMM, qualidade, kNN, logística, AUC; spies confirmam falha antes de trabalho oneroso | 06,09 |
| TG07 — referência ampliada | m=4097 e 8192 inventados com N=2,G=0,k=1, passagem integral em teste separado (preferir um teste paramétrico leve); D_gen=8194 e 16384 por execução; m=8193 rejeitado. Não chamar energia quadrática acima do orçamento; comprovar nenhuma truncagem por tamanho/contagem de distâncias e teste de valor em posição tardia | 02,06,09 |
| TG08 — empírico/marginais | Todos os valores brutos por eixo presentes, empírico cópia exata de linhas com duplicatas e coincidência=1; marginais copiadas sem inversa e sem round-trip; tamanho, seed e RNG separados | 04,07 |
| TG09 — Gaussiana | Média/covariância ML+ridge em z conferidas em dados pequenos calculáveis; Cholesky válida; constante, domínio depois da inversa e RNG; monkeypatch de amostragem forçando rejeição e esgotamento sem retorno parcial | 07,09,10 |
| TG10 — GMM | Tercis determinísticos inclusive empates, 50 atualizações/51 diagnósticos, pesos positivos/soma 1 (1e-12), piso 0,01, massa insuficiente e não finitude com erro fixo; preservação do histórico; sem certificar convergência | 07,09,10 |
| TG11 — qualidade | W1 e energia zero para populações idênticas, Spearman nulo em coluna constante, distâncias analíticas, cobertura reversa, contagem exata de únicos/cópias e domínio; energia de arredondamento preservada; comparação externa sem alterar novidade ao treino | 08,09 |
| TG12 — discriminação | Escores analíticos negativos=[0,0,0], positivos=[1,1,1] ⇒ BA=AUC=1; ambos=(0.5, 0.5) (duas notas 0,5 por classe) ⇒ BA=AUC=0,5, especificidade 0, sensibilidade 1; kNN empate fracionário conhecido. Logística: casos separáveis simples e cálculo manual de atualização unitária; coeficientes/escores não dependem do teste. Sem limiar de qualidade para geradores | 08 |
| TG13 — isolamento | Alterar somente metadados excluídos ou partições externas fictícias, reemitir recibos válidos; genes, escala, geração e custos invariantes na mesma seed; vínculo global pode mudar. Proibir chamadas a I/O e seleção de partição integral no novo motor. Mutar origem após preparo não afeta contexto | 02,04,06,09 |
| TG14 — segurança/erros | Tipos, parâmetros e contextos forjados; modelos de contexto diferente; repr/erro/saída padrão sem genes, valores, hashes, IDs ou caminhos; ausência de causa sensível; nenhuma saída de sucesso incompleta; flags de autorização inalteradas | 01,09 |
| TG15 — ensaio nominal | Duas seeds, cinco métodos, dois papéis; cardinalidades, contadores, controle e métricas reportados para populações completas, sem seleção retrospectiva. Replay mesma plataforma: repetir ao menos um braço NSGA-II N=16,G=4, +80 propostas e ≤5120 distâncias; tempos excluídos da igualdade | 02–09 |
| TG16 — regressão/CI | Suíte integral histórica de 659 casos, mais casos novos coletados; contratos e resultados históricos preservados (incluindo replay, falhas conhecidas e wrappers A3/M5); CI candidato Windows/Ubuntu e revisão de diff, aceite posterior | 01,10,11,12 |

Em todos os testes, casos artificiais são pré-definidos. Para comparação de floats, usar tolerância explícita por métrica (round-trip e equivalência de novos cálculos simples: 1e-12 relativo/absoluto; invariantes discretos exatos). Diferença numérica entre plataformas será reportada, não mascarada ampliando tolerância após observar resultados. Se não for possível obter artefatos comparáveis, informar que equivalência numérica não foi auditada. Testes de controles analíticos não demonstram desempenho em dados reais.

## 5. Estratégia de testes e ambiente

Após autorização: verificar clone/baseline, executar coleta e testes focados com o runner vigente (candidatos `uv run --locked python -m pytest --collect-only -q`, `uv run --locked python -m pytest -q tests/test_geo_integration.py tests/test_geo_evaluation.py`, `uv run --locked python -m pytest -q`; confirmar sintaxe e workflow canônico antes da execução). Não instalar versões divergentes nem contabilizar coleta como teste executado. Se ambiente local não disponível, registrar limitação e usar CI canônica do candidato; não inventar testes locais. Fixtures temporárias isoladas, sem rede ou caminhos reais. Não relaxar guardas de dados para depurar. Guardar resultado de falhas, comandos, tempos, commit e revisão; reexecuções contam como execuções tecnológicas, não réplicas científicas. Testes de orçamento acima do limite devem falhar sem alocar o trabalho previsto. Unitários que fazem evolução/avaliação devem ter configurações pequenas explícitas e contabilidade de chamadas; não executar tetos máximos como benchmark nesta etapa.

## 6. Evidências e portões

| Portão | Evidência necessária | Ação em falha |
|---|---|---|
| G-T3.3-A — aprovação | Aceite explícito das duas minutas e decisões; autorização separada de implementação e publicação de PR conforme escopo | Não criar branch nem código |
| G-T3.3-B — escopo | Base, paths permitidos, diff, código revisado, fixtures exclusivamente inventadas, nenhuma alteração em main | Interromper se extrapolar e solicitar ampliação |
| G-T3.3-C — execução | Coleta, resultados novos e regressão; logs CI em SHA candidato, ambas plataformas, contadores e falhas, análise dos critérios 01–11 | Preservar falhas, investigar, sem merge |
| G-T3.3-D — aceite e integração | Parecer com ressalvas, aceite expresso, autorização específica de merge; conferir head esperado e base, verificar árvores pós-merge | Não integrar se divergência ou falta de autorização |
| G-T3.3-E — reconciliação | GitHub, Drive privado, matriz/Diário, recibo VS Code, referências ChatGPT; confirmar todos no escopo autorizado | Não declarar CT3.3-12 encerrado antes das evidências e aceite |

Registro futuro no Diário de pesquisa como tecnologia/administração, campos D/E/K vazios enquanto T3.x/CT não forem IDs oficiais. Não inserir experimentos, resultados científicos ou aceites B4–B8. A matriz deve preservar validações, fórmulas e histórico. Custódia de evidências artificiais em local privado aprovado, hashes e permissões verificados; sem anexar conteúdo protegido ou publicar outputs do estudo. Persistência automática nova fica fora do escopo; testes em memória/temporário e logs técnicos sanitizados são suficientes para T3.3, inventário e evidência do parecer a registrar depois. Não usar a autorização de elaborar minutas como autorização para escrever no GitHub, Drive ou matriz.

## 7. Condições de parada e dependências

Interromper se HEAD divergir, houver dado real, tentativa de acesso a reserva real, falha de recibo ou domínio, limite de referência/orçamento excedido, incompatibilidade de escala, erro numérico, falha de ajuste/amostragem, ledger inconsistente, exposição de dados ou regressão histórica. Distinguir rejeição normal de uma proposta finita fora do domínio (prevista) de falha estrutural/numérica (aborta). Não omitir condições com falhas, substituir seeds ou alterar hipóteses retrospectivamente. O portão real não se abre ao concluir T3.3. T3.4: discreto/misto, operadores e distâncias tipados, política de código desconhecido. T3.5: integração ponta a ponta ampliada, escalabilidade, persistência/proteção e reprodutibilidade; não extrapolar desempenho nominal para a pesquisa. T4: protocolo real a deliberar separadamente. T1/T2, ratificação de A+C e aceites da Fundação permanecem condicionantes.

## 8. Estado de aprovação desta minuta

DT3.3-01–07, especificação de interfaces, limites, RGEO-ENG-v0.1, orçamento, seeds e matriz de testes: propostas, não aprovadas em detalhe. T3.3.1 aguarda aceite; T3.3.2–10 não iniciadas. CT3.3-01–12: não avaliados. Nenhuma nova execução, branch, PR, alteração de código, matriz ou publicação. As fontes canônicas com hashes estão listadas no contrato associado.
