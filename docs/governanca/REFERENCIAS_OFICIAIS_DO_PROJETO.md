# Referências e fontes de verdade — Lung Nodule GA

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 04/12/2026 · 0.1 (minuta para revisão do pesquisador)  
**Marco histórico de origem:** [Iris GA Minimal, commit `384821c`](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884)

## 1. Finalidade e precedência

Índice mestre do projeto, não revisão sistemática nem bibliografia ABNT definitiva. A expressão referência oficial significa fonte adotada pelo projeto, não aprovação institucional ou revisão por pares. Ordem de precedência: (1) normas vigentes do PPGCC/IFCE e orientações expressas do orientador, conforme seu escopo; (2) repositório e artefatos versionados para implementação e resultados; (3) matriz experimental para planejamento e acompanhamento; (4) documentação oficial de dependências na versão instalada; (5) referências científicas primárias; (6) materiais didáticos e resumos. Se houver divergência, conferir data, versão, commit e evidência; não reescrever resultados.

## 2. Infraestrutura oficial

| Recurso | Link | Responsabilidade |
|---|---|---|
| Repositório principal | [https://github.com/fmfelipemartins/lung-nodule-ga](https://github.com/fmfelipemartins/lung-nodule-ga) | Código, testes, documentação e configuração versionada. Privado, branch main, acesso confirmado anteriormente. |
| Pasta acadêmica | [lung-nodule-ga](https://drive.google.com/drive/folders/1Swbyr6A10-B50b641zj7eRZBNKTmAgun) | Materiais de orientação, apresentações, relatórios acadêmicos e acompanhamento |
| Matriz experimental | [Matriz de experimentos - lung-nodule-ga](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit) | Planejamento, cenários, execuções e resultados consolidados vinculados à evidência |
| Projeto ChatGPT | `lung-nodule-ga` | Discussões, estudo e planejamento; cópias de referência, não versão canônica |
| Ambiente local | VS Code, Python, Git, .venv | Desenvolvimento e execução; versões a verificar |

Pasta e matriz localizadas e relação de pertencimento confirmada em 04/12/2026. A estrutura das abas não foi inspecionada nesta elaboração. Não pressupor sincronia automática dos ambientes. Após revisão e publicação dos Markdown no GitHub, registrar commit nas cópias do ChatGPT; atualizar cópias somente quando necessário. Documentos de decisões e roadmap ficam canônicos no GitHub.

## 3. Dataset e proveniência

| Item | Fonte e papel | Limite |
|---|---|---|
| `lung_nodule_image_metadata.csv` | Arquivo fornecido à pesquisa, anexado ao projeto | Derivado da coleção LIDC-IDRI; script original de extração e licença específica do derivado a confirmar |
| [TCIA — LIDC-IDRI](https://www.cancerimagingarchive.net/collection/lidc-idri/) | Coleção original, documentação, citação e condições de uso | O CSV não é a coleção integral; não equiparar seus 875 pacientes aos 1.010 da coleção |
| Armato et al. (2011), *The Lung Image Database Consortium (LIDC) and Image Database Resource Initiative (IDRI): A completed reference database of lung nodules on CT scans*, Medical Physics | [DOI 10.1118/1.3528204](https://doi.org/10.1118/1.3528204) — fonte primária de domínio | Descreve a coleção e seu protocolo, não a extração deste CSV |
| [TCIA — documentação e problemas conhecidos](https://wiki.cancerimagingarchive.net/pages/viewpage.action?pageId=133072843) | Anomalia internalStructure=5, escalas de lobulação/espiculação e demais ressalvas | Verificar se o pipeline de origem corrigiu as inconsistências; não corrigir silenciosamente |
| [pylidc](https://pylidc.github.io/), [Annotation](https://pylidc.github.io/annotation.html), [tutorial](https://pylidc.github.io/tuts/annotation.html) | Semântica das escalas e medidas derivadas de contornos | Compatibilidade com nomes do CSV não prova que essa biblioteca ou versão foi utilizada |

SHA-256 verificado: `742f927821230fced1459ed19795ed38da093e9d8c921c58a8de606dcc37c7dc`; tamanho 1.440.812 bytes. 2.625 linhas, 17 colunas, 875 pacientes, 6.789 anotações esperadas após expansão alinhada; 13 listas de comprimentos compatíveis. Preservar arquivo bruto; definir regras de uso/redistribuição, acesso e tratamento institucional antes de divulgar dados. O dicionário de dados deverá vincular cada definição, domínio, unidade e transformação à evidência disponível, explicitando lacunas. O código de suspeita de malignidade não é diagnóstico confirmado.

## 4. Antecedentes de orientação

- `resultados-26-06-2024.pdf` (Saulo Oliveira): p. 2 e 4–7, estratégias de consenso; p. 9, configuração; p. 11, resultados de classificação; p. 12–13, limitações de classes minoritárias. A estratégia mais provável apresentou BA binária 0,85 com SMOTE e 0,80 sem SMOTE; quatro classes, BA 0,66 e 0,68. São números históricos, não reproduzidos. O relatório não confirma split agrupado por paciente.
- `22-07-2024.pdf` (Saulo Oliveira): p. 2, média dos atributos e moda da malignidade; p. 5, dificuldades sem consenso; p. 9, cenário agregado CVAE com teste discriminativo 100% e insucesso reportado nos testes KS; p. 10–11, CEVAE; p. 13, próximos passos propostos. Não tratar todos os modelos como se tivessem obtido a mesma métrica ou protocolo. A orientação posterior (comunicação do pesquisador em 04/12/2026) é: “Quando tiver um nódulo com mais de uma anotação, considerar nódulos diferentes”. Prevalece na preparação do novo dataset; não altera os resultados de 2024.

## 5. Projetos predecessores e legado

- [Iris Generativa/NatGenAI](https://github.com/fmfelipemartins/iris-generativa-natgenai): marco histórico v2.5, investigação exploratória distinta; não fundir resultados.
- [Iris GA Minimal](https://github.com/fmfelipemartins/iris-ga-minimal): [release v0.4.0](https://github.com/fmfelipemartins/iris-ga-minimal/releases/tag/v0.4.0) histórica e [commit de referência](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884), após PR #13. E01–E08 concluídos em seus escopos; E09 condicional. A formulação de 21/11/2026 foi adotada pelo pesquisador, pendente de validação acadêmica.
- [README.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/README.md), [docs/problema_e_objetivos_pesquisa.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/problema_e_objetivos_pesquisa.md), [docs/arquitetura_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/arquitetura_v04.md), [docs/avaliacao_discriminativa_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/avaliacao_discriminativa_v04.md), [docs/linha_base_engenharia_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/linha_base_engenharia_v04.md).
- [docs/relatorio_auditoria_e05.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e05.md), [docs/relatorio_auditoria_e06.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e06.md), [docs/relatorio_auditoria_e07.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e07.md), [docs/relatorio_auditoria_e08.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e08.md), [docs/relatorio_regressao_historica_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_regressao_historica_v04.md).
- [Matriz experimental Iris v0.3](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit#gid=1467817284) — histórico, não matriz ativa da nova pesquisa.
- [Exemplo cclw-mlm](https://github.com/sauloafoliveira/cclw-mlm), indicado pelo orientador como organização arquitetural, não validação de equivalência de métodos.
- Os quatro arquivos em `docs/legado/` consolidam a transferência. Fontes primárias prevalecem sobre resumos.

## 6. Fundamentação científica prioritária

| Referência | Localização / versão | Papel e limite |
|---|---|---|
| Shi, Y.; Gupta, A.; Wu, Y.; Wong, M.; Tsang, I.; Rios, T.; Menzel, S.; Sendhoff, B.; Hou, Y.; Ong, Y.-S. (2025), *Evolutionary Computation as Natural Generative AI* | [arXiv v1](https://arxiv.org/abs/2510.08590v1), [HTML v1](https://arxiv.org/html/2510.08590v1); [registro permanente](https://arxiv.org/abs/2510.08590) | Referência conceitual central. v1 submetida em 04/10/2025, preprint/position paper; versões posteriores podem ter título e autoria em ordem diferente. Não pressupor implementação ou validação de todos os mecanismos. |
| Deb, K.; Pratap, A.; Agarwal, S.; Meyarivan, T. (2002), *A Fast and Elitist Multiobjective Genetic Algorithm: NSGA-II*, IEEE Transactions on Evolutionary Computation, 6(2), 182–197 | [DOI 10.1109/4235.996017](https://doi.org/10.1109/4235.996017) | Ordenação não dominada, elitismo e crowding distance; S1 não integra o método original. |
| Melanie Mitchell (1996), *An Introduction to Genetic Algorithms* | PDF anexado | Representação, fitness, operadores e dinâmica evolutiva |
| Sivanandam e Deepa (2008), *Introduction to Genetic Algorithms* | PDF anexado | Operadores, variantes e otimização multiobjetivo |
| Sean Luke (2009), *Essentials of Metaheuristics* | PDF anexado, versão 0.5, edição zeroth; [página do autor](http://cs.gmu.edu/~sean/book/metaheuristics/) | Busca populacional, niching, EDAs e multiobjetivo; não confundir edições |
| Darrell Whitley (1994), *A Genetic Algorithm Tutorial* | PDF anexado | Fundamentos de AG e dinâmica evolutiva |
| Melián, Moreno Pérez e Moreno Vega (2003), *Metaheuristics: A Global View* | PDF anexado | Conceituação e taxonomia |

Referências históricas adicionais do índice Iris: Holland (1975), Goldberg (1989) e demais obras podem integrar a bibliografia após consulta à edição apropriada. Não afirmar que PDFs não listados estão anexados. NatGenAI e NSGA-II ficam como links; não duplicar em PDF sem necessidade. O índice não substitui leitura integral das fontes para citações acadêmicas.

## 7. Documentação técnica e metodologia

| Recurso | Link | Papel |
|---|---|---|
| Python | https://docs.python.org/3/ | Linguagem, ambiente e parser seguro |
| pandas | https://pandas.pydata.org/docs/ | Ingestão e expansão alinhada |
| NumPy | https://numpy.org/doc/ | Vetores, álgebra e seeds |
| SciPy | https://docs.scipy.org/doc/scipy/ | Distâncias, distribuições e estatística |
| scikit-learn | https://scikit-learn.org/stable/ | Pré-processamento, agrupamento no split, modelos e métricas |
| GroupShuffleSplit / StratifiedGroupKFold | https://scikit-learn.org/stable/modules/cross_validation.html | Alternativas de split agrupado; validar balanceamento e independência |
| BA / ROC-AUC | https://scikit-learn.org/stable/modules/model_evaluation.html | Indicadores do discriminador, não fitness automático |
| PyGAD | https://pygad.readthedocs.io/en/latest/ | Controle escalar candidato, não implementação do NSGA-II próprio |
| pytest | https://docs.pytest.org/ | Testes e validação automatizada |

Verificar versões efetivamente instaladas; links atuais não certificam compatibilidade. Métricas para dados mistos, privacidade e utilidade downstream exigirão revisão específica. Não declarar KS contínuo automaticamente válido para códigos nominais ou dados com muitos empates.

## 8. Fontes acadêmicas e institucionais

- [Normas PPGCC/IFCE](https://ppgcc.ifce.edu.br/informacoes-academicas/regimentos-e-normas) e [modelos institucionais](https://ppgcc.ifce.edu.br/informacoes-academicas/modelos-de-documentos): consultar vigência no momento da qualificação/dissertação; não verificadas integralmente nesta revisão.
- [Modelo LaTeX indicado pelo orientador](https://github.com/omadson/modelo-dissertacao-ppgcc) — referência operacional subordinada às normas.
- [Exemplo de qualificação Walber](https://github.com/walberfa/Projeto-de-qualificacao-Mestrado) — secundário. Dissertação de Saulo (2016) sobre redimensionamento sensível ao conteúdo e qualificação de Ulisses (2026) são referências metodológicas históricas; presença no novo projeto não confirmada.

## 9. Política de atualização e uso

Para cada experimento, registrar hipótese, dados e hash, unidades/grupos, split, versão de código, configuração, seeds, orçamento, métricas primárias, ambiente, baselines, resultados, artefatos, auditoria e decisão. Resultados históricos não mudam com novos objetivos. Distinguir métricas internas de geração das avaliações externas; preservar dados de teste final da adaptação. Registrar data e origem de orientações. Não prometer privacidade por novidade ou BA próxima de 0,5.

Revisar este índice quando houver nova decisão, versão, artigo essencial ou mudança de fonte. A versão canônica proposta fica em `docs/governanca/`; o arquivo anexado ao ChatGPT será uma cópia datada. Antes de substituir, preservar a revisão anterior no Git. Na presente minuta, páginas oficiais TCIA, pylidc, arXiv v1 e registro bibliográfico NSGA-II foram consultados; as demais referências foram herdadas do índice de 21/11 e devem ser verificadas conforme uso. Não houve alterações de repositório ou planilha.
