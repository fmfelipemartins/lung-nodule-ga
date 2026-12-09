"""Validate C5 with the existing D1 artificial preparation fixture."""  # Keep generated populations in memory.

from collections import Counter  # Summarize observed method outcomes.
from dataclasses import replace  # Create isolated negative declarations.
import json  # Print only integrated summary counters.
from math import dist, isclose  # Build an independent fitness oracle.
import random  # Confirm no use of the global RNG.

import pytest  # Execute only selected artificial validations.

from lung_nodule_ga import pilot_budget, pilot_generation as gen, pilot_geometry as geo, pilot_plan  # Exercise the actual production boundaries.
from lung_nodule_ga.split import _digest  # Check exact input and output stability.
from test_pilot_geometry import _prepare, make_scenario  # Reuse the validated D1 fixture without executing its tests.


@pytest.fixture(scope="module")  # Fix the historical 512-row default before observing results.
def context(make_scenario):  # Use the genuine D1 preparation and independent artificial geometry act.
    source = make_scenario()  # Use the preexisting unsorted four-value profile.
    geometry = _prepare(source)  # Build strict geometry from restricted R.
    binding = pilot_plan.GeometryBinding(geometry.contract_version, geometry.protocol_id, "artificial", geometry.source_id, geometry.reference_partition_sha256, geometry.geometry_sha256, geometry.genes, len(geometry.reference_raw))  # Bind only verified metadata.
    agenda = pilot_plan.build_pilot_agenda(pilot_plan.PilotConfiguration(), binding)  # Preserve the exact seeded design.
    budget = pilot_budget.build_pilot_budget(agenda)  # Use the validated C3 limits.
    act = gen.ArtificialGenerationAuthorization("C5-INVENTED-ACT", gen.GENERATE_PILOT, "artificial", geometry.protocol_id, geometry.source_id, geometry.reference_partition_sha256, geometry.geometry_sha256, agenda.seeded_agenda_sha256)  # Issue a separate artificial generation act.
    return source.prepared, geometry, agenda, budget, act  # Return genuine components rather than fabricated envelopes.


def _generate(context, keys=None):  # Execute one authorized scope through the public facade.
    prepared, geometry, agenda, budget, act = context  # Recover the artificial fixture.
    return gen.generate_pilot(prepared, geometry, agenda, budget, authorization_id=act.authorization_id, authority=act, flow_keys=keys)  # Bind the requested generation act explicitly.


def _key(context, method):  # Select the first approved key for one method.
    return next(flow.key for flow in context[2].flows if flow.key.method == method)  # Derive the key from the actual agenda.


def test_refuses_authority_and_mismatched_bindings(context, monkeypatch):  # Establish early refusal before the first fit or draw.
    prepared, geometry, agenda, budget, act = context  # Keep the legitimate binding available.
    def forbidden(*args, **kwargs):  # Detect unexpected numerical work.
        pytest.fail("C5 reached adjustment before the binding guard")  # Fail at the first prohibited call.
    monkeypatch.setattr(gen, "_fit_models", forbidden)  # Limit the sentinel to early ingress.
    for args, authority, code in (  # Test separate scope, budget and reference conflicts.
        ((prepared, geometry, agenda, budget), replace(act, origin="unknown"), "GEN-E01"),  # Reject unrelated scope.
        ((prepared, geometry, agenda, replace(budget, baseline_proposal_ceiling=1)), act, "GEN-E03"),  # Refuse self-declared limits.
        ((prepared, replace(geometry, reference_robust=geometry.reference_robust[::-1]), agenda, budget), act, "GEN-E02"),  # Detect actual robust reference tampering.
        ((prepared, geometry, agenda, budget), replace(act, reference_partition_sha256="a" * 64), "GEN-E02"),  # Verify separate trusted reference evidence.
    ):  # Keep all mutations local.
        with pytest.raises(gen.PilotGenerationError) as error:  # Require a sanitized planning refusal.
            gen.generate_pilot(*args, authorization_id=act.authorization_id, authority=authority)  # Call the real ingress.
        assert error.value.code == code  # Check the intended diagnostic.


