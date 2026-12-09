"""Evaluate the artificial pilot in memory on the frozen R-GEO scale."""

from collections import Counter  # Reconcile allocation, duplicates and genealogy.
from dataclasses import dataclass  # Keep the in-memory evidence grouped by responsibility.
from hashlib import sha256  # Separate evaluation seeds from the generator codec.
import json  # Encode the versioned seed and ordering payloads.
from math import dist, isfinite  # Use robust-space Euclidean distances.
from random import Random  # Isolate C-E from all generative randomness.
from statistics import mean, median  # Summarize distributions and paired seeds.
from time import perf_counter  # Measure evaluation independently from generation.

from .artificial import energy, spearman  # Reuse the historical energy and rank conventions.
from .artificial_fidelity import discrimination_metrics  # Reuse BA and tie-aware AUC.
from .artificial_niches import _sigmoid  # Reuse the stable historical sigmoid.
from .artificial_pairing import _inverse, _shuffle  # Reuse the reversible Fisher–Yates precedent.
from .evolution import quantile  # Use the historical type-7 interpolation.
from .geo_evaluation import _features, _knn, _quality  # Preserve the historical feature order, voting and quality measures.
from .integration import Row  # Retain the native R-GEO row contract.
from .pilot_generation import FlowResult, PilotGenerationError, PilotGenerationResult, ProposalTrace, _check_geometry  # Read native generation evidence without invoking generation.
from .pilot_geometry import PilotGeometryContext, PilotGeometryError  # Consume the already frozen geometry.
from .pilot_input import ARTIFICIAL_PROTOCOL_ID, CONTRACT_VERSION, PreparedPilotInput  # Restrict ingress to the artificial preparation.
from .pilot_observation import FlowObservation, PilotObservationError, reconcile_observations  # Reuse the complete flow/seed/budget reconciliation.
from .pilot_plan import GENES, PROTECTED_INPUT_PROTOCOL, FlowKey, GeometryBinding, PilotAgenda, sha256_prefix_seed  # Share the planned axes and structural identities.
from .split import GROUP_BY, SplitError, _digest, _same, validate_partition  # Verify native B8 evidence without an external resolver.

VERSION = "lung-nodule-ga-pilot-evaluation-v1"  # Version role order, C-E and the evaluation policy.
ROLE_NAMES = ("V1", "V2", "V3", "V4")  # Assign successive whole-patient prefixes.
ROLE_MIN = 64
ROLE_POLICY = "whole-patient-prefix-eligible-max-v1"
CE_SEEDS = tuple(range(601, 611))  # Fix every allowed C-E scenario before observing outcomes.
K, STEPS, RATE, L2, THRESHOLD = 5, 400, 0.03, 0.01, 0.5  # Freeze the evaluator settings.
PAIRS = ((0, 1), (0, 2), (1, 2))  # Preserve the historical association order.
Rows = tuple[Row, ...]  # Keep complete populations and multiplicities.
Localizer = tuple[int, int]  # Link each annotation to its native position.


class PilotEvaluationError(ValueError):  # Report fixed diagnostics without records or values.
    """Refuse incompatible artificial evidence or invalid evaluation work."""


def _require(condition: bool, code: str) -> None:  # Fail closed at each boundary.
    if not condition:  # Keep the diagnostic independent of input values.
        raise PilotEvaluationError(code)


@dataclass(frozen=True, slots=True, repr=False)  # Keep patient and row evidence out of ordinary representations.
class Role:
    """Hold the complete observations allocated to one evaluation role."""

    name: str  # Bind the position to the scientific role.
    patients: tuple[str, ...]  # Retain the deterministic whole-group selection order.
    localizers: tuple[Localizer, ...]  # Retain annotation order at projection.
    rows: Rows  # Preserve raw coordinates without emission filtering.
    robust: Rows  # Freeze the corresponding observations under R's scale.


@dataclass(frozen=True, slots=True, repr=False)  # Keep allocation evidence in memory.
class Allocation:
    """Bind one shared assignment of the four roles to validation and a main seed."""

    main_seed: int  # Use the same seed label as all five methods.
    validation_sha256: str  # Anchor the native validation contents.
    geometry_sha256: str  # Identify the scale used for the robust projections.
    sha256: str  # Identify the versioned allocation and native positions.
    roles: tuple[Role, ...]  # Preserve V1–V4 in order.
    unused_patients: int  # Count groups outside the four allocated prefixes.
    unused_annotations: int  # Keep their annotation count distinct.


