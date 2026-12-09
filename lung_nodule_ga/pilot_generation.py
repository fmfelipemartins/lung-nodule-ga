"""Execute the seeded pilot on an independently authorized artificial reference."""  # Keep generation, evaluation and custody separate.

from collections import Counter  # Count work when operations occur.
from dataclasses import dataclass, fields, replace  # Freeze evidence and preserve budget unit names.
from math import dist, isclose, isfinite  # Reuse Euclidean distance and check numeric results.
from random import Random  # Create exactly one stream for each executed flow.
from statistics import mean  # Preserve the historical support objective.

from . import artificial_baselines as models, evolution, pilot_geometry as geo  # Reuse compatible numeric primitives and emission.
from .geo_integration import GeoDomain  # Reconcile the existing immutable boundaries.
from .integration import ContinuousTransform, ReferenceEvidence, Row  # Preserve native geometry and evidence types.
from .pilot_budget import FlowBudget, PilotBudget, PilotBudgetError, WorkCounts, build_pilot_budget, remaining_units, validate_work_counts  # Check capacities before work.
from .pilot_input import ARTIFICIAL_PROTOCOL_ID, CONTRACT_VERSION as INPUT_VERSION, PreparedPilotInput, SelectionEvidence  # Require the prepared artificial ingress.
from .pilot_observation import FitObservation, FlowObservation, PilotObservations, Status, reconcile_observations  # Reconcile every supplied outcome.
from .pilot_plan import FlowKey, GeometryBinding, PilotAgenda, PilotConfiguration, Purpose  # Use approved seeded declarations.
from .split import SplitError, _digest, _is_sha256, _same  # Reconcile typed identities without reselecting R.

GENERATE_PILOT = "generate_pilot"  # Scope the independent act to this artificial operation.
_MESSAGES = {  # Keep ordinary errors free of records, identifiers and external details.
    "GEN-E01": "Autorização de geração artificial incompatível.",  # Refuse a missing, reused or mismatched operation act.
    "GEN-E02": "Entrada artificial ou geometria incompatível.",  # Refuse incompatible types or reference provenance.
    "GEN-E03": "Agenda, orçamento ou fluxo incompatível.",  # Refuse inconsistent declarations before stochastic work.
}  # Keep preflight diagnostics independent of flow outcomes.
Model = models.Gaussian | models.Mixture  # Use only the two historical native parametric models.


class PilotGenerationError(ValueError):  # Refuse a controlled preflight failure.
    """Report a fixed generation diagnostic without replaying detailed evidence."""  # Keep workflow errors separate from valid failure observations.

    def __init__(self, code: str) -> None:  # Record the local control code.
        self.code = code  # Let the caller distinguish authorization, provenance, and planning.
        super().__init__(_MESSAGES[code])  # Preserve the fixed diagnostic.


@dataclass(frozen=True, slots=True, repr=False)  # Exclude authority evidence from ordinary representations.
class ArtificialGenerationAuthorization:  # Bind an independent artificial act to the exact execution inputs.
    authorization_id: str  # Identify the generation act separately from preparation and fitting geometry.
    operation: str  # Limit the act to the artificial generation facade.
    origin: str  # Require the trusted artificial origin.
    protocol_id: str  # Bind the prepared input protocol.
    source_id: str  # Bind the registered artificial source.
    reference_partition_sha256: str  # Anchor the restricted training reference independently.
    geometry_sha256: str  # Anchor the frozen transformation and domains.
    seeded_agenda_sha256: str  # Anchor the exact configuration, associations and agenda.


@dataclass(frozen=True, slots=True, repr=False)  # Keep proposals and their origins in immutable in-memory evidence.
class ProposalTrace:  # Retain the fields needed by historical ranking and later provenance.
    id: int  # Use a sequential identity within the seeded flow.
    generation: int | None = None  # Distinguish evolutionary generations from baseline sampling.
    proposed_raw: Row | None = None  # Retain proposals made in the original empirical space.
    proposed_robust: Row | None = None  # Preserve original operator output separately from the emitted image.
    raw: Row | None = None  # Retain the admitted genotype when available.
    robust: Row | None = None  # Record the actual forward image of the admitted raw genotype.
    costs: tuple[float, float] | None = None  # Carry fitness only if evaluated on the emitted image.
    rejection: str | None = None  # Preserve an ordinary emission rejection and its status.
    failure: str | None = None  # Keep an exceptional emission or fitness failure distinct from a rejection.
    parents: tuple[int, int] | None = None  # Link offspring to their two selected parents.
    sources: tuple[int, ...] = ()  # Retain sampled R indices without identifiers or external access.
    crossover_alpha: float | None = None  # Record the common crossover coefficient when selected.
    mutation_mask: tuple[bool, ...] = ()  # Preserve which genes received the Gaussian perturbation.
    component: int | None = None  # Record the chosen diagonal-mixture component when applicable.


