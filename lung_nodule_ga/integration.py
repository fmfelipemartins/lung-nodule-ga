"""Fronteira de integração T3.2; uso exclusivamente artificial nesta etapa."""  # Não autoriza tratamento real.

from dataclasses import dataclass  # Define contratos imutáveis.
from math import isclose, isfinite  # Valida representabilidade numérica.
from statistics import median  # Calcula centro robusto.

from .eda import EDAError, validate_representation  # Reutiliza contrato candidato.
from .loader import Diagnostic  # Preserva diagnósticos existentes.
from .split import PartitionReceipt, PartitionView, SplitError, validate_partition  # Reutiliza fronteira local.

Scalar = int | float  # Preserva medidas e códigos inteiros.
Row = tuple[Scalar, ...]  # Representa apenas genes.
_MESSAGES = {  # Mantém erros sem dados de entrada.
    "INT-E001": "Entrada ou partição incompatível.",  # Rejeita escopo indevido.
    "INT-E002": "Contrato de representação incompatível.",  # Não promove recorte.
    "INT-E003": "Recibo ou seleção inconsistente.",  # Não autentica evidência.
    "INT-E004": "Estrutura de genes incompatível.",  # Não converte tipos.
    "INT-E005": "Domínio não deliberado para consumo gerativo.",  # Mantém inspeção separada.
    "INT-E006": "Transformação numérica incompatível.",  # Interrompe overflow ou perda excessiva.
}  # Encerra catálogo.


class IntegrationError(ValueError):  # Sinaliza falha sem resultado parcial.
    """Erro fixo, sem valores, caminhos, hashes ou localizadores."""  # Protege mensagens.
    def __init__(self, code: str) -> None:  # Recebe código interno.
        self.code = code  # Permite auditoria controlada.
        super().__init__(f"{code} {_MESSAGES[code]}")  # Não propaga a entrada.


@dataclass(frozen=True)  # Mantém a especificação declarativa.
class GeneSpec:  # Descreve um atributo candidato.
    name: str  # Usa o nome canônico.
    nature: str  # Distingue tipos semânticos.
    reference_domain: tuple[int, ...] | None  # Domínio documental, não de emissão.


@dataclass(frozen=True)  # Preserva ordem e recorte.
class RepresentationSpec:  # Descreve a projeção candidata.
    name: str  # Identifica o recorte.
    version: str  # Registra versão do contrato.
    genes: tuple[GeneSpec, ...]  # Ordena explicitamente atributos.


_LEVELS = (1, 2, 3, 4, 5)  # Domínio ordinal documental.
_CONTINUOUS = tuple(GeneSpec(f"Nodule {name}", "continuous", None) for name in ("Diameter", "Surface Area", "Volume"))  # Não impõe limites artificiais.
_ORDINAL = tuple(GeneSpec(f"Nodule {name}", "ordinal", _LEVELS) for name in ("Subtlety", "Sphericity", "Margin", "Lobulation", "Spiculation", "Texture"))  # Preserva ordem declarada.
_NOMINAL = (GeneSpec("Nodule Internal Structure", "nominal", (1, 2, 3, 4)), GeneSpec("Nodule Calcification", "nominal", (1, 2, 3, 4, 5, 6)))  # Não atribui magnitude.
_SPECS = {name: RepresentationSpec(name, "0.1-candidate", genes) for name, genes in (("R-GEO", _CONTINUOUS), ("R-SEM", _ORDINAL + _NOMINAL), ("R-MIX", _CONTINUOUS + _ORDINAL + _NOMINAL))}  # Define recortes fixos.
_SEM9 = (_ORDINAL[0], *_NOMINAL, *_ORDINAL[1:], GeneSpec("Nodule Malignancy", "ordinal", _LEVELS))  # Usa a ordem semântica do CSV e inclui suspeita radiológica.
_SPECS["R-SEM9"] = RepresentationSpec("R-SEM9", "0.3-candidate", _SEM9)  # Novo recorte sem alterar as representações históricas.