@dataclass(frozen=True, slots=True, repr=False)  # Keep scores and labels available without automatic disclosure.
class ClassifierEvidence:
    """Make every discriminative metric recalculable from test observations."""

    name: str  # Identify the evaluator.
    settings: tuple[tuple[str, int | float], ...]  # Freeze the effective configuration with the result.
    coefficients: tuple[float, ...] | None  # Retain the ten fitted logistic coefficients when applicable.
    scores: tuple[float, ...]  # Keep one score per test annotation.
    labels: tuple[int, ...]  # Record negative followed by positive labels.
    predictions: tuple[int, ...]  # Apply the inclusive positive threshold.
    confusion: tuple[tuple[int, int], tuple[int, int]]  # Rows are true labels, columns are predictions.
    balanced_accuracy: float  # Retain both diagnostic quantities without folding them.
    roc_auc: float  # Give half credit to tied positive–negative scores.
    gap_ba: float  # Take the absolute deviation from chance.
    gap_auc: float  # Take the absolute deviation from chance.
    diagnostic_met: bool | None  # Record heuristic control outcomes only on controls.


@dataclass(frozen=True, slots=True, repr=False)  # Retain every evaluated or incomplete condition separately.
class Condition:
    """Link a method or control to its allocation and realized evaluation work."""

    name: str  # Use a method ID, negative control or positive control.
    main_seed: int  # Preserve the paired design block.
    allocation_sha256: str  # Identify the exact evaluation allocation.
    generation: tuple[FlowObservation, ...]  # Preserve both purpose-specific bindings and statuses for a method.
    status: str  # Distinguish evaluated from unavailable conditions.
    fit_sizes: tuple[int, int] | None  # Record actual negative and positive fit denominators.
    test_sizes: tuple[int, int] | None  # Record actual negative and positive test denominators.
    evaluators: tuple[ClassifierEvidence, ...]  # Preserve both reports in fixed order.
    work: dict[str, int]  # Separate distances, optimization work and metrics.
    seconds: float | None  # Measure completed evaluation only.


@dataclass(frozen=True, slots=True, repr=False)  # Keep record maps in memory without publishing linkable identifiers.
class RecordPermutation:
    """Map destination annotation indices to origin indices within a logical record."""

    source_record: int  # Bind the map to the native logical record.
    patient: str  # Preserve the patient's group.
    localizers: tuple[Localizer, ...]  # Bind every position without renumbering it.
    area: tuple[int, ...]  # Retain the area permutation independently.
    volume: tuple[int, ...]  # Retain the volume permutation independently.


@dataclass(frozen=True, slots=True, repr=False)  # Preserve unrounded C-E outcomes and their maps.
class CEScenario:
    """Describe one alternative to the positional reference."""

    main_seed: int  # Identify the prescribed C-E seed label.
    effective_seed: int  # Retain the independent versioned derivation.
    payload: bytes  # Make the seed derivation reproducible.
    maps: tuple[RecordPermutation, ...]  # Permit direct replay and inversion.
    energy_v: float  # Compare both complete references on the frozen scale.
    spearman: tuple[dict, ...]  # Keep the three coefficients, differences and any undefined reason.
    changed_rows: int  # Count changed triplets while preserving cardinality.
    distance_evaluations: int  # Count historical energy's cross and within comparisons.


@dataclass(frozen=True, slots=True, repr=False)  # Prevent accidental printing of in-memory evidence.
class PilotEvaluationResult:
    """Return separate populations, quality, discriminators and C-E evidence."""

    reference_sha256: str  # Anchor the restricted positional reference.
    geometry_sha256: str  # Anchor the frozen normalization and domains.
    configuration_sha256: str  # Anchor all approved generation declarations.
    agenda_sha256: str  # Anchor the exact generator flows and seeds.
    allocations: tuple[Allocation, ...]  # Keep the complete validation evidence per main seed.
    reuse: tuple[tuple[int, int, int], ...]  # Count shared allocated patients for each seed pair.
    quality: tuple[dict, ...]  # Report every available complete test population.
    conditions: tuple[Condition, ...]  # Include the two controls and all method conditions per seed.
    ce: tuple[CEScenario, ...]  # Keep all ten alternatives and reversible maps.
    paired_summary: dict  # Describe seed-level outcomes, paired to M01 when available.
    work: dict[str, int]  # Keep heterogeneous evaluation units separate.
    seconds: float  # Measure the evaluation intervention apart from generation.
    work_limits: dict[str, int]