@dataclass(frozen=True, slots=True, repr=False)  # Distinguish result identity from fitted parameter values.
class FitResult:  # Preserve one report per shared adjustment.
    observation: FitObservation  # Bind status, work and plan identity to the agenda.
    parameters_sha256: str | None = None  # Identify actual fitted parameters separately from the plan.
    failure: str | None = None  # Describe an unsuccessful operation with a fixed category.
    parameters: tuple | None = None  # Capture the actual immutable raw-scale model parameters.
    log_likelihood: tuple[float, ...] | None = None  # Retain the observed GMM fit diagnostics when applicable.


@dataclass(frozen=True, slots=True, repr=False)  # Preserve final output and generation evidence without automatic serialization.
class FlowResult:  # Keep one population per logical flow and purpose.
    observation: FlowObservation  # Carry the reconciled scientific and observed counters.
    proposals: tuple[ProposalTrace, ...] = ()  # Retain rejected, failed and accepted proposal evidence.
    states: tuple[tuple[int, ...], ...] = ()  # Preserve survivor IDs for G0 and completed generations.
    final: tuple[ProposalTrace, ...] | None = None  # Expose a final population only after full completion.
    operations: tuple[tuple[str, int], ...] = ()  # Record additional stochastic and geometric work separately.
    failure: str | None = None  # Preserve why a flow stopped without pretending it completed.
    parent_rankings: tuple[tuple[int, tuple[tuple[int, int, float], ...]], ...] = ()  # Retain the actual tournament ranking as (generation, (ID, front, crowding)).

    @property  # Expose the complete raw population for a future consumer.
    def raw_population(self) -> tuple[Row, ...] | None:  # Keep a partial flow distinct from an empty complete population.
        return None if self.final is None else tuple(item.raw for item in self.final)  # Preserve the admitted genotype types and order.

    @property  # Expose the corresponding robust population.
    def robust_population(self) -> tuple[Row, ...] | None:  # Use emitted forward images for all methods.
        return None if self.final is None else tuple(item.robust for item in self.final)  # Keep robust proposals separate from the final representation.


@dataclass(frozen=True, slots=True, repr=False)  # Make results usable without carrying mutable models or RNGs.
class PilotGenerationResult:  # Transport the outcome of a full agenda or an authorized test subset.
    observations: PilotObservations  # Preserve the common binding and verified observations.
    flows: tuple[FlowResult, ...]  # Keep separate populations keyed by method, seed and purpose.
    shared_fits: tuple[FitResult, ...]  # Retain distinct adjustment and fitted-parameter identities.
    binding_direct_transforms: int  # Record the extra forwards needed to verify the stored robust reference.

    def for_purpose(self, purpose: Purpose) -> tuple[FlowResult, ...]:  # Allow a future consumer to select one purpose explicitly.
        return tuple(item for item in self.flows if item.observation.key.purpose == purpose)  # Keep adjustment and test populations separate.


def _require(condition: bool, code: str) -> None:  # Apply a known preflight refusal.
    if not condition:  # Stop before any unauthorized work.
        raise PilotGenerationError(code)  # Report only the local diagnostic.


