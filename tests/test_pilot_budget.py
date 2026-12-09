"""Verify analytical work units against artificial seeded planning inputs."""  # Keep C3 tests independent of generative methods.

from collections import Counter  # Reconcile the number of flow links to each fit.
from dataclasses import replace  # Alter only isolated test declarations.

import pytest  # Exercise parameterized guards and artificial dimensions.

from lung_nodule_ga import pilot_budget as budgeting, pilot_plan as plan  # Use only the authorized planning and budgeting interfaces.


def _agenda(r: int = 640) -> plan.PilotAgenda:  # Build a genuine plan with invented metadata and no rows.
    geometry = plan.GeometryBinding(  # Bind the budget to an artificial reference envelope.
        "pilot-geometry-v0.1-candidate", "lung-nodule-ga-pilot-input-artificial-v0.2", "artificial", "C3-INVENTED",  # Give the known scope and a fake source.
        "a" * 64, "b" * 64, ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume"), r,  # Declare invented hashes, axes, and the size under test.
    )  # Keep data and models outside the fixture.
    return plan.build_pilot_agenda(plan.PilotConfiguration(), geometry)  # Construct the authenticated-by-structure seeded declaration.


@pytest.fixture(scope="module")  # Share one immutable budget at the approved reference ceiling.
def budget() -> budgeting.PilotBudget:  # Use the normal budgeting entry point.
    return budgeting.build_pilot_budget(_agenda())  # Verify the nominal protocol with no observed execution.


def test_seeded_agenda_and_nominal_outputs(budget: budgeting.PilotBudget) -> None:  # Reconcile all agenda axes and the conditional final rows.
    agenda = _agenda()  # Rebuild an equivalent declaration independently of the budget.
    assert tuple(item.flow for item in budget.flows) == agenda.flows  # Preserve all logical keys, limits and seeds in the original order.
    assert budget.identity == budgeting.AgendaIdentity(agenda.configuration.configuration_sha256, agenda.seeded_agenda_sha256, agenda.geometry.geometry_sha256)  # Preserve all three observation links.
    assert len(budget.flows) == 50 and Counter(item.flow.key.main_seed for item in budget.flows) == dict.fromkeys((101, 203, 307, 409, 503), 10)  # Verify fifty flows across five design seeds.
    assert Counter(item.flow.key.purpose for item in budget.flows) == {"discriminator-fit": 25, "discriminator-test": 25}  # Preserve the two balanced purposes.
    assert tuple((method.method, method.flow_count, method.nominal_final_rows) for method in budget.methods) == tuple((method, 10, 640) for method in ("M01", "M02", "M03", "M04", "M05"))  # Verify per-method populations and nominal lines.
    assert budget.nominal_rows_by_purpose == (("discriminator-fit", 1600), ("discriminator-test", 1600))  # Preserve the conditional lines for each purpose.
    assert budget.nominal_final_rows == 3200  # Sum final rows separately from proposal maxima.


def test_evolutionary_ceilings(budget: budgeting.PilotBudget) -> None:  # Reconcile the accepted M01 aggregate without counting rejected proposals as evaluated.
    evolution = budget.methods[0]  # Read the evolutionary method separately.
    assert evolution.fixed_proposals == 13_440  # Include initialization and descendants in the completed schedule.
    assert evolution.ceiling == budgeting.WorkCounts(  # Check each independent aggregate unit.
        proposals=13_440, initial_proposals=640, offspring_proposals=12_800, population_states=210,  # Account for ten G0 states and 200 subsequent states.
        fitness_evaluations=13_440, fitness_distances=8_601_600, line_draws=640, fitness_reencodings=13_440,  # Bound fitness work and possible additional emitted-coordinate transforms.
    )  # Treat the evaluation-related fields as ceilings.
    assert budget.fitness_distances_at_reference_ceiling == 8_601_600  # Preserve the historical distance ceiling.
    first = budget.flows[0]  # Check the per-flow constraint handed to C5.
    assert (first.flow.generations_after_g0, first.flow.offspring_per_generation, first.ceiling.initial_proposals, first.ceiling.population_states) == (20, 64, 64, 21)  # Preserve the actual evolution dimensions.


def test_baseline_ceilings_and_adjustment_dependencies(budget: budgeting.PilotBudget) -> None:  # Reconcile proposal limits independently of draws, fitness or final rows.
    joint, marginal, gaussian, mixture = budget.methods[1:]  # Separate all four baseline models.
    assert joint.fixed_proposals == marginal.fixed_proposals == 640  # Require exactly 64 proposals per successful empirical call.
    assert joint.ceiling == budgeting.WorkCounts(proposals=640, line_draws=640)  # Count whole lines only.
    assert marginal.ceiling == budgeting.WorkCounts(proposals=640, gene_draws=1920)  # Count three independent gene draws per proposed individual.
    assert gaussian.fixed_proposals is None and mixture.fixed_proposals is None  # Keep parametric proposals as maxima rather than fixed counts.
    assert gaussian.ceiling == budgeting.WorkCounts(proposals=32_000, gaussian_draws=96_000)  # Count Gaussian variates separately.
    assert mixture.ceiling == budgeting.WorkCounts(proposals=32_000, gaussian_draws=96_000, component_draws=32_000)  # Distinguish component selections from Gaussian variates.
    assert budget.baseline_proposal_ceiling == 65_280  # Sum only the four proposal ceilings.
    assert tuple((item.plan.method, item.adjustment_limit, item.responsibilities) for item in budget.shared_fits) == (("M04", 1, None), ("M05", 1, 97_920))  # Account for one fit each and GMM responsibilities only.
    links = Counter(item.flow.shared_fit_sha256 for item in budget.flows)  # Count flow links without counting new adjustments.
    assert links == {None: 30, **{item.plan.plan_sha256: 10 for item in budget.shared_fits}}  # Verify ten sampling links for each single shared fit.


