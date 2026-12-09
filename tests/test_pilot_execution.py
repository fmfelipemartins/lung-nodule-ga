"""Exercise artificial execution, custody and independent calculations without protected sources."""

from copy import deepcopy  # Isolate in-memory tampering from the genuine archive.
from dataclasses import replace  # Supply targeted false declarations.
from datetime import timedelta  # Keep the historical artificial authorization clock.
from hashlib import sha256  # Inspect manifests independently.
import json  # Read and write canonical artificial fixtures outside the checkout.
import os  # Make the single integrated archive destination explicit.
from pathlib import Path  # Resolve a programmer-supplied artificial root.
import random  # Detect any interference with the global RNG.

import pytest  # Run only the local artificial cases.

from lung_nodule_ga import pilot_budget, pilot_execution as execution, pilot_generation as generation, pilot_input
from lung_nodule_ga import pilot_persistence as archive
from lung_nodule_ga.integrated_persistence import _bytes, _decode  # Use the production canonical encoding in byte-integrity tests.
from test_pilot_evaluation import case  # Reuse the exact 06.4.3 artificial validation and agenda.
from test_pilot_geometry import DOCS, ISSUER, PREP_ACT, PROTOCOL, SOURCE, START, make_scenario  # Reuse the genuine C5 source and authority declarations.

COMMIT = "14d2f9d9778a9e5fb37e0dd7d9c8a89abacc2831"  # Declare the revalidated local Git anchor.
FIXTURE = "c5-r512-with-06.4.3-validation303-v1"  # Name the unchanged artificial experiment.
TEST_NAME = "pilot-artificial-check"  # Reserve a short temporary path for Windows.


@pytest.fixture(scope="module")
def context(case, make_scenario):
    prepared, geometry, agenda = case
    base = make_scenario()  # Retain exactly the independently established 06.4.3 partitions.
    schema = prepared.schema
    representation = json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))
    bundle = pilot_input.AuthorizedPartitionBundle(SOURCE, schema, base.training, prepared.parent_receipt,
                                                   prepared.validation, prepared.validation_receipt)
    source = pilot_input.ArtificialSource(SOURCE, bundle.train_receipt.schema_sha256, bundle.train_receipt,
                                          bundle.validation_receipt, representation, lambda: bundle)
    original = pilot_input.AuthorizationContext(PREP_ACT, ISSUER, "0.2-candidate", PROTOCOL, "prepare_pilot_input", "artificial",
                                              SOURCE, ("train", "validation"), (19, 512, 640), START, START + timedelta(hours=1), "active")
    authority = pilot_input.ArtificialPreparationAuthority(ISSUER, {PREP_ACT: original}, {SOURCE: source}, lambda: START)
    request = pilot_input.PreparationRequest("0.2-candidate", PROTOCOL, "prepare_pilot_input", PREP_ACT, SOURCE, "artificial", "R-GEO",
                                            ("train", "validation"), 19, 512, 640)
    act = generation.ArtificialGenerationAuthorization("CUSTODY-FAKE-GEN", generation.GENERATE_PILOT, "artificial", PROTOCOL, SOURCE,
                                                       geometry.reference_partition_sha256, geometry.geometry_sha256, agenda.seeded_agenda_sha256)
    return request, authority, base.authority, act


def _act(root, name=TEST_NAME):
    return execution.ArtificialExecutionAuthorization("CUSTODY-FAKE-EXEC", execution.OPERATION, "artificial", PROTOCOL, SOURCE, FIXTURE,
                                                      COMMIT, root, name)


def _run(context, act):
    request, authority, geometry, generation_act = context
    return execution.execute_pilot(request, preparation_authority=authority, geometry_authority=geometry,
                                   generation_authority=generation_act, execution_authority=act)


