"""Test the artificial evaluation using invented rows and the frozen C5 reference."""

from collections import Counter  # Verify exact role and permutation multiplicities.
from dataclasses import replace  # Build isolated fault cases without mutating trusted objects.
from datetime import timedelta  # Reuse the fixed artificial authorization clock.
from hashlib import sha256  # Supply independent seed and ordering oracles.
import json  # Load the approved representation and emit aggregate-only receipts.
from statistics import median  # Summarize the five paired main seeds.
from time import perf_counter  # Separate observed generation and evaluation duration.

import pytest  # Execute the essential artificial contract cases.

from lung_nodule_ga import pilot_budget, pilot_evaluation as ev, pilot_generation as gen, pilot_input, pilot_plan  # Exercise the native integration boundaries.
from lung_nodule_ga.pilot_observation import FitObservation, FlowObservation, reconcile_observations  # Make uncompleted flow observations without rerunning a generator.
from lung_nodule_ga.split import GROUP_BY, _partition_digest  # Verify in-memory native partition identity.
from test_pilot_geometry import DOCS, ISSUER, PREP_ACT, PROTOCOL, SOURCE, START, _issue, _prepare, _rows, make_scenario  # Reuse the original 512-row C5 fixture and its issuance oracle.


@pytest.fixture(scope="module")  # Fix the validation construction before observing any outcome.
def case(make_scenario):
    base = make_scenario()  # Use the byte-equivalent C5 train, selection and geometry contract.
    schema = base.prepared.schema
    representation = json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))  # Read only a versioned declaration.
    records = []
    for patient in range(39):  # A separate artificial population of 303 annotations in groups of 4–12.
        vectors = tuple((
            8 + ((37 * patient + 11 * j) % 89) / 5,
            18 + ((23 * patient + 17 * j) % 143) / 5,
            35 + ((47 * patient + 29 * j) % 271) / 5,
        ) for j in range(4 + patient % 9))  # Include external-to-R coordinates with fixed deterministic formulas.
        records.extend(_rows(schema, f"EVAL-FAKE-PATIENT-{patient:02}", 1000 + patient, vectors))  # One logical record per validation patient.
    validation, receipt = _issue(schema, "validation", records)  # Use independent native partition receipts.
    bundle = pilot_input.AuthorizedPartitionBundle(SOURCE, schema, base.training, base.prepared.parent_receipt, validation, receipt)
    source = pilot_input.ArtificialSource(SOURCE, base.training.schema_sha256, bundle.train_receipt, receipt, representation, lambda: bundle)
    act = pilot_input.AuthorizationContext(PREP_ACT, ISSUER, "0.2-candidate", PROTOCOL, "prepare_pilot_input", "artificial", SOURCE, ("train", "validation"), (19, 512, 640), START, START + timedelta(hours=1), "active")
    authority = pilot_input.ArtificialPreparationAuthority(ISSUER, {PREP_ACT: act}, {SOURCE: source}, lambda: START)
    request = pilot_input.PreparationRequest("0.2-candidate", PROTOCOL, "prepare_pilot_input", PREP_ACT, SOURCE, "artificial", "R-GEO", ("train", "validation"), 19, 512, 640)
    prepared = pilot_input.prepare_pilot_input(request, authority=authority)  # Consume only the invented train and extended validation.
    geometry = _prepare(replace(base, prepared=prepared))  # Build the same strict geometry as in C5.
    binding = pilot_plan.GeometryBinding(geometry.contract_version, geometry.protocol_id, "artificial", geometry.source_id, geometry.reference_partition_sha256, geometry.geometry_sha256, geometry.genes, len(geometry.reference_raw))
    agenda = pilot_plan.build_pilot_agenda(pilot_plan.PilotConfiguration(), binding)
    assert len(records) == 303 and len(geometry.reference_raw) == 512  # Fix the expected input denominators independently.
    assert prepared.reference_receipt.partition_sha256 == base.prepared.reference_receipt.partition_sha256
    assert geometry.geometry_sha256 == _prepare(base).geometry_sha256  # Changing only validation leaves C5's scale and agenda unchanged.
    return prepared, geometry, agenda


