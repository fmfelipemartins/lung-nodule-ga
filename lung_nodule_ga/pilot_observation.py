"""Reconcile supplied artificial observations without running or steering the pilot."""  # Keep completed output separate from incomplete or failed work.

from dataclasses import dataclass, fields  # Freeze observations and inspect explicitly reported counters.
from typing import Literal  # Enumerate the distinct completion states.

from .pilot_budget import (  # Reuse the same validated limits and unit definitions.
    AgendaIdentity, FitBudget, FlowBudget, WorkCounts, build_pilot_budget, remaining_units, validate_work_counts,  # Bind observations to the seeded budget.
)  # Keep the observation layer independent of generation.
from .pilot_plan import FlowKey, PilotAgenda  # Use only the declarative agenda and key types.

Status = Literal["not_started", "completed", "incomplete", "interrupted", "failed"]  # Distinguish absence, completion and unsuccessful endings.
_STATUSES = ("not_started", "completed", "incomplete", "interrupted", "failed")  # Validate the exact supported status literals.
_MESSAGES = {  # Fixed messages avoid exposing seeds, identifiers or exception payloads.
    "OBS-E01": "Observação incompatível com a identidade da agenda.",  # Reject an unknown flow, fit, seed or common binding.
    "OBS-E02": "Estrutura, estado ou contagem de observação incompatível.",  # Reject malformed types or counters.
    "OBS-E03": "Contagens observadas inconsistentes.",  # Reject contradictions between units or dispositions.
    "OBS-E04": "Estado de conclusão ou esgotamento incompatível.",  # Keep partial work out of final output.
    "OBS-E05": "Observação duplicada ou dependência de ajuste ausente.",  # Require one snapshot per declaration and a completed sampling dependency.
}  # Keep observation errors independent of resource and planning errors.


class PilotObservationError(ValueError):  # Expose a controlled reconciliation diagnostic.
    """Reject inconsistent evidence without exposing supplied values."""  # Report no results for an invalid snapshot.

    def __init__(self, code: str) -> None:  # Accept an internal observation code.
        self.code = code  # Give integration code a stable category.
        super().__init__(_MESSAGES[code])  # Return only the fixed message.


@dataclass(frozen=True, slots=True, repr=False)  # Keep a flow snapshot immutable without printing its identities.
class FlowObservation:  # Record supplied work and its relationship to the seeded plan.
    identity: AgendaIdentity  # Bind configuration, seeded agenda and geometry.
    key: FlowKey  # Identify the planned flow regardless of report order.
    effective_seed: int  # Confirm the actual declaration rather than deriving a replacement.
    status: Status  # Preserve incomplete, interrupted and failed states separately.
    shared_fit_sha256: str | None = None  # Record the shared dependency only for applicable methods.
    work: WorkCounts = WorkCounts()  # Preserve unreported units as None.
    admissions: int | None = None  # Count all accepted proposals, including nonsurviving offspring.
    rejections: int | None = None  # Count observed rejected proposals separately.
    final_size: int | None = None  # Supply a final population size only for a completed flow.
    budget_exhausted: bool = False  # Distinguish reported exhaustion from other unsuccessful outcomes.
    operational_proposal_limit: int | None = None  # Allow an explicitly smaller operating cap, independent of the scientific limit.


@dataclass(frozen=True, slots=True, repr=False)  # Keep parametric adjustment work outside per-flow snapshots.
class FitObservation:  # Observe a shared fit once under its declarative identity.
    identity: AgendaIdentity  # Bind the same configuration, agenda and geometry as the sampling flows.
    method: str  # Identify the Gaussian or mixture fit declaration.
    plan_sha256: str  # Bind the observation to its deterministic plan.
    status: Status  # Distinguish completed adjustment from an interrupted or failed attempt.
    adjustments: int | None = None  # Report observed attempts without assuming a completed one.
    responsibilities: int | None = None  # Report GMM component–row work when observed.


@dataclass(frozen=True, slots=True, repr=False)  # Return the reconciled snapshot without altering observation order.
class PilotObservations:  # Preserve unsuccessful observations as supplied by the producer.
    identity: AgendaIdentity  # Carry the common binding once for the snapshot.
    flows: tuple[FlowObservation, ...]  # Keep every supplied flow observation.
    shared_fits: tuple[FitObservation, ...]  # Keep one observation per supplied adjustment plan.
    unreported_flows: int  # Distinguish an absent report from an explicit not-started report.

    @property  # Derive an output total only from complete observations.
    def completed_rows(self) -> int:  # Report validated final output without counting accumulated admissions.
        return sum(item.final_size for item in self.flows if item.status == "completed")  # Use only final sizes proven present in reconciliation.


