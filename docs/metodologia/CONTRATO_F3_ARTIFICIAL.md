# Lung Nodule GA — Contrato técnico candidato F3 artificial

**Adendo de delimitação — 12/12/2026.** Conforme [DC016](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), as referências históricas à Iris e aos identificadores TR documentam exclusivamente a origem de escolhas de engenharia, não fundamentação científica, validação metodológica ou evidência do mestrado. O corpo original deste documento é preservado como registro de sua data. Métodos e condições próprias do Lung Nodule GA requerem fundamentação independente na literatura pertinente e evidências do domínio. Nenhum parâmetro, protocolo, condição experimental, critério de aceite ou resultado é alterado por este adendo; não há autorização de reexecução, acesso ao holdout ou divulgação.

**Revisão:** 0.1 · 06/12/2026 · **Estado:** contrato aprovado pelo pesquisador para implementação artificial; candidato a integração.  
**Base canônica:** `1af6c6aad44cee7431680304a887d1499417db27` (PR #20).  
**Revisão prospectiva:** [PR #21](https://github.com/fmfelipemartins/lung-nodule-ga/pull/21), candidato `36393426b99c544bfdadcc2ee4674c512021b981`. A implementação só poderá começar após integração autorizada do adendo do roadmap.  
**Fontes:** plano integrado CF07–F1/F2 aprovado provisoriamente; contexto científico, roadmap, registro de decisões e matriz de transferência Iris–Lung Nodule (TR13–TR25, TR27, TR29, TR34, TR38) na baseline. Os valores e mecanismos específicos abaixo são propostas de engenharia, não resultados nem parâmetros científicos aprovados.

## 1. Escopo, portão e entrega

Construir um núcleo NSGA-II mínimo, contínuo, de três dimensões, com custos individuais de suporte e novidade, genealogia e avaliação descritiva externa. A execução demonstrativa deverá usar apenas uma fixture inventada, sem acesso ao CSV, treino real, validação, holdout, manifestos, agregados reais, coordenadas ou artefatos protegidos. Nenhuma descoberta automática de arquivos, importação de loaders reais, download de datasets, execução em notebooks com dados protegidos ou integração do discriminador ao fitness. Não usar os resultados da EDA privada para definir a fixture ou seus parâmetros.

A trilha artificial não encerra B4–B8, F1–F7, P001–P010, não congela split, não cadastra experimento Lung Nodule e não autoriza release. P002/P010 permanecem especialmente condicionantes para futuro uso real. O contrato é candidato: somente após merge autorizado do PR #21 e autorização de implementação em branch própria serão criados módulos, fixtures e testes. O portão real será separado. O motor não deve implementar ou presumir diagnósticos clínicos.

## 2. Organização proposta

| Componente | Responsabilidade |
|---|---|
| `lung_nodule_ga/evolution.py` | Núcleo puro: configuração, avaliação, frentes, crowding, seleção, variação, sobrevivência e execução em memória |
| `lung_nodule_ga/artificial.py` | Fixture determinística, transformação, suporte artificial e runner demonstrativo sem entrada de arquivo |
| `tests/test_evolution.py` | Testes unitários, propriedades e integração artificial |
| `docs/metodologia/CONTRATO_F3_ARTIFICIAL.md` | Contrato versionado após revisão |

Nomes candidatos, a ajustar apenas após inspeção da árvore e convenções do repositório. Priorizar Python 3.11.18 e NumPy já presente na dependência transitiva, verificar declaração direta se importado pelo código; nenhuma nova dependência sem revisão explícita. Alternativamente utilizar biblioteca padrão se a implementação continuar clara. Não modificar módulos B1–B8 nem workflow sem justificativa específica. Funções pequenas, type hints, docstrings e comentário explicativo ao lado de cada linha Python quando sintaticamente possível. Evitar abstrações de F5 antecipadas.

## 3. Fixture e representação artificial

A fixture A3-v0.1 é um conjunto determinístico de 96 pontos tridimensionais, em unidades arbitrárias, produzido por fórmula exclusivamente artificial (sem RNG e sem arquivo). Para i = 0..95:

- t = -2 + 4*i/95;
- u = ((37*i) mod 97)/96 - 0,5;
- v = ((19*i + 7) mod 89)/88 - 0,5;
- x = (t, 0,75*t + 0,6*u, -0,45*t + 0,25*t*t + 0,4*v).

Domínio rígido desta fixture: cada componente finito e pertencente a [-4, 4]. Não é regra clínica ou unidade de medição. Os pontos possuem dependências artificiais conhecidas e não são amostras do Lung Nodule. Os três genes x1/x2/x3 são uma analogia estrutural a R-GEO, não valores de diâmetro/área/volume.

O contrato de configuração exige matriz finita N×3 (N >= 5), números reais finitos, referências dentro dos limites, dimensão e orçamento válidos; rejeitar bool, NaN, infinito e formatos inválidos. O runner demonstrativo constrói internamente A3-v0.1; não aceita caminho de entrada. O núcleo matemático recebe referências artificiais em memória e seus testes não alegam autenticidade da origem de arrays arbitrários.

Transformação: z_j = (x_j - mediana_j)/IQR_j, quantis lineares em referência fixa. IQR zero: escala 1 em unidade artificial, com flag registrada; não adicionar ruído nem excluir atributo. Validar finitude e inversão dentro de tolerância explícita de ponto flutuante; domínio rígido aplicado na escala original. Preservar valores brutos em G0 para evitar diferenças artificiais de igualdade por roundtrip. Não reajustar transformação durante evolução.

## 4. Funções objetivo e domínio

Todos os objetivos são custos a minimizar. Para cada candidato válido x e referência fixa R, calcule as distâncias euclidianas d_i em z, ordenadas crescentemente. k = 5 (proposta artificial), incluindo ocorrências repetidas da referência, sem remoção de coincidência com o candidato. Use:

- f_suporte(x) = (d_(1) + ... + d_(k))/k;
- f_novidade(x) = -d_(1).

Sem normalização adaptativa por geração ou limiar aprendido com holdout. Valores podem ser negativos (novidade); não reaproveitar hipervolume histórico [0,1]. Objetivo de suporte é proxy de densidade local; não garante plausibilidade nem fidelidade populacional. Objetivos podem produzir trade-off trivial ou favorecer regiões densas/raras; não interpretar o resultado como demonstração de qualidade. Diagnosticar redundância e concentração no piloto. Alternativas de fitness ficam para F4, com controle e hipótese próprios. Não usar energia populacional ou discriminador no fitness inicial.

Propostas inválidas são rejeitadas antes da avaliação, com código e contador; não fazer clipping, imputação, reparo silencioso ou retries no piloto. A geração seleciona sobreviventes dentre pais válidos e filhos válidos; se nenhum filho válido, pais preservados. Domínio deve permanecer invariante. Erros aritméticos não esperados, inconsistência de configuração ou objetivos não finitos devem interromper a execução com status explícito, sem resultado parcial declarado bem-sucedido.

## 5. NSGA-II mínimo

- Dominância estrita em minimização: a domina b quando todos os custos de a são <= aos de b e pelo menos um é <. Igualdade completa não gera dominância.
- Ordenação não dominada determinística, rank 0 para primeira frente. Complexidade quadrática aceitável para smoke test; registrar custo, não afirmar escalabilidade.
- Crowding: por objetivo, ordenar por custo e ID estável. Se amplitude zero, contribuição zero e não marcar fronteiras artificiais nesse objetivo. Se amplitude positiva, extremos recebem infinito, intermediários somam diferença normalizada entre vizinhos. Frente com 1 ou 2 membros recebe infinito. Infinito é sentinela interna de crowding, não valor de fitness nem JSON não padrão; exportar como flag explícita. Empates de custos e crowding são resolvidos por ID crescente; documentar esse viés determinístico.
- Torneio binário: selecionar dois índices distintos por RNG, preferir rank menor, crowding maior e ID menor. Dois torneios independentes podem escolher mesmo progenitor. Recalcular rank/crowding no início de cada geração sobre a população sobrevivente.
- G0: reamostrar 64 linhas da fixture com reposição; registrar índice artificial de origem e ID de instância distinto. Cada cópia mantém seus valores, não é novidade.
- Para cada descendente, dois progenitores; crossover aritmético com probabilidade 0,9, alpha uniforme em [0,1], único alpha por filho no espaço escalonado (combinação convexa). Sem crossover, cópia do primeiro pai. Mutação gaussiana independente por gene com probabilidade 1/3 e sigma 0,15 em z. Se nenhum operador modificar os valores, preservar cópia bruta e registrar evento. Não forçar mutação; não interpretar filho idêntico como novidade. Registrar máscara, parâmetros de operador e pais; nenhuma mutação dos arrays de entrada.
- Cada geração propõe exatamente 64 filhos; cada proposta recebe ID mesmo quando rejeitada. Avaliar cada filho válido uma vez, reutilizar custos dos pais (referência fixa). Combinar pais e filhos válidos; ordenar frentes e selecionar 64 por rank/crowding, com desempate por ID; sobreviver não cria novo ID. Registrar propostas, rejeições, avaliações, sobrevivência, geração de nascimento e relação parental.
- RNG explícito por execução, candidato NumPy Generator/PCG64; nenhuma RNG global. Determinismo no mesmo ambiente/configuração e fixture; comparar plataformas com tolerância declarada, não presumir igualdade bit a bit entre versões.

## 6. Configuração de smoke test (não científica)

| Campo | Valor candidato |
|---|---|
| Fixture | A3-v0.1, 96 pontos |
| Genes | 3 contínuos, unidades arbitrárias |
| População / descendentes | 64 / 64 |
| Gerações | 30 |
| Seeds | 11, 23, 47 (três execuções) |
| k de suporte | 5 |
| Crossover / mutação | 0,9 / 1/3 por gene |
| Sigma | 0,15 em z |
| Rejeições | Sem retries |

Orçamento de propostas: 64 + 30×64 = 1.984 por seed; 5.952 no conjunto de três seeds, caso todos os runs completem. Avaliações de fitness <= propostas (rejeições não avaliadas). Com G0 válida, avaliações + rejeições = propostas; pais reusados não contam nova avaliação. Chamadas de métricas populacionais e custo de fit/transform registrados separadamente. Nenhuma extrapolação para orçamento científico ou contagem histórica de aprovações de testes.

## 7. Saída, métricas e genealogia

Relatório artificial de todas as propostas e população final completa, não top-k: configuração, versão da fixture, hash do conteúdo artificial quando serializado, seed, versão Python/NumPy, commit quando disponível, status, contadores, tempos separados, objetivos e rastreabilidade. IDs de instância sem relação com pacientes. Cada filho liga os pais já existentes; G0 aponta para linha artificial; rejeitado não pode ser pai nem sobrevivente. Não incluir IDs reais, caminhos da custódia, dados privados ou parâmetros derivados. Exportação exclusiva em diretório artificial escolhido; não sobrescrever arquivos; JSON estrito (allow_nan=False), campos/flags definidos e erros sem conteúdo real. Preferir retorno em memória no núcleo; persistência somente pelo runner explicitamente autorizado. Se o runner não for implementado no primeiro PR, não afirmar que exportação foi validada.

Métricas descritivas externas ao fitness (implementação incremental, eventualmente PR F2/F3 específico):

- Fidelidade marginal: Wasserstein-1 por gene e quantis; escala declarada.
- Fidelidade conjunta: estatística de energia V = 2*mean(d(X,Y)) - mean(d(X,X)) - mean(d(Y,Y)) com distâncias euclidianas no espaço z, incluindo diagonais; sem raiz. Valores negativos pequenos por arredondamento podem ser tolerados e registrados, valores substanciais são erro. Spearman por par com tratamento explícito de constantes (indefinido, não zero).
- Novidade: distribuição de d_(1), taxa de igualdade exata na escala bruta (igualdade numérica, não identidade genealógica), cópias de G0 e eventos de reprodução. Distância maior não é necessariamente melhor; sem limiar de privacidade.
- Plausibilidade artificial: violações do domínio rígido, cobertura do suporte, rejeições. Relatar propostas e sobreviventes separadamente.
- Comparadores artificiais: reamostragem empírica e marginais independentes com mesmo tamanho final; diagnóstico de dependência, sem afirmar evidência real ou equivalência. Gaussiana/GMM e discriminadores pertencem ao protocolo F2 e serão implementados em entregas próprias após critérios definidos. Não usar discriminação para ajustar esta execução.

## 8. Plano de testes e critérios candidatos

| ID | Família / condições de aceite |
|---|---|
| TF3-01 | Configuração e entrada: formas, domínio, finitude, bool, k, seed, população, probabilidades, sigma e limites inválidos |
| TF3-02 | Fixture determinística: 96×3, valores em domínio, ausência de entrada de arquivo, relações artificiais, identidade repetível |
| TF3-03 | Transformação: mediana/IQR conhecidos, IQR zero, roundtrip, não mutação, aplicação de limites na escala original |
| TF3-04 | Objetivos: valores analíticos conhecidos, d1 zero em cópia, média dos k, minimização e empates, invariância a permutação da referência dentro da tolerância |
| TF3-05 | Dominância/frentes: casos analíticos, duplicatas, trade-off, dimensão inválida e custos não finitos |
| TF3-06 | Crowding e torneio: frentes pequenas, objetivos constantes, extremos, empates, desempate por ID e RNG explícito |
| TF3-07 | Variação: probabilidade 0/1, alpha, máscara, sigma, cópia, independência de buffers e rejeições de domínio |
| TF3-08 | Sobrevivência: elitismo, ranks, tamanho, IDs únicos, todos filhos rejeitados e ausência de mutação de pais |
| TF3-09 | Genealogia/contadores: G0, pais válidos e anteriores, rejeitados sem descendência, gerações, conservação propostas = avaliados + rejeitados |
| TF3-10 | Integração artificial: repetibilidade por seed no mesmo ambiente, três execuções, população completa, 1.984 propostas por execução, ausência de dados reais e tolerâncias numéricas |
| TF3-11 | Métricas externas quando implementadas: identidade, discrepância marginal/dependência, constantes, igualdade e custo, nenhuma realimentação ao fitness |
| TF3-12 | Exportação quando implementada: JSON estrito, saída exclusiva, status de falha, completude, sem campos protegidos; não simular testes que ainda não existem |
| TF3-13 | Regressão: 503 casos existentes na baseline, mais casos novos efetivamente coletados; CI Windows e Ubuntu, candidato exato, preservar falhas |

Número de casos depende de implementação/parametrização. As 13 famílias não são 13 casos executados. Aceite tecnológico exige testes pertinentes aprovados, revisão de diff, verificação de escopo e logs, conferência dos invariantes e autorização de merge. Sem dados reais, nenhum claim de indistinguibilidade, novidade científica, privacidade, superioridade ou validação clínica. A comprovação de eficácia no domínio real é objeto de fases posteriores e portões próprios.

## 9. Questões acumulativas para Saulo

Além de P001–P010 e Q-A–Q-F no plano integrado, registrar como questões de engenharia/metodologia (sem criar novos IDs oficiais): adequação do proxy de suporte versus novidade, estimando por anotação, recorte geométrico, política de unidades e domínios, critérios de equivalência e precisão, papel de baselines, critérios de transição ao espaço misto, orçamento e justificativa de generalização. A configuração artificial é reversível e não compromete a validação acadêmica. Eventual mudança de hipótese ou protocolo deve ser prospectiva e documentada, não ajustada para favorecer resultados.

## 10. Adendo de implementação candidata

O PR #21 foi integrado por autorização expressa, baseline `814fe83754cb42a25482a7714a79fc0e477d5e58`. A implementação foi autorizada em branch separada. A revisão 0.1 histórica acima preserva a motivação, os limites e os critérios; a implementação usa exclusivamente a biblioteca padrão e `random.Random` (MT19937) em vez do candidato NumPy/PCG64, evitando dependência direta e alteração do lock. Sem promessa de igualdade numérica entre ambientes. Limites defensivos: N de referência 5–4096, população 2–256, gerações 0–1000, até 100.000 propostas, seed 0..2^64−1, k válido. Roundtrip da referência: tolerâncias absoluta e relativa 1e-12. A avaliação descritiva usa energia V com pequeno negativo preservado e sinalizado (tolerância relativa 1e-12 com piso 1), W1 em z, quantis em z, Spearman, coincidência numérica, novidade, domínio e dois comparadores. O runner interno não recebe caminho e retorna relatório em memória, com JSON estrito; exportação em disco, registro do commit dentro do relatório e testes de falha de persistência ficam para entrega posterior (TF3-12 parcial). Erros propagam exceção, sem relatório de sucesso parcial. O ledger registra os parâmetros globais, alpha, máscara, pais, genes e rejeições; não registra cada variate gaussiana nem crowding interno, que não integra o JSON. TF3-13 depende de CI. Testes exclusivamente artificiais, sem execução científica, acesso real, holdout ou release.