def _ordered(seed, patients):  # Reconstruct the specified historical-style order independently of ev._patient_key.
    def key(patient):
        payload = json.dumps(["lung-nodule-ga-pilot-evaluation-v1", "patient", seed, patient], separators=(",", ":"), ensure_ascii=True).encode("ascii")
        return sha256(payload).digest(), patient
    return sorted(patients, key=key)


def _role_records(case, sizes, seed=101):  # Put chosen group sizes exactly in independent hash order.
    patients = _ordered(seed, [f"ROLE-FAKE-{i}" for i in range(len(sizes))])
    return [
        row
        for i, (patient, size) in enumerate(zip(patients, sizes, strict=True))
        for row in _rows(case[0].schema, patient, 100 + i, ((777, 888, 999),) * size)
    ]


def test_roles_use_whole_prefixes_and_keep_64_and_80(case):
    records = _role_records(case, (32, 32, 15, 48, 17, 64, 64, 2))  # The second role must retain a 16-row excess.
    allocation = ev._allocate(records, case[1], 101, "a" * 64)
    assert tuple(r.name for r in allocation.roles) == ("V1", "V2", "V3", "V4")
    assert tuple(len(r.rows) for r in allocation.roles) == (64, 80, 64, 64)
    assert tuple(len(r.patients) for r in allocation.roles) == (2, 3, 1, 1)
    all_patients = tuple(p for r in allocation.roles for p in r.patients)
    assert list(all_patients) == _ordered(101, set(row[GROUP_BY] for row in records))[:-1]
    counts = Counter(row[GROUP_BY] for row in records)
    assert all(len(r.rows) == sum(counts[p] for p in r.patients) for r in allocation.roles)
    assert len(set(all_patients)) == len(all_patients) and allocation.unused_annotations == 2
    assert any(not case[1].raw_domain.contains(row) for row in allocation.roles[0].rows)  # Valid external observations must survive.
    assert allocation.sha256 == ev._allocate(list(reversed(records)), case[1], 101, "a" * 64).sha256


@pytest.mark.parametrize("sizes,first", [((63, 18, 64, 64, 64, 1), 81), ((86, 64, 64, 64, 64), 86)])
def test_roles_accept_excess_from_complete_groups(case, sizes, first):
    allocation = ev._allocate(_role_records(case, sizes), case[1], 101, "a" * 64)
    assert tuple(len(role.rows) for role in allocation.roles) == (first, 64, 64, 64)
    assert allocation.unused_annotations == sizes[-1]


def test_roles_refuse_shortage_without_skipping(case):
    with pytest.raises(ev.PilotEvaluationError, match="^EVAL-ROLE-SIZE$"):
        ev._allocate(_role_records(case, (64, 64, 64, 63)), case[1], 101, "a" * 64)


def test_evaluation_limits_use_realized_role_sizes():
    limits = ev._evaluation_limits([(65, 86, 71, 79)], 512, 64, 5)
    assert limits == {
        "knn_distances": 5 * 129 * 150 + 2 * 136 * 165,
        "gradient_terms": 400 * 10 * (5 * 129 + 2 * 136),
        "auc_pairs": 10 * 86 * 64 + 4 * 86 * 79,
        "test_scores": 10 * 150 + 4 * 165,
        "quality_distances": 5 * (576 ** 2 + 150 ** 2 + 2016),
    }