def _require(condition: bool, code: str) -> None:  # Apply a controlled guard without inspecting exception payloads.
    if not condition:  # Stop at the first incompatible part of a snapshot.
        raise PilotObservationError(code)  # Report a fixed diagnostic.


def _check_identity(actual: AgendaIdentity, expected: AgendaIdentity) -> None:  # Verify concrete strings before comparing any binding.
    _require(type(actual) is AgendaIdentity, "OBS-E01")  # Refuse a lookalike identity envelope.
    identifiers = (actual.configuration_sha256, actual.seeded_agenda_sha256, actual.geometry_sha256)  # Read only the three necessary digest fields.
    _require(all(type(identifier) is str for identifier in identifiers) and actual == expected, "OBS-E01")  # Match the complete bound identity.


def _check_status(status: Status) -> None:  # Validate before applying outcome-specific conditions.
    _require(type(status) is str and status in _STATUSES, "OBS-E02")  # Refuse unsupported or coerced states.


def _check_counts(*counts: int | None) -> None:  # Allow missing observations and require strict types for those provided.
    _require(all(value is None or (type(value) is int and value >= 0) for value in counts), "OBS-E02")  # Keep zero distinct from a missing value.


def _check_fit(item: FitObservation, budget: FitBudget) -> None:  # Validate the one allowed observed adjustment separately from sampling.
    _check_status(item.status)  # Recognize the declared adjustment outcome.
    _check_counts(item.adjustments, item.responsibilities)  # Refuse negative or coerced values.
    if item.adjustments is not None:  # Preserve unknown adjustment counts in partial reports.
        remaining_units(budget.adjustment_limit, item.adjustments)  # Enforce the single shared adjustment cap.
    if item.responsibilities is not None:  # Only M05 can report this unit.
        _require(budget.responsibilities is not None, "OBS-E02")  # Reject Gaussian responsibility work even if it is zero.
        remaining_units(budget.responsibilities, item.responsibilities)  # Enforce the actual-reference work ceiling.
        _require(item.adjustments != 0 or item.responsibilities == 0, "OBS-E03")  # Require a started adjustment for positive work when its count is known.
    if item.status == "not_started":  # An explicit not-started report contains no observations of work.
        _require(item.adjustments is None and item.responsibilities is None, "OBS-E04")  # Distinguish no observation from a reported zero.
    if item.status == "completed":  # Claim success only after the shared adjustment has been observed.
        _require(item.adjustments == 1, "OBS-E04")  # Keep model readiness tied to exactly one observed adjustment.


def _check_work_relations(item: FlowObservation, limit: FlowBudget, r: int, genes: int) -> None:  # Reconcile known counts without inventing values for missing measurements.
    work = item.work  # Keep observed counts separate from both the plan and the ceiling.
    proposals = work.proposals  # Read the observed attempts started, if available.
    complete = item.status == "completed"  # Use exact relationships only when the flow finished.
    if proposals is not None:  # Preserve partial dispositions if an attempt was interrupted.
        disposed = sum(value for value in (item.admissions, item.rejections) if value is not None)  # Count only known outcomes.
        _require(disposed <= proposals, "OBS-E03")  # Refuse more outcomes than attempts.
        phased = sum(value for value in (work.initial_proposals, work.offspring_proposals) if value is not None)  # Count M01 phases independently.
        _require(phased <= proposals, "OBS-E03")  # Refuse phase counts incompatible with the total.
    if work.population_states:  # Each observed state requires its full planned set of submitted proposals.
        initial = limit.flow.output_size  # A recorded G0 requires the complete initialization batch.
        offspring = (work.population_states - 1) * limit.flow.offspring_per_generation  # Count completed descendant batches only.
        _require(proposals is None or proposals >= initial + offspring, "OBS-E03")  # Reject a state that precedes its required proposals.
        _require(work.initial_proposals is None or work.initial_proposals == initial, "OBS-E03")  # Reconcile G0 against any reported phase count.
        _require(work.offspring_proposals is None or work.offspring_proposals >= offspring, "OBS-E03")  # Reconcile later states against the descendant count.
    if work.fitness_evaluations is not None:  # Bound reported fitness work without treating rejected children as evaluated.
        if proposals is not None:  # Require a proposal for each evaluation.
            _require(work.fitness_evaluations <= proposals, "OBS-E03")  # Enforce the no-recomputation model.
        if item.admissions is not None:  # Reconcile against known rather than assumed admissions.
            _require(work.fitness_evaluations <= item.admissions, "OBS-E03")  # Require admission before fitness.
    reconstruction_base = work.fitness_evaluations if complete else proposals  # Allow partial work on an attempt that has not yet finished.
    for value, basis, factor in (  # Compare only pairs of known values in their own units.
        (work.line_draws, work.initial_proposals if limit.flow.key.method == "M01" else proposals, 1),  # Count complete-line draws in the applicable phase.
        (work.gene_draws, proposals, genes), (work.component_draws, proposals, 1), (work.gaussian_draws, proposals, genes),  # Bind observed sampling work to its attempts.
        (work.fitness_distances, reconstruction_base, r),  # Use one reference pass per finished evaluation under the analytical model.
    ):  # Let an interrupted attempt have fewer completed draws or distances.
        if value is not None and basis is not None:  # Preserve unreported measurements as None.
            bound = basis * factor  # Calculate the comparable count for known work.
            _require(value == bound if complete else value <= bound, "OBS-E03")  # Require exact accounting only for completed work.
    if work.fitness_reencodings is not None and reconstruction_base is not None:  # Allow reuse of an already computed emitted-coordinate transform.
        _require(work.fitness_reencodings <= reconstruction_base, "OBS-E03")  # Count at most one additional transform per applicable attempt or evaluation.


