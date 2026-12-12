# Referências e fontes de verdade — Lung Nodule GA

**Delimitação científica — 12/12/2026.** Conforme [DC016](REGISTRO_DE_DECISOES_CIENTIFICAS.md#dc016--delimitação-científica-do-mestrado-12122026), o acervo Iris está segregado exclusivamente para rastreabilidade histórica e tecnológica. Não integra as referências científicas admissíveis. O índice de literatura primária e as fontes próprias do Lung Nodule GA conservam seus papéis e limitações. As fotografias históricas, revisões e aceites anteriores permanecem como registros de suas datas; a interpretação científica do percurso Iris é superada pela DC016, sem alteração de protocolos ou resultados.

**Projeto:** Lung Nodule GA — PPGCC/IFCE  
**Orientação:** Prof. Dr. Saulo Anderson Freitas de Oliveira  
**Revisão:** 06/12/2026 · 0.5 — reconciliação de evidências B8 e custódia; candidata  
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
| Ambiente local | [Registro do ambiente](REGISTRO_DO_AMBIENTE_LOCAL.md) | Desenvolvimento e execução; CPython 3.11.18, uv 0.13.13, venv isolada; RC01 e C.4 reportadas e aceitas |

Pasta e matriz localizadas em 04/12/2026. RC04 reconciliou 21 anexos (13 Markdown, sete PDFs e CSV); RC05 e D.4 consolidaram 37 objetos privados; RC06 reconciliou 39 células da matriz, mantendo 13 abas, 41 IDs e 13 eventos. G-B1-08D/B1.8.7 encerrados por aceite. B1 — Ambiente foi encerrada por aceite expresso do pesquisador após G-B1-09D, com [LNG-EVT0014](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A17:L17), [ENT-B1-08](https://drive.google.com/file/d/1BcjPK81cuS4pPkLYKeOGOiYim0Ce4AqZ/view) custodiado e auditoria final aceita. O parecer anterior é condicional por sua data de emissão; o aceite posterior completou a condição. G-RD-01 confirmou a presença do parecer e o inventário de 47 arquivos privados, sem recálculo independente do hash. G-RD-01 confirmou 13 abas, 41 IDs, 13 fórmulas de painel e 14 eventos; esse estado administrativo era anterior a B2 e constitui fotografia histórica. G-RD-01 reportou a divergência da cópia de contexto científico entre as referências do ChatGPT e a versão corrigida no GitHub; substituir somente mediante autorização e confirmar efetivação. G-RA-02B foi aceito pelo pesquisador em 06/12/2026. PA08–PA12 encerradas: 25/25 objetos no [acervo privado B4–B8](https://drive.google.com/drive/folders/1ITUA9FyQmSEXRfRP8yAiZ4y6jhxxRUsO), 882.273 bytes, hashes e tamanhos integralmente conferidos após recuperação independente do Drive; inventário SHA-256 `ecc105145b10ae05a5f42a68326b669514f40db5b76904d75ccaf79df9d8d541`. Permissões privadas verificadas; triagem por seis padrões sem sinalizações, sem certificação de ausência de informações sensíveis. Restam 43 pendências (7 administrativas, 16 tecnológicas, 10 científicas P001–P010 e 10 propostas DC006–DC015). A matriz, o clone local e as referências ChatGPT ainda exigem reconciliação; PA01–PA07 permanecem abertas. Nenhuma autorização de uso do CSV real, mudança científica, merge ou release decorre da atualização documental.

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

## 5. Acervo histórico exclusivamente didático — fora da fundamentação científica

- [Iris Generativa/NatGenAI](https://github.com/fmfelipemartins/iris-generativa-natgenai): marco histórico v2.5, exercício exclusivamente didático; não utilizar seus resultados no mestrado.
- [Iris GA Minimal](https://github.com/fmfelipemartins/iris-ga-minimal): [release v0.4.0](https://github.com/fmfelipemartins/iris-ga-minimal/releases/tag/v0.4.0) histórica e [commit de referência](https://github.com/fmfelipemartins/iris-ga-minimal/commit/384821c0963eb5e5fd1fbb028d1ecfcca006b884), após PR #13. E01–E08 concluídos em seus escopos; E09 condicional. A formulação histórica de 21/11/2026 pertence ao percurso didático e não orienta a identidade científica do mestrado.
- [README.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/README.md), [docs/problema_e_objetivos_pesquisa.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/problema_e_objetivos_pesquisa.md), [docs/arquitetura_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/arquitetura_v04.md), [docs/avaliacao_discriminativa_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/avaliacao_discriminativa_v04.md), [docs/linha_base_engenharia_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/linha_base_engenharia_v04.md).
- [docs/relatorio_auditoria_e05.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e05.md), [docs/relatorio_auditoria_e06.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e06.md), [docs/relatorio_auditoria_e07.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e07.md), [docs/relatorio_auditoria_e08.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_auditoria_e08.md), [docs/relatorio_regressao_historica_v04.md](https://github.com/fmfelipemartins/iris-ga-minimal/blob/384821c0963eb5e5fd1fbb028d1ecfcca006b884/docs/relatorio_regressao_historica_v04.md).
- [Matriz experimental Iris v0.3](https://docs.google.com/spreadsheets/d/1G1vaUTJHm-T406Hp-w_qTzt_wdo4lRNZHUSa0FFbMbI/edit#gid=1467817284) — acervo exclusivamente didático, não matriz ativa nem fonte de evidência científica.
- Os cinco arquivos em `docs/legado/` preservam a trajetória didática e a rastreabilidade histórica de engenharia. Não constituem fontes científicas do mestrado.

### 5.1. Referência arquitetural independente

- [Exemplo cclw-mlm](https://github.com/sauloafoliveira/cclw-mlm), indicado pelo orientador como organização arquitetural, não validação de equivalência de métodos.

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

Obras primárias adicionais, como Holland (1975) e Goldberg (1989), podem integrar a bibliografia por pertinência própria, após consulta à edição apropriada, sem recorrer ao acervo didático como fonte científica. Não afirmar que PDFs não listados estão anexados. NatGenAI e NSGA-II ficam como links; não duplicar em PDF sem necessidade. O índice não substitui leitura integral das fontes para citações acadêmicas.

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
| uv | https://docs.astral.sh/uv/ | Gerenciamento de Python, ambiente e lock; versão 0.13.13 adotada em B1 |
| Git | https://git-scm.com/docs | Versionamento e identidade de blobs/árvores |
| GitHub Actions | https://docs.github.com/en/actions | CI por PR, matriz de plataformas e rastreabilidade |
| setup-uv, SHA fixado | https://github.com/astral-sh/setup-uv/tree/36300bab3f61b84e19f32b6bd26b7897f3c7e951 | Action v10.4.2; checksums explícitos em B1.8.2a |
| uv 0.13.13 | https://github.com/astral-sh/uv/releases/tag/0.13.13 | Release e checksums de distribuição |
| actions/checkout, SHA fixado | https://github.com/actions/checkout/tree/3d3c42e5aac5ba805825da76410c181273ba90b1 | Action v7.0.1; checkout do SHA candidato |

Verificar versões efetivamente instaladas; links atuais não certificam compatibilidade. Métricas para dados mistos, privacidade e utilidade downstream exigirão revisão específica. Não declarar KS contínuo automaticamente válido para códigos nominais ou dados com muitos empates.

## 8. Fontes acadêmicas e institucionais

- [Normas PPGCC/IFCE](https://ppgcc.ifce.edu.br/informacoes-academicas/regimentos-e-normas) e [modelos institucionais](https://ppgcc.ifce.edu.br/informacoes-academicas/modelos-de-documentos): consultar vigência no momento da qualificação/dissertação; não verificadas integralmente nesta revisão.
- [Modelo LaTeX indicado pelo orientador](https://github.com/omadson/modelo-dissertacao-ppgcc) — referência operacional subordinada às normas.
- [Exemplo de qualificação Walber](https://github.com/walberfa/Projeto-de-qualificacao-Mestrado) — secundário. Dissertação de Saulo (2016) sobre redimensionamento sensível ao conteúdo e qualificação de Ulisses (2026) são referências metodológicas históricas; presença no novo projeto não confirmada.

## 9. Evidências canônicas de B1

| Recurso | Identidade e papel |
|---|---|
| [Roadmap](ROADMAP_DO_PROJETO.md) | Estado operacional e portões; revisão 0.8 candidata |
| [Registro de implementação](REGISTRO_DE_IMPLEMENTACAO_B1.md) | Cadeia de entregáveis, PR, testes e limites; revisão 0.2 |
| [Registro local](REGISTRO_DO_AMBIENTE_LOCAL.md) | Genesis histórica, B1 e distinção da baseline remota; revisão 0.4 candidata |
| [Guia de reprodução](../REPRODUCAO_DO_AMBIENTE.md) | Procedimento offline e evidências remotas |
| [Política de dados](POLITICA_PROTECAO_DADOS.md) | PP01–PP10; não constitui autorização ética |
| [Configuração](../../pyproject.toml) / [lock](../../uv.lock) | Dependências e versões selecionadas por plataforma |
| [Workflow](../../.github/workflows/ci.yml) | CI; Python e uv fixados; checksums explícitos |
| [PR #6](https://github.com/fmfelipemartins/lung-nodule-ga/pull/6) | Infraestrutura integrada |
| [Commit candidato](https://github.com/fmfelipemartins/lung-nodule-ga/commit/8d16ae9c2c92edd4fd1d022dfa39b3e46c9ff634) | SHA executado na CI |
| [Merge commit](https://github.com/fmfelipemartins/lung-nodule-ga/commit/9c3f1b9d0d241af2f652af0338b6d881bf5ef8c8) | Árvore integrada idêntica ao candidato |
| [CI Windows e Linux](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47513785304) | 94 aprovações de 47 casos distintos em duas plataformas; não resultados científicos |
| [PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/pull/7) | Reconciliação documental integrada |
| [CI PR #7](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47521535715) | 94 aprovações históricas em duas plataformas |
| [Baseline PR #7](https://drive.google.com/file/d/1Ew6mJYip2kaAIXx4bkwuDm81Ztlj5WFq/view) | 22 caminhos; LF/CRLF e blobs |
| [Acervo B1](https://drive.google.com/drive/folders/1COWSwlzuqo3KRjJ_Aq562qa7zjpFHk4r) | 37 arquivos privados na fotografia D.4 |
| [Manifesto de custódia](https://drive.google.com/file/d/19YhdDz4XP26gkDTaEdT4ST6PUrD15_jF/view) | 31 evidências-base; preservado historicamente |
| [Aditamento de custódia](https://drive.google.com/file/d/1vmTPE1NVfmOzroiOXCxOF-bIB4a7tWRh/view) | Entregáveis RC06 |
| [Parecer de auditoria cruzada](https://drive.google.com/file/d/1JFWdR5VV-tuNcDYR0V021QyYuuqldDjL/view) | Evidência D.4; custódia e aceite confirmados posteriormente |
| [LNG-EVT0011–0013](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A14:L16) | Registros administrativos RC06 |
| [Parecer ACL final](https://drive.google.com/file/d/1R89fxoDry_yERCLWInsPTJPWnRLlgKAa/view) | Encerramento ACL documentado em LNG-EVT0010 |

Os recibos ENT-B1-01–07, manifestos, logs e pareceres estão no [acervo privado de B1](https://drive.google.com/drive/folders/1COWSwlzuqo3KRjJ_Aq562qa7zjpFHk4r). O inventário de 37 arquivos refere-se à auditoria D.4 aceita; o inventário final de 47 arquivos e ENT-B1-08 foram confirmados em G-RD-01. B1 — Ambiente foi encerrada por aceite expresso do pesquisador após G-B1-09D, com [LNG-EVT0014](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A17:L17), [ENT-B1-08](https://drive.google.com/file/d/1BcjPK81cuS4pPkLYKeOGOiYim0Ce4AqZ/view) custodiado e auditoria final aceita. O parecer anterior é condicional por sua data de emissão; o aceite posterior completou a condição. G-RD-01 confirmou a presença do parecer e o inventário de 47 arquivos privados, sem recálculo independente do hash. As referências técnicas acima não alteram o catálogo científico nem aprovam dependências adiadas.

## 10. Evidências canônicas de B2, B3 e proteção documental

| Intervenção | Evidência | Candidato / resultado |
|---|---|---|
| G-B2-01 / G-B2-03A | [Proveniência](../dados/PROVENIENCIA_DO_DATASET.md) | Investigação e minutas aceitas, com lacunas; consultas preparadas, sem envio pelo copiloto |
| G-B2-03B | [CI 47553600850](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47553600850) | `af24974f6194e9db03ef715a9c38d0935d58e18c`; 101/101 por plataforma |
| G-PD-01–03 | [PR #10](https://github.com/fmfelipemartins/lung-nodule-ga/pull/10), [CI 47554917996](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47554917996) | `25c9162a40c1ccf5a8a2649b9117bf39a00baaec`; 47/47 por plataforma; merge `61cdd5960ae0f6c4e61c7ed1691bbebdec625e27` |
| G-B2-03C/D | [PR #9](https://github.com/fmfelipemartins/lung-nodule-ga/pull/9), [CI 47555987015](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47555987015) | `799423baeb735d8b9f317e5b6a55a2f285410967`; 101/101 por plataforma; merge `5cfb7467da705f3371307739aa7ad3219c5e73ea` |
| G-B3-01/02 | [PR #11](https://github.com/fmfelipemartins/lung-nodule-ga/pull/11), [CI 47558463027](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47558463027) | `358f27ff0124ec4e931acc19b1497fd797e43280`; 172/172 por plataforma; merge `1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9` |

| Contrato ou código | Escopo |
|---|---|
| [Schema](../dados/schema.json) e [dicionário](../dados/DICIONARIO_DE_DADOS.md) | Contratos preliminares de B2; não autenticam o CSV |
| [Proveniência](../dados/PROVENIENCIA_DO_DATASET.md) | Evidências documentais, licenças e lacunas |
| [Contrato de ingestão](../dados/CONTRATO_DE_INGESTAO.md) | Gramática candidata, diagnósticos e limites |
| [provenance.py](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9/lung_nodule_ga/provenance.py) e [loader.py](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9/lung_nodule_ga/loader.py) | Implementação preliminar integrada |
| [test_provenance.py](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9/tests/test_provenance.py) e [test_loader.py](https://github.com/fmfelipemartins/lung-nodule-ga/blob/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9/tests/test_loader.py) | 54 e 71 casos artificiais/documentais |

A [baseline tecnológica de 05/12/2026](https://github.com/fmfelipemartins/lung-nodule-ga/tree/1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9), commit `1bb95617d3fb4efd00091c6cc2d7501c7f14d7d9`, árvore `0ebd03591f21b9b7550cf5f80ab8f1eb334f6d24`, 30 arquivos contém 172 casos distintos: 47 de B1, 54 de B2 e 71 de B3, aprovados em Ubuntu 24.04 e Windows Server 2025 na [CI 47558463027](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47558463027), do candidato `358f27ff0124ec4e931acc19b1497fd797e43280`. A árvore do merge é idêntica à do candidato; não houve execução adicional no SHA de merge. Todos os testes de registros usam fixtures artificiais.

Até o encerramento de B1: 18 execuções integrais, 846 aprovações acumuladas (564 locais, 282 remotas). Depois de B1: quatro workflows, oito jobs e 842 aprovações adicionais, total histórico de 26 execuções integrais e 1.688 aprovações (564 locais, 1.124 remotas). Cada aprovação corresponde a um caso executado em uma plataforma/execução; não são 1.688 casos distintos, evoluções independentes, benchmarks ou resultados científicos. Contagem encerrada no marco tecnológico de G-B3-02; a CI desta revisão documental ainda não é contabilizada.

As fontes científicas e institucionais investigadas em G-B2-01 constam na seção 6 da [proveniência](../dados/PROVENIENCIA_DO_DATASET.md); esta revisão referencia essas evidências, sem nova validação bibliográfica, jurídica ou ética. A custódia B2/B3 foi posteriormente registrada no acervo privado de 17 objetos; a revisão do parecer parcial histórico (PA01) continua pendente.

## 10.1. Evidências canônicas de B4 a B8

A [baseline tecnológica B8](https://github.com/fmfelipemartins/lung-nodule-ga/tree/93052c13dd66e26f8892dc129e9c68131898ebd1) de 05/12/2026 possui commit `93052c13dd66e26f8892dc129e9c68131898ebd1`, árvore `29b80f0ad789814b7e21587f64a1e1593b61835b`, 47 blobs (699.896 bytes). A suíte nessa fotografia contém 503 casos distintos; a [CI definitiva](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47579962227) aprovou 503/503 em Windows e Ubuntu no candidato `036b8152ddeda3fc98bfe22f83e2ae47553d9cf8`, cuja árvore é idêntica à do merge. Não houve execução adicional no SHA de merge.

| Bloco | Implementação e teste artificial | Estado formal |
|---|---|---|
| B4 | Expansão simultânea, localizadores e preservação dos vínculos; [PR #13](https://github.com/fmfelipemartins/lung-nodule-ga/pull/13), 244 casos | 5/7; B4.6–B4.7 pendentes |
| B5 | Curadoria não destrutiva, diagnósticos e reconciliação; [PR #14](https://github.com/fmfelipemartins/lung-nodule-ga/pull/14), 323 casos | 5/7; B5.6–B5.7 pendentes |
| B6 | EDA e representação candidata; [PR #15](https://github.com/fmfelipemartins/lung-nodule-ga/pull/15), 379 casos | 5/7; B6.6–B6.7 pendentes |
| B7 | Split agrupado artificial, manifesto e validação; [PR #16](https://github.com/fmfelipemartins/lung-nodule-ga/pull/16), 443 casos | 5/7; B7.6–B7.7 pendentes |
| B8 | Consolidação transversal e recibos de partição; [PR #17](https://github.com/fmfelipemartins/lung-nodule-ga/pull/17), 503 casos | 5/7; B8.6–B8.7 pendentes |

| Referência | Escopo |
|---|---|
| [Expansão](../dados/CONTRATO_DE_EXPANSAO.md) | Contrato e testes artificiais B4 |
| [Curadoria](../dados/CONTRATO_DE_CURADORIA.md) | Preservação e diagnósticos B5 |
| [EDA](../dados/CONTRATO_EDA_REPRESENTACAO.md) e [representação candidata](../dados/representacao_candidata.json) | B6; sem decisão final de genes |
| [Segregação](../dados/CONTRATO_DE_SEGREGACAO.md) e [configuração artificial](../dados/configuracao_split_artificial.json) | B7; sem split real autorizado |
| [Consolidação](../dados/CONTRATO_DE_CONSOLIDACAO.md) | B8, partições, recibos e limites |
| [Registro consolidado](REGISTRO_DE_IMPLEMENTACAO_DA_FUNDACAO.md) | PRs, CI, pendências e aceite de custódia |
| [Inventário privado](https://drive.google.com/file/d/1E-Mni4xz7A7yNTlpIxCUq6gK-Gy6fqxA/view) e [manifesto](https://drive.google.com/file/d/1jCZcosBU-Tktw6ER7UtY6lLEMsya0ytk/view) | Acervo tecnológico B4–B8, não manifesto clínico |

Contagem histórica até B8 (antes da CI de G-RA-03): 40 execuções de suíte por plataforma, das quais 38 integralmente aprovadas e duas com uma falha cada; 6.820 aprovações acumuladas (564 locais e 6.256 remotas), não casos distintos, evoluções independentes, benchmarks ou resultados científicos. À fotografia G-RD-02 (28 execuções, 2.032 aprovações) somam-se 12 execuções, 4.788 aprovações e duas falhas históricas de B4–B8.

G-RA-02B foi aceito pelo pesquisador em 06/12/2026. PA08–PA12 encerradas: 25/25 objetos no [acervo privado B4–B8](https://drive.google.com/drive/folders/1ITUA9FyQmSEXRfRP8yAiZ4y6jhxxRUsO), 882.273 bytes, hashes e tamanhos integralmente conferidos após recuperação independente do Drive; inventário SHA-256 `ecc105145b10ae05a5f42a68326b669514f40db5b76904d75ccaf79df9d8d541`. Permissões privadas verificadas; triagem por seis padrões sem sinalizações, sem certificação de ausência de informações sensíveis. Restam 43 pendências (7 administrativas, 16 tecnológicas, 10 científicas P001–P010 e 10 propostas DC006–DC015). A matriz, o clone local e as referências ChatGPT ainda exigem reconciliação; PA01–PA07 permanecem abertas. Nenhuma autorização de uso do CSV real, mudança científica, merge ou release decorre da atualização documental.

## 11. Política de atualização e uso

Para cada experimento, registrar hipótese, dados e hash, unidades/grupos, split, versão de código, configuração, seeds, orçamento, métricas primárias, ambiente, baselines, resultados, artefatos, auditoria e decisão. Resultados históricos não mudam com novos objetivos. Distinguir métricas internas de geração das avaliações externas; preservar dados de teste final da adaptação. Registrar data e origem de orientações. Não prometer privacidade por novidade ou BA próxima de 0,5.

Revisar este índice quando houver nova decisão, versão, artigo essencial ou mudança de fonte. A versão canônica fica em `docs/governanca/`; as cópias no ChatGPT são atualizadas somente mediante autorização. Preservar revisões anteriores no Git. A revisão 0.1 registrou consultas a TCIA, pylidc, arXiv v1 e registro bibliográfico NSGA-II; as revisões 0.2 e 0.3 preservam essas referências, sem alegar nova revisão bibliográfica. A revisão 0.3 consolida a reconciliação B1.8.7 e o protocolo de encerramento condicionado; não equivale a aprovação científica. A revisão 0.4 acrescenta evidências de B2/B3 e G-PD; não altera o catálogo científico nem declara concluídas as pendências.

A revisão 0.5 atualiza o índice de implementação e custódia, sem nova revisão bibliográfica ou alteração de decisões científicas.


## Adendo factual — T3.5 integrada, reconciliação pendente (07/12/2026)

Registro tecnológico autorizado em G-T3.5-E, após aceite expresso CT3.5-01–14 e merge controlado do PR #35. Não promove as minutas científicas anteriores, não altera contratos aceitos ou encerra T3.5/T3. Fonte: [registro de reconciliação](REGISTRO_RECONCILIACAO_T3_5.md), [LNG-EVT0098](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A101:L101).

Fontes canônicas: [PR #35](https://github.com/fmfelipemartins/lung-nodule-ga/pull/35), [candidato](https://github.com/fmfelipemartins/lung-nodule-ga/commit/6bab5d38758903bd246033d6226253a2d2438e71), [merge](https://github.com/fmfelipemartins/lung-nodule-ga/commit/bfa29c0eebb84f662aeed5f453cd84ca8c5d0a13), [contrato T3.5](../metodologia/CONTRATO_T3_5_VALIDACAO_INTEGRADA.md), [plano T3.5](../metodologia/PLANO_T3_5_VALIDACAO_INTEGRADA.md), [CI35](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47874085546), [CI36 reprovada](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47904898050), [CI37](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47908599174), [acervo privado](https://drive.google.com/drive/folders/1moZ0aK6JGlvFQ2s4dB69temI3lzoH8Ow), [manifesto](https://docs.google.com/document/d/1VUuWA2z99n0XPWRzobvnRNtCWA-J5cXHTSgqws8PcdA/edit), [parecer](https://docs.google.com/document/d/1dc7OVuuA_fDJCS6wh_tHhXhWj_zhvI813_p0BVw130Q/edit). Seis Docs com 612 marcadores sanitizados, 1.907.121 bytes de texto UTF-8/LF, releitura e SHA-256 coincidentes; não logs integrais nem armazenamento imutável. Sem nova revisão bibliográfica, sem publicação de dados. A referência tecnológica de T3.5 e as minutas de transição real não se confundem.

## Referências canônicas — v0.3.0 publicada (10/12/2026)

| Recurso | Referência |
|---|---|
| Release oficial atual | [release v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.3.0) |
| Snapshot reproduzível | [tag v0.3.0](https://github.com/fmfelipemartins/lung-nodule-ga/tree/v0.3.0) |
| Integração | [PR #40](https://github.com/fmfelipemartins/lung-nodule-ga/pull/40) / [merge](https://github.com/fmfelipemartins/lung-nodule-ga/commit/7d234c1fb24d8720d2e4001e255ff781b92b73ed) |
| Candidato validado | [be6fef1](https://github.com/fmfelipemartins/lung-nodule-ga/commit/be6fef1aa0106811655f14ac5027e1e09268adb3) |
| Evidências tecnológicas | [Infrastructure CI 48466704980](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704980) / [piloto artificial 48466704990](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/48466704990) |
| Notas e limites | [Notas v0.3.0](../RELEASE_NOTES_V030.md) / [Consolidação 09B](REGISTRO_CONSOLIDACAO_SEM9_09B.md) / [Protocolo 09B](../metodologia/PROTOCOLO_SEM9_09B.md) |
| Notebook versionável | [R-SEM9 artificial na tag](https://github.com/fmfelipemartins/lung-nodule-ga/blob/v0.3.0/notebooks/Lung_Nodule_GA_Demo_SEM9_Artificial.ipynb) |
| Baseline anterior | [v0.2.0](https://github.com/fmfelipemartins/lung-nodule-ga/releases/tag/v0.2.0) |

GitHub permanece fonte canônica; a documentação em main é atualizável, a tag é a fotografia da distribuição. Nenhuma revisão bibliográfica nova ou transferência de acervo real decorre deste índice. Matriz, Drive, contexto ChatGPT e aplicação local serão reconciliados nas atividades 10.5 restantes.

## Referência demonstrativa posterior à tag — R-SEM9 real (10/12/2026)

- [edição agregada R-SEM9](../../notebooks/Lung_Nodule_GA_Demo_SEM9_Real_Agregados.ipynb): edição de consulta da referência integral, com 16 tabelas e nove figuras renderizadas, derivada da execução original sem nova geração. [Commit de publicação na branch dedicada](https://github.com/fmfelipemartins/lung-nodule-ga/commit/6a6a215a9ca59a41c3000f4f3ca7b5bac1003e6e).
- [Registro da revisão e autorização](REGISTRO_CONSOLIDACAO_SEM9_09B.md#edição-agregada-real-integral--revisão-e-distribuição-específica-10122026).
- [Diário de pesquisa — reconciliação anterior](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A111:L115).

O snapshot v0.3.0 permanece congelado; consultar a documentação corrente para a edição posterior à tag. A ratificação é específica à edição agregada auditada, observadas as condições de uso e exigências institucionais aplicáveis; não constitui certificação independente de conformidade, anonimização ou validação clínica. PP01–PP10 e DC013 permanecem aplicáveis. CSV, derivados individuais, notebook original, relatórios privados, recibo local e comparação A/B permanecem protegidos. Nenhuma nova geração, alteração de fitness, protocolo, dependências, holdout ou tag.