def test_native_validation_and_reference_evidence_must_match(case):
    prepared, geometry, agenda = case
    reference, validation, receipt = ev._input_records(prepared, geometry, agenda)  # Validate both authoritative artificial views.
    assert len(reference) == 512 and len(validation) == 303
    assert receipt == prepared.validation_receipt.partition_sha256
    altered = prepared.validation
    altered.records[0][pilot_plan.GENES[0]] += 2  # Corrupt a defensive copy only.
    with pytest.raises(ev.PilotEvaluationError, match="^EVAL-BINDING$"):
        ev._input_records(replace(prepared, _validation=altered), geometry, agenda)
    overlapping = ev._raw(reference[:1])
    view, evidence = _issue(prepared.schema, "validation", _rows(prepared.schema, reference[0][GROUP_BY], 9000, overlapping))
    with pytest.raises(ev.PilotEvaluationError, match="^EVAL-OVERLAP$"):
        ev._input_records(replace(prepared, _validation=view, _validation_receipt=evidence), geometry, agenda)


def _unstarted(agenda):
    budget = pilot_budget.build_pilot_budget(agenda)
    flows = tuple(FlowObservation(budget.identity, item.key, item.effective_seed, "not_started", item.shared_fit_sha256) for item in agenda.flows)
    fits = tuple(FitObservation(budget.identity, item.method, item.plan_sha256, "not_started") for item in agenda.shared_fits)
    observed = reconcile_observations(agenda, flows, fits)
    return gen.PilotGenerationResult(observed, tuple(gen.FlowResult(x) for x in flows), tuple(gen.FitResult(x) for x in fits), 0)


def test_flow_binding_preserves_unavailable_and_rejects_wrong_seed(case):
    _, geometry, agenda = case
    generated = _unstarted(agenda)  # Produce only native observations, without stochastic work.
    by_key = ev._bind_flows(agenda, geometry, generated)
    assert len(by_key) == 50 and all(f.final is None for f in by_key.values())
    first = generated.flows[0]
    wrong = replace(first, observation=replace(first.observation, effective_seed=first.observation.effective_seed ^ 1))
    with pytest.raises(ev.PilotEvaluationError, match="^EVAL-FLOWS$"):
        ev._bind_flows(agenda, geometry, replace(generated, flows=(wrong, *generated.flows[1:])))
    with pytest.raises(ev.PilotEvaluationError, match="^EVAL-FLOWS$"):
        ev._bind_flows(agenda, geometry, replace(generated, flows=generated.flows[1:]))


def test_logistic_balanced_gradient_matches_first_step_oracle():
    zeros, displaced = (0., 0., 0.), (2., 0., 0.)
    coeff, scores = ev._logistic((zeros,) * 3, (displaced,), (zeros, displaced), steps=1)
    assert coeff == pytest.approx((0., .015, 0., 0., .03, 0., 0., 0., 0., 0.))  # The class totals are .5 each and there is no second denominator.
    assert scores[0] == .5 and scores[1] > .5
    second, _ = ev._logistic((zeros,), (displaced,) * 5, (zeros,), steps=1)
    assert second == pytest.approx(coeff)  # Replication inside either class does not change its total weight.


def test_fit_is_independent_of_test_and_scores_cover_unequal_classes(case):
    allocation = ev.Allocation(101, "a" * 64, case[1].geometry_sha256, "b" * 64, (), 0, 0)
    zero, one, two = (0., 0., 0.), (1., 0., 0.), (2., 0., 0.)
    fit_negative, fit_positive = (zero,) * 4, (two,) * 2
    first = ev._discriminate("M01", allocation, fit_negative, fit_positive, (zero, one, zero), (two,))
    second = ev._discriminate("M01", allocation, fit_negative, fit_positive, (zero, one, one, one), (two, two))
    assert first.fit_sizes == (4, 2) and first.test_sizes == (3, 1)
    assert first.evaluators[1].coefficients == second.evaluators[1].coefficients  # Test rows and test class ratios do not alter the fit.
    assert first.evaluators[0].scores[0] == second.evaluators[0].scores[0]  # kNN scores also depend on the fit set only.
    assert first.work == dict(knn_distances=24, optimization_steps=400, gradient_terms=24000, auc_pairs=6, test_scores=8, discriminator_metric_sets=2)
    assert all(tuple(map(sum, report.confusion)) == (3, 1) for report in first.evaluators)


