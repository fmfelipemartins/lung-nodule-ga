"""Plan local work ceilings from a validated artificial agenda."""  # Keep scientific dimensions separate from observed work and resource estimates.

from dataclasses import dataclass, fields  # Freeze the budget and reuse its named units.
from typing import Iterable  # Describe the internal aggregation of work units.

from .pilot_plan import PilotAgenda, PilotFlow, PilotPlanError, Purpose, SharedFitPlan  # Consume the frozen seeded planning interface.

_GMM_RESPONSIBILITY_PASSES = 51  # Use the historical 50 updates plus one final diagnostic pass.
_MESSAGES = {  # Keep failures independent of supplied identifiers or data.
    "BUD-E01": "Agenda incompatível com o orçamento do piloto.",  # Refuse an invalid scientific source.
    "BUD-E02": "Contagem, unidade ou limite operacional incompatível.",  # Reject invalid counters and inapplicable units.
    "BUD-E03": "Contagem observada acima do limite aplicável.",  # Distinguish existing overflow from an unavailable next operation.
    "BUD-E04": "Capacidade insuficiente para a operação solicitada.",  # Refuse exhaustion without expanding the budget.
}  # Keep the budget diagnostics local.


class PilotBudgetError(ValueError):  # Expose a stable budget diagnostic.
    """Report a controlled refusal without including operation payloads."""  # Carry only an internal code and fixed text.

    def __init__(self, code: str) -> None:  # Accept known internal budget codes.
        self.code = code  # Allow a caller to distinguish invalid input, overflow and exhaustion.
        super().__init__(_MESSAGES[code])  # Keep the message independent of input data.


@dataclass(frozen=True, slots=True)  # Store only the identities shared by budget and observation.
class AgendaIdentity:  # Link observations without carrying source payloads.
    configuration_sha256: str  # Bind the scientific configuration.
    seeded_agenda_sha256: str  # Bind the ordered seeded agenda.
    geometry_sha256: str  # Bind the reference geometry.


@dataclass(frozen=True, slots=True)  # Preserve a stable schema for ceilings and reports.
class WorkCounts:  # Keep heterogeneous units in separate named fields.
    """Hold ceilings or observed counts, with None representing no value for a unit."""  # Use the matching ceiling to determine whether a unit applies.

    proposals: int | None = None  # Count proposed individuals or sampling attempts started.
    initial_proposals: int | None = None  # Count M01 initialization proposals.
    offspring_proposals: int | None = None  # Count the M01 descendant proposals.
    population_states: int | None = None  # Count M01 states including G0.
    fitness_evaluations: int | None = None  # Count evaluations of the pair of M01 objectives.
    fitness_distances: int | None = None  # Count reference distances reused by both objectives.
    line_draws: int | None = None  # Count complete reference-line draws in M01 G0 and M02.
    gene_draws: int | None = None  # Count independent empirical gene draws in M03.
    component_draws: int | None = None  # Count mixture component selections in M05.
    gaussian_draws: int | None = None  # Count parametric sampling variates and exclude RNG implementation internals.
    fitness_reencodings: int | None = None  # Count additional direct transforms for emitted M01 genotypes when needed.


@dataclass(frozen=True, slots=True)  # Associate scientific work ceilings with one immutable declaration.
class FlowBudget:  # Put method-specific limits next to the original flow.
    flow: PilotFlow  # Reuse the agenda's exact key, seed and limits.
    ceiling: WorkCounts  # Keep conditionally observed work separate from its maxima.
    fixed_proposals: int | None  # State the exact proposal count on successful completion, when prescribed.


@dataclass(frozen=True, slots=True)  # Expose one aggregate per method.
class MethodBudget:  # State nominal output and separate work ceilings for the method.
    method: str  # Preserve the planned method ID.
    flow_count: int  # Count the declared flows.
    nominal_final_rows: int  # Count final rows only if every method flow completes.
    ceiling: WorkCounts  # Aggregate each applicable work unit independently.
    fixed_proposals: int | None  # Keep fixed proposal schedules distinct from parametric ceilings.


@dataclass(frozen=True, slots=True)  # Count shared preparation outside the per-flow totals.
class FitBudget:  # Represent one deterministic parametric fit plan.
    plan: SharedFitPlan  # Link exactly one declared fit, shared among its sampling flows.
    adjustment_limit: int  # Bound this plan to one attempted adjustment.
    responsibilities: int | None  # Bound M05 component–row work at the actual reference size.
    responsibilities_at_reference_ceiling: int | None  # Preserve the historical ceiling at maximum R.


@dataclass(frozen=True, slots=True)  # Name the units of the independent C1 preparation.
class GeometryWork:  # Keep historical geometric preparation separate from generation.
    adjustments: int  # Count the single robust fit.
    defensive_copies: int  # Count the two main B8 copies.
    column_sorts: int  # Count one ordering per continuous gene.
    quantiles: int  # Count Q1, median and Q3 per gene.
    direct_transforms: int  # Include both transformed extremes in addition to R.
    inverse_transforms: int  # Count one inverse per reference row.
    round_trip_comparisons: int  # Count one comparison per coordinate of each reference row.
    digests: int  # Count the local reference and geometry identities.