def _canonical_spec(spec: RepresentationSpec) -> RepresentationSpec:  # Valida o descritor recebido.
    if type(spec) is not RepresentationSpec or type(spec.name) is not str or spec.name not in _SPECS:  # Rejeita recorte desconhecido.
        raise IntegrationError("INT-E002")  # Não imprime o descritor.
    expected = _SPECS[spec.name]  # Recupera contrato canônico.
    if type(spec.version) is not str or type(spec.genes) is not tuple or spec.version != expected.version or len(spec.genes) != len(expected.genes):  # Exige forma exata.
        raise IntegrationError("INT-E002")  # Não infere campos.
    for actual, wanted in zip(spec.genes, expected.genes, strict=True):  # Confere atributos em ordem.
        if type(actual) is not GeneSpec or type(actual.name) is not str or type(actual.nature) is not str or actual.name != wanted.name or actual.nature != wanted.nature:  # Recusa tipos e nomes alterados.
            raise IntegrationError("INT-E002")  # Não propaga valores.
        domain = actual.reference_domain  # Recupera domínio declarado.
        if wanted.reference_domain is None:  # Medidas não têm domínio documental discreto.
            if domain is not None:  # Impede limite inventado.
                raise IntegrationError("INT-E002")  # Recusa alteração.
        elif type(domain) is not tuple or any(type(code) is not int for code in domain) or domain != wanted.reference_domain:  # Rejeita coerção bool/int e mudança de ordem.
            raise IntegrationError("INT-E002")  # Preserva especificação.
    return expected  # Usa somente descritor conhecido.


def _number(value: Scalar, code: str = "INT-E004") -> float:  # Valida medida representável.
    try:  # Encapsula conversões e overflow.
        if type(value) not in (int, float) or not isfinite(value):  # Exclui bool e números não finitos.
            raise ValueError  # Interrompe sem divulgar valor.
        return float(value)  # Converte apenas para cálculo.
    except (ValueError, TypeError, OverflowError):  # Mantém erro controlado.
        raise IntegrationError(code) from None  # Não encadeia conteúdo externo.


def _inspect_row(row: Row, spec: RepresentationSpec) -> tuple[int, ...]:  # Valida estrutura e sinaliza domínios.
    if type(row) is not tuple or len(row) != len(spec.genes):  # Exige genótipo imutável de forma exata.
        raise IntegrationError("INT-E004")  # Não trunca nem completa.
    outside = []  # Acumula posições excepcionais.
    for index, (value, gene) in enumerate(zip(row, spec.genes, strict=True)):  # Preserva a ordem.
        if gene.nature == "continuous":  # Valida somente representabilidade.
            _number(value)  # Não altera o valor bruto.
        elif type(value) is not int:  # Exige inteiro discreto estrito.
            raise IntegrationError("INT-E004")  # Não converte categoria.
        elif value not in gene.reference_domain:  # Distingue domínio de tipo.
            outside.append(index)  # Preserva valor em inspeção.
    return tuple(outside)  # Entrega índices, não valores.


@dataclass(frozen=True, repr=False)  # Não exibe genótipos no repr.
class TrainingReference:  # Guarda projeção bruta imutável.
    spec: RepresentationSpec  # Mantém descrição ordenada.
    inspection_rows: tuple[Row, ...]  # Preserva inclusive exceções e duplicatas.

    def _exceptions(self) -> tuple[tuple[int, str], ...]:  # Revalida estrutura e domínio sem flag autoatribuída.
        spec = _canonical_spec(self.spec)  # Confere recorte.
        if type(self.inspection_rows) is not tuple or not self.inspection_rows:  # Não aceita conjunto vazio.
            raise IntegrationError("INT-E004")  # Não produz referência parcial.
        return tuple((index, spec.genes[axis].name) for index, row in enumerate(self.inspection_rows) for axis in _inspect_row(row, spec))  # Sinaliza exceções projetadas.

    @property  # Deriva prontidão apenas do domínio documental.
    def ready_for_artificial_use(self) -> bool:  # Não prova origem artificial ou autorização.
        return not self._exceptions()  # Bloqueia qualquer exceção projetada.

    def generator_rows(self) -> tuple[Row, ...]:  # Expõe matriz apenas no contrato artificial válido.
        if not self.ready_for_artificial_use:  # Interrompe quando há domínio não deliberado.
            raise IntegrationError("INT-E005")  # Não descarta observações.
        return self.inspection_rows  # Entrega tuplas independentes da origem.