def test_five_methods_replay_reversed_order_and_admissibility(context, monkeypatch):  # Exercise every method without running the full agenda twice.
    _, geometry, agenda, _, _ = context  # Inspect the same protected-by-contract artificial reference.
    before = (_digest((geometry.reference_raw, geometry.reference_robust)), agenda.seeded_agenda_sha256, random.getstate())  # Capture typed contents and global RNG state.
    keys = tuple(_key(context, method) for method in agenda.configuration.methods)  # Select one approved flow per method.
    calls = Counter()  # Measure actual raw-scale fit invocations.
    for name in ("_fit_gaussian_numeric", "_fit_mixture_numeric"):  # Preserve each historical primitive under the spy.
        original = getattr(gen.models, name)  # Capture the real operation.
        def counted(rows, *, delegate=original, label=name, **kwargs):  # Count the fit while preserving its parameters.
            calls[label] += 1  # Record only observed calls.
            assert rows is geometry.reference_raw  # Verify the exact raw reference, not robust coordinates.
            return delegate(rows, **kwargs)  # Use the historical fitter.
        monkeypatch.setattr(gen.models, name, counted)  # Keep the spy scoped to this test.
    forward = _generate(context, keys)  # Execute the first order.
    reverse = _generate(context, keys[::-1])  # Replay those exact keys in reverse.
    assert forward.flows == reverse.flows[::-1] and forward.shared_fits == reverse.shared_fits  # Match complete evidence per flow.
    assert calls == {"_fit_gaussian_numeric": 2, "_fit_mixture_numeric": 2}  # Observe one fit per method per invocation.
    assert forward.observations.completed_rows == 320  # Require full populations in this essential test.
    for result in forward.flows:  # Check all returned raw and robust pairs.
        assert result.observation.status == "completed" and len(result.raw_population) == 64  # Verify completion genuinely occurred.
        assert all(geometry.admit_raw(row).status == "admitted" for row in result.raw_population)  # Check raw domain without altering the result.
        assert result.robust_population == tuple(geometry.to_robust(row) for row in result.raw_population)  # Verify the emitted image.
    m01 = forward.flows[0]  # Inspect representative evolution evidence.
    assert m01.observation.work.proposals == 1344 and len(m01.states) == 21  # Observe exact generation schedule.
    assert all(item.parents is not None for item in m01.proposals[64:])  # Verify offspring genealogy including rejections.
    assert (_digest((geometry.reference_raw, geometry.reference_robust)), agenda.seeded_agenda_sha256, random.getstate()) == before  # Verify stable R, agenda and global RNG state.


def test_fitness_uses_emitted_image_on_rounding_discrepancy(make_scenario, context):  # Use the documented D1-R1 rounding oracle.
    midpoint = 2**54  # Fix the independently known center and ULP scale.
    geometry = _prepare(make_scenario((midpoint - 8,) * 256 + (midpoint + 8,) * 256))  # Prepare the legitimate extreme artificial R.
    run = gen._Run(context[3].flows[0])  # Use a valid local M01 work limit.
    original = (0.01, 0.0, 0.0)  # Propose a coordinate that changes under inverse rounding.
    run.charge("proposals")  # Observe the one proposed individual.
    traced = gen._emit(run, geometry, gen.ProposalTrace(0, 1, proposed_robust=original))  # Pass through actual C1 robust admission.
    scored = gen._fitness(run, traced, geometry.reference_robust, 5)  # Compute fitness on the emitted coordinates.
    distances = sorted(dist(scored.robust, row) for row in geometry.reference_robust)  # Build an independent objective oracle.
    assert scored.proposed_robust == original and scored.raw[0] == midpoint and scored.robust[0] == 0.0  # Confirm the concrete discrepancy.
    assert isclose(scored.costs[0], sum(distances[:5]) / 5) and scored.costs[1] == -distances[0]  # Require the emitted image's fitness.
    wrong = sorted(dist(original, row) for row in geometry.reference_robust)  # Independently evaluate what the incorrect input would imply.
    assert not isclose(scored.costs[0], sum(wrong[:5]) / 5) and run.work["fitness_reencodings"] == 1  # Distinguish paths and count the additional transform.


def test_m01_rejection_never_clips_repairs_or_replaces(context, monkeypatch):  # Reject every descendant through the real domain gate.
    original = geo.PilotGeometryContext.admit_robust  # Preserve the actual admission operation.
    def reject(self, row):  # Inject an external robust proposal without weakening domain rules.
        return original(self, (self.robust_domain.upper[0] + 100, row[1], row[2]))  # Require a true out-of-domain response.
    monkeypatch.setattr(geo.PilotGeometryContext, "admit_robust", reject)  # Force the robust path to refuse.
    original_emit = gen._emit  # Keep raw G0 admissions and production counting.
    def reject_children(run, geometry, trace):  # Force unchanged offspring through the same rejection scenario too.
        return original_emit(run, geometry, replace(trace, proposed_raw=None)) if trace.generation else original_emit(run, geometry, trace)  # Leave G0 intact.
    monkeypatch.setattr(gen, "_emit", reject_children)  # Make the entire offspring schedule fail admission.
    result = _generate(context, (_key(context, "M01"),)).flows[0]  # Exercise the complete fixed schedule.
    assert result.observation.status == "completed" and result.observation.rejections == 1280  # Preserve parents even when all descendants fail.
    assert result.observation.work.proposals == 1344 and result.observation.work.fitness_evaluations == 64  # Confirm no extra attempts or rejected fitness.
    assert all(item.rejection == "outside_domain" and item.raw is None for item in result.proposals[64:])  # Preserve rejected proposals without output repair.
    assert result.states[0] == result.states[-1]  # Keep the valid G0 population.


