"""Exercise observation reconciliation with scripted artificial reports."""  # Keep every scenario outside the scientific runtime.

from dataclasses import replace  # Adulterate independent fixture snapshots.
import random  # Provide a scoped sentinel for accidental RNG access.

import pytest  # Check controlled refusals and restore sentinels.

from lung_nodule_ga import pilot_budget as budgeting, pilot_observation as observing, pilot_plan as plan  # Use the planning, budget and observation interfaces only.

Scenario = tuple[plan.PilotAgenda, budgeting.PilotBudget]  # Share one valid artificial scope.


@pytest.fixture(scope="module")  # Prepare an immutable test agenda without running any declared work.
def scenario() -> Scenario:  # Give tests common identifiers and the actual reference size.
    geometry = plan.GeometryBinding(  # Declare a wholly artificial geometry.
        "pilot-geometry-v0.1-candidate", "lung-nodule-ga-pilot-input-artificial-v0.2", "artificial", "C4-INVENTED",  # Bind the synthetic scope.
        "c" * 64, "d" * 64, ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume"), 512,  # Use fabricated hashes and no records.
    )  # Keep all observations independent of protected data.
    agenda = plan.build_pilot_agenda(plan.PilotConfiguration(), geometry)  # Build and validate a real declarative fixture.
    return agenda, budgeting.build_pilot_budget(agenda)  # Retain the identifiers for observations.


def _flow(scenario: Scenario, method: str, *, index: int = 0, **changes: object) -> observing.FlowObservation:  # Bind one scripted observation to an approved flow.
    _, budget = scenario  # Read the trusted metadata from the existing budget.
    flow = tuple(item.flow for item in budget.flows if item.flow.key.method == method)[index]  # Choose an explicitly indexed declaration in this method.
    base = observing.FlowObservation(budget.identity, flow.key, flow.effective_seed, "not_started", flow.shared_fit_sha256)  # Start without any observed work.
    return replace(base, **changes)  # Apply the selected measured or malformed values to the test snapshot.


def _fit(scenario: Scenario, method: str, **changes: object) -> observing.FitObservation:  # Bind one scripted fit report to the shared plan.
    _, budget = scenario  # Retrieve the plan's actual scope.
    fit = next(item.plan for item in budget.shared_fits if item.plan.method == method)  # Find the single corresponding plan.
    return replace(observing.FitObservation(budget.identity, method, fit.plan_sha256, "completed", 1), **changes)  # Use one observed adjustment unless testing a different outcome.


def _reject(scenario: Scenario, code: str, flows: tuple[observing.FlowObservation, ...] = (), fits: tuple[observing.FitObservation, ...] = ()) -> None:  # Verify either planning-limit or observation refusals.
    with pytest.raises((observing.PilotObservationError, budgeting.PilotBudgetError)) as error:  # Fail on unexpected exception types or acceptance.
        observing.reconcile_observations(scenario[0], flows, fits)  # Exercise the real reconciler.
    assert error.value.code == code  # Require the intended invariant or limit.


def test_records_completed_evolution_and_empirical_population(scenario: Scenario) -> None:  # Preserve actual fitness work and separate admissions from final output.
    evolution = _flow(  # Model more admissions than survive the final state.
        scenario, "M01", status="completed", admissions=1000, rejections=344, final_size=64,  # Set the exact disposition without pretending every proposal was evaluated.
        work=budgeting.WorkCounts(proposals=1344, initial_proposals=64, offspring_proposals=1280, population_states=21, fitness_evaluations=1000, fitness_distances=512000, line_draws=64, fitness_reencodings=25),  # Report observed, lower-than-ceiling fitness work.
    )  # Keep the final population distinct from all admitted candidates.
    empirical = _flow(scenario, "M03", status="completed", work=budgeting.WorkCounts(proposals=64, gene_draws=192), admissions=64, rejections=0, final_size=64)  # Report the entire marginal sample with zero actual rejections.
    result = observing.reconcile_observations(scenario[0], (empirical, evolution))  # Preserve the supplied observation order.
    assert result.identity == scenario[1].identity and result.flows == (empirical, evolution)  # Keep exact scope and reports.
    assert result.completed_rows == 128 and result.unreported_flows == 48  # Count final output, not all admissions.
    assert result.flows[0].rejections == 0 and result.flows[0].work.fitness_evaluations is None  # Distinguish a measured zero and an inapplicable unit.


def test_uses_two_shared_fits_without_recounting_sampling_links(scenario: Scenario) -> None:  # A completed adjustment may serve more than one reporting flow.
    fits = (_fit(scenario, "M04"), _fit(scenario, "M05", responsibilities=51 * 512 * 3))  # Report each adjustment only once.
    gaussian = _flow(scenario, "M04", status="completed", work=budgeting.WorkCounts(proposals=65, gaussian_draws=195), admissions=64, rejections=1, final_size=64)  # Complete Gaussian sampling under its nominal cap.
    mixtures = tuple(_flow(scenario, "M05", index=index, status="completed", work=budgeting.WorkCounts(proposals=66, component_draws=66, gaussian_draws=198), admissions=64, rejections=2, final_size=64) for index in (0, 1))  # Reuse the single mixture fit across two observations.
    result = observing.reconcile_observations(scenario[0], (gaussian, *mixtures), fits)  # Vary proposal counts while preserving the fixed output size.
    assert result.shared_fits == fits and result.completed_rows == 192  # Preserve explicit adjustments and three complete populations.
    assert sum(item.adjustments for item in result.shared_fits) == 2  # Count the two actual reports rather than the three sampling links.