@dataclass(frozen=True, repr=False)  # Protege hashes e localizadores na representação.
class ReferenceEvidence:  # Mantém vínculo separado do genótipo.
    partition: str  # Identifica somente treino.
    receipt_version: str  # Identifica formato da evidência.
    representation: str  # Vincula recorte.
    schema_sha256: str  # Vincula schema validado.
    snapshot_sha256: str  # Vincula origem integral sem recebê-la.
    manifest_sha256: str  # Vincula segregação.
    partition_sha256: str  # Vincula seleção.
    localizers: tuple[tuple[int, int], ...]  # Mapeia posição projetada à origem.
    warning_counts: tuple[tuple[str, int], ...]  # Copia contagens locais.
    diagnostics: tuple[Diagnostic, ...]  # Preserva ocorrências reconciliadas.
    projected_domain_exceptions: tuple[tuple[int, str], ...]  # Sinaliza exceções sem apagar registros.
    global_limitations: tuple[str, ...]  # Preserva lacunas.
    semantic_alignment_confirmed: bool = False  # Não comprova P002.
    geometry_units_confirmed: bool = False  # Não confirma unidade.
    independent_observations_assumed: bool = False  # Não presume independência.
    access_control_enforced: bool = False  # Não autentica nem autoriza.
    real_data_authorized: bool = False  # Não habilita dados reais.


def prepare_reference(view: PartitionView, receipt: PartitionReceipt, schema: dict, representation: dict, recorte: str) -> tuple[TrainingReference, ReferenceEvidence]:  # Projeta seleção já preparada.
    """Não materializa partições, não acessa arquivos e não comprova origem artificial."""  # Delimita responsabilidade.
    if type(view) is not PartitionView or type(view.partition) is not str or view.partition != "train" or type(receipt) is not PartitionReceipt:  # Rejeita antes de inspecionar registros.
        raise IntegrationError("INT-E001")  # Mantém escopo de treino.
    if type(recorte) is not str or recorte not in _SPECS:  # Não seleciona recorte automaticamente.
        raise IntegrationError("INT-E002")  # Não expõe entrada.
    try:  # Confere contratos declarativos e vínculo.
        validate_representation(representation, schema)  # Não promove representação definitiva.
    except (EDAError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):  # Mantém erros fixos.
        raise IntegrationError("INT-E002") from None  # Não propaga contexto.
    try:  # Valida somente seleção e recibo.
        validate_partition(view, receipt, schema)  # Não exige origem integral.
    except (SplitError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):  # Encapsula inconsistência.
        raise IntegrationError("INT-E003") from None  # Não reproduz conteúdo.
    spec = _SPECS[recorte]  # Recupera ordem fixa.
    rows = tuple(tuple(row[gene.name] for gene in spec.genes) for row in view.records)  # Copia escalares sem coerção.
    reference = TrainingReference(spec, rows)  # Não inclui metadados.
    exceptions = reference._exceptions()  # Confere estrutura e sinaliza domínio.
    evidence = ReferenceEvidence(view.partition, receipt.receipt_version, spec.name, receipt.schema_sha256, receipt.snapshot_sha256, receipt.manifest_sha256, receipt.partition_sha256, tuple((row["source_record_number"], row["annotation_index"]) for row in view.records), tuple(sorted(receipt.warning_counts.items())), tuple(receipt.diagnostics), exceptions, tuple(receipt.global_limitations))  # Copia vínculo protegido.
    return reference, evidence  # Mantém consumidores separados.


def _quantile(ordered: list[float], probability: float) -> float:  # Quantil linear tipo 7.
    index = (len(ordered) - 1) * probability  # Calcula posição fracionária.
    lower = int(index)  # Obtém posição inferior.
    upper = min(lower + 1, len(ordered) - 1)  # Respeita extremidade.
    fraction = index - lower  # Obtém interpolação.
    return _number(ordered[lower] * (1.0 - fraction) + ordered[upper] * fraction, "INT-E006")  # Evita diferença intermediária desnecessária.