def test_parametric_exhaustion_and_failed_fit(context, monkeypatch):  # Preserve incomplete and failed flows distinctly.
    monkeypatch.setattr(gen.models.Gaussian, "draw", lambda self, rng: (1e6, 1e6, 1e6))  # Force all Gaussian candidates outside R.
    key = _key(context, "M04")  # Exercise just the Gaussian sampling path.
    outcome = _generate(context, (key,)).flows[0]  # Execute the fixed approved cap.
    assert outcome.observation.status == "incomplete" and outcome.observation.budget_exhausted  # Report real exhaustion without a final population.
    assert outcome.final is None and outcome.observation.work.proposals == outcome.observation.rejections == len(outcome.proposals) == 3200  # Preserve rejected evidence and stop exactly at the ceiling.
    def fail(rows):  # Simulate a controlled historical numerical adjustment failure.
        raise ArithmeticError("artificial failure")  # Exercise failure reporting rather than substituting a fit.
    monkeypatch.setattr(gen.models, "_fit_gaussian_numeric", fail)  # Refuse the next independent fixture run's fit.
    failed = _generate(context, (key,))  # Preserve the blocked flow in the result.
    assert failed.shared_fits[0].observation.status == failed.flows[0].observation.status == "failed"  # Distinguish failure from exhaustion.
    assert failed.flows[0].observation.work.proposals is None and failed.flows[0].final is None  # Report no unobserved sampling.


def test_artificial_main_agenda(context):  # Run the single authorized integrated artifact after essential tests pass.
    result = _generate(context)  # Execute the frozen fixture and all fifty canonical keys.
    assert len(result.flows) == 50 and len(result.shared_fits) == 2 and result.observations.unreported_flows == 0  # Reconcile every declaration and both shared fits.
    summary = {}  # Print only essential observed counts, never population values.
    for method in context[2].configuration.methods:  # Share the actual planned order.
        flows = [item for item in result.flows if item.observation.key.method == method]  # Keep method aggregates separate.
        states = Counter(item.observation.status for item in flows)  # Preserve every outcome category.
        work = {name: sum(getattr(item.observation.work, name) or 0 for item in flows) for name in ("proposals", "initial_proposals", "offspring_proposals", "population_states", "fitness_evaluations", "fitness_distances", "line_draws", "gene_draws", "component_draws", "gaussian_draws", "fitness_reencodings") if any(getattr(item.observation.work, name) is not None for item in flows)}  # Report only applicable observed aggregates.
        extra = Counter()  # Combine only like additional operations.
        for item in flows:  # Keep outcomes and emitted images tied to their own flows.
            extra.update(dict(item.operations))  # Reconcile additional observations.
            if item.final is not None:  # Inspect only actual final populations.
                assert len(item.final) == 64 and all(context[1].admit_raw(row).status == "admitted" for row in item.raw_population)  # Require geometrically admissible final output.
        summary[method] = dict(states=states, work=work, extra=extra, rejections=sum(item.observation.rejections or 0 for item in flows), rows=sum(item.observation.final_size or 0 for item in flows), exhausted=sum(item.observation.budget_exhausted for item in flows), failures=Counter(item.failure for item in flows if item.failure))  # Report observed totals without forcing success.
    print("C5_INTEGRATED " + json.dumps(summary, sort_keys=True))  # Emit only aggregated artificial evidence.
    print("C5_FITS " + json.dumps([(fit.observation.method, fit.observation.status, fit.observation.adjustments, fit.observation.responsibilities, fit.parameters_sha256) for fit in result.shared_fits]))  # Identify the two observed adjustments.
    print("C5_BINDING_FORWARDS " + str(result.binding_direct_transforms))  # Account separately for verifying R's stored robust images.
    assert len(result.for_purpose("discriminator-fit")) == len(result.for_purpose("discriminator-test")) == 25  # Preserve purpose isolation without concatenating populations.
