"""Agenda demonstrativa geométrica candidata, exclusivamente artificial até liberação específica."""  # Não autentica origem nem autoriza dados reais.

from dataclasses import dataclass  # Contratos explícitos e imutáveis.
from hashlib import sha256  # Sementes e ordenação determinísticas.
import json  # Codificação inequívoca de chaves.
from math import isfinite  # Recusa perturbação não finita.
from typing import Any  # Contratos heterogêneos e relatórios.

from . import demo_selection as selection, geo_integration as geo, integrated_validation as iv  # Reutiliza o motor e a seleção validados.
from .split import GROUP_BY, PartitionReceipt, PartitionView, SplitError, validate_partition  # Valida somente visões já fornecidas pela custódia.

METHODS = ("nsga2", "empirical", "independent_marginals", "gaussian", "gmm_diagonal")  # Agenda fechada GEO.
GENES = ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume")  # Ordem canônica a conferir com a representação.
ROLES = ("reference_train", "reference_test", "control_train", "control_test")  # Quatro grupos reais disjuntos por semente.
VERSION = "demo-geo-agenda-v0.1"  # Domínio das chaves determinísticas.
N, G = 32, 4  # Dimensões aprovadas da demonstração nominal.
ATTEMPTS = 1600  # Teto por população paramétrica, não garantia de emissão.


class DemoOrchestrationError(ValueError):  # Falha controlada sem interpolar entradas.
    """Erro fixo sem genes, identificadores ou caminhos."""  # Não representa autorização.


def _require(condition: bool, code: str) -> None:  # Fronteira de validação.
    if not condition:  # Não corrige nem substitui entradas.
        raise DemoOrchestrationError(code)  # Emite somente código fixo.


def _seed(value: int) -> bool:  # Exige inteiro sem coerção.
    return type(value) is int and 0 <= value < 2**64  # Recusa bool e valores fora do domínio.


def _hash(*parts: Any) -> bytes:  # Separa domínios, papéis e sementes.
    return sha256(json.dumps([VERSION, *parts], ensure_ascii=True, separators=(",", ":")).encode("ascii")).digest()  # Não registra chaves protegidas.


def derive_seed(base: int, purpose: str, method: str = "") -> int:  # Deriva fluxo de 64 bits explicitamente identificado.
    _require(_seed(base) and type(purpose) is str and type(method) is str, "DEM-O001")  # Valida parâmetros.
    return int.from_bytes(_hash("seed", base, purpose, method)[:8], "big")  # Sem RNG global.


@dataclass(frozen=True)  # Não contém dados ou parâmetros ajustados.
class DemoPlan:  # Agenda geométrica com valores explícitos, sem defaults científicos.
    selection: selection.DemoSelectionConfig  # Configuração confiável previamente deliberada, independente da evidência.
    seeds: tuple[int, int]  # Duas sementes principais distintas.
    k: int  # Vizinhos do objetivo de suporte.
    crossover: float  # Probabilidade de cruzamento.
    mutation: float  # Probabilidade por gene.
    sigma: float  # Desvio de mutação no espaço transformado.

    def __post_init__(self) -> None:  # Revalida inclusive objetos reconstituídos.
        _require(type(self.selection) is selection.DemoSelectionConfig, "DEM-O001")  # Exige contrato 04.1.
        self.selection.__post_init__()  # Confere limites da seleção.
        _require(type(self.seeds) is tuple and len(self.seeds) == 2 and all(_seed(s) for s in self.seeds) and self.seeds[0] != self.seeds[1], "DEM-O001")  # Sem sementes repetidas.
        try:  # Reusa validação dos operadores.
            geo.GeoConfig(N, G, self.seeds[0], self.k, self.crossover, self.mutation, self.sigma)  # Sem gerar indivíduos.
        except (geo.GeoError, ValueError, TypeError, OverflowError):  # Sanitiza falha prevista.
            raise DemoOrchestrationError("DEM-O001") from None  # Não divulga parâmetros inválidos.
        flows = [derive_seed(s, "roles") for s in self.seeds]  # Fluxos de seleção dos papéis.
        flows.extend(derive_seed(s, p, m) for s in self.seeds for m in METHODS for p in ("train", "test"))  # Fluxos de geração separados.
        _require(len(set(flows + [*self.seeds, self.selection.seed])) == len(flows) + 3, "DEM-O001")  # Recusa colisão ou reutilização de sementes explícitas.