@dataclass(frozen=True, repr=False)  # Protege parâmetros ajustados.
class ContinuousTransform:  # Define transformação candidata congelada.
    spec: RepresentationSpec  # Vincula dimensões e tipos.
    positions: tuple[int, ...]  # Seleciona apenas contínuos.
    centers: tuple[float, ...]  # Medianas de treino.
    widths: tuple[float, ...]  # IQRs positivos com fallback.
    zero_iqr: tuple[bool, ...]  # Registra degeneração.

    def _apply(self, row: Row, inverse: bool) -> Row:  # Compartilha validação e transformação.
        spec = _canonical_spec(self.spec)  # Confere recorte.
        if _inspect_row(row, spec):  # Não transforma domínio não deliberado.
            raise IntegrationError("INT-E005")  # Não altera categorias.
        expected = tuple(index for index, gene in enumerate(spec.genes) if gene.nature == "continuous")  # Deriva posições canônicas.
        if type(self.positions) is not tuple or any(type(index) is not int for index in self.positions) or self.positions != expected:  # Confere eixos.
            raise IntegrationError("INT-E006")  # Não aceita transformação em categorias.
        if any(type(values) is not tuple or len(values) != len(expected) for values in (self.centers, self.widths, self.zero_iqr)) or any(type(flag) is not bool for flag in self.zero_iqr):  # Exige parâmetros congelados compatíveis.
            raise IntegrationError("INT-E006")  # Não combina dimensões divergentes.
        result = list(row)  # Copia os valores.
        for axis, center, width, zero in zip(expected, self.centers, self.widths, self.zero_iqr, strict=True):  # Transforma apenas contínuos.
            c, w = _number(center, "INT-E006"), _number(width, "INT-E006")  # Confere finitude.
            if w <= 0 or (zero and w != 1.0):  # Preserva fallback explícito.
                raise IntegrationError("INT-E006")  # Não divide por zero.
            x = _number(row[axis], "INT-E006")  # Obtém medida representável.
            value = x * w + c if inverse else (x - c) / w  # Aplica parâmetros fixos.
            result[axis] = _number(value, "INT-E006")  # Rejeita overflow.
        return tuple(result)  # Preserva discretos exatamente.

    def transform(self, row: Row) -> Row:  # Aplica escala candidata.
        return self._apply(row, False)  # Não reajusta parâmetros.

    def inverse(self, row: Row) -> Row:  # Recupera escala original.
        return self._apply(row, True)  # Não converte discretos.


def fit_transform(reference: TrainingReference) -> ContinuousTransform:  # Ajusta apenas referência preparada de treino.
    """Ajuste artificial separado do motor, sem I/O ou autorização implícita."""  # Não comprova proveniência.
    if type(reference) is not TrainingReference:  # Recusa matriz ou partição integral.
        raise IntegrationError("INT-E001")  # Exige contrato de referência.
    rows = reference.generator_rows()  # Bloqueia exceções de domínio.
    spec = _canonical_spec(reference.spec)  # Confere dimensões.
    positions = tuple(index for index, gene in enumerate(spec.genes) if gene.nature == "continuous")  # Seleciona contínuos.
    centers, widths, zeros = [], [], []  # Acumula parâmetros.
    for axis in positions:  # Ajusta exclusivamente colunas de treino.
        ordered = sorted(_number(row[axis], "INT-E006") for row in rows)  # Copia e converte para cálculo.
        center = _quantile(ordered, .5)  # Mediana tipo 7.
        iqr = _number(_quantile(ordered, .75) - _quantile(ordered, .25), "INT-E006")  # Calcula IQR finito.
        if iqr < 0:  # Rejeita inconsistência numérica.
            raise IntegrationError("INT-E006")  # Não corrige escala.
        centers.append(center)  # Registra centro.
        widths.append(iqr if iqr else 1.0)  # Aplica fallback declarado.
        zeros.append(iqr == 0.0)  # Registra degeneração.
    fitted = ContinuousTransform(spec, positions, tuple(centers), tuple(widths), tuple(zeros))  # Congela parâmetros.
    for row in rows:  # Audita reversibilidade antes de retornar.
        recovered = fitted.inverse(fitted.transform(row))  # Aplica round-trip.
        if any(not isclose(row[axis], recovered[axis], rel_tol=1e-12, abs_tol=1e-12) for axis in positions):  # Exige tolerância aprovada.
            raise IntegrationError("INT-E006")  # Não entrega transformação incompatível.
    return fitted  # R-SEM resulta em identidade explícita.