def test_preserves_partial_failures_and_unreported_counts(scenario: Scenario) -> None:  # Keep outcomes and measured zeros visible without inventing final output.
    incomplete = _flow(scenario, "M02", status="incomplete", work=budgeting.WorkCounts(proposals=10, line_draws=10), admissions=3, rejections=0)  # Leave the remaining dispositions genuinely unknown.
    interrupted = _flow(scenario, "M03", status="interrupted", work=budgeting.WorkCounts(proposals=2, gene_draws=4), admissions=1)  # Allow a partial attempt and an unreported rejection count.
    failed = _flow(scenario, "M04", status="failed", work=budgeting.WorkCounts(proposals=0))  # Retain a failure before sampling despite an explicit zero.
    idle = _flow(scenario, "M05")  # Provide an explicit not-started observation.
    fit_failure = _fit(scenario, "M04", status="failed")  # Preserve failure of the shared preparation rather than treating it as ready.
    result = observing.reconcile_observations(scenario[0], (incomplete, interrupted, failed, idle), (fit_failure,))  # Preserve all supplied reports.
    assert result.flows == (incomplete, interrupted, failed, idle) and result.shared_fits == (fit_failure,)  # Preserve every unsuccessful or unstarted outcome.
    assert result.completed_rows == 0 and result.unreported_flows == 46  # Keep missing reports distinct from known states.
    assert failed.work.proposals == 0 and idle.work.proposals is None and interrupted.rejections is None  # Distinguish observed zero from unknown work.


@pytest.mark.parametrize("field", ("configuration_sha256", "seeded_agenda_sha256", "geometry_sha256"))  # Guard each part of the common identity independently.
def test_rejects_incorrect_identity(scenario: Scenario, field: str) -> None:  # Preserve every other declared identifier.
    wrong_identity = replace(scenario[1].identity, **{field: "e" * 64})  # Use well-formed but mismatched invented evidence.
    _reject(scenario, "OBS-E01", (_flow(scenario, "M01", identity=wrong_identity),))  # Refuse an observation outside the exact binding.


@pytest.mark.parametrize(("field", "value"), (("effective_seed", -1), ("effective_seed", True), ("key", plan.FlowKey("M06", 101, "discriminator-fit")), ("shared_fit_sha256", None)))  # Reject an incompatible seed, key or declared fit link.
def test_rejects_incorrect_flow_declaration(scenario: Scenario, field: str, value: object) -> None:  # Keep the flow scope otherwise legitimate.
    _reject(scenario, "OBS-E01", (_flow(scenario, "M05", **{field: value}),))  # Require an exact seeded flow association.


@pytest.mark.parametrize(("work", "admissions", "code"), (  # Check work limits and relational consistency for partial observations.
    (budgeting.WorkCounts(proposals=-1), None, "BUD-E02"), (budgeting.WorkCounts(proposals=True), None, "BUD-E02"),  # Reject negative and Boolean counts.
    (budgeting.WorkCounts(proposals=65), None, "BUD-E03"), (budgeting.WorkCounts(proposals=1, gaussian_draws=0), None, "BUD-E02"),  # Enforce the cap and method applicability.
    (budgeting.WorkCounts(proposals=1), 2, "OBS-E03"), (budgeting.WorkCounts(proposals=1, line_draws=2), None, "OBS-E03"),  # Reject impossible relationships below individual ceilings.
    (budgeting.WorkCounts(proposals=1), 1.0, "OBS-E02"),  # Disallow numeric coercion for reported dispositions.
))  # Preserve whether the conflict is structural, budgetary or relational.
def test_rejects_invalid_observed_work(scenario: Scenario, work: budgeting.WorkCounts, admissions: int | None, code: str) -> None:  # Report otherwise correctly bound work.
    _reject(scenario, code, (_flow(scenario, "M02", status="incomplete", work=work, admissions=admissions),))  # Require the targeted guard.