@dataclass(frozen=True, repr=False)  # Não imprime registros ou identificadores.
class EvaluationRoles:  # Papéis preparados em memória, sob custódia.
    rows: tuple[tuple[tuple[float, float, float], ...], ...]  # Quatro conjuntos de genes na ordem ROLES.
    patients: tuple[frozenset[str], ...]  # Grupos integralmente reservados a cada papel.
    localizers: tuple[tuple[tuple[int, int], ...], ...]  # Proveniência das anotações efetivamente usadas.
    omitted: tuple[int, ...]  # Excedentes dos grupos reservados, não reutilizados em outro papel.


@dataclass(frozen=True, repr=False)  # Resultados protegidos, sem impressão automática.
class DemoCondition:  # Uma condição por semente e método.
    seed: int  # Semente principal.
    method: str  # Identidade do gerador.
    train_population: tuple  # População sintética para ajuste discriminativo.
    test_population: tuple  # População sintética para avaliação.
    train_result: Any  # Ledger ou resumo nativo integral em memória.
    test_result: Any  # Ledger ou resumo nativo integral em memória.
    quality: dict  # Métricas nativas completas.
    discrimination: dict  # Dois discriminadores.


@dataclass(frozen=True, repr=False)  # Não divulga resultados ou referências implicitamente.
class DemoResult:  # Entrega apenas após execução integral.
    plan: DemoPlan  # Configuração explícita.
    reference: tuple  # Genes da referência de ajuste, protegidos.
    selection_evidence: selection.DemoSelectionEvidence  # Vínculo derivado protegido.
    native_evidence: Any  # Vínculo canônico protegido.
    roles: tuple[EvaluationRoles, ...]  # Evidência de disjunção por semente.
    conditions: tuple[DemoCondition, ...]  # Dez comparações completas.
    controls: tuple[tuple[int, str, dict], ...]  # Quatro controles discriminativos.
    planned: dict[str, int]  # Limites superiores previstos.
    actual: dict[str, int]  # Contadores reconciliados, incluindo tetos de dominância.
    fit: dict  # Diagnósticos e tempos de ajuste, não pesos.


def preflight(plan: DemoPlan, m: int, budget: iv.IntegratedBudget) -> dict[str, int]:  # Não recebe dados nem executa motores.
    _require(type(plan) is DemoPlan and type(budget) is iv.IntegratedBudget and type(budget.per_call) is geo.GeoBudget, "DEM-O001")  # Exige contratos GEO.
    try:  # Revalida limites efetivos antes de qualquer cálculo oneroso.
        plan.__post_init__()  # Confere parâmetros e colisões.
        budget.__post_init__()  # Preserva tetos nativos e agregados.
        b = budget.per_call  # Recupera orçamento por chamada.
        _require(type(m) is int and plan.selection.minimum <= m <= min(plan.selection.maximum, b.reference) and plan.k <= m, "DEM-O002")  # Cardinalidade efetiva.
        _require(b.sampling_attempts == ATTEMPTS and 153 * m <= b.gmm_components_rows, "DEM-O002")  # Tentativas e ajuste GMM.
        p, f, d = iv.evolution_counts(m, N, G, b)  # Limites nativos por evolução.
        q, c = iv.quality_counts("R-GEO", m, N, N, b)  # Um relatório por condição.
        k, g, a = iv.discrimination_counts("R-GEO", N, N, b)  # Quatro classes por comparação.
        _require(c == 0, "DEM-O002")  # Nenhuma contingência tipada.
        planned = dict.fromkeys(dict(iv.TOTALS), 0)  # Inventário fechado, inclusive contadores nulos.
        planned.update(evolutions=4, proposals=4*p, fitness_distances=4*f, dominance_pairs_bound=4*d, populations=20, lines=20*N, attempts=8*ATTEMPTS+8*N, gmm_components_rows=153*m, quality_reports=10, quality_distances=10*q, discrimination_reports=14, knn_distances=14*k, gradient_terms=14*g, auc_pairs=14*a, preparations=1, fits=1)  # Agenda sem replay nem sensibilidade.
        iv.check_study_budget(budget, planned)  # Recusa qualquer excedente agregado.
        return planned  # Sem execução.
    except DemoOrchestrationError:  # Preserva categoria local.
        raise  # Não converte falha em sucesso.
    except (iv.IntegratedError, geo.GeoError, selection.DemoSelectionError, ValueError, TypeError, AttributeError, OverflowError):  # Sanitiza falhas previstas.
        raise DemoOrchestrationError("DEM-O002") from None  # Sem dados na mensagem.