@pytest.mark.parametrize("case_name,code", [
    ("missing", "EXEC-AUTHORITY"), ("real", "EXEC-ORIGIN"), ("real-geometry", "EXEC-ORIGIN"),
    ("reserve-role", "EXEC-SCOPE"), ("act-reused", "EXEC-IDENTITY"),
])
def test_early_refusals_leave_source_and_destination_untouched(context, tmp_path, monkeypatch, case_name, code):
    original = _act(tmp_path)
    scoped = list(context)
    if case_name == "missing":
        original = None
    elif case_name == "real":
        scoped[0] = replace(scoped[0], origin="real")
    elif case_name == "real-geometry":
        scoped[2] = replace(scoped[2], origin="real")
    elif case_name == "reserve-role":
        scoped[0] = replace(scoped[0], roles=("train", "holdout"))  # An inert declaration, with no holdout payload.
    else:
        original = replace(original, authorization_id=scoped[0].authorization_id)

    def forbidden(*args, **kwargs):
        pytest.fail("The preparation boundary was reached by a refused declaration")

    monkeypatch.setattr(pilot_input, "prepare_pilot_input", forbidden)
    with pytest.raises(execution.PilotExecutionError, match=f"^{code}$"):
        _run(scoped, original)
    assert not tuple(tmp_path.iterdir())


def test_collision_and_partial_failure_keep_the_original_receipt(context, tmp_path, monkeypatch):
    act = _act(tmp_path)

    def fails(*args, **kwargs):
        raise pilot_input.PilotPreparationError("PREP-E04")  # Preserve a controlled artificial failure at its actual stage.

    monkeypatch.setattr(pilot_input, "prepare_pilot_input", fails)
    receipt = _run(context, act)
    folder = tmp_path / TEST_NAME
    assert receipt["status"] == "FAILED" and receipt["failure"] == {"stage": "preparation", "code": "PREP-E04"}
    assert receipt["audit"] is None and receipt["manifest_sha256"] == sha256((folder / "manifest.json").read_bytes()).hexdigest()
    first = (folder / "terminal.json").read_bytes()
    assert (folder / "started.json").is_file() and (folder / "execution.json").is_file()
    assert not (folder / "generation.json").exists()
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-COLLISION$"):
        _run(context, act)
    assert (folder / "terminal.json").read_bytes() == first
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-NOT-COMPLETED$"):
        archive.open_archive(folder, root=tmp_path)


def test_checkout_and_escape_destinations_are_rejected():
    root = Path(__file__).resolve().parents[1]
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-DESTINATION$"):
        archive.reserve_archive(root / TEST_NAME, root=root, started={})
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-DESTINATION$"):
        archive.reserve_archive(root / ".." / TEST_NAME, root=root, started={})


@pytest.mark.parametrize("alteration,code", [
    ("missing", "ARCHIVE-INVENTORY"), ("unexpected", "ARCHIVE-INVENTORY"), ("changed", "ARCHIVE-HASH"), ("receipt", "ARCHIVE-RECEIPT"),
])
def test_seal_rejects_unsanctioned_inventory_or_bytes(tmp_path, alteration, code):
    folder = tmp_path / TEST_NAME
    folder.mkdir()  # All bytes are test-only and isolated from the production archive.
    files = {name: _bytes({"name": name}) for name in archive.FILES}
    manifest = archive._manifest(files)
    manifest_raw = _bytes(manifest)
    receipt = _bytes(dict(version=archive.VERSION, status="COMPLETED", audit={}, failure=None,
                          manifest_sha256=sha256(manifest_raw).hexdigest(), execution_sha256=manifest["execution_sha256"]))
    for name, raw in {**files, "manifest.json": manifest_raw, "terminal.json": receipt}.items():
        (folder / name).write_bytes(raw)
    if alteration == "missing":
        (folder / "reference.json").unlink()
    elif alteration == "unexpected":
        (folder / "other.json").write_bytes(_bytes({}))
    elif alteration == "changed":
        (folder / "generation.json").write_bytes(_bytes({"forged": True}))
    else:
        (folder / "terminal.json").write_bytes(_bytes(dict(_decode(receipt), execution_sha256="a" * 64)))
    with pytest.raises(archive.PilotArchiveError, match=f"^{code}$"):
        archive.open_archive(folder, root=tmp_path)