@dataclass(frozen=True, slots=True)  # Publish immutable declarative ceilings with no runtime counters.
class PilotBudget:  # Keep per-flow checks and per-method totals available to C5.
    identity: AgendaIdentity  # Bind the budget to validated plan and geometry identities.
    reference_count: int  # Preserve actual R size for work that depends on it.
    reference_ceiling: int  # Preserve the approved maximum R for comparative analytics.
    gene_count: int  # Distinguish per-gene work from per-individual work.
    flows: tuple[FlowBudget, ...]  # Preserve seeded ordinal order for consumers.
    methods: tuple[MethodBudget, ...]  # Preserve one aggregate per method.
    shared_fits: tuple[FitBudget, ...]  # Avoid counting a fit again for each sampling flow.
    geometry: GeometryWork  # Track preparation separately from both evolution and sampling.
    nominal_rows_by_purpose: tuple[tuple[Purpose, int], ...]  # Report final output conditional on completion.
    baseline_proposal_ceiling: int  # Aggregate only proposals across the four baselines.
    fitness_distances_at_reference_ceiling: int  # Preserve the M01 ceiling under the no-recomputation model.

    @property  # Derive the nominal total from the declared purposes.
    def nominal_final_rows(self) -> int:  # Count conditioned output rather than work performed.
        return sum(rows for _, rows in self.nominal_rows_by_purpose)  # Sum only final-row units.


def _count(value: object) -> bool:  # Enforce the exact nonnegative integer type.
    return type(value) is int and value >= 0  # Reject booleans, coercion and negative values.


def remaining_units(scientific_limit: int, used: int, *, operational_limit: int | None = None, requested: int = 0) -> int:  # Preflight one unit without reserving or performing work.
    """Return inclusive remaining capacity before a request, or refuse it if exhausted."""  # Require explicit operational caps to stay within the scientific ceiling.
    if not all(_count(value) for value in (scientific_limit, used, requested)):  # Keep counts strict before comparing them.
        raise PilotBudgetError("BUD-E02")  # Refuse an invalid domain.
    if operational_limit is not None and (not _count(operational_limit) or operational_limit > scientific_limit):  # Keep an operational cap independent and conservative.
        raise PilotBudgetError("BUD-E02")  # Refuse incompatible ceilings.
    limit = scientific_limit if operational_limit is None else operational_limit  # Apply the explicit operational cap when supplied.
    if used > limit:  # Validate already reported work independently of an additional request.
        raise PilotBudgetError("BUD-E03")  # Do not present an overflow as capacity.
    if requested > limit - used:  # Compare the prospective charge against remaining capacity.
        raise PilotBudgetError("BUD-E04")  # Refuse the request without extending the limit.
    return limit - used  # Keep exact-limit observations valid with zero capacity left.


def validate_work_counts(ceiling: WorkCounts, observed: WorkCounts) -> None:  # Check only explicitly observed units.
    """Reconcile a partial set of counts without filling any missing values."""  # Treat None in the ceiling as a unit outside the method.
    if type(ceiling) is not WorkCounts or type(observed) is not WorkCounts:  # Refuse malformed envelopes.
        raise PilotBudgetError("BUD-E02")  # Require the defined unit schema.
    for unit in fields(WorkCounts):  # Validate every comparable unit in the same order.
        limit = getattr(ceiling, unit.name)  # Read applicability and the declared maximum.
        value = getattr(observed, unit.name)  # Preserve an unreported count.
        if limit is not None and not _count(limit):  # Refuse an invalid ceiling even when count is missing.
            raise PilotBudgetError("BUD-E02")  # Keep validity independent of observed work.
        if value is not None:  # Validate only named observations with values.
            if limit is None:  # A count of zero still needs an applicable unit.
                raise PilotBudgetError("BUD-E02")  # Do not convert an observation into an inapplicable field.
            remaining_units(limit, value)  # Enforce type, nonnegativity and the inclusive limit.


def _flow_budget(flow: PilotFlow, r: int, genes: int) -> FlowBudget:  # Convert one validated declaration into operation ceilings.
    if flow.key.method == "M01":  # Count initialization, offspring and conditional fitness separately.
        offspring = flow.generations_after_g0 * flow.offspring_per_generation  # Use the seeded agenda's generation and proposal dimensions.
        initial = flow.output_size  # G0 fills one nominal population by drawing complete lines.
        proposals = initial + offspring  # Count every potential evaluation opportunity, including rejected proposals.
        work = WorkCounts(  # Represent the no-recomputation upper bounds.
            proposals=proposals, initial_proposals=initial, offspring_proposals=offspring, population_states=flow.generations_after_g0 + 1,  # Include G0 separately.
            fitness_evaluations=proposals, fitness_distances=proposals * r, line_draws=initial, fitness_reencodings=proposals,  # Allow at most one extra emitted-coordinate transform per evaluation.
        )  # Keep the evaluation model conditional on admission and distance reuse.
        return FlowBudget(flow, work, proposals)  # A successfully completed schedule uses all its proposals.
    if flow.proposals_per_population is not None:  # Empirical methods prescribe a fixed number of proposals.
        proposals = flow.proposals_per_population  # Preserve the cap as an exact successful schedule.
        work = WorkCounts(proposals=proposals, line_draws=proposals) if flow.key.method == "M02" else WorkCounts(proposals=proposals, gene_draws=proposals * genes)  # Distinguish full-line draws from per-gene draws.
        return FlowBudget(flow, work, proposals)  # Preserve the exact empirical count.
    proposals = flow.attempt_limit  # The two parametric methods share the configured sampling cap.
    components = proposals if flow.key.method == "M05" else None  # Only M05 selects one component per attempt.
    return FlowBudget(flow, WorkCounts(proposals=proposals, component_draws=components, gaussian_draws=proposals * genes), None)  # Keep sampling maxima independent of the number needed to fill the population.