def test_knn_boundary_and_auc_ties_have_independent_oracles():
    one, zero = (1., 0., 0.), (0., 0., 0.)
    training = ((one, 0),) * 3 + ((one, 1),) * 4  # All seven distances tie across the fifth neighbor.
    assert ev._knn(training, (zero,), 5) == ev._knn(training[::-1], (zero,), 5) == pytest.approx([4 / 7])
    scores = (0.2, 0.5, 0.8, 0.5, 0.9)
    report = ev._metric_evidence("knn", scores, 3, None, "M02")
    assert report.labels == (0, 0, 0, 1, 1) and report.predictions == (0, 1, 1, 1, 1)
    assert report.confusion == ((1, 2), (0, 2))
    assert report.balanced_accuracy == pytest.approx(2 / 3)
    assert report.roc_auc == .75 and report.gap_auc == .25  # Four wins and one tie over six ordered cross-class pairs.


def test_controls_apply_the_preregistered_transform_and_thresholds():
    assert ev._positive(((1., 3., 4.), (2., 5., 6.))) == ((9., 3., 4.), (10., 5., 6.))
    equal = ev._metric_evidence("knn", (.5, .5, .5, .5), 2, None, "negative")
    separate = ev._metric_evidence("knn", (.2, .4, .6, .9), 2, None, "positive")
    adverse = ev._metric_evidence("knn", (.2, .4, .6, .9), 2, None, "negative")
    assert equal.diagnostic_met and separate.diagnostic_met and not adverse.diagnostic_met
    assert equal.balanced_accuracy == equal.roc_auc == .5 and separate.balanced_accuracy == separate.roc_auc == 1
    assert adverse.scores == (.2, .4, .6, .9)  # A failed heuristic keeps its unmodified evidence.


def test_quality_oracle_keeps_multiplicities_and_undefined_associations():
    r = ((0., 0., 0.), (2., 0., 0.))
    p = ((1., 0., 0.), (1., 0., 0.))
    report = ev._compare(r, r, p, p)
    assert report["wasserstein"] == (1., 0., 0.) and report["energy_v"] == 1.
    assert report["novelty_mean"] == report["coverage_reverse_mean"] == 1.
    assert report["exact_matches"] == 0 and report["distances"] == 16
    assert all(pair["reference"] is None and pair["absolute_difference"] is None and pair["undefined_constant_rank"] == ("reference", "population") for pair in report["spearman"])
    repeated = ev._compare(r, r, (r[0], r[0]), (r[0], r[0]))
    assert repeated["exact_matches"] == 2 and repeated["exact_match_rate"] == 1
    assert ev._diversity(p, p)["unique_fraction"] == .5 and ev._diversity(p, p)["internal_pair_mean"] == 0
    assert ev._diversity(p[:1], p[:1])["internal_pair_undefined"] == "fewer_than_two_rows"


def test_ce_is_reversible_with_independent_domains_and_native_groups(case):
    prepared, geometry, _ = case
    records = prepared.reference.records
    scenario = ev._scenario(records, geometry, 601)
    independent = b'["lung-nodule-ga-pilot-evaluation-v1","ce",601]'
    assert scenario.payload == independent and scenario.effective_seed == int.from_bytes(sha256(independent).digest()[:8], "big")
    alternative = ev._permuted(records, scenario.maps)
    ordered_sources = tuple(dict.fromkeys(row["source_record_number"] for row in records))
    assert tuple(m.source_record for m in scenario.maps) == ordered_sources
    assert all(m.area != m.volume for m in scenario.maps)
    assert len(alternative) == len(records) and scenario.changed_rows > 0
    assert tuple(row[0] for row in alternative) == tuple(row[0] for row in geometry.reference_raw)
    modified = [dict(row, **dict(zip(pilot_plan.GENES, values, strict=True))) for row, values in zip(records, alternative, strict=True)]
    for mapping in scenario.maps:
        original = [row for row in records if row["source_record_number"] == mapping.source_record]
        permuted = [row for row in modified if row["source_record_number"] == mapping.source_record]
        assert [r[GROUP_BY] for r in original] == [r[GROUP_BY] for r in permuted]
        assert all(Counter(r[g] for r in original) == Counter(r[g] for r in permuted) for g in pilot_plan.GENES)
    assert ev._permuted(modified, scenario.maps, inverse=True) == geometry.reference_raw
    with pytest.raises(ev.PilotEvaluationError, match="^EVAL-CE-MAP$"):
        ev._permuted(records, (replace(scenario.maps[0], area=(0,) * len(scenario.maps[0].area)), *scenario.maps[1:]))