def test_applies_capacity_and_preserves_exhaustion(scenario: Scenario) -> None:  # Reconcile a partial parametric flow at both budget boundaries.
    fit = _fit(scenario, "M05")  # Observe the required shared fit once.
    partial = _flow(scenario, "M05", status="incomplete", work=budgeting.WorkCounts(proposals=3200), admissions=63, rejections=3137, budget_exhausted=True)  # Exhaust the scientific ceiling without producing 64 admitted rows.
    result = observing.reconcile_observations(scenario[0], (partial,), (fit,))  # Accept exclusive capacity use and preserve the unsuccessful outcome.
    assert result.completed_rows == 0 and result.flows[0].budget_exhausted is True  # Refuse to present an exhausted partial population as final.
    capped = replace(partial, work=budgeting.WorkCounts(proposals=10), admissions=3, rejections=7, operational_proposal_limit=10)  # Reach a smaller explicit operating cap.
    assert observing.reconcile_observations(scenario[0], (capped,), (fit,)).flows == (capped,)  # Accept the exact operational ceiling.
    _reject(scenario, "BUD-E03", (replace(capped, operational_proposal_limit=9),), (fit,))  # Refuse overrunning an operational cap within the scientific maximum.
    _reject(scenario, "OBS-E04", (replace(capped, operational_proposal_limit=11),), (fit,))  # Refuse a claim of exhaustion with capacity remaining.
    _reject(scenario, "OBS-E04", (replace(capped, work=budgeting.WorkCounts(), admissions=None, rejections=None),), (fit,))  # Require an observed total before treating a limit as exhausted.


def test_refuses_surplus_admissions_even_on_partial_sampling(scenario: Scenario) -> None:  # Sampling stops accepting individuals at the nominal population size.
    fit = _fit(scenario, "M04")  # Keep the declared Gaussian dependency satisfied.
    partial = _flow(scenario, "M04", status="interrupted", work=budgeting.WorkCounts(proposals=65), admissions=65, rejections=0)  # Exceed N without exceeding the attempt ceiling.
    _reject(scenario, "BUD-E03", (partial,), (fit,))  # Enforce the admission ceiling independently of completion.


def test_refuses_mislabeled_completion(scenario: Scenario) -> None:  # Guard complete results without overwriting partial evidence.
    partial = _flow(scenario, "M02", status="incomplete", work=budgeting.WorkCounts(proposals=63), admissions=63, rejections=0)  # Create a partial empirical population.
    _reject(scenario, "OBS-E04", (replace(partial, final_size=63),))  # A partial result has no final population field.
    _reject(scenario, "OBS-E04", (replace(partial, status="completed", final_size=64),))  # Relabeling cannot complete the exact schedule.
    _reject(scenario, "OBS-E04", (_flow(scenario, "M02", work=budgeting.WorkCounts(proposals=0)),))  # An explicit zero is a report and does not belong to not-started state.
    false_g0 = _flow(scenario, "M01", status="interrupted", work=budgeting.WorkCounts(proposals=63, population_states=1))  # Claim an initial state before its required proposals.
    _reject(scenario, "OBS-E03", (false_g0,))  # Reject an impossible observed state count.


def test_refuses_duplicate_or_missing_fit_evidence(scenario: Scenario) -> None:  # Declared fit references alone cannot establish readiness.
    fit = _fit(scenario, "M05")  # Construct one valid completion report.
    sample = _flow(scenario, "M05", status="interrupted", work=budgeting.WorkCounts(component_draws=1))  # Observe positive sampling work while leaving the total unknown.
    _reject(scenario, "OBS-E05", (sample,))  # Require the shared fit even if the proposal count is unknown.
    _reject(scenario, "OBS-E05", (sample,), (replace(fit, status="failed"),))  # A failed fit cannot support reported sampling.
    _reject(scenario, "OBS-E05", (), (fit, fit))  # Prevent counting duplicate fit records.
    _reject(scenario, "OBS-E05", (sample, sample), (fit,))  # Prevent repeated snapshots of the same flow.
    _reject(scenario, "BUD-E03", (), (replace(fit, responsibilities=51 * 512 * 3 + 1),))  # Bound the shared GMM work by the actual reference size.


def test_reconciliation_leaves_agenda_and_seeds_unchanged(scenario: Scenario, monkeypatch: pytest.MonkeyPatch) -> None:  # Verify that observation neither uses an RNG nor modifies the seeded declarations.
    agenda, budget = scenario  # Save the trusted baseline binding and seed order.
    before = (agenda.seeded_agenda_sha256, agenda.flows, tuple(plan.derive_pilot_seed(flow.key) for flow in agenda.flows), random.getstate())  # Capture the actual deterministic associations and global state.
    def forbidden(*args: object, **kwargs: object) -> None:  # Fail immediately on RNG construction or a global draw.
        pytest.fail("C4 attempted to use a generator RNG")  # Keep the sentinel scoped to reconciliation.
    with monkeypatch.context() as patch:  # Restore normal random APIs after the assertion.
        patch.setattr(random, "Random", forbidden)  # Catch initialization of a private stream.
        patch.setattr(random, "random", forbidden)  # Catch an ordinary global draw.
        result = observing.reconcile_observations(agenda, (_flow(scenario, "M01"),))  # Reconcile the same immutable agenda with the sentinels armed.
    after = (agenda.seeded_agenda_sha256, agenda.flows, tuple(plan.derive_pilot_seed(flow.key) for flow in agenda.flows), random.getstate())  # Recheck seeds, declarations, binding and global state.
    assert after == before and result.identity == budget.identity  # Verify pure observation within the exercised path.