def _validate_binding(prepared: PreparedPilotInput, geometry: geo.PilotGeometryContext, agenda: PilotAgenda, budget: PilotBudget, authorization_id: str, authority: ArtificialGenerationAuthorization) -> None:  # Authorize and reconcile the prepared artificial source before drawing.
    _require(type(prepared) is PreparedPilotInput and type(geometry) is geo.PilotGeometryContext, "GEN-E02")  # Require the real preparation and geometry envelopes.
    _require(type(authority) is ArtificialGenerationAuthorization and type(authorization_id) is str and bool(authorization_id), "GEN-E01")  # Require an independent recognized act.
    _require(_same((authority.authorization_id, authority.operation, authority.origin), (authorization_id, GENERATE_PILOT, "artificial")), "GEN-E01")  # Check scope before accessing reference records.
    _require(type(prepared.authorization_id) is str and type(geometry.authorization_id) is str and authorization_id not in (prepared.authorization_id, geometry.authorization_id), "GEN-E01")  # Keep the earlier acts from granting generation.
    _require(_same((prepared.protocol_id, geometry.protocol_id, authority.protocol_id), (ARTIFICIAL_PROTOCOL_ID,) * 3) and _same(prepared.contract_version, INPUT_VERSION), "GEN-E02")  # Preserve the frozen input protocol.
    _require(type(authority.source_id) is str and bool(authority.source_id) and _same((prepared.source_id, geometry.source_id), (authority.source_id,) * 2), "GEN-E02")  # Bind the trusted source independently.
    reference_hash, geometry_hash, agenda_hash = authority.reference_partition_sha256, authority.geometry_sha256, authority.seeded_agenda_sha256  # Obtain only the approved anchors.
    _require(all(_is_sha256(value) for value in (reference_hash, geometry_hash, agenda_hash)), "GEN-E01")  # Reject malformed authority hashes.
    selection, projection = prepared.selection_evidence, prepared.projection_evidence  # Read immutable provenance metadata first.
    _require(type(selection) is SelectionEvidence and type(projection) is ReferenceEvidence, "GEN-E02")  # Require the original provenanced declaration.
    _require(_same((selection.reference_partition_sha256, projection.partition_sha256, geometry.reference_partition_sha256, geometry.geometry_sha256), (reference_hash, reference_hash, reference_hash, geometry_hash)), "GEN-E02")  # Reconcile R and geometry with the independent anchors.
    _require(type(agenda) is PilotAgenda and type(budget) is PilotBudget, "GEN-E03")  # Require native plan and budget objects.
    try:  # Reconcile the trusted seeded universe and its analytical limits.
        expected = build_pilot_budget(agenda)  # Validate the actual agenda, including effective seeds.
    except PilotBudgetError:  # Translate a known incompatible agenda.
        raise PilotGenerationError("GEN-E03") from None  # Keep source errors out of the public message.
    _require(expected.identity.seeded_agenda_sha256 == agenda_hash, "GEN-E01")  # Bind the exact agenda to the generation act.
    _require(_same(budget, expected), "GEN-E03")  # Refuse altered ceilings or copied metadata.
    binding = GeometryBinding(geometry.contract_version, geometry.protocol_id, "artificial", geometry.source_id, reference_hash, geometry_hash, geometry.genes, selection.sample_count)  # Build the declared binding from the trusted input and C1 context.
    _require(_same(agenda.geometry, binding), "GEN-E03")  # Compare all geometry and cardinality fields.
    _check_geometry(prepared, geometry, reference_hash)  # Verify the actual restricted values, without accessing validation or fitting.


def _check_geometry(prepared: PreparedPilotInput, geometry: geo.PilotGeometryContext, reference_hash: str) -> None:  # Reconcile the restricted contents rather than trusting a digest field alone.
    transform, raw_domain, robust_domain = geometry.transform, geometry.raw_domain, geometry.robust_domain  # Read only the frozen C1 components.
    _require(type(transform) is ContinuousTransform and type(raw_domain) is GeoDomain and type(robust_domain) is GeoDomain, "GEN-E02")  # Refuse substitute interfaces before calling them.
    _require(_same((geometry.contract_version, geometry.quantile_convention, transform.spec, transform.positions, transform.zero_iqr), (geo.CONTRACT_VERSION, geo.QUANTILE_CONVENTION, geo._SPEC, (0, 1, 2), (False, False, False))), "GEN-E02")  # Require the exact strict C1 convention and axes.
    try:  # Use C1's native limited reference reconciliation and its typed identity payload.
        observed_geometry = _digest((  # Reconstruct the published C1 geometry identity without refitting.
            geometry.contract_version, reference_hash, transform.spec.name, transform.spec.version, geometry.genes, geometry.quantile_convention,  # Bind the same contract, R and gene order.
            transform.centers, transform.widths, raw_domain.lower, raw_domain.upper, robust_domain.lower, robust_domain.upper,  # Bind exact parameters and both domains.
        ))  # Keep the B8 identity convention.
        _require(observed_geometry == geometry.geometry_sha256, "GEN-E02")  # Refuse parameters or limits that differ from the trusted identity.
        reference = geo._capture_reference(prepared, reference_hash)  # Reconcile the defensive R and its native B8 receipt, without reselection.
        _require(_same((geometry.selection_evidence, geometry.projection_evidence, geometry.localizers, geometry.global_limitations), (prepared.selection_evidence, prepared.projection_evidence, prepared.projection_evidence.localizers, prepared.global_limitations)), "GEN-E02")  # Preserve row and source provenance.
        _require(_digest(geometry.reference_raw) == _digest(reference) and type(geometry.reference_robust) is tuple and len(geometry.reference_robust) == len(reference), "GEN-E02")  # Preserve typed R and alignment of the robust projection.
        for raw, robust in zip(reference, geometry.reference_robust, strict=True):  # Validate images that the geometry digest does not directly cover.
            _require(geo._same_raw(geo._row(robust), geometry.to_robust(raw)), "GEN-E02")  # Reconfirm exact images using the existing frozen transform only.
    except (geo.PilotGeometryError, SplitError, RecursionError):  # Translate known malformed reference or numerical contract errors.
        raise PilotGenerationError("GEN-E02") from None  # Preserve a fixed ingress diagnostic.


