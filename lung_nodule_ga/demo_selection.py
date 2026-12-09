"""Seleção demonstrativa candidata; validação exclusivamente artificial neste escopo."""  # Não concede autorização de uso real.

from collections import Counter  # Conta anotações por paciente.
from copy import deepcopy  # Separa os contêineres da origem.
from dataclasses import dataclass, replace  # Define configuração e evidência imutáveis.
from hashlib import sha256  # Ordena grupos de maneira determinística.
import json  # Codifica a chave de ordenação sem ambiguidades.
from typing import Any  # Representa o schema heterogêneo.

from .split import (  # Reutiliza o contrato de seleção existente, sem editar B7.
    GROUP_BY,  # Preserva o agrupador canônico.
    PartitionReceipt,  # Mantém compatibilidade com a fachada existente.
    PartitionView,  # Restringe a entrada a uma visão de partição.
    SplitError,  # Encapsula falhas canônicas.
    _diagnostic_counts,  # Reutiliza a contagem canônica de ocorrências.
    _partition_digest,  # Reutiliza a serialização tipada e ordenada.
    _same,  # Compara estruturas com tipos estritos.
    validate_partition,  # Valida a seleção e o recibo nativos.
)  # Dependências internas deliberadas da mesma baseline.

STRATEGY = "demo-patient-prefix-sha256-v0.1"  # Identifica a regra candidata.
MAX_REFERENCE = 607  # Limite analítico da agenda nominal, não teto geral do motor.
MIN_REFERENCE = 6  # Mínimo tecnológico nativo, não critério de suficiência científica.


class DemoSelectionError(ValueError):  # Expõe somente código fixo.
    """Falha controlada, sem valores, caminhos ou identificadores."""  # Não propaga conteúdo protegido.


@dataclass(frozen=True)  # Impede alteração acidental da configuração.
class DemoSelectionConfig:  # Exige parâmetros explícitos.
    seed: int  # Semente exclusiva da seleção.
    target: int  # Cardinalidade-alvo, não quantidade obrigatória.
    maximum: int  # Teto da seleção.
    minimum: int = MIN_REFERENCE  # Piso exclusivamente tecnológico.

    def __post_init__(self) -> None:  # Valida sem coerção.
        values = (self.seed, self.target, self.maximum, self.minimum)  # Reúne parâmetros.
        if any(type(value) is not int for value in values):  # Exclui bool e float.
            raise DemoSelectionError("DEM-S001")  # Recusa configuração inválida.
        if not (0 <= self.seed < 2**64 and MIN_REFERENCE <= self.minimum <= self.target <= self.maximum <= MAX_REFERENCE):  # Confere intervalos.
            raise DemoSelectionError("DEM-S001")  # Não corrige parâmetros.


@dataclass(frozen=True, repr=False)  # Não expõe vínculos protegidos no repr.
class DemoSelectionEvidence:  # Complementa, sem substituir, o recibo nativo.
    strategy: str  # Identifica a regra de seleção.
    config: DemoSelectionConfig  # Registra os parâmetros pré-especificados.
    parent_partition_sha256: str  # Vincula a seleção de origem sob custódia.
    derived_partition_sha256: str  # Vincula o conteúdo efetivamente selecionado.
    parent_sample_count: int  # Denominador de origem.
    parent_patient_count: int  # Denominador agrupado de origem.
    sample_count: int  # Cardinalidade efetiva.
    patient_count: int  # Número de grupos preservados.
    source_record_count: int  # Número de registros lógicos preservados.
    real_data_authorized: bool = False  # Não declara autorização real.
    access_control_enforced: bool = False  # Não declara ACL ou autenticação.


def _patient_order(patient: str, seed: int) -> tuple[bytes, str]:  # Ordena IDs opacos sem normalização.
    encoded = json.dumps([STRATEGY, seed, patient], ensure_ascii=True, separators=(",", ":")).encode("ascii")  # Delimita campos.
    return sha256(encoded).digest(), patient  # Desempata eventual colisão deterministicamente.


def _choose_patients(counts: Counter[str], config: DemoSelectionConfig) -> frozenset[str]:  # Escolhe o prefixo admissível mais próximo.
    ordered = sorted(counts, key=lambda patient: _patient_order(patient, config.seed))  # Não consulta atributos clínicos.
    total, best_size, best_rank = 0, None, None  # Mantém apenas os contadores necessários.
    for rank, patient in enumerate(ordered, 1):  # Percorre grupos completos em ordem fixa.
        total += counts[patient]  # Preserva todas as anotações do paciente.
        if total > config.maximum:  # Prefixos posteriores também excederiam o teto.
            break  # Não pula pacientes nem troca a semente.
        if total < config.minimum:  # Exige o piso tecnológico.
            continue  # Examina o próximo prefixo.
        if best_size is None or (abs(total - config.target), total) < (abs(best_size - config.target), best_size):  # Empates favorecem menos amostras.
            best_size, best_rank = total, rank  # Guarda a melhor cardinalidade admissível.
    if best_rank is None:  # Não existe prefixo admissível.
        raise DemoSelectionError("DEM-S003")  # Falha sem saída parcial.
    return frozenset(ordered[:best_rank])  # Retorna somente IDs internos de seleção.