def test_score_arithmetic_is_independent_and_tie_aware():
    values = archive._score_metrics([0., .5, .9, .5, 1.], [0, 0, 0, 1, 1])
    assert values["balanced_accuracy"] == pytest.approx(2 / 3)
    assert values["roc_auc"] == .75 and values["gap_auc"] == .25 and values["confusion"] == [[1, 2], [0, 2]]
    assert archive.jsonable(float("inf")) == {"$float": "+inf"}
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-NONFINITE$"):
        archive.jsonable(float("nan"))


def test_capture_observes_actual_rankings_and_does_not_draw(case, context, monkeypatch):
    prepared, geometry, agenda = case
    budget = pilot_budget.build_pilot_budget(agenda)
    generation_act = context[3]
    key = next(f.key for f in agenda.flows if f.key.method == "M01")
    historical = generation.evolution.ranking
    actual_calls = []

    def observe(population):
        ranking = historical(population)  # Let the unmodified historical ranking run once at each original call.
        actual_calls.append(tuple((p.id, ranking[i][0], -ranking[i][1]) for i, p in enumerate(population)))
        return ranking

    monkeypatch.setattr(generation.evolution, "ranking", observe)
    state = random.getstate()
    result = generation.generate_pilot(prepared, geometry, agenda, budget, authorization_id=generation_act.authorization_id, authority=generation_act, flow_keys=(key,))
    assert random.getstate() == state
    flow = result.flows[0]
    assert len(flow.parent_rankings) == agenda.configuration.generations_after_g0
    assert [keys for _, keys in flow.parent_rankings] == actual_calls[::2]  # Each fixture generation has an observed parent ranking and a survival ranking.
    assert all(tuple(x[0] for x in keys) == flow.states[g - 1] for g, keys in flow.parent_rankings)
    assert any(archive.jsonable(value) == {"$float": "+inf"} for _, keys in flow.parent_rankings for _, _, value in keys)


def test_integrated_archive(context, monkeypatch):
    """Run the explicit full artificial archive only when the operator supplies custody."""

    requested = os.environ.get("LUNG_NODULE_GA_ARCHIVE_ROOT")
    name = os.environ.get("LUNG_NODULE_GA_ARCHIVE_NAME")
    if requested is None and name is None:
        pytest.skip("A execução integrada exige uma raiz artificial e um nome de acervo explícitos.")
    assert requested and name, "Explicit artificial archive root and name required."
    root = Path(requested).resolve(strict=True)
    act = _act(root, name)
    receipt = _run(context, act)
    print("PILOT_TERMINAL " + json.dumps(receipt, allow_nan=False, sort_keys=True))
    assert receipt["status"] == "COMPLETED"
    assert receipt["audit"]["reference_rows"] == 512 and receipt["audit"]["population_rows"] == 3200
    assert receipt["audit"]["flows"] == 50 and receipt["audit"]["test_scores"] == 9184

    def forbidden(*args, **kwargs):
        pytest.fail("Read-only archive consumption tried to run generation or evaluation.")

    monkeypatch.setattr(generation, "generate_pilot", forbidden)
    monkeypatch.setattr(archive.ev, "evaluate_pilot", forbidden)
    monkeypatch.setattr(archive.ev, "_compare", forbidden)
    folder = root / name
    opened = archive.open_archive(folder, root=root, expected_manifest=receipt["manifest_sha256"])
    assert opened["receipt"] == receipt
    assert opened["verified"]["conditions_evaluated"] == 35 and opened["verified"]["discriminator_metric_sets"] == 70
    actual = opened["documents"]
    orphan = deepcopy(actual)
    orphan["generation.json"]["flows"][0]["final_ids"][0] = 99999
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-FINAL$"):
        archive._audit(orphan, recalculate=False)
    absent = deepcopy(actual)
    absent["evaluation.json"]["conditions"][0]["evaluators"][0]["scores"].pop()
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-SCORES$"):
        archive._audit(absent, recalculate=False)
    assert actual["execution.json"]["agenda"]["configuration"]["main_seeds"] == [101, 203, 307, 409, 503]