def _select_flows(budget: PilotBudget, flow_keys: tuple[FlowKey, ...] | None) -> tuple[FlowBudget, ...]:  # Permit an explicit ordered subset for replay without changing the plan.
    if flow_keys is None:  # Use the ratified full order by default.
        return budget.flows  # Keep all fifty flows in their seeded order.
    _require(type(flow_keys) is tuple and bool(flow_keys), "GEN-E03")  # Refuse mutable or empty selections.
    index = {item.flow.key: item for item in budget.flows}  # Resolve against the validated agenda rather than recomputing seeds.
    selected = []  # Preserve the requested operational order.
    seen = set()  # Prevent a duplicate execution within one request.
    for key in flow_keys:  # Verify concrete types before using a supplied key to index.
        _require(type(key) is FlowKey and type(key.method) is str and type(key.main_seed) is int and type(key.purpose) is str, "GEN-E03")  # Refuse structural substitutes and coerced key fields.
        _require(key in index and key not in seen, "GEN-E03")  # Require each requested flow exactly once.
        selected.append(index[key])  # Keep the canonical flow declaration and its limits.
        seen.add(key)  # Protect the context from repeated sampling and adjustment work.
    return tuple(selected)  # Return an immutable ordered selection.


class _Run:  # Accumulate one flow's observed work in memory.
    def __init__(self, limit: FlowBudget) -> None:  # Initialize only applicable counters.
        self.limit = limit  # Retain scientific caps.
        self.work = {f.name: 0 for f in fields(WorkCounts) if getattr(limit.ceiling, f.name) is not None}  # Distinguish unused from inapplicable.
        self.extra: Counter[str] = Counter()  # Track extra operations separately.
        self.traces: list[ProposalTrace] = []  # Preserve attempted proposals.
        self.states: list[tuple[int, ...]] = []  # Preserve complete population states.
        self.parent_rankings: list[tuple[int, tuple[tuple[int, int, float], ...]]] = []  # Preserve rankings in generation order without drawing randomness.
        self.accepted = self.rejected = 0  # Count dispositions as they occur.

    def check(self, unit: str, amount: int = 1) -> None:  # Preflight bounded work.
        remaining_units(getattr(self.limit.ceiling, unit), self.work[unit], requested=amount)  # Refuse before doing work.

    def charge(self, unit: str) -> None:  # Count a bounded operation at its start.
        self.check(unit)  # Ensure capacity.
        self.work[unit] += 1  # Record the attempt.


class _SamplingRandom(Random):  # Observe historical model draws without replacing their formulas.
    def __init__(self, seed: int, run: _Run) -> None:  # Use one independent stream per flow.
        super().__init__(seed)  # Preserve the full unsigned seed.
        self.run = run  # Link only local counters.
        self.component: int | None = None  # Preserve the latest mixture component.

    def gauss(self, mu: float = 0.0, sigma: float = 1.0) -> float:  # Observe a Gaussian variate at the historical boundary.
        self.run.charge("gaussian_draws")  # Check the per-flow capacity first.
        return super().gauss(mu, sigma)  # Retain the local Random implementation.

    def choices(self, population, weights=None, *, cum_weights=None, k=1):  # Observe the historical single-component draw.
        self.run.charge("component_draws")  # Check capacity before sampling.
        result = super().choices(population, weights, cum_weights=cum_weights, k=k)  # Preserve weighted sampling.
        self.component = result[0]  # Retain the selected component.
        return result  # Preserve the historical draw interface.