def _allocate_roles(records: list[dict], seed: int, domain: geo.GeoDomain) -> EvaluationRoles:  # Opera somente sobre validação já conferida.
    groups: dict[str, list[dict]] = {}  # Agrupa registros por paciente sem consultar genes.
    for row in records:  # Preserva ordem original de anotações.
        groups.setdefault(row[GROUP_BY], []).append(row)  # Reserva grupos completos.
    ordered = sorted(groups, key=lambda patient: (_hash("patient", seed, patient), patient))  # Ordenação independente de atributos.
    cursor = 0  # Cada paciente pode pertencer a apenas um papel nesta semente.
    rows, patients, localizers, omitted = [], [], [], []  # Acumula quatro papéis.
    for _ in ROLES:  # Aloca sem saltar ou substituir grupos.
        selected, reserved = [], []  # Registros e grupos deste papel.
        while len(selected) < N and cursor < len(ordered):  # Reserva paciente inteiro até atingir N.
            patient = ordered[cursor]  # Obtém grupo seguinte.
            cursor += 1  # Não reutiliza grupo entre papéis.
            reserved.append(patient)  # Registra todo o grupo.
            selected.extend(groups[patient])  # Preserva multiplicidade.
        _require(len(selected) >= N, "DEM-O003")  # Falha integral se papel insuficiente.
        chosen = selected[:N]  # Excedente fica reservado, nunca migrado para outro papel.
        chosen.sort(key=lambda row: (row["source_record_number"], row["annotation_index"]))  # Restaura ordem original.
        projected = tuple(tuple(row[name] for name in GENES) for row in chosen)  # Exclui identificadores e metadados.
        _require(all(domain.contains(row) for row in projected), "DEM-O003")  # Recusa sem substituir registros.
        rows.append(projected)  # Genes somente.
        patients.append(frozenset(reserved))  # Grupos completos reservados.
        localizers.append(tuple((r["source_record_number"], r["annotation_index"]) for r in chosen))  # Evidência protegida.
        omitted.append(len(selected) - N)  # Documenta truncamento exclusivamente avaliativo.
    return EvaluationRoles(tuple(rows), tuple(patients), tuple(localizers), tuple(omitted))  # Sem I/O.


def _positive(rows: tuple, width: float) -> tuple:  # Perturbação tecnológica histórica explicitamente separada.
    shifted = tuple((r[0] + 8*width, *r[1:]) for r in rows)  # Pode exceder domínio, permitido apenas no controle positivo GEO.
    _require(all(isfinite(x) for row in shifted for x in row), "DEM-O003")  # Não entrega valores não finitos.
    return shifted  # Não constitui população de método gerativo.