def _report(result, generated, generation_seconds):  # Keep full result objects in memory and expose only aggregate evidence.
    quality = {}
    for method in ("M01", "M02", "M03", "M04", "M05"):
        rows = [r for r in result.quality if r["method"] == method]
        comparisons = {}
        for target in ("reference", "validation"):
            comparisons[target] = {
                "energy": median(r[target]["energy_v"] for r in rows),
                "w1": tuple(map(median, zip(*(r[target]["wasserstein"] for r in rows), strict=True))),
                "novelty": median(r[target]["novelty_mean"] for r in rows),
                "coverage": median(r[target]["coverage_reverse_mean"] for r in rows),
                "match": median(r[target]["exact_match_rate"] for r in rows),
                "spearman": tuple(median(values) if values else None for values in (
                    [r[target]["spearman"][i]["absolute_difference"] for r in rows if r[target]["spearman"][i]["absolute_difference"] is not None] for i in range(3)
                )),
            }
        quality[method] = dict(comparisons=comparisons, unique=median(r["diversity"]["unique_fraction"] for r in rows),
                               internal=median(r["diversity"]["internal_pair_mean"] for r in rows),
                               admissible=sum(r["admissible"] for r in rows))
    genealogy = [dict(seed=r["main_seed"], g0_energy_R=r["genealogy"]["g0_vs_reference"]["energy_v"],
                      final_energy_R=r["reference"]["energy_v"], distance_g0_final=r["genealogy"]["final_vs_g0"]["energy_v"],
                      founder_count=r["genealogy"]["distinct_g0_founders"], g0_survivors=r["genealogy"]["g0_survivors"])
                 for r in result.quality if r["method"] == "M01"]
    methods = {method: {k: dict(medians=v["medians"], by_seed=v["by_seed"]) for k, v in values.items()} for method, values in result.paired_summary.items()}
    controls = [(c.main_seed, c.name, tuple((r.name, r.balanced_accuracy, r.roc_auc, r.diagnostic_met) for r in c.evaluators)) for c in result.conditions if c.name in ("negative", "positive")]
    ce = [(s.main_seed, s.effective_seed, s.energy_v, s.changed_rows, tuple(p["population"] for p in s.spearman)) for s in result.ce]
    allocations = [(a.main_seed, tuple(len(r.rows) for r in a.roles), tuple(len(r.patients) for r in a.roles), a.unused_annotations, a.sha256) for a in result.allocations]
    print("EVAL_SUMMARY " + json.dumps(dict(quality=quality, genealogy=genealogy, methods=methods, controls=controls, ce=ce,
          ce_original_spearman=tuple(p["reference"] for p in result.ce[0].spearman), allocations=allocations, reuse=result.reuse,
          work=result.work, generation_seconds=generation_seconds, evaluation_seconds=result.seconds,
          reference_sha256=result.reference_sha256, geometry_sha256=result.geometry_sha256, agenda_sha256=result.agenda_sha256,
          flow_states=Counter(x.observation.status for x in generated.flows)), allow_nan=False, sort_keys=True))