def _emit(run: _Run, geometry: geo.PilotGeometryContext, trace: ProposalTrace) -> ProposalTrace:  # Reconcile proposal and admitted coordinates.
    raw_mode = trace.proposed_raw is not None  # Raw copies use the raw admission contract.
    run.traces.append(trace)  # Retain the proposal even if emission aborts.
    try:  # Count only confirmed operations from the frozen interface.
        admission = geometry.admit_raw(trace.proposed_raw) if raw_mode else geometry.admit_robust(trace.proposed_robust)  # Apply C1 gates.
    except geo.PilotGeometryError as error:  # Internal work may be partially unknown on exceptions.
        run.extra["admissions_with_unresolved_work"] += 1  # Preserve the accounting limitation.
        run.traces[-1] = replace(trace, failure=error.code)  # Keep failure distinct from regular rejection.
        raise  # Preserve the original controlled failure.
    if raw_mode and admission.raw_in_domain:  # This raw path evaluated its forward transform.
        run.extra["admission_forwards"] += 1  # Count the confirmed operation.
    if not raw_mode and admission.robust_in_domain:  # This robust path completed its inverse.
        run.extra["admission_inverses"] += 1  # Count the confirmed inverse.
        if admission.raw_in_domain:  # C1 also checked the reconstructed raw image.
            run.extra["admission_forwards"] += 1  # Count the confirmed internal forward.
    if admission.status != "admitted":  # Preserve a rejection without retry or repair.
        trace = replace(trace, rejection=admission.status)  # Retain its original proposed coordinates.
        run.rejected += 1  # Count only ordinary refusals.
    else:  # Retain the exact admitted genotype.
        run.accepted += 1  # Record admission independently of fitness.
        trace = replace(trace, raw=admission.raw, robust=admission.robust if raw_mode else None)  # Use the raw path's forward image only.
        run.traces[-1] = trace  # Preserve admission even if re-encoding fails.
        if not raw_mode:  # C1 returns the proposed robust value on this path.
            run.check("fitness_reencodings")  # Preflight the additional transform.
            trace = replace(trace, robust=geometry.to_robust(admission.raw))  # Compute T of the actually emitted raw row.
            run.work["fitness_reencodings"] += 1  # Count the successful additional forward.
    run.traces[-1] = trace  # Publish the current complete trace.
    return trace  # Hand admission or rejection to the method.


def _fitness(run: _Run, trace: ProposalTrace, reference: tuple[Row, ...], k: int) -> ProposalTrace:  # Evaluate only an admitted, represented genotype.
    run.check("fitness_evaluations")  # Reserve capacity for one objective pair.
    run.check("fitness_distances", len(reference))  # Preflight one shared distance pass.
    distances = []  # Reuse the same distances for both objectives.
    for row in reference:  # Retain annotation multiplicity.
        distance = dist(trace.robust, row)  # Compare emitted robust coordinates to R.
        run.work["fitness_distances"] += 1  # Count each actual distance.
        if not isfinite(distance):  # Refuse unusable fitness without repair.
            raise ArithmeticError("FITNESS_NONFINITE")  # Preserve the failure outcome.
        distances.append(distance)  # Keep only the distances needed for the objectives.
    distances.sort()  # Preserve the historical ordered neighborhood.
    scored = replace(trace, costs=(mean(distances[:k]), -distances[0]))  # Minimize support and negative novelty.
    run.work["fitness_evaluations"] += 1  # Count the completed evaluation.
    run.traces[-1] = scored  # Attach fitness to the proposal genealogy.
    return scored  # Make only evaluated individuals eligible for survival.