def prepare_demo_reference(  # Prepara uma referência derivada, sem I/O.
    parent: PartitionView,  # Recebe visão de treino previamente emitida pela custódia.
    parent_receipt: PartitionReceipt,  # Recebe recibo original confiável.
    schema: dict[str, Any],  # Recebe contrato estrutural existente.
    config: DemoSelectionConfig,  # Recebe regra explícita.
) -> tuple[PartitionView, PartitionReceipt, DemoSelectionEvidence]:  # Devolve visão, recibo e evidência separadamente.
    """Seleciona grupos inteiros; a custódia deve atestar que a visão é a partição original."""  # Hashes não autenticam origem nem autorização.
    if type(config) is not DemoSelectionConfig:  # Recusa configurações alternativas.
        raise DemoSelectionError("DEM-S001")  # Não avalia dados.
    config.__post_init__()  # Revalida inclusive objetos reconstituídos.
    if type(parent) is not PartitionView or type(parent_receipt) is not PartitionReceipt or parent.partition != "train" or parent_receipt.partition != "train":  # Recusa papéis não permitidos antes de inspecionar registros.
        raise DemoSelectionError("DEM-S002")  # Não materializa partições externas.
    try:  # Encapsula falhas previstas de contrato.
        validate_partition(parent, parent_receipt, schema)  # Confere o vínculo original antes da seleção.
        counts = Counter(row[GROUP_BY] for row in parent.records)  # Conta grupos sem consultar genes.
        chosen = _choose_patients(counts, config)  # Aplica regra determinística.
        records = [deepcopy(row) for row in parent.records if row[GROUP_BY] in chosen]  # Preserva ordem, tipos e multiplicidades.
        sources = {row["source_record_number"] for row in records}  # Obtém localizadores dos registros selecionados.
        diagnostics = deepcopy(tuple(item for item in parent_receipt.diagnostics if item.record_number in sources))  # Preserva diagnósticos reconciliados dos grupos inteiros.
        derived = replace(parent, records=records)  # Mantém schema, snapshot, manifesto e flags.
        receipt = replace(  # Emite recibo compatível sem reutilizar conteúdo do anterior.
            parent_receipt,  # Mantém metadados do contrato nativo.
            partition_sha256=_partition_digest(records),  # Vincula o novo conteúdo.
            sample_count=len(records),  # Registra a cardinalidade efetiva.
            source_record_count=len(sources),  # Conta registros lógicos.
            patient_count=len(chosen),  # Conta grupos.
            warning_counts=_diagnostic_counts(diagnostics),  # Reconcilia ocorrências locais.
            diagnostics=diagnostics,  # Preserva as ocorrências selecionadas.
        )  # Encerra recibo derivado.
        validate_partition(derived, receipt, schema)  # Confere compatibilidade com o contrato nativo.
        evidence = DemoSelectionEvidence(  # Mantém a prova de derivação separada dos genes.
            STRATEGY, config, parent_receipt.partition_sha256, receipt.partition_sha256,  # Vincula regra, origem e destino.
            parent_receipt.sample_count, parent_receipt.patient_count,  # Registra denominadores originais.
            receipt.sample_count, receipt.patient_count, receipt.source_record_count,  # Registra cardinalidades derivadas.
        )  # Não inclui IDs individuais ou autorização real.
        return derived, receipt, evidence  # Entrega apenas após validação integral.
    except DemoSelectionError:  # Preserva código fixo da regra.
        raise  # Não converte inviabilidade em sucesso.
    except (SplitError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):  # Captura apenas falhas previstas.
        raise DemoSelectionError("DEM-S002") from None  # Não propaga o conteúdo da entrada.


def validate_demo_reference(  # Reaudita a derivação antes de entregar ao consumidor.
    parent: PartitionView,  # Recebe a visão original sob custódia.
    parent_receipt: PartitionReceipt,  # Recebe o recibo original confiável.
    schema: dict[str, Any],  # Recebe o contrato estrutural.
    derived: PartitionView,  # Recebe a seleção candidata.
    receipt: PartitionReceipt,  # Recebe o recibo compatível com o motor.
    evidence: DemoSelectionEvidence,  # Recebe o vínculo de derivação.
) -> None:  # Não devolve dados nem produz efeitos externos.
    """Confere a seleção determinística contra a origem; não autentica a custódia."""  # Delimita a garantia.
    if type(evidence) is not DemoSelectionEvidence or type(derived) is not PartitionView or type(receipt) is not PartitionReceipt or derived.partition != "train" or receipt.partition != "train":  # Rejeita papéis antes de examinar registros.
        raise DemoSelectionError("DEM-S004")  # Não aceita equivalências informais.
    try:  # Protege a comparação de evidências.
        expected = prepare_demo_reference(parent, parent_receipt, schema, evidence.config)  # Recalcula a regra sobre a origem validada.
        if not _same((derived, receipt, evidence), expected):  # Compara conteúdo, ordem, tipos e todos os vínculos.
            raise DemoSelectionError("DEM-S004")  # Rejeita alterações mesmo com recibo nativo recalculado.
        validate_partition(derived, receipt, schema)  # Confirma o contrato de consumo.
    except DemoSelectionError:  # Preserva o código sanitizado.
        raise  # Não encadeia uma exceção externa.
    except (SplitError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):  # Captura falhas previsíveis.
        raise DemoSelectionError("DEM-S004") from None  # Não divulga dados.
