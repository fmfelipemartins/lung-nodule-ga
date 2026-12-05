# Proveniência e condições de uso — LNG-D001

**Revisão 0.2 (minuta tecnológica; reconciliação documental candidata) · 05/12/2026**

## 1. Escopo e autorizações

G-B2-01: investigação documental B2.1/B2.2 executada e aceita com lacunas; comunicações ao orientador e CEP preparadas, sem envio pelo copiloto. G-B2-03A: minutas de B2.4/B2.5 aprovadas; G-B2-03B implementou e validou o candidato sem merge. G-PD-01–03: correção de proteção documental integrada pelo [PR #10](https://github.com/fmfelipemartins/lung-nodule-ga/pull/10), sem reescrita de histórico. G-B2-03C reconciliou a branch; G-B2-03D integrou os cinco arquivos de B2 pelo [PR #9](https://github.com/fmfelipemartins/lung-nodule-ga/pull/9). G-B3-01/02 implementaram e integraram a ingestão preliminar com fixtures exclusivamente artificiais. B2 permanece aberta; B2.3 (autenticação real) e B2.7 não iniciadas. B3 permanece aberta; B3.6/B3.7 e B4 não iniciadas. Este registro não modifica decisões científicas.

## 2. Identidade histórica

LNG-D001, arquivo lung_nodule_image_metadata.csv. O [contexto científico](../governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md) documenta verificação em 04/12/2026: UTF-8, vírgula, 1.440.812 bytes, 2.625 registros, 875 pacientes, 17 colunas, 13 listas e 6.789 anotações esperadas antes de curadoria. O SHA-256 histórico consta do contexto e do schema, como referência declarativa; não foi recalculado. Nenhuma nova leitura, acesso ou verificação estrutural do CSV real. Não reproduzir identificadores individuais, amostras ou caminhos privados.

## 3. Cadeia de proveniência e lacunas

| Achado candidato | Evidência e limite |
|---|---|
| AP-B2-01 | LIDC-IDRI, TCIA, DOI 10.7937/K9/TCIA.2015.LO9QL9SX. Catálogo original: 1.010 pacientes; artigo: 1.018 casos. A contagem histórica de 875 não comprova seleção nem equivalência de coortes. |
| AP-B2-02 | Armato et al. descrevem quatro radiologistas e duas leituras, sem consenso obrigatório; cada anotação é unidade amostral por DC002, não observação independente. |
| AP-B2-03 | Relatório do orientador de 26/06/2024 indica Eduardo como fornecedor de dados pré-processados. Identidade da cópia atual e autoria do script não confirmadas; relatório de 22/07/2024 documenta antecedentes generativos. Materiais acadêmicos sob custódia autorizada. |
| AP-B2-04 | 16 dos 17 campos têm propriedades correspondentes no pylidc; não comprova uso da biblioteca. Nodule ID depende da regra de agrupamento. |
| AP-B2-05/06 | cluster_annotations pode retornar grupos acima de quatro após redução de tolerância; hipótese para os 13 grupos históricos, não diagnóstico dos registros. Versão/parâmetros a recuperar. |
| AP-B2-07 | TCIA documenta código inválido 5 de internalStructure e problemas de escala de lobulação/espiculação; ocorrência histórica compatível, tratamento no CSV não confirmado. |
| AP-B2-08 | pylidc documenta centroide em índices e diâmetro, área e volume em mm, mm² e mm³. Unidades do CSV não confirmadas. |
| AP-B2-09 | TCIA indica CC BY 3.0 para a coleção original e anotações; não comprova permissões específicas do derivado. |
| AP-B2-10 | Enquadramento ético e institucional específico permanece pendente. |

P001: obter script/notebook, biblioteca/versão, filtros, regras de agrupamento e proveniência da cópia. P002: comprovar que cada posição das 13 listas corresponde à mesma anotação; comprimentos iguais não bastam. P003–P005: encaminhar hipóteses e anomalias a B5 sem correções. P006–P010 permanecem abertas. Identificadores de achados são localizadores documentais, não IDs de experimentos ou novas decisões DC.

## 4. Licença, ética e proteção

A licença CC BY 3.0 permite usos e adaptações sob seus termos, com atribuição; observar também as políticas TCIA (não reidentificação, não contato com participantes, atribuição e revisão de compartilhamento). Verificar condições específicas do CSV derivado e exigências institucionais antes de tratamento/divulgação. Não presumir anonimização de dados médicos ou de sintéticos.

A consulta documental de G-B2-01 identificou LGPD (Lei 13.709/2018, especialmente arts. 5, 7, 11–13, 33–36 conforme aplicabilidade), Resolução CD/ANPD 19/2024, Lei 14.874/2024, Decreto 12.651/2025 e normas éticas/institucionais pertinentes. Não constitui parecer jurídico ou dispensa ética. A consulta ao orientador e ao CEP-IFCE foi preparada; sem manifestação institucional confirmada. A iniciativa INAEP de ética e IA é referência candidata, não aprovação.

Mantém-se a [política PP01–PP10](../governanca/POLITICA_PROTECAO_DADOS.md). Não enviar dados reais ou derivados a GitHub, CI, logs, caches, artefatos ou fixtures; testes artificiais exclusivamente. Manifesto real, quando autorizado, terá custódia privada. O hash confirma igualdade de bytes ante uma referência, não origem semântica, licenciamento ou qualidade clínica.

## 5. Contratos e validação

- [Schema declarativo](schema.json): formato próprio, não JSON Schema formal. Distingue domínios de referência e mapeamento efetivo, lacunas explícitas e restrições candidatas. O histórico agregado é documentação, não fixture clínica.
- [Dicionário](DICIONARIO_DE_DADOS.md): inventário de 17 campos e tabela de projeção verificável, com definições semânticas e fontes.
- `lung_nodule_ga/provenance.py`: leitura de contrato JSON com detecção de chaves duplicadas; validação declarativa e de coerência da tabela; cálculo de impressão de arquivo fornecido explicitamente e validação de manifesto em memória, sem descoberta automática, escrita, CLI ou execução sobre o CSV.
- `tests/test_provenance.py`: TB2-01–10, com mutações de especificações e bytes artificiais. Verificação de forma não comprova fonte, autorização nem validade clínica. B2.6 não implementa loader, expansão, curadoria ou regras de genes; o loader preliminar foi implementado separadamente em B3.

Contrato de manifesto candidato: manifest_version=0.1; dataset_id e source_name opacos (nome sem caminho); scope artificial/protected; verified_at ISO 8601 com fuso; fingerprint contendo file_size_bytes (inteiro não negativo) e sha256 (64 hex minúsculos); limitations não vazias. Sem conteúdo de registros. Nenhuma instância de manifesto real produzida.

Erro estrutural (lista ilegível, comprimentos incompatíveis, centroide incompleto) deve ser separado de anomalia semântica (internalStructure=5, grupos >4, escala incerta). Propostas RE01–12 orientam B3/B4/B5; B2.6 valida apenas contratos, não registros. Identificadores opacos, valores finitos, tipos e preservação do bruto foram detalhados preliminarmente no [contrato de ingestão](CONTRATO_DE_INGESTAO.md); a validação real permanece condicionada. Alinhamento semântico continua impeditivo para validar expansão real; permissões aplicáveis continuam impeditivas para operações reais dependentes.

## 6. Referências rastreáveis

- [Armato et al. (2011), artigo](https://doi.org/10.1118/1.3528204), [dataset (2015)](https://doi.org/10.7937/K9/TCIA.2015.LO9QL9SX), [Clark et al. (2013)](https://doi.org/10.1007/s10278-013-9622-7).
- [TCIA — LIDC-IDRI](https://www.cancerimagingarchive.net/collection/lidc-idri/), [políticas](https://www.cancerimagingarchive.net/data-usage-policies-and-restrictions/), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- [pylidc — Scan](https://pylidc.github.io/scan.html), [Annotation](https://pylidc.github.io/annotation.html), [código de Scan](https://pylidc.github.io/_modules/pylidc/Scan.html), [Hancock e Magnan (2016)](https://doi.org/10.1117/1.JMI.3.4.044504).
- [LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm), [Lei 14.874/2024](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/l14874.htm), [Decreto 12.651/2025](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2025/decreto/d12651.htm).
- [CEP-IFCE](https://portal.ifce.edu.br/institucional/pesquisa-pos-graduacao-e-inovacao/comite-de-etica-em-pesquisa/), [INAEP — IA em pesquisas](https://www.gov.br/saude/pt-br/composicao/orgaos-colegiados/inaep/ia-em-pesquisas-com-seres-humanos).
- [Referências oficiais](../governanca/REFERENCIAS_OFICIAIS_DO_PROJETO.md), [decisões](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md), [roadmap](../governanca/ROADMAP_DO_PROJETO.md).

As referências foram recuperadas do trabalho documental já aceito; nenhuma nova consulta institucional ou inspeção de dados é alegada. A revisão científica final e a autenticação real continuam separadas deste documento.

## 7. Evidências de integração e limites atuais

A [CI 47553600850](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47553600850) aprovou 101 casos por plataforma no candidato original de B2. Após G-PD, a [CI 47555987015](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47555987015) aprovou os mesmos 101 casos no candidato reconciliado `799423baeb735d8b9f317e5b6a55a2f285410967`; merge `5cfb7467da705f3371307739aa7ad3219c5e73ea` com árvore idêntica. O schema permanece 0.1-draft; dicionário e primitivas preliminares aceitos. Não houve nova identificação do arquivo real. O hash e as contagens da seção 2 são históricos, não manifesto de autenticação atual.

B3.1–B3.5 foram integradas pelo PR #11, com 172 testes por plataforma na CI do candidato. B2.3B poderá aproveitar o loader somente após autorização e verificação das condições de custódia e uso. B2.3A (identidade) e B2.3C (manifesto real) permanecem condicionadas. P001–P010 e DC006–DC015 mantêm seus estados. G-RD-01 foi aceito; G-RD-02A/B autoriza apenas publicação e validação documental. Merge documental, custódia das novas evidências, matriz, substituição das referências do ChatGPT e sincronização local dependem das autorizações e verificações subsequentes. A matriz permanece na fotografia administrativa de B1 durante esta preparação; não pressupor sincronia automática. A próxima deliberação, após reconciliação, poderá tratar B2.3 protegida ou planejamento artificial de B4, sem autorização implícita para dados reais ou para iniciar B4.