def _check_completion(item: FlowObservation, limit: FlowBudget, available: int | None) -> None:  # Distinguish final output from partial execution.
    work = item.work  # Keep all reported counts together for the completion checks.
    size = limit.flow.output_size  # Use the planned complete population size.
    if item.status != "completed":  # Reserve final population size for a completed flow.
        _require(item.final_size is None, "OBS-E04")  # Preserve admissions as partial evidence instead of final output.
    if item.status == "not_started":  # Separate an explicit starting state from attempted work with zero counts.
        amounts = (item.admissions, item.rejections, *(getattr(work, unit.name) for unit in fields(WorkCounts)))  # Inspect only registered work units.
        _require(all(value is None for value in amounts), "OBS-E04")  # Reject observed values on an unstarted flow.
    if item.budget_exhausted:  # Require an unsuccessful outcome and documented absence of remaining capacity.
        _require(item.status in ("incomplete", "interrupted", "failed") and available == 0, "OBS-E04")  # Keep exhaustion separate from ordinary completion.
    if item.status != "completed":  # Preserve valid partial or unsuccessful evidence without filling any counts.
        return  # Leave completion-specific checks to completed observations.
    _require(item.final_size == size and work.proposals is not None and item.admissions is not None and item.rejections is not None, "OBS-E04")  # Require complete output and an observed disposition.
    _require(item.admissions + item.rejections == work.proposals and item.admissions >= size, "OBS-E04")  # Reconcile all proposals and require sufficient admitted individuals.
    _require(limit.fixed_proposals is None or work.proposals == limit.fixed_proposals, "OBS-E04")  # Enforce the complete method schedule when fixed.
    if limit.flow.key.method == "M01":  # Separate accumulated admissions from the final surviving population.
        _require(work.initial_proposals == limit.ceiling.initial_proposals and work.offspring_proposals == limit.ceiling.offspring_proposals and work.population_states == limit.ceiling.population_states, "OBS-E04")  # Require the complete G0 and offspring sequence.
        _require(item.rejections <= work.offspring_proposals, "OBS-E04")  # Require the initial reference population to have been admitted.
        _require(work.fitness_evaluations == item.admissions, "OBS-E04")  # Require one reported objective pair per admitted evolutionary proposal under the no-recomputation model.
    else:  # Successful sampling stops when the population reaches N.
        _require(item.admissions == size, "OBS-E04")  # Refuse surplus admissions or retroactive replacement.


def _check_flow(item: FlowObservation, limit: FlowBudget, r: int, genes: int) -> None:  # Verify observed identity, limits and completion without deriving new scientific work.
    _check_status(item.status)  # Refuse unsupported outcome labels.
    _check_counts(item.admissions, item.rejections, item.final_size)  # Preserve zero, missing and invalid values distinctly.
    _require(type(item.budget_exhausted) is bool, "OBS-E02")  # Avoid coerced exhaustion flags.
    validate_work_counts(limit.ceiling, item.work)  # Apply method applicability and exact scientific ceilings.
    if limit.flow.key.method != "M01" and item.admissions is not None:  # A baseline stops admitting once it fills its population, even if later work fails.
        remaining_units(limit.flow.output_size, item.admissions)  # Keep the admission limit separate from the proposal ceiling.
    used = 0 if item.work.proposals is None else item.work.proposals  # Use zero only to validate a cap without asserting any work was observed.
    available = remaining_units(limit.ceiling.proposals, used, operational_limit=item.operational_proposal_limit)  # Enforce the optional explicit operational cap.
    _check_work_relations(item, limit, r, genes)  # Reconcile relationships between known observations.
    _check_completion(item, limit, None if item.work.proposals is None else available)  # Require observed work before inferring exhausted capacity.