def _evolve(run: _Run, geometry: geo.PilotGeometryContext, config: PilotConfiguration, rng: Random) -> tuple[ProposalTrace, ...]:  # Adapt the historic evolutionary schedule to strict emission.
    flow = run.limit.flow  # Use the original declared schedule.
    n = flow.output_size  # Fix both parents and each offspring batch.
    reference = geometry.reference_robust  # Use the previously verified robust R.
    population = []  # Assemble complete G0 before any tournament.
    for _ in range(n):  # Reuse empirical initialization with replacement.
        run.charge("proposals")  # Bound every attempt.
        run.charge("initial_proposals")  # Count only G0 proposals here.
        run.charge("line_draws")  # Bound the empirical draw.
        source = rng.randrange(len(reference))  # Draw from the private stream.
        trace = _emit(run, geometry, ProposalTrace(len(run.traces), 0, proposed_raw=geometry.reference_raw[source], sources=(source,)))  # Preserve the sampled row and source.
        if trace.rejection is not None:  # R should already satisfy the frozen domain.
            raise ArithmeticError("G0_REJECTED")  # Stop without substituting another row.
        population.append(_fitness(run, trace, reference, config.support_neighbors))  # Score G0 on its emitted representation.
    run.charge("population_states")  # Count completed G0.
    run.states.append(tuple(item.id for item in population))  # Preserve initial identities.
    probability = config.mutation_probability[0] / config.mutation_probability[1]  # Convert the approved rational only for sampling.
    for generation in range(1, flow.generations_after_g0 + 1):  # Follow the declared complete schedule.
        ranking = evolution.ranking(population)  # Reuse Pareto ranking and crowding.
        run.parent_rankings.append((generation, tuple((p.id, ranking[i][0], -ranking[i][1]) for i, p in enumerate(population))))  # Observe the existing tournament keys before selecting any parents.
        children = []  # Keep only admitted offspring.
        for _ in range(flow.offspring_per_generation):  # Never replace a rejected descendant.
            run.charge("proposals")  # Check before random work.
            run.charge("offspring_proposals")  # Distinguish offspring attempts from G0.
            first = evolution.tournament(population, ranking, rng)  # Reuse the historical binary tournament.
            second = evolution.tournament(population, ranking, rng)  # Draw the second parent independently.
            run.extra["tournaments"] += 2  # Record both completed calls.
            alpha = rng.random() if rng.random() < config.crossover_probability else None  # Preserve historical crossover draw order.
            run.extra["crossover_checks"] += 1  # Record the activation draw.
            run.extra["crossover_coefficients"] += alpha is not None  # Count only active arithmetic crossover.
            mixed = first.robust if alpha is None else tuple(alpha * a + (1 - alpha) * b for a, b in zip(first.robust, second.robust, strict=True))  # Apply one coefficient across genes.
            mask = tuple(rng.random() < probability for _ in mixed)  # Draw the independent mutation mask.
            run.extra["mutation_checks"] += len(mask)  # Record the observed mask draws.
            proposed = tuple(value + rng.gauss(0, config.robust_mutation_sigma) if active else value for value, active in zip(mixed, mask, strict=True))  # Apply mutations in the historical order.
            run.extra["mutation_gaussian_draws"] += sum(mask)  # Count only Gaussian draws actually used.
            copied = first.raw if proposed == first.robust else None  # Preserve historical exact copies without round-trip.
            trace = ProposalTrace(len(run.traces), generation, copied, proposed, parents=(first.id, second.id), crossover_alpha=alpha, mutation_mask=mask)  # Keep parentage and the original robust proposal.
            trace = _emit(run, geometry, trace)  # Reconcile before evaluation.
            if trace.rejection is None:  # Only admissible children enter the pool.
                children.append(_fitness(run, trace, reference, config.support_neighbors))  # Score the emitted representation.
        if children:  # Reuse elitism with parents and admitted descendants only.
            population = evolution.survive(population + children, n)  # Preserve historical deterministic tie rules.
        run.charge("population_states")  # Count each completed generation.
        run.states.append(tuple(item.id for item in population))  # Preserve evidence even when every child was rejected.
    return tuple(population)  # Return the final surviving population.


def _sample(run: _Run, geometry: geo.PilotGeometryContext, rng: Random, model: Model | None) -> tuple[ProposalTrace, ...]:  # Share one bounded emission loop across the baselines.
    flow = run.limit.flow  # Read method and nominal output.
    rows = geometry.reference_raw  # Fit and sample in the original scale.
    accepted = []  # Retain admitted population members locally.
    for _ in range(run.limit.ceiling.proposals):  # Honor fixed proposals and parametric ceilings.
        run.charge("proposals")  # Refuse any work beyond the cap before drawing.
        sources = ()  # Parametric results have no empirical origin index.
        if flow.key.method == "M02":  # Joint empirical re-sampling preserves dependencies.
            run.charge("line_draws")  # Track one observed line draw.
            sources = (rng.randrange(len(rows)),)  # Draw one full line with replacement.
            raw = rows[sources[0]]  # Preserve all genes from that line.
        elif flow.key.method == "M03":  # Independent empirical marginals draw separately for each gene.
            indices = []  # Preserve empirical origin positions by axis.
            for _ in geometry.genes:  # Keep the fixed R-GEO axis order.
                run.charge("gene_draws")  # Check before each distinct draw.
                indices.append(rng.randrange(len(rows)))  # Draw that marginal with replacement.
            sources = tuple(indices)  # Preserve provenance without source identifiers.
            raw = tuple(rows[index][axis] for axis, index in enumerate(sources))  # Reconstruct the raw candidate.
        else:  # Apply the frozen historical Gaussian or mixture draw in raw space.
            raw = model.draw(rng)  # The local counted RNG observes actual Gaussian and component draws.
        component = rng.component if isinstance(rng, _SamplingRandom) else None  # Preserve the mixture choice if applicable.
        trace = _emit(run, geometry, ProposalTrace(len(run.traces), proposed_raw=raw, sources=sources, component=component))  # Apply strict raw admission.
        if trace.rejection is None:  # Count only accepted emissions in the output population.
            accepted.append(trace)  # Keep the result in admission order.
            if model is not None and len(accepted) == flow.output_size:  # Parametric methods stop on completion.
                break  # Avoid unnecessary draws.
    return tuple(accepted)  # The caller distinguishes complete and incomplete outputs.