def _sum_work(values: Iterable[WorkCounts]) -> WorkCounts:  # Aggregate matching units without treating missing units as observed zeros.
    work = tuple(values)  # Reuse the small immutable sequence for each unit.
    counters = {}  # Pass only applicable aggregate values to the result.
    for unit in fields(WorkCounts):  # Retain separation across count types.
        comparable = [value for item in work if (value := getattr(item, unit.name)) is not None]  # Exclude inapplicable fields.
        if comparable:  # Keep inapplicable aggregates absent.
            counters[unit.name] = sum(comparable)  # Sum matching units only.
    return WorkCounts(**counters)  # Freeze the resulting analytical ceiling.


def _method_budget(method: str, flows: tuple[FlowBudget, ...]) -> MethodBudget:  # Derive totals for one method from its actual declarations.
    selected = tuple(item for item in flows if item.flow.key.method == method)  # Keep only the requested method's flow budgets.
    fixed = None if selected[0].fixed_proposals is None else sum(item.fixed_proposals for item in selected)  # Preserve fixed totals only for fixed schedules.
    return MethodBudget(method, len(selected), sum(item.flow.output_size for item in selected), _sum_work(item.ceiling for item in selected), fixed)  # Keep nominal rows and work units separate.


def build_pilot_budget(agenda: PilotAgenda) -> PilotBudget:  # Obtain all scientific inputs from a validated seeded agenda.
    """Build nominal output and analytical maxima without executing a flow."""  # Treat each parametric fit as a single shared dependency.
    if type(agenda) is not PilotAgenda:  # Refuse arbitrary substitutes before accessing metadata.
        raise PilotBudgetError("BUD-E01")  # Require the native seeded envelope.
    try:  # Identify the agenda through the property that validates all declarations first.
        agenda_sha256 = agenda.seeded_agenda_sha256  # Reconcile the key–seed associations before using dimensions.
    except PilotPlanError:  # Convert only the known planning diagnostic.
        raise PilotBudgetError("BUD-E01") from None  # Avoid exposing the upstream planning exception.
    configuration = agenda.configuration  # Use the validated closed policy.
    r = agenda.geometry.reference_count  # Account for work that depends on actual R.
    maximum = configuration.reference_ceiling  # Keep the approved maximum visible separately.
    genes = len(configuration.genes)  # Derive the dimensionality from the approved representation.
    identity = AgendaIdentity(configuration.configuration_sha256, agenda_sha256, agenda.geometry.geometry_sha256)  # Freeze the three links needed at observation time.
    flows = tuple(_flow_budget(flow, r, genes) for flow in agenda.flows)  # Reuse nominal limits from individual declarations.
    methods = tuple(_method_budget(method, flows) for method in configuration.methods)  # Preserve method order in the aggregate.
    fits = tuple(  # Count one proposed adjustment per declared plan.
        FitBudget(fit, 1, r * configuration.gmm_components * _GMM_RESPONSIBILITY_PASSES, maximum * configuration.gmm_components * _GMM_RESPONSIBILITY_PASSES)  # Bound component–row evaluations for the historical fixed-pass GMM.
        if fit.method == "M05" else FitBudget(fit, 1, None, None)  # Leave Gaussian responsibility counts inapplicable.
        for fit in agenda.shared_fits  # Count plans rather than the ten sampling links per plan.
    )  # Preserve M04 and M05 order.
    geometry = GeometryWork(1, 2, genes, 3 * genes, r + 2, r, genes * r, 2)  # Keep C1 preparation costs distinct from generation.
    rows_by_purpose = tuple((purpose, sum(flow.output_size for flow in agenda.flows if flow.key.purpose == purpose)) for purpose in configuration.purposes)  # Count conditional final rows per purpose.
    baseline_ceiling = sum(item.ceiling.proposals for item in methods if item.method != "M01")  # Aggregate baseline proposal units only.
    evolution = next(item for item in methods if item.method == "M01")  # Identify the separately budgeted evolutionary method.
    return PilotBudget(identity, r, maximum, genes, flows, methods, fits, geometry, rows_by_purpose, baseline_ceiling, evolution.ceiling.fitness_evaluations * maximum)  # Expose the historical distance ceiling at maximum R.