def reconcile_observations(agenda: PilotAgenda, flows: tuple[FlowObservation, ...] = (), shared_fits: tuple[FitObservation, ...] = ()) -> PilotObservations:  # Validate one supplied snapshot in memory.
    """Return ordered observations, including failures, bound to a validated artificial agenda."""  # Leave missing reports unreported.
    budget = build_pilot_budget(agenda)  # Anchor all limits and identifiers in the actual seeded agenda.
    _require(type(flows) is tuple and type(shared_fits) is tuple, "OBS-E02")  # Accept only immutable observation collections.
    fit_limits = {item.plan.method: item for item in budget.shared_fits}  # Index the two shared fit declarations.
    fit_states = {}  # Record each reported adjustment outcome once.
    for item in shared_fits:  # Reconcile reported fits independently of sampling flow order.
        _require(type(item) is FitObservation, "OBS-E02")  # Refuse foreign observation envelopes.
        _check_identity(item.identity, budget.identity)  # Confirm all common agenda identities.
        _require(type(item.method) is str and item.method in fit_limits and type(item.plan_sha256) is str, "OBS-E01")  # Match a planned method and typed fit identity.
        limit = fit_limits[item.method]  # Retrieve only the fit already present in the budget.
        _require(item.plan_sha256 == limit.plan.plan_sha256, "OBS-E01")  # Refuse cross-plan observations.
        _require(item.method not in fit_states, "OBS-E05")  # Prohibit duplicate reports from inflating adjustment counts.
        _check_fit(item, limit)  # Reconcile counts and readiness to sample.
        fit_states[item.method] = item.status  # Preserve the reported outcome without marking a failure as successful.
    limits = {(item.flow.key.method, item.flow.key.main_seed, item.flow.key.purpose): item for item in budget.flows}  # Index logical identities without applying the seed codec to reports.
    seen = set()  # Reject repeated observations without dropping any of them silently.
    for item in flows:  # Preserve the supplied order of report evidence.
        _require(type(item) is FlowObservation, "OBS-E02")  # Require a native flow observation.
        _check_identity(item.identity, budget.identity)  # Confirm the three common identities.
        _require(type(item.key) is FlowKey, "OBS-E01")  # Verify the key envelope before accessing fields.
        key = (item.key.method, item.key.main_seed, item.key.purpose)  # Compare the exact logical identity tuple.
        _require(type(key[0]) is str and type(key[1]) is int and type(key[2]) is str and key in limits, "OBS-E01")  # Refuse invalid keys before indexing.
        limit = limits[key]  # Retrieve the declaration and its scientific work ceilings.
        _require(type(item.effective_seed) is int and item.effective_seed == limit.flow.effective_seed, "OBS-E01")  # Require the planned effective seed without correction.
        _require((item.shared_fit_sha256 is None or type(item.shared_fit_sha256) is str) and item.shared_fit_sha256 == limit.flow.shared_fit_sha256, "OBS-E01")  # Reconcile adjustment links even for unsuccessful flows.
        _require(key not in seen, "OBS-E05")  # Refuse duplicate reports by logical key.
        _check_flow(item, limit, budget.reference_count, budget.gene_count)  # Verify the snapshot without drawing, filtering or executing anything.
        if item.shared_fit_sha256 is not None:  # Require an actual ready adjustment before any reported sampling work.
            amounts = (item.work.proposals, item.work.component_draws, item.work.gaussian_draws, item.admissions, item.rejections)  # Use positive evidence even when the total attempt count was not reported.
            if item.status == "completed" or any(value is not None and value > 0 for value in amounts):  # A failed preflight may have no sampling work.
                _require(fit_states.get(item.key.method) == "completed", "OBS-E05")  # Prevent treating a failed or missing fit as ready.
        seen.add(key)  # Keep the key of each validated observation.
    return PilotObservations(budget.identity, flows, shared_fits, len(limits) - len(seen))  # Preserve failures and count only absent flow reports as unreported.