def _fit_models(budget: PilotBudget, selected: tuple[FlowBudget, ...], rows: tuple[Row, ...]) -> tuple[dict[str, Model], tuple[FitResult, ...], bool]:  # Fit each requested parametric method at most once.
    fitted = {}  # Keep model objects local to this invocation.
    reports = []  # Preserve successful or failed adjustment evidence.
    interrupted = False  # Stop all later work after an explicit interruption.
    needed = {item.flow.key.method for item in selected}  # Skip fits unused by a replay subset.
    for limit in budget.shared_fits:  # Follow the canonical plan order independently of flow order.
        method = limit.plan.method  # Select the distinct adjustment declaration.
        if method not in needed or interrupted:  # Leave unrelated or interrupted work untouched.
            continue  # Advance without fitting.
        remaining_units(limit.adjustment_limit, 0, requested=1)  # Preflight the single fit.
        if limit.responsibilities is not None:  # Bound the historical fixed-pass GMM before invoking it.
            remaining_units(limit.responsibilities, 0, requested=limit.responsibilities)  # Keep fit ceiling separate from samples.
        base = FitObservation(budget.identity, method, limit.plan.plan_sha256, "completed", 1)  # Bind the observed attempt to its plan.
        try:  # Delegate only compatible raw-scale numerical work.
            if method == "M04":  # Adapt the historical deterministic multivariate fit.
                model = models._fit_gaussian_numeric(rows)  # Preserve its original regularization and factorization.
                parameters = (model.center, model.lower)  # Capture the center and Cholesky factor of the actual adjustment.
            else:  # Fit the historical diagonal mixture once.
                model = models._fit_mixture_numeric(rows, check_final=True)  # Preserve fixed passes and final mass check.
                parameters = (model.weights, model.centers, model.variances)  # Identify actual model parameters separately.
                passes = len(model.log_likelihood)  # Use the diagnostic history of completed passes, not a nominal substitution.
                base = replace(base, responsibilities=passes * len(rows) * len(model.weights))  # Reconcile work whose full passes were recorded.
                remaining_units(limit.responsibilities, base.responsibilities)  # Reject an unexpected accounting overflow.
            if not _finite_parameters(parameters):  # Preserve numerical failures instead of substituting a model.
                raise ArithmeticError("FIT_NONFINITE")  # Abort this model only.
        except KeyboardInterrupt:  # Preserve interruption without starting other methods.
            interrupted = True  # Stop the remaining scope.
            reports.append(FitResult(replace(base, status="interrupted"), failure="FIT_INTERRUPTED"))  # Preserve known counts only.
        except (ArithmeticError, ValueError):  # Preserve a numeric adjustment failure without fallback.
            reports.append(FitResult(replace(base, status="failed"), failure="FIT_NUMERICAL"))  # Do not expose exception payloads.
        else:  # Publish only the valid local fitted object for sampling.
            fitted[method] = model  # Reuse the same deterministic model across that method's flows.
            history = tuple(model.log_likelihood) if method == "M05" else None  # Preserve the diagnostic history from the same fit.
            reports.append(FitResult(base, _digest((limit.plan.plan_sha256, parameters)), parameters=parameters, log_likelihood=history))  # Bind and retain the actual parameters.
    return fitted, tuple(reports), interrupted  # Preserve both useful models and all adjustment reports.


def _finite_parameters(value: object) -> bool:  # Verify frozen numeric parameters without changing them.
    return all(_finite_parameters(item) for item in value) if type(value) is tuple else type(value) in (int, float) and isfinite(value)  # Reject nonfinite or foreign payloads.


