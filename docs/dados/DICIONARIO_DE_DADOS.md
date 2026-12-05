# Dicionário de dados — LNG-D001

**Revisão 0.1 (minuta) · 05/12/2026 · G-B2-03A/03B**

## 1. Escopo

Contrato preliminar, sem nova leitura do CSV. O [schema](schema.json) descreve a camada lógica candidata de 17 campos; a ordem da tabela não confirma a ordem física do cabeçalho. HIST = histórico registrado; FONTE = documentado na fonte externa; INF = inferido; PEND = pendente; DIV = divergente; PROP = proposto. O mapeamento efetivo das definições externas ao CSV permanece pendente. Tipos lógicos são propostas de engenharia; não definem genes.

## 2. Inventário declarativo

A tabela abaixo constitui a projeção verificável do schema. A unidade indicada é exclusivamente a unidade de referência externa, não a unidade confirmada no CSV. O símbolo — indica ausência de definição aplicável na projeção. A validação automatizada verifica a coerência textual desta tabela, não o mérito científico das descrições.

<!-- BEGIN CONTRACT -->
| Atributo | Tipo lógico | Natureza | Cardinalidade | Unidade de referência | Domínio de referência | Evidência de referência |
| --- | --- | --- | --- | --- | --- | --- |
| Patient ID | string | identifier | scalar | — | — | FONTE |
| Study UID | string | identifier | scalar | — | — | FONTE |
| Series UID | string | identifier | scalar | — | — | FONTE |
| Nodule ID | string | identifier | scalar | — | — | INF |
| Nodule Centroid | vector3 | geometric | annotation_list | image_index | — | INF |
| Nodule Diameter | real | continuous | annotation_list | mm | — | INF |
| Nodule Surface Area | real | continuous | annotation_list | mm2 | — | INF |
| Nodule Volume | real | continuous | annotation_list | mm3 | — | INF |
| Nodule Subtlety | integer | ordinal | annotation_list | — | 1,2,3,4,5 | FONTE |
| Nodule Internal Structure | integer | nominal | annotation_list | — | 1,2,3,4 | FONTE |
| Nodule Calcification | integer | nominal | annotation_list | — | 1,2,3,4,5,6 | DIV |
| Nodule Sphericity | integer | ordinal | annotation_list | — | 1,2,3,4,5 | FONTE |
| Nodule Margin | integer | ordinal | annotation_list | — | 1,2,3,4,5 | FONTE |
| Nodule Lobulation | integer | ordinal | annotation_list | — | 1,2,3,4,5 | DIV |
| Nodule Spiculation | integer | ordinal | annotation_list | — | 1,2,3,4,5 | DIV |
| Nodule Texture | integer | ordinal | annotation_list | — | 1,2,3,4,5 | FONTE |
| Nodule Malignancy | integer | ordinal | annotation_list | — | 1,2,3,4,5 | FONTE |
<!-- END CONTRACT -->

## 3. Identificadores

- **Patient ID:** referência do paciente na coleção; não comprova anonimização.
- **Study UID:** referência do estudo DICOM; preservar como string opaca.
- **Series UID:** referência da série DICOM; não assumir uma série por paciente.
- **Nodule ID:** referência do agrupamento de anotações; regra e escopo de unicidade pendentes. Não confundir com uma anotação XML individual.

Preservar identificadores para rastreabilidade; exclusão do espaço gerativo é proposta DC007. A chave candidata de registro é (Patient ID, Study UID, Series UID, Nodule ID); a chave de anotação acrescenta índice posicional (base zero proposta). Unicidade e alinhamento ainda não validados. Índice não identifica radiologista globalmente. Não tratar agrupamentos anatômicos como confirmados.

## 4. Atributos de anotação

Cada campo é uma lista de comprimento n; o centroide é uma lista de vetores de três componentes. Os métodos geométricos abaixo são os de referência do pylidc, cuja utilização não foi confirmada. Não converter unidades nem comparar centroides de exames distintos como coordenadas físicas sem evidência.

- **Nodule Centroid:** Centro derivado dos índices dos contornos; referencial, eixos e método efetivos desconhecidos.
- **Nodule Diameter:** Maior extensão estimada no plano axial segundo o método de referência; unidade e método efetivos pendentes.
- **Nodule Surface Area:** Estimativa da área superficial tridimensional; reconstrução, método e unidade efetivos pendentes.
- **Nodule Volume:** Estimativa volumétrica a partir dos contornos; integração e unidade efetivas pendentes.
- **Nodule Subtlety:** Perceptibilidade: 1 extremamente sutil, 5 evidente; posições intermediárias ordinais.
- **Nodule Internal Structure:** 1 tecido mole, 2 líquido, 3 gordura, 4 ar. Código 5 historicamente observado e documentado como inválido; preservar e sinalizar, sem correção.
- **Nodule Calcification:** 1 pipoca, 2 laminada, 3 sólida, 4 não central, 5 central, 6 ausente. Omissão textual do código 5 no pylidc não invalida a categoria.
- **Nodule Sphericity:** Forma: 1 linear, 3 ovoide, 5 arredondada.
- **Nodule Margin:** Definição dos limites: 1 mal definida, 5 bem definida.
- **Nodule Lobulation:** Lobulação: 1 ausente, 5 acentuada na escala pretendida; correções em parte da coleção não confirmadas no CSV.
- **Nodule Spiculation:** Espiculação: 1 ausente, 5 acentuada na escala pretendida; correções em parte da coleção não confirmadas no CSV.
- **Nodule Texture:** Aspecto de solidez: 1 não sólido, 3 parcialmente sólido/misto, 5 sólido.
- **Nodule Malignancy:** Suspeita radiológica: 1 altamente improvável, 2 moderadamente improvável, 3 indeterminada, 4 moderadamente suspeita, 5 altamente suspeita. Não é diagnóstico clínico nem probabilidade calibrada; papel gerativo pendente.

Os sete ordinais têm domínio de referência 1–5 e não pressupõem intervalos métricos iguais. Os nominais não representam grandezas contínuas. As descrições intermediárias não criam categorias clínicas novas. O papel da malignidade no modelo permanece aberto (P006); eventual binarização requer deliberação própria (DC009). Nenhum limite geométrico empírico ou regra de imputação é definido aqui.

## 5. Limites e encaminhamento

P001/P002: recuperar código de extração, versão, filtros e ordem posicional; igualdade de comprimentos não prova alinhamento. P003: sinalizar grupos acima de quatro sem impor teto arbitrário. P004/P005: preservar anomalias e investigar correções, sem aplicar curadoria. P006/P007: representação, pesos e split em aberto. P008/P009/P010: pendentes. B3 definirá parsing e rejeição de erros estruturais; B4 dependerá de alinhamento; B5 deliberará sobre curadoria. Este documento não autoriza processamento real.

## 6. Fontes

- [Contexto científico histórico](../governanca/CONTEXTO_CIENTIFICO_DO_PROJETO.md).
- [McNitt-Gray et al. (2007), protocolo de anotação](https://pmc.ncbi.nlm.nih.gov/articles/PMC2176079/).
- [TCIA — LIDC-IDRI, problemas conhecidos](https://www.cancerimagingarchive.net/collection/lidc-idri/).
- [pylidc — Annotation](https://pylidc.github.io/annotation.html), [Scan](https://pylidc.github.io/scan.html) e [código de Annotation](https://pylidc.github.io/_modules/pylidc/Annotation.html).
- [Armato et al. (2011)](https://doi.org/10.1118/1.3528204).
- [Cloud-Based NoSQL Open Database of Pulmonary Nodules (2016)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5114234/).