@pytest.mark.parametrize("r", (512, 640))  # Exercise both approved reference size boundaries.
def test_reference_size_changes_only_relevant_work(r: int) -> None:  # Check actual versus normative reference maxima.
    budget = budgeting.build_pilot_budget(_agenda(r))  # Use an invented reference of the requested cardinality.
    assert (budget.reference_count, budget.reference_ceiling, budget.gene_count) == (r, 640, 3)  # Preserve actual size and the approved ceiling independently.
    assert budget.methods[0].ceiling.fitness_distances == 13_440 * r and budget.fitness_distances_at_reference_ceiling == 8_601_600  # Scale actual-reference fitness work only.
    assert budget.shared_fits[1].responsibilities == 51 * r * 3 and budget.shared_fits[1].responsibilities_at_reference_ceiling == 97_920  # Preserve the historical GMM pass hypothesis.
    assert budget.geometry == budgeting.GeometryWork(1, 2, 3, 9, r + 2, r, 3 * r, 2)  # Check every independent C1 preparation unit.
    assert budget.baseline_proposal_ceiling == 65_280 and budget.nominal_final_rows == 3200  # Keep proposal and final-row limits independent of r.


def test_refuses_a_tampered_seeded_agenda() -> None:  # Ensure a budget derives only from a fully validated agenda.
    agenda = _agenda()  # Start from a genuine artificial declaration.
    invalid = replace(agenda, flows=(replace(agenda.flows[0], effective_seed=True), *agenda.flows[1:]))  # Alter one seed without changing nominal dimensions.
    with pytest.raises(budgeting.PilotBudgetError) as error:  # Require the local budget diagnostic.
        budgeting.build_pilot_budget(invalid)  # Try to build against the incompatible agenda.
    assert error.value.code == "BUD-E01"  # Refuse the scientific source before calculating the budget.


def test_observed_work_is_not_filled_from_the_ceiling(budget: budgeting.PilotBudget) -> None:  # Reconcile reported units without copying nominal values.
    ceiling = budget.flows[0].ceiling  # Use M01's actual-reference limits.
    observed = budgeting.WorkCounts(proposals=64, line_draws=64, fitness_evaluations=0)  # Explicitly report zero evaluations and leave distances unknown.
    budgeting.validate_work_counts(ceiling, observed)  # Validate without materializing an output count.
    assert observed.fitness_evaluations == 0 and observed.fitness_distances is None and ceiling.fitness_evaluations == 1344  # Preserve zero, missing and maximum separately.


@pytest.mark.parametrize(("limit", "used", "operational", "charge", "code"), (  # Exercise invalid values, incompatible caps, overflow and exhaustion.
    (-1, 0, None, 0, "BUD-E02"), (10, True, None, 0, "BUD-E02"), (10, 1.0, None, 0, "BUD-E02"),  # Reject invalid scalar types.
    (10, 0, -1, 0, "BUD-E02"), (10, 0, 11, 0, "BUD-E02"), (10, 0, None, -1, "BUD-E02"),  # Reject invalid caps and charges.
    (10, 11, None, 0, "BUD-E03"), (10, 9, 8, 0, "BUD-E03"),  # Detect an already exceeded scientific or operational cap.
    (10, 10, None, 1, "BUD-E04"), (10, 7, 8, 2, "BUD-E04"),  # Refuse requests beyond remaining capacity.
))  # Keep the diagnostic expectations explicit.
def test_budget_guard_diagnostics(limit: int, used: int, operational: int | None, charge: int, code: str) -> None:  # Check one comparable work unit.
    with pytest.raises(budgeting.PilotBudgetError) as error:  # Require a controlled refusal.
        budgeting.remaining_units(limit, used, operational_limit=operational, requested=charge)  # Check the proposed capacity without reserving it.
    assert error.value.code == code  # Distinguish invalid input, overflow and exhaustion.


def test_inclusive_limits_and_compatible_operational_cap() -> None:  # Allow requests that consume exactly the remaining capacity.
    assert budgeting.remaining_units(10, 7, operational_limit=8, requested=1) == 1  # A future one-unit operation is still compatible.
    assert budgeting.remaining_units(10, 8, operational_limit=8) == 0  # Exact exhaustion remains a valid observation.
    assert budgeting.remaining_units(10, 10) == 0 and budgeting.remaining_units(10, 0, operational_limit=0) == 0  # Apply inclusive scientific and explicit zero caps.


@pytest.mark.parametrize(("ceiling", "work", "code"), (  # Check that type, applicability and ceilings are reconciled even for partial reports.
    (budgeting.WorkCounts(proposals=-1), budgeting.WorkCounts(), "BUD-E02"),  # Refuse an invalid ceiling when observations are absent.
    (budgeting.WorkCounts(proposals=64), budgeting.WorkCounts(gaussian_draws=0), "BUD-E02"),  # Zero requires an applicable unit.
    (budgeting.WorkCounts(proposals=64), budgeting.WorkCounts(proposals=65), "BUD-E03"),  # Apply the exact work maximum.
))  # Keep incompatible reports independent of execution.
def test_incompatible_work_counts(ceiling: budgeting.WorkCounts, work: budgeting.WorkCounts, code: str) -> None:  # Use the common unit checker.
    with pytest.raises(budgeting.PilotBudgetError) as error:  # Require the controlled work diagnostic.
        budgeting.validate_work_counts(ceiling, work)  # Validate supplied counts only.
    assert error.value.code == code  # Preserve the exact reason for refusal.