def _execute_flow(budget: PilotBudget, limit: FlowBudget, geometry: geo.PilotGeometryContext, config: PilotConfiguration, fitted: dict[str, Model]) -> FlowResult:  # Execute one flow without sharing RNG state.
    flow = limit.flow  # Read the canonical declarations.
    base = FlowObservation(budget.identity, flow.key, flow.effective_seed, "not_started", flow.shared_fit_sha256)  # Preserve immutable observation identity.
    model = fitted.get(flow.key.method)  # Resolve the one shared parametric adjustment, if any.
    if flow.shared_fit_sha256 is not None and model is None:  # Refuse sampling after a failed adjustment.
        return FlowResult(replace(base, status="failed"), failure="FIT_UNAVAILABLE")  # Preserve failure without claiming proposals.
    run = _Run(limit)  # Allocate a local ledger.
    status: Status = "completed"  # Revise on incomplete or exceptional execution.
    failure = None  # Preserve a fixed outcome category when needed.
    final = None  # Publish only a full output population.
    exhausted = False  # Distinguish no more proposals from numeric failure.
    try:  # Start one stream only for this authorized flow.
        rng = Random(flow.effective_seed) if model is None else _SamplingRandom(flow.effective_seed, run)  # Use the exact agenda seed.
        result = _evolve(run, geometry, config, rng) if flow.key.method == "M01" else _sample(run, geometry, rng, model)  # Dispatch without any evaluation other than M01 fitness.
        if len(result) == flow.output_size:  # Confirm a full population before publishing it.
            final = result  # Preserve the complete emitted population.
        else:  # Keep the partial ledger and report honestly.
            status = "incomplete"  # Do not present partial output as final.
            exhausted = run.work["proposals"] == limit.ceiling.proposals  # Confirm use of the available schedule.
    except KeyboardInterrupt:  # Report the interrupted flow and retain its partial work.
        status, failure = "interrupted", "FLOW_INTERRUPTED"  # Keep interruption distinct from numerical failure.
    except (geo.PilotGeometryError, ArithmeticError, ValueError) as error:  # Record controlled numeric or budget failures without substituting work.
        status = "failed"  # Preserve the original observations.
        failure = error.code if isinstance(error, (geo.PilotGeometryError, PilotBudgetError)) else "FLOW_NUMERICAL"  # Avoid exposing values in source exceptions.
    work = WorkCounts(**run.work)  # Freeze counts recorded at their operation points.
    validate_work_counts(limit.ceiling, work)  # Enforce actual applicable ceilings.
    observation = replace(base, status=status, work=work, admissions=run.accepted, rejections=run.rejected, final_size=None if final is None else len(final), budget_exhausted=exhausted)  # Publish only observed values.
    return FlowResult(observation, tuple(run.traces), tuple(run.states), final, tuple(sorted(run.extra.items())), failure, tuple(run.parent_rankings))  # Retain the original work and the observed tournament ranking.


def generate_pilot(prepared: PreparedPilotInput, geometry: geo.PilotGeometryContext, agenda: PilotAgenda, budget: PilotBudget, *, authorization_id: str, authority: ArtificialGenerationAuthorization, flow_keys: tuple[FlowKey, ...] | None = None) -> PilotGenerationResult:  # Execute exactly the authorized artificial seeded work.
    """Generate separate in-memory populations and reconcile their actual observations."""  # Require all earlier boundaries plus a separate generation act.
    _validate_binding(prepared, geometry, agenda, budget, authorization_id, authority)  # Refuse incompatible and unauthorized inputs first.
    return _generate_authorized(geometry, agenda, budget, flow_keys)


def _generate_authorized(geometry: geo.PilotGeometryContext, agenda: PilotAgenda, budget: PilotBudget,
                         flow_keys: tuple[FlowKey, ...] | None = None) -> PilotGenerationResult:
    """Run the shared engine after the entry point has reconciled authority and provenance."""

    selected = _select_flows(budget, flow_keys)  # Validate optional replay order before any fitting or RNG use.
    fitted, fit_reports, interrupted = _fit_models(budget, selected, geometry.reference_raw)  # Fit each required model once on the validated raw R.
    results = []  # Preserve requested order and all observed failures.
    for limit in selected:  # Run no work after an interruption.
        if interrupted:  # Preserve explicit absence of work for the rest of the requested scope.
            flow = limit.flow  # Record only declared identities.
            result = FlowResult(FlowObservation(budget.identity, flow.key, flow.effective_seed, "not_started", flow.shared_fit_sha256))  # Avoid fabricated zero counts.
        else:  # Run just the selected flow.
            result = _execute_flow(budget, limit, geometry, agenda.configuration, fitted)  # Keep model parameters shared but RNG state local.
            interrupted = result.observation.status == "interrupted"  # Stop after the first explicit interruption.
        results.append(result)  # Preserve every outcome without selection.
    observations = reconcile_observations(agenda, tuple(item.observation for item in results), tuple(item.observation for item in fit_reports))  # Verify all observed units and dependencies.
    return PilotGenerationResult(observations, tuple(results), fit_reports, budget.reference_count)  # Return reconciled in-memory results with the counted binding forwards.