def run_demo(parent: PartitionView, parent_receipt: PartitionReceipt, derived: PartitionView, receipt: PartitionReceipt, evidence: selection.DemoSelectionEvidence, validation: PartitionView, validation_receipt: PartitionReceipt, schema: dict, representation: dict, *, plan: DemoPlan, domain: geo.GeoDomain, budget: iv.IntegratedBudget) -> DemoResult:  # Entrada explícita em memória; sem leitor de CSV ou holdout.
    """Orquestra somente a agenda artificial autorizada; origem confiável e autorização são externas."""  # Tipos e hashes não comprovam origem artificial.
    _require(type(plan) is DemoPlan and type(domain) is geo.GeoDomain and type(evidence) is selection.DemoSelectionEvidence, "DEM-O001")  # Recusa configuração informal.
    _require(all(type(v) is PartitionView for v in (parent, derived, validation)) and all(type(r) is PartitionReceipt for r in (parent_receipt, receipt, validation_receipt)), "DEM-O003")  # Sem origem integral.
    _require((parent.partition, derived.partition, validation.partition, parent_receipt.partition, receipt.partition, validation_receipt.partition) == ("train", "train", "validation", "train", "train", "validation"), "DEM-O003")  # Recusa sentinela holdout antes de inspecionar registros.
    try:  # Sanitiza falhas previsíveis, sem retry ou persistência parcial.
        plan.__post_init__()  # Confere contrato confiável.
        domain.__post_init__()  # Valida domínio explicitamente fornecido.
        _require(type(evidence.config) is selection.DemoSelectionConfig and evidence.config == plan.selection, "DEM-O003")  # Não confia apenas na configuração autoatribuída da evidência.
        _require(type(derived.records) is list, "DEM-O003")  # Cardinalidade real, não contador autodeclarado.
        planned = preflight(plan, len(derived.records), budget)  # Antes de seleção ou motor oneroso.
        selection.validate_demo_reference(parent, parent_receipt, schema, derived, receipt, evidence)  # Reaudita derivação e tipos estritos.
        validate_partition(validation, validation_receipt, schema)  # Reaudita referência externa confiável.
        _require((parent.snapshot_sha256, parent.schema_sha256, parent.manifest_sha256) == (validation.snapshot_sha256, validation.schema_sha256, validation.manifest_sha256), "DEM-O003")  # Mesma origem e split.
        _require(not ({r[GROUP_BY] for r in parent.records} & {r[GROUP_BY] for r in validation.records}), "DEM-O003")  # Disjunção com TODO treino, não apenas subconjunto.
        _require(not ({r["source_record_number"] for r in parent.records} & {r["source_record_number"] for r in validation.records}), "DEM-O003")  # Também disjunção de registros lógicos.
        roles = tuple(_allocate_roles(validation.records, derive_seed(s, "roles"), domain) for s in plan.seeds)  # Prepara todos os papéis antes de motores.
        context, native_evidence = iv.prepare_integrated(derived, receipt, schema, representation, recorte="R-GEO", domain=domain, budget=budget)  # Único ajuste de escala.
        _require(tuple(g.name for g in context.native.reference.spec.genes) == GENES and native_evidence.partition_sha256 == evidence.derived_partition_sha256, "DEM-O004")  # Confere ordem e vínculo.
        positives = tuple((_positive(r.rows[2], context.native.transform.widths[0]), _positive(r.rows[3], context.native.transform.widths[0])) for r in roles)  # Prepara controles antes de baselines e evolução.
        models = iv.fit_integrated(context, budget=budget)  # Ajuste compartilhado.
        fit = iv.fit_summary(context, models)  # Agregados nativos.
        actual = dict.fromkeys(planned, 0)  # Inventário fechado.
        actual.update(preparations=1, fits=1, gmm_components_rows=fit["gmm_components_rows"])  # Contadores de ajuste.
        conditions, controls = [], []  # Resultados protegidos.
        for base, role, positive in zip(plan.seeds, roles, positives, strict=True):  # Mesmas referências para todos os métodos por semente.
            rt, re, nt, ne = role.rows  # Quatro objetos e grupos distintos.
            for j, method in enumerate(METHODS):  # Ordem fixa, sem escolher por desempenho.
                model = None if j == 0 else models[j-1]  # Vincula modelo ao contexto.
                outputs = []  # Duas populações independentes em RNG, condicionadas à mesma referência.
                for purpose in ("train", "test"):  # Papéis separados.
                    config = geo.GeoConfig(N, G, derive_seed(base, purpose, method), plan.k, plan.crossover, plan.mutation, plan.sigma)  # Sem config_for artificial fixa.
                    population, result = iv.generate_integrated(context, method, config=config, model=model, budget=budget)  # População integral.
                    outputs.append((population, result))  # Sem nova execução para gráficos.
                    actual["populations"] += 1  # Conta emissão completa.
                    actual["lines"] += len(population)  # Conta linhas emitidas.
                    if j == 0:  # Evolução.
                        actual["evolutions"] += 1  # Uma execução, não uma geração.
                        actual["proposals"] += len(result.proposals)  # Ledger integral.
                        actual["fitness_distances"] += result.fitness_distances  # Distâncias efetivas.
                        actual["dominance_pairs_bound"] += result.dominance_pairs_bound  # Teto, não medição.
                    else:  # Baseline.
                        actual["attempts"] += result.attempts  # Inclui rejeições paramétricas.
                (pt, tr), (pe, te) = outputs  # Separa papéis sintéticos.
                quality = iv.describe_integrated(context, pe, comparison=re, budget=budget)  # Uma qualidade por condição, treino e validação separados.
                discrimination = iv.evaluate_integrated(context, rt, pt, re, pe, control=None, budget=budget)  # Pós-geração sem feedback.
                actual["quality_reports"] += 1  # Conta relatório completo.
                actual["quality_distances"] += quality["quality_distances"]  # Contador nativo.
                _count_discrimination(actual, discrimination)  # Reconcilia recursos de ambos os avaliadores.
                conditions.append(DemoCondition(base, method, pt, pe, tr, te, quality, discrimination))  # Guarda sem selecionar subconjuntos favoráveis.
            for name, a, b in (("negative", nt, ne), ("positive", *positive)):  # Controles, sem gerar populações extras.
                report = iv.evaluate_integrated(context, rt, a, re, b, control=name, budget=budget)  # Mesmos avaliadores.
                _count_discrimination(actual, report)  # Inclui custo dos controles.
                controls.append((base, name, report))  # Mantém resultados inclusive desfavoráveis.
        variable = {"attempts", "fitness_distances"}  # Rejeições podem reduzir fitness ou elevar tentativas até o limite.
        _require(all(0 <= actual[k] <= planned[k] if k in variable else actual[k] == planned[k] for k in planned), "DEM-O004")  # Reconciliação integral da agenda.
        iv.check_study_budget(budget, actual)  # Confirma tetos finais.
        return DemoResult(plan, context.native.reference.generator_rows(), evidence, native_evidence, roles, tuple(conditions), tuple(controls), planned, actual, fit)  # Somente sucesso completo, em memória.
    except DemoOrchestrationError:  # Preserva falhas locais.
        raise  # Não tenta nova configuração.
    except (selection.DemoSelectionError, SplitError, iv.IntegratedError, geo.GeoError, ValueError, TypeError, KeyError, AttributeError, ArithmeticError, RecursionError):  # Falhas previstas, sem valores ou traceback encadeado.
        raise DemoOrchestrationError("DEM-O004") from None  # Não declara execução bem-sucedida.


def _count_discrimination(actual: dict[str, int], report: dict) -> None:  # Contabiliza uma chamada com dois classificadores.
    actual["discrimination_reports"] += 1  # Não duplica a chamada por avaliador.
    actual["knn_distances"] += report["knn_distances"]  # Distâncias kNN.
    actual["gradient_terms"] += report["gradient_terms"]  # Termos logísticos previstos pelo algoritmo.
    actual["auc_pairs"] += report["auc_pairs_per_evaluator"]  # Convenção canônica: pares por avaliador, não soma dos dois.