def _payload(*fields: int | str) -> bytes:  # Define the evaluation's separate canonical ASCII encoding.
    return json.dumps((VERSION, *fields), ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def _localizer(row: dict) -> Localizer:  # Preserve the original annotation positions.
    return row["source_record_number"], row["annotation_index"]


def _raw(records: list[dict]) -> Rows:  # Project only the approved geometric axes in native order.
    return tuple(tuple(row[gene] for gene in GENES) for row in records)


def _patient_key(seed: int, patient: str) -> tuple[bytes, str]:  # Adapt the historical digest-and-ID ordering.
    return sha256(_payload("patient", seed, patient)).digest(), patient


def _role_ceiling(eligible_sizes) -> int:
    return ROLE_MIN - 1 + max(eligible_sizes, default=0)


def _allocate(records: list[dict], geometry: PilotGeometryContext, seed: int, validation_sha256: str) -> Allocation:  # Assign a single shared ordered set of four disjoint roles.
    groups: dict[str, list[dict]] = {}  # Gather complete patient groups before selecting.
    for row in records:  # Preserve annotations independently of attribute values.
        groups.setdefault(row[GROUP_BY], []).append(row)
    ordered = sorted(groups, key=lambda patient: _patient_key(seed, patient))  # Use the digest then exact ID as tie-break.
    cursor = 0  # Consume each group at most once.
    roles = []  # Hold every complete prefix.
    for name in ROLE_NAMES:  # Keep the protocol's V1–V4 order.
        start = cursor  # Identify the current role's contiguous group prefix.
        ceiling = _role_ceiling(len(groups[patient]) for patient in ordered[start:])
        chosen: list[dict] = []  # Accumulate all annotations, including the last group's excess.
        while len(chosen) < ROLE_MIN and cursor < len(ordered):  # Stop at the first prefix reaching the target.
            chosen.extend(groups[ordered[cursor]])
            cursor += 1  # Advance with no skipping or reseeding.
        _require(ROLE_MIN <= len(chosen) <= ceiling, "EVAL-ROLE-SIZE")
        chosen.sort(key=_localizer)  # Restore canonical annotation order without altering membership.
        raw = _raw(chosen)
        roles.append(Role(name, tuple(ordered[start:cursor]), tuple(map(_localizer, chosen)), raw, tuple(map(geometry.to_robust, raw))))
    identity = _digest((VERSION, "allocation", validation_sha256, geometry.geometry_sha256, seed, tuple((r.name, r.patients, r.localizers) for r in roles)))  # Bind the chosen groups and ordered rows.
    return Allocation(seed, validation_sha256, geometry.geometry_sha256, identity, tuple(roles), len(ordered) - cursor, len(records) - sum(len(r.rows) for r in roles))


def _evaluation_limits(role_sizes, reference_size: int, population_size: int, method_count: int) -> dict[str, int]:
    limits = Counter()
    for v1, v2, v3, v4 in role_sizes:
        methods = [((v1, population_size), (v2, population_size))] * method_count
        controls = [((v1, v3), (v2, v4))] * 2
        for fit, test in methods + controls:
            limits.update(knn_distances=sum(fit) * sum(test), gradient_terms=STEPS * 10 * sum(fit),
                          auc_pairs=2 * test[0] * test[1], test_scores=2 * sum(test))
        limits["quality_distances"] += method_count * ((reference_size + population_size) ** 2
            + (v2 + population_size) ** 2 + population_size * (population_size - 1) // 2)
    return dict(limits)


def _input_records(prepared: PreparedPilotInput, geometry: PilotGeometryContext, agenda: PilotAgenda, *,
                   protected: bool = False) -> tuple[list[dict], list[dict], str]:  # Reconcile both authorized views and the frozen geometry.
    _require(type(prepared) is PreparedPilotInput and type(geometry) is PilotGeometryContext and type(agenda) is PilotAgenda, "EVAL-INPUT")
    protocol, origin = (PROTECTED_INPUT_PROTOCOL, "real") if protected else (ARTIFICIAL_PROTOCOL_ID, "artificial")
    _require(prepared.contract_version == CONTRACT_VERSION and prepared.protocol_id == geometry.protocol_id == protocol and prepared.source_id == geometry.source_id, "EVAL-INPUT")
    reference, reference_receipt = prepared.reference, prepared.reference_receipt  # Consume only the restricted training view.
    validation, valid_receipt = prepared.validation, prepared.validation_receipt  # Consume only the prepared validation view.
    _require(reference.partition == reference_receipt.partition == "train" and validation.partition == valid_receipt.partition == "validation", "EVAL-INPUT")
    binding = GeometryBinding(geometry.contract_version, geometry.protocol_id, origin, geometry.source_id, geometry.reference_partition_sha256, geometry.geometry_sha256, GENES, len(geometry.reference_raw))
    _require(_same(binding, agenda.geometry), "EVAL-BINDING")
    _require(_same((valid_receipt.schema_sha256, valid_receipt.snapshot_sha256, valid_receipt.manifest_sha256), (reference_receipt.schema_sha256, reference_receipt.snapshot_sha256, reference_receipt.manifest_sha256)), "EVAL-BINDING")
    schema = prepared.schema  # Use the same defensive schema snapshot for both checks.
    try:  # Validate native evidence and the actual restricted geometry without a fit.
        validate_partition(reference, reference_receipt, schema)
        validate_partition(validation, valid_receipt, schema)
        _check_geometry(prepared, geometry, binding.reference_partition_sha256)
    except (SplitError, PilotGenerationError):
        raise PilotEvaluationError("EVAL-BINDING") from None
    _require(_same(_raw(reference.records), geometry.reference_raw) and _same(tuple(map(_localizer, reference.records)), geometry.localizers), "EVAL-BINDING")
    _require(not ({r[GROUP_BY] for r in reference.records} & {r[GROUP_BY] for r in validation.records}), "EVAL-OVERLAP")
    _require(not ({r["source_record_number"] for r in reference.records} & {r["source_record_number"] for r in validation.records}), "EVAL-OVERLAP")
    _require(prepared.segregation_evidence.patient_overlap_count == prepared.segregation_evidence.source_record_overlap_count == 0, "EVAL-OVERLAP")
    return reference.records, validation.records, valid_receipt.partition_sha256


def _bind_flows(agenda: PilotAgenda, geometry: PilotGeometryContext, generated: PilotGenerationResult) -> dict[FlowKey, FlowResult]:  # Reconcile released populations before evaluating any of them.
    _require(type(generated) is PilotGenerationResult, "EVAL-FLOWS")
    flows = tuple(item.observation for item in generated.flows)  # Reconcile observations from the supplied output.
    fits = tuple(item.observation for item in generated.shared_fits)  # Include shared fit readiness and identities.
    try:
        observed = reconcile_observations(agenda, flows, fits)
    except PilotObservationError:
        raise PilotEvaluationError("EVAL-FLOWS") from None
    _require(_same(observed, generated.observations) and observed.unreported_flows == 0 and len(fits) == len(agenda.shared_fits), "EVAL-FLOWS")
    for flow in generated.flows:  # Check each native final population at its own purpose and seed.
        if flow.observation.status != "completed":
            _require(flow.final is None, "EVAL-POPULATION")
            continue  # Preserve unavailable conditions without manufacturing a partial final population.
        _require(type(flow.final) is tuple and len(flow.final) == flow.observation.final_size == agenda.configuration.population_size, "EVAL-POPULATION")
        for trace in flow.final:  # Reconcile each emitted row with the exact frozen transform and its source trace.
            _require(type(trace) is ProposalTrace and trace.rejection is None and trace.failure is None, "EVAL-POPULATION")
            _require(type(trace.id) is int and 0 <= trace.id < len(flow.proposals) and _same(trace, flow.proposals[trace.id]), "EVAL-POPULATION")
            admission = geometry.admit_raw(trace.raw)
            _require(admission.status == "admitted" and _same(admission.robust, trace.robust), "EVAL-POPULATION")
        _require(len({trace.id for trace in flow.final}) == len(flow.final), "EVAL-POPULATION")  # Duplicate genotypes remain permitted.
    return {item.observation.key: item for item in generated.flows}  # Key by purpose as well as method and seed.


def _correlations(reference: Rows, population: Rows, historical: dict | None = None) -> tuple[dict, ...]:  # Attach a reason to every undefined association or discrepancy.
    rc = tuple(zip(*reference, strict=True))  # Keep each raw attribute on its original scale for ranks.
    pc = tuple(zip(*population, strict=True))
    output = []
    for i, j in PAIRS:  # Preserve the fixed attribute-pair order.
        if historical is None:
            ref, pop = spearman(list(rc[i]), list(rc[j])), spearman(list(pc[i]), list(pc[j]))
        else:
            values = historical[f"{i + 1}-{j + 1}"]
            ref, pop = values["reference"], values["population"]
        reason = tuple(side for side, value in (("reference", ref), ("population", pop)) if value is None)
        output.append(dict(genes=(GENES[i], GENES[j]), reference=ref, population=pop, absolute_difference=None if reason else abs(pop - ref), undefined_constant_rank=reason))
    return tuple(output)


def _compare(reference: Rows, rz: Rows, population: Rows, pz: Rows) -> dict:  # Use historical W1 and energy, plus explicitly defined bidirectional distances.
    result = _quality(reference, population, rz, pz)  # W1 in robust units, energy V with diagonals, Spearman on raw ranks.
    distances = tuple(tuple(dist(row, base) for base in rz) for row in pz)  # Reuse each cross-distance for both nearest directions.
    novelty = tuple(map(min, distances))  # One nearest-reference distance per complete synthetic row.
    coverage = tuple(map(min, zip(*distances, strict=True)))  # One nearest-synthetic distance per reference row.
    reference_set = set(reference)  # Compare exact numerical triplets.
    matches = sum(row in reference_set for row in population)  # Count population multiplicities.
    result.update(  # Keep the historical results and the complementary measures side by side.
        spearman=_correlations(reference, population, result["spearman"]),
        novelty_mean=mean(novelty), novelty_median=median(novelty),
        novelty_quantiles=tuple(quantile(list(novelty), q) for q in (.25, .5, .75)),
        coverage_reverse_mean=mean(coverage), exact_matches=matches, exact_match_rate=matches / len(population),
        distances=len(rz) ** 2 + len(pz) ** 2 + 2 * len(pz) * len(rz),
    )
    return result


def _diversity(raw: Rows, z: Rows) -> dict:  # Keep exact diversity, robust per-axis dispersion and internal pair distances separate.
    pairs = tuple(dist(x, y) for i, x in enumerate(z) for y in z[i + 1:])  # Use unordered distinct positions, including zero distances between duplicate rows.
    return dict(unique=len(set(raw)), unique_fraction=len(set(raw)) / len(raw), internal_pair_mean=mean(pairs) if pairs else None,
                internal_pair_undefined=None if pairs else "fewer_than_two_rows", internal_pairs=len(pairs),
                quantiles=tuple(tuple(quantile(list(column), q) for q in (.25, .5, .75)) for column in zip(*z, strict=True)))


def _genealogy(flow: FlowResult, geometry: PilotGeometryContext) -> dict:  # Compare the same evolutionary test flow from G0 to its final state.
    _require(bool(flow.states) and len(flow.states[0]) == len(flow.final) and flow.states[-1] == tuple(item.id for item in flow.final), "EVAL-GENEALOGY")
    _require(len(set(flow.states[0])) == len(flow.final) and all(type(i) is int and 0 <= i < len(flow.proposals) for i in flow.states[0]), "EVAL-GENEALOGY")
    initial = tuple(flow.proposals[i] for i in flow.states[0])  # Recover the actual initial population without reconstructing random draws.
    _require(all(p.generation == 0 and p.raw is not None and p.robust is not None and p.costs is not None for p in initial), "EVAL-GENEALOGY")
    lineage = set()
    pending = [p.id for p in flow.final]  # Follow actual parents back through the original trace.
    while pending:
        index = pending.pop()
        if index in lineage:
            continue
        p = flow.proposals[index]
        _require(p.id == index and (p.parents is None or all(type(i) is int and 0 <= i < index for i in p.parents)), "EVAL-GENEALOGY")
        lineage.add(index)
        pending.extend(p.parents or ())
    g0 = tuple(p.raw for p in initial)
    g0z = tuple(p.robust for p in initial)
    final = flow.final
    g0_r = _compare(geometry.reference_raw, geometry.reference_robust, g0, g0z)
    direct = _compare(g0, g0z, flow.raw_population, flow.robust_population)
    diversity = _diversity(g0, g0z)
    links = tuple((i, flow.proposals[i].parents, flow.proposals[i].sources) for i in sorted(lineage))  # Retain the observed parent edges and sampled founder indices.
    return dict(g0_ids=flow.states[0], final_ids=flow.states[-1], lineage_links=links,
                final_by_generation=tuple(sorted(Counter(p.generation for p in final).items())),
                g0_survivors=sum(p.generation == 0 for p in final), distinct_g0_founders=len(lineage.intersection(flow.states[0])),
                g0_fitness_mean=tuple(map(mean, zip(*(p.costs for p in initial), strict=True))),
                final_fitness_mean=tuple(map(mean, zip(*(p.costs for p in final), strict=True))),
                g0_vs_reference=g0_r, final_vs_g0=direct, g0_diversity=diversity,
                distances=g0_r["distances"] + direct["distances"] + diversity["internal_pairs"])


def _quality_report(flow: FlowResult, geometry: PilotGeometryContext, allocation: Allocation) -> dict:  # Assess the already verified complete test population.
    validation = allocation.roles[1]  # Keep V2 external to all adjustment.
    raw, z = flow.raw_population, flow.robust_population
    r = _compare(geometry.reference_raw, geometry.reference_robust, raw, z)
    v2 = _compare(validation.rows, validation.robust, raw, z)
    diversity = _diversity(raw, z)
    key = flow.observation.key
    genealogy = _genealogy(flow, geometry) if key.method == "M01" else None
    return dict(method=key.method, main_seed=key.main_seed, allocation_sha256=allocation.sha256, observation=flow.observation,
                population_size=len(raw), reference=r, validation=v2, diversity=diversity, genealogy=genealogy,
                admissible=len(raw), domain_violations=0, quality_distances=r["distances"] + v2["distances"] + diversity["internal_pairs"],
                genealogy_distances=0 if genealogy is None else genealogy["distances"])


def _logistic(negative: Rows, positive: Rows, test: Rows, *, steps: int = STEPS) -> tuple[tuple[float, ...], tuple[float, ...]]:  # Fit only on training with equal total class weight.
    rows = tuple((_features(row), label, 0.5 / len(group)) for label, group in enumerate((negative, positive)) for row in group)
    weights = [0.0] * 10  # Start all coefficients at zero.
    for _ in range(steps):  # Use a fixed number of optimization steps.
        gradient = [0.0] * 10
        for features, label, weight in rows:  # Sum the class-weighted gradient without another denominator.
            logit = sum(a * b for a, b in zip(weights, features, strict=True))
            _require(isfinite(logit), "EVAL-NUMERIC")
            error = (_sigmoid(logit) - label) * weight
            for j, value in enumerate(features):
                gradient[j] += error * value
        weights = [value - RATE * (g + (L2 * value if j else 0.0)) for j, (value, g) in enumerate(zip(weights, gradient, strict=True))]  # Exclude the intercept from L2.
        _require(all(map(isfinite, weights)), "EVAL-NUMERIC")
    logits = tuple(sum(a * b for a, b in zip(weights, _features(row), strict=True)) for row in test)  # Score without updating coefficients.
    _require(all(map(isfinite, logits)), "EVAL-NUMERIC")
    return tuple(weights), tuple(map(_sigmoid, logits))


def _metric_evidence(name: str, scores: tuple[float, ...], n0: int, coefficients: tuple[float, ...] | None, condition: str) -> ClassifierEvidence:  # Attach the complete test evidence to historical BA and AUC.
    metrics = discrimination_metrics(list(scores[:n0]), list(scores[n0:]))
    labels = (0,) * n0 + (1,) * (len(scores) - n0)
    predictions = tuple(int(value >= THRESHOLD) for value in scores)
    tn, fp = predictions[:n0].count(0), predictions[:n0].count(1)
    fn, tp = predictions[n0:].count(0), predictions[n0:].count(1)
    ba, auc = metrics["balanced_accuracy"], metrics["roc_auc"]
    gap_ba, gap_auc = abs(ba - .5), abs(auc - .5)
    diagnostic = None
    if condition == "negative":
        diagnostic = gap_ba <= .15 and gap_auc <= .15
    elif condition == "positive":
        diagnostic = ba >= .80 and auc >= .80
    settings = (("threshold", THRESHOLD), ("k", K)) if name == "knn" else (("threshold", THRESHOLD), ("steps", STEPS), ("rate", RATE), ("l2", L2), ("class_fit_weight", .5))
    return ClassifierEvidence(name, settings, coefficients, scores, labels, predictions, ((tn, fp), (fn, tp)), ba, auc, gap_ba, gap_auc, diagnostic)


def _discriminate(name: str, allocation: Allocation, fit_negative: Rows, fit_positive: Rows, test_negative: Rows, test_positive: Rows, generation: tuple[FlowObservation, ...] = ()) -> Condition:  # Use separate, fully allocated fit and test sets.
    start = perf_counter()
    fit_sizes = len(fit_negative), len(fit_positive)
    test_sizes = len(test_negative), len(test_positive)
    _require(min(*fit_sizes, *test_sizes) > 0 and sum(fit_sizes) >= K, "EVAL-CLASSES")
    training = tuple((row, label) for label, group in enumerate((fit_negative, fit_positive)) for row in group)
    test = test_negative + test_positive  # Match the stored labels and denominators.
    knn = tuple(_knn(training, test, K))
    weights, logistic = _logistic(fit_negative, fit_positive, test)
    reports = (_metric_evidence("knn", knn, test_sizes[0], None, name), _metric_evidence("logistic", logistic, test_sizes[0], weights, name))
    work = dict(knn_distances=sum(fit_sizes) * len(test), optimization_steps=STEPS,
                gradient_terms=STEPS * 10 * sum(fit_sizes), auc_pairs=2 * test_sizes[0] * test_sizes[1],
                test_scores=2 * len(test), discriminator_metric_sets=len(reports))
    return Condition(name, allocation.main_seed, allocation.sha256, generation, "evaluated", fit_sizes, test_sizes, reports, work, perf_counter() - start)


def _positive(rows: Rows) -> Rows:  # Displace only diameter by eight units of the frozen robust scale.
    return tuple((diameter + 8.0, area, volume) for diameter, area, volume in rows)


def _record_positions(records: list[dict]) -> dict[int, tuple[int, ...]]:  # Group native annotation positions by logical record, never by nodule.
    indices: dict[int, list[int]] = {}
    for index, row in enumerate(records):
        indices.setdefault(row["source_record_number"], []).append(index)
    return {source: tuple(positions) for source, positions in sorted(indices.items())}


def _permuted(records: list[dict], maps: tuple[RecordPermutation, ...], *, inverse: bool = False) -> Rows:  # Reapply reversible maps to the same ordered positions.
    positions = _record_positions(records)
    _require(tuple(positions) == tuple(m.source_record for m in maps), "EVAL-CE-MAP")
    rows = _raw(records)
    out = list(rows)
    for mapping in maps:
        indices = positions[mapping.source_record]
        _require(mapping.localizers == tuple(_localizer(records[i]) for i in indices) and all(records[i][GROUP_BY] == mapping.patient for i in indices), "EVAL-CE-MAP")
        expected = tuple(range(len(indices)))
        _require(tuple(sorted(mapping.area)) == tuple(sorted(mapping.volume)) == expected, "EVAL-CE-MAP")
        area, volume = (_inverse(mapping.area), _inverse(mapping.volume)) if inverse else (mapping.area, mapping.volume)
        for dest, a, v in zip(indices, area, volume, strict=True):  # Leave diameter and the destination's record metadata fixed.
            out[dest] = rows[dest][0], rows[indices[a]][1], rows[indices[v]][2]
    return tuple(out)


def _scenario(records: list[dict], geometry: PilotGeometryContext, seed: int) -> CEScenario:  # Run one deliberately non-generative C-E comparison.
    payload = _payload("ce", seed)
    effective = sha256_prefix_seed(payload, prefix_bytes=8, byteorder="big")
    rng = Random(effective)
    maps = tuple(RecordPermutation(source, records[indices[0]][GROUP_BY], tuple(_localizer(records[i]) for i in indices),
                                   _shuffle(len(indices), rng), _shuffle(len(indices), rng))
                 for source, indices in _record_positions(records).items())  # Sort logical records, draw area then volume independently.
    alternative = _permuted(records, maps)
    z = tuple(map(geometry.to_robust, alternative))  # Apply the original scale without changing the emission domains.
    reference = geometry.reference_raw
    return CEScenario(seed, effective, payload, maps, energy(geometry.reference_robust, z), _correlations(reference, alternative),
                      sum(a != b for a, b in zip(reference, alternative, strict=True)), 3 * len(reference) ** 2)


def _paired(conditions: tuple[Condition, ...], methods: tuple[str, ...]) -> dict:  # Summarize each method by main seed with optional paired contrasts against M01.
    by_key = {(c.name, c.main_seed): c for c in conditions if c.status == "evaluated"}
    output = {}
    for method in methods:
        members = [c for c in conditions if c.name == method and c.status == "evaluated"]
        by_method = {}
        for index, name in enumerate(("knn", "logistic")):
            values = tuple((c.main_seed, c.evaluators[index].balanced_accuracy, c.evaluators[index].roc_auc, c.evaluators[index].gap_ba, c.evaluators[index].gap_auc) for c in members)
            contrasts = []
            for seed, ba, auc, _, _ in values:  # Compare only conditions with the same allocated seed.
                base = by_key.get(("M01", seed))
                if base is not None:
                    evaluator = base.evaluators[index]
                    contrasts.append((seed, ba - evaluator.balanced_accuracy, auc - evaluator.roc_auc))
            by_method[name] = dict(by_seed=values, medians=tuple(map(median, zip(*(v[1:] for v in values), strict=True))) if values else None,
                                   paired_differences_vs_m01=tuple(contrasts))
        output[method] = by_method
    return output


def evaluate_pilot(prepared: PreparedPilotInput, geometry: PilotGeometryContext, agenda: PilotAgenda, generated: PilotGenerationResult) -> PilotEvaluationResult:  # Consume complete native evidence without a generator call or persistence.
    """Run one artificial evaluation with aligned quality, classifiers and C-E."""

    return _evaluate_authorized(prepared, geometry, agenda, generated, protected=False)


def _evaluate_authorized(prepared: PreparedPilotInput, geometry: PilotGeometryContext, agenda: PilotAgenda,
                         generated: PilotGenerationResult, *, protected: bool) -> PilotEvaluationResult:
    """Evaluate the two admitted views and the matching generation evidence."""

    start = perf_counter()
    try:
        reference, validation, valid_hash = _input_records(prepared, geometry, agenda, protected=protected)
        flows = _bind_flows(agenda, geometry, generated)
        allocations = tuple(_allocate(validation, geometry, seed, valid_hash) for seed in agenda.configuration.main_seeds)
        limits = _evaluation_limits((tuple(len(role.rows) for role in a.roles) for a in allocations),
                                    len(reference), agenda.configuration.population_size, len(agenda.configuration.methods))
        logical_records = _record_positions(reference).values()  # Check that each permuted attribute varies within at least one logical record.
        _require(all(any(len({reference[i][gene] for i in positions}) > 1 for positions in logical_records) for gene in GENES[1:]), "EVAL-CE-NONINFORMATIVE")
        quality, conditions = [], []
        for allocation in allocations:  # Share the exact allocation across all conditions in this block.
            v1, v2, v3, v4 = (r.robust for r in allocation.roles)
            seed = allocation.main_seed
            for method in agenda.configuration.methods:
                fit, test = (flows[FlowKey(method, seed, purpose)] for purpose in ("discriminator-fit", "discriminator-test"))
                observed = fit.observation, test.observation
                if test.final is not None:  # A valid final test population can be described even if adjustment is unavailable.
                    quality.append(_quality_report(test, geometry, allocation))
                if fit.final is None or test.final is None:
                    conditions.append(Condition(method, seed, allocation.sha256, observed, "unavailable", None, None, (), {}, None))
                else:
                    conditions.append(_discriminate(method, allocation, v1, fit.robust_population, v2, test.robust_population, observed))
            conditions.append(_discriminate("negative", allocation, v1, v3, v2, v4))
            conditions.append(_discriminate("positive", allocation, v1, _positive(v3), v2, _positive(v4)))
        ce = tuple(_scenario(reference, geometry, seed) for seed in CE_SEEDS)  # No generator consumes these alternatives.
    except (PilotGeometryError, ArithmeticError):  # Do not emit values from a controlled numeric failure.
        raise PilotEvaluationError("EVAL-NUMERIC") from None
    assigned = [(a.main_seed, {patient for role in a.roles for patient in role.patients}) for a in allocations]
    reuse = tuple((s1, s2, len(p1 & p2)) for i, (s1, p1) in enumerate(assigned) for s2, p2 in assigned[i + 1:])
    work = Counter(dict(quality_reports=len(quality), quality_comparisons=2 * len(quality), ce_scenarios=len(ce)))
    for report in quality:
        work.update({key: report[key] for key in ("quality_distances", "genealogy_distances")})
    for condition in conditions:
        work.update(condition.work)
    work["conditions_evaluated"] = sum(c.status == "evaluated" for c in conditions)
    work["ce_distances"] = sum(s.distance_evaluations for s in ce)
    work["genealogy_comparisons"] = 2 * sum(r["genealogy"] is not None for r in quality)  # Compare G0 with R and with the final state outside the 50 primary comparisons.
    work["emission_checks"] = sum(len(flow.final) for flow in flows.values() if flow.final is not None)  # Count exactly the rechecked final emissions from both purposes.
    _require(all(work[unit] <= maximum for unit, maximum in limits.items()), "EVAL-WORK-LIMIT")
    return PilotEvaluationResult(geometry.reference_partition_sha256, geometry.geometry_sha256, agenda.configuration.configuration_sha256,
                                 agenda.seeded_agenda_sha256, allocations, reuse, tuple(quality), tuple(conditions), ce,
                                 _paired(tuple(conditions), agenda.configuration.methods), dict(work), perf_counter() - start, limits)