def test_integrated_artificial_evaluation(case, monkeypatch):
    prepared, geometry, agenda = case
    budget = pilot_budget.build_pilot_budget(agenda)
    authority = gen.ArtificialGenerationAuthorization("EVAL-INVENTED-GEN-ACT", gen.GENERATE_PILOT, "artificial", geometry.protocol_id, geometry.source_id, geometry.reference_partition_sha256, geometry.geometry_sha256, agenda.seeded_agenda_sha256)
    start = perf_counter()
    generated = gen.generate_pilot(prepared, geometry, agenda, budget, authorization_id=authority.authorization_id, authority=authority)  # One complete generation only, preserving every flow.
    generation_seconds = perf_counter() - start
    snapshot = tuple((f.observation, f.raw_population, f.robust_population, f.states, f.proposals) for f in generated.flows)
    agenda_before = agenda.seeded_agenda_sha256
    valid_before = _partition_digest(prepared.validation.records)

    def forbidden(*args, **kwargs):
        pytest.fail("Evaluation called the generator or a fit")  # Guard the in-memory read-only boundary once generation has completed.

    monkeypatch.setattr(gen, "generate_pilot", forbidden)
    monkeypatch.setattr(gen, "_fit_models", forbidden)
    result = ev.evaluate_pilot(prepared, geometry, agenda, generated)
    assert agenda.seeded_agenda_sha256 == result.agenda_sha256 == agenda_before
    assert _partition_digest(prepared.validation.records) == valid_before
    assert snapshot == tuple((f.observation, f.raw_population, f.robust_population, f.states, f.proposals) for f in generated.flows)
    expected_completed = sum(f.observation.status == "completed" for f in generated.for_purpose("discriminator-test"))
    assert len(result.quality) == expected_completed and len(result.conditions) == 35 and len(result.ce) == 10
    assert len(result.allocations) == 5
    assert all(row["observation"].key.purpose == "discriminator-test" and row["population_size"] == row["admissible"] == 64 for row in result.quality)
    for allocation in result.allocations:
        patients = [p for role in allocation.roles for p in role.patients]
        assert len(set(patients)) == len(patients) and not set(patients).intersection(prepared.selection_evidence.patients)
        conditions = [c for c in result.conditions if c.main_seed == allocation.main_seed]
        assert len(conditions) == 7 and {c.allocation_sha256 for c in conditions} == {allocation.sha256}
        for condition in conditions:
            if condition.status == "evaluated":
                assert all(len(r.labels) == len(r.predictions) == len(r.scores) == sum(condition.test_sizes) for r in condition.evaluators)
                assert condition.fit_sizes[0] == len(allocation.roles[0].rows) and condition.test_sizes[0] == len(allocation.roles[1].rows)
                assert all(tuple(map(sum, r.confusion)) == condition.test_sizes for r in condition.evaluators)
                if condition.generation:
                    assert tuple(x.key.purpose for x in condition.generation) == ("discriminator-fit", "discriminator-test")
                    assert condition.generation[0].effective_seed != condition.generation[1].effective_seed
            else:
                assert any(f.status != "completed" for f in condition.generation) and not condition.evaluators
    assert tuple(s.main_seed for s in result.ce) == tuple(range(601, 611))
    assert all(s.changed_rows > 0 for s in result.ce)
    assert not {s.effective_seed for s in result.ce} & {f.effective_seed for f in agenda.flows}
    assert result.work["test_scores"] == sum(sum(len(r.scores) for r in c.evaluators) for c in result.conditions)
    if all(f.observation.status == "completed" for f in generated.flows):  # Verify planned totals only when all outputs are actually present.
        assert len(result.quality) == 25 and result.work["quality_comparisons"] == 50
        assert result.work["discriminator_metric_sets"] == 70 and 8960 <= result.work["test_scores"] <= 10400
        assert result.work["emission_checks"] == 3200 and result.work["genealogy_comparisons"] == 10
        _report(result, generated, generation_seconds)
    else:
        print("EVAL_INCOMPLETE " + json.dumps(dict(states=Counter(f.observation.status for f in generated.flows), work=result.work), sort_keys=True))
