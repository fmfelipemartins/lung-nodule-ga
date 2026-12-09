"""Test the protected boundary using fabricated decisions and local artificial views only."""

from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import stat

import pytest

from lung_nodule_ga import pilot_budget, pilot_evaluation as evaluation, pilot_generation as generation, pilot_geometry as geometry
from lung_nodule_ga import pilot_input as ingress, pilot_persistence as archive, pilot_plan as plan, pilot_protected as protected
from lung_nodule_ga.integrated_persistence import _bytes, _decode
from lung_nodule_ga.split import _digest, _same
from test_pilot_evaluation import case
from test_pilot_geometry import DOCS, SOURCE, _issue, make_scenario

NOW = datetime(2030, 1, 2, tzinfo=timezone.utc)
GRANT_ID = "fixture-only-650"
RUN = "pilot-real-rehearsal-fixture"


class FixtureClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW


def _evidence(name, scope):
    return {"record_id": "fixture-" + name, "sha256": sha256(name.encode()).hexdigest(), "scope": scope}


def _grant(source, snapshot, manifest, schema, representation, inputs):
    return dict(version=protected.GRANT_VERSION, authorization_id=GRANT_ID, issuer_id="fixture-authority",
                origin="real", operation=protected.EXECUTE, run_name=RUN, valid_from="2030-01-01T00:00:00+00:00",
                valid_until="2030-01-03T00:00:00+00:00", source_id=source, source_commit="a" * 40,
                code_sha256="b" * 64, configuration_sha256=plan.PilotConfiguration().configuration_sha256, schema_sha256=_digest(schema),
                representation_sha256=_digest(representation), semantic_alignment_confirmed=False,
                decisions={"academic": _evidence("academic", "A+C/R-GEO"), "contract": _evidence("contract", "CB4-19/R-GEO"),
                           "use": _evidence("use", "local-R-GEO/train-validation"), "custody": _evidence("custody", "protected-pilot-root")},
                sg01=dict(state="frozen", strategy="SG01-sha256-v0.1", seed=20261206, weights=[70, 15, 15],
                          group_by="Patient ID", patient_overlap=0, snapshot_sha256=snapshot, manifest_sha256=manifest,
                          frozen_record=_evidence("sg01", "SG01-frozen-and-disjoint")),
                preparation_id="fixture-preparation", geometry_id="fixture-geometry", generation_id="fixture-generation", inputs=inputs)


def _payload(view):
    records = deepcopy(view.records)
    for row in records:
        if type(row["Nodule Centroid"]) is tuple:
            row["Nodule Centroid"] = {"$tuple": list(row["Nodule Centroid"])}
    return _bytes(dict(role=view.partition, records=records))


@pytest.fixture
def admission(case, make_scenario, tmp_path):
    prepared, _, _ = case
    schema = prepared.schema
    representation = json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))
    source = make_scenario().training  # Retrieve only the invented historical source.
    views = (source, prepared.validation)
    receipts = (prepared.parent_receipt, prepared.validation_receipt)
    base = tmp_path / "inputs" / SOURCE / source.snapshot_sha256
    base.mkdir(parents=True)
    inputs = {}
    for view, receipt in zip(views, receipts, strict=True):
        data = _payload(view)
        (base / f"{view.partition}.json").write_bytes(data)
        inputs[view.partition] = {"bytes_sha256": sha256(data).hexdigest(), "receipt": archive.jsonable(receipt)}
    declaration = _grant(SOURCE, source.snapshot_sha256, source.manifest_sha256, schema, representation, inputs)
    return declaration, schema, representation, base


def _check(payload, *, now=NOW, operation=protected.EXECUTE, pin=None):
    raw = _bytes(payload)
    return protected._validate_grant(raw, sha256(raw).hexdigest() if pin is None else pin, GRANT_ID, operation, now)


def _exploratory_decisions(declaration):
    decisions = declaration["decisions"]
    del decisions["academic"]
    decisions["researcher"] = _evidence("researcher", "researcher-accepted/A+C/R-GEO/exploratory")
    decisions["ratification_applicability"] = _evidence("applicability", "internal-ratification-only/R-GEO/exploratory")


def test_unprovisioned_public_execution_refuses_before_any_file_read(monkeypatch):
    def no_read(*args, **kwargs):
        pytest.fail("Grant or input opened without machine authority")

    monkeypatch.setattr(protected, "_contained_read", no_read)
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-AUTHORITY$"):
        protected.execute_protected_pilot("nonprovisioned-fixture-650-test")


@pytest.mark.parametrize("fault,code", [
    ("missing-academic", "PROTECTED-EVIDENCE"), ("missing-contract", "PROTECTED-EVIDENCE"),
    ("missing-use", "PROTECTED-EVIDENCE"), ("missing-custody", "PROTECTED-EVIDENCE"),
    ("not-frozen", "PROTECTED-SPLIT"), ("split-overlap", "PROTECTED-SPLIT"), ("staff-root", "PROTECTED-SCOPE"),
    ("third-input", "PROTECTED-RECEIPT"), ("third-map", "PROTECTED-SPLIT"),
    ("old-pin", "PROTECTED-AUTHORITY"), ("expired", "PROTECTED-TIME"), ("future", "PROTECTED-TIME"),
    ("artificial", "PROTECTED-SCOPE"), ("wrong-operation", "PROTECTED-SCOPE"), ("same-act", "PROTECTED-SCOPE"),
    ("promoted-semantics", "PROTECTED-SCOPE"), ("receipt-role", "PROTECTED-RECEIPT"), ("receipt-snapshot", "PROTECTED-RECEIPT"),
])
def test_invalid_pinned_metadata_stops_public_entry_before_inputs(admission, monkeypatch, fault, code):
    declaration, _, _, _ = admission
    if fault.startswith("missing-"):
        del declaration["decisions"][fault.split("-")[1]]
    elif fault == "not-frozen":
        declaration["sg01"]["state"] = "draft"
    elif fault == "split-overlap":
        declaration["sg01"]["patient_overlap"] = 1
    elif fault == "staff-root":
        declaration["archive_root"] = "input-from-caller"
    elif fault == "third-input":
        declaration["inputs"]["holdout"] = {}
    elif fault == "third-map":
        declaration["sg01"]["assignments"] = {}
    elif fault == "expired":
        declaration["valid_until"] = "2000-01-01T00:00:00+00:00"
    elif fault == "future":
        declaration["valid_from"] = "2099-01-01T00:00:00+00:00"
    elif fault == "artificial":
        declaration["origin"] = "artificial"
    elif fault == "wrong-operation":
        declaration["operation"] = protected.VIEW
    elif fault == "same-act":
        declaration["generation_id"] = declaration["geometry_id"]
    elif fault == "promoted-semantics":
        declaration["semantic_alignment_confirmed"] = True
    elif fault == "receipt-role":
        declaration["inputs"]["train"]["receipt"]["partition"] = "holdout"
    elif fault == "receipt-snapshot":
        declaration["inputs"]["train"]["receipt"]["snapshot_sha256"] = "7" * 64
    else:
        assert fault == "old-pin"
    raw = _bytes(declaration)
    monkeypatch.setattr(protected, "datetime", FixtureClock)
    monkeypatch.setattr(protected, "_machine_pin", lambda key: "0" * 64 if fault == "old-pin" else sha256(raw).hexdigest())
    calls = []

    def authority_only(root, relative):
        assert relative == Path("authority") / f"{GRANT_ID}.json"
        calls.append(relative)
        return raw

    monkeypatch.setattr(protected, "_contained_read", authority_only)
    with pytest.raises(protected.ProtectedPilotError, match=f"^{code}$"):
        protected.execute_protected_pilot(GRANT_ID)
    assert len(calls) == 1


def test_current_pin_is_rechecked_when_grant_is_used(admission, monkeypatch):
    grant = _check(admission[0])
    class Clock:
        @staticmethod
        def now(zone):
            return NOW
    monkeypatch.setattr(protected, "datetime", Clock)
    monkeypatch.setattr(protected, "_machine_pin", lambda key: "0" * 64)
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-AUTHORITY$"):
        protected._live(grant)


@pytest.mark.parametrize("mode", ("academic", "exploratory"))
def test_protected_dispatch_binds_metadata_and_owned_views(admission, case, tmp_path, monkeypatch, mode):
    declaration, schema, representation, _ = admission
    if mode == "exploratory":
        _exploratory_decisions(declaration)
    code = {"fixture-code": "b" * 64}
    declaration["code_sha256"] = _digest(code)
    grant = _check(declaration)
    monkeypatch.setattr(archive, "PROTECTED_ROOT", tmp_path)
    monkeypatch.setattr(protected, "_load_grant", lambda identity, op: grant if (identity, op) == (GRANT_ID, protected.EXECUTE) else pytest.fail(op))
    monkeypatch.setattr(protected, "_live", lambda received: None if received is grant else pytest.fail("wrong grant"))
    monkeypatch.setattr(protected, "_load_contracts", lambda declared: (schema, representation))
    monkeypatch.setattr(protected.pilot_execution, "_metadata", lambda: (code, {"python": "fixture"}))

    def dispatch(destination, root, public_act, acts, profile, **stages):
        assert root == tmp_path and destination == tmp_path / RUN and profile is archive._PROTECTED
        assert public_act["grant_sha256"] == stages["protection"]["grant_sha256"] == grant.sha256
        assert stages["protection"]["decisions"] == declaration["decisions"]
        assert stages["metadata"][0] == code
        prepared, authority = stages["prepare"]()
        assert authority["authorization_id"] == acts["preparation"]["authorization_id"]
        assert _same(prepared.projection, case[0].projection)
        assert stages["fit"](prepared).geometry_sha256 == case[1].geometry_sha256
        return {"fixture_dispatch_verified": True}  # No scientific result or real archive is written by this test.

    monkeypatch.setattr(protected.pilot_execution, "_run_authorized", dispatch)
    assert protected.execute_protected_pilot(GRANT_ID) == {"fixture_dispatch_verified": True}
    assert not (tmp_path / RUN).exists()


@pytest.mark.parametrize("fault", ("missing-applicability", "wrong-applicability", "missing-use", "mixed-profiles"))
def test_exploratory_acceptance_keeps_external_preconditions(admission, monkeypatch, fault):
    declaration = admission[0]
    academic = declaration["decisions"]["academic"]
    _exploratory_decisions(declaration)
    if fault == "missing-applicability":
        del declaration["decisions"]["ratification_applicability"]
    elif fault == "wrong-applicability":
        declaration["decisions"]["ratification_applicability"]["scope"] = "academic-ratification-required"
    elif fault == "missing-use":
        del declaration["decisions"]["use"]
    else:
        declaration["decisions"]["academic"] = academic
    raw = _bytes(declaration)
    monkeypatch.setattr(protected, "datetime", FixtureClock)
    monkeypatch.setattr(protected, "_machine_pin", lambda identity: sha256(raw).hexdigest())

    def grant_only(root, relative):
        assert relative == Path("authority") / f"{GRANT_ID}.json"
        return raw

    monkeypatch.setattr(protected, "_contained_read", grant_only)
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-EVIDENCE$"):
        protected.execute_protected_pilot(GRANT_ID)


def test_different_code_is_rejected_before_reading_inputs(admission, tmp_path, monkeypatch):
    grant = _check(admission[0])
    monkeypatch.setattr(archive, "PROTECTED_ROOT", tmp_path)
    monkeypatch.setattr(protected, "_load_grant", lambda *a: grant)
    monkeypatch.setattr(protected.pilot_execution, "_metadata", lambda: ({}, {}))
    monkeypatch.setattr(protected, "_load_contracts", lambda *a: pytest.fail("Code pin was not checked first"))
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-CODE$"):
        protected.execute_protected_pilot(GRANT_ID)


def test_media_and_independent_receipt_detect_distinct_adulterations(admission, tmp_path):
    declaration, schema, representation, base = admission
    original = (base / "train.json").read_bytes()
    document = _decode(original)
    document["records"][0][plan.GENES[0]] += 1
    altered = _bytes(document)
    (base / "train.json").write_bytes(altered)
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-RECEIPT$"):
        protected._prepare_input(declaration, tmp_path, schema, representation)
    declaration["inputs"]["train"]["bytes_sha256"] = sha256(altered).hexdigest()
    with pytest.raises(ingress.PilotPreparationError, match="PREP-E04"):
        protected._prepare_input(declaration, tmp_path, schema, representation)


def test_native_receipts_cannot_hide_patient_overlap(admission, case, make_scenario, tmp_path):
    declaration, schema, representation, base = admission
    prepared = case[0]
    training = make_scenario().training
    records = prepared.validation.records
    patient = records[0]["Patient ID"]
    for row in records:
        if row["Patient ID"] == patient:
            row["Patient ID"] = training.records[0]["Patient ID"]
    view, receipt = _issue(schema, "validation", records)
    data = _payload(view)
    (base / "validation.json").write_bytes(data)
    declaration["inputs"]["validation"] = {"bytes_sha256": sha256(data).hexdigest(), "receipt": archive.jsonable(receipt)}
    _check(declaration)  # Independent metadata alone cannot establish the claims about opened rows.
    with pytest.raises(ingress.PilotPreparationError, match="PREP-E06"):
        protected._prepare_input(declaration, tmp_path, schema, representation)


def test_view_rejects_any_third_role_without_read(admission, tmp_path, monkeypatch):
    monkeypatch.setattr(protected, "_contained_read", lambda *a: pytest.fail("Opened a third role"))
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-SCOPE$"):
        protected._load_view(tmp_path, SOURCE, "holdout", {}, admission[1])


def test_profile_equivalence_uses_the_same_scientific_cores(admission, case, tmp_path):
    declaration, schema, representation, base = admission
    _check(declaration)
    previous, artificial_geometry, original_agenda = case
    prepared = protected._prepare_input(declaration, tmp_path, schema, representation)
    assert prepared.protocol_id != previous.protocol_id
    assert prepared.projection == previous.projection
    assert prepared.selection_evidence.patients == previous.selection_evidence.patients
    assert prepared.segregation_evidence == previous.segregation_evidence
    assert prepared.projection_evidence.semantic_alignment_confirmed is False
    assert not hasattr(prepared, "holdout")

    protected_geometry = protected._prepare_geometry(prepared, declaration["geometry_id"])
    assert protected_geometry.geometry_sha256 == artificial_geometry.geometry_sha256
    assert _same(protected_geometry.reference_robust, artificial_geometry.reference_robust)
    binding = replace(original_agenda.geometry, origin="real", protocol_id=prepared.protocol_id)
    agenda = plan.build_pilot_agenda(original_agenda.configuration, binding)
    assert tuple((f.key, f.effective_seed, f.output_size) for f in agenda.flows) == tuple(
        (f.key, f.effective_seed, f.output_size) for f in original_agenda.flows)
    assert agenda.seeded_agenda_sha256 != original_agenda.seeded_agenda_sha256
    budget, original_budget = map(pilot_budget.build_pilot_budget, (agenda, original_agenda))
    assert _same(tuple(f.ceiling for f in budget.flows), tuple(f.ceiling for f in original_budget.flows))

    keys = tuple(next(f.key for f in agenda.flows if f.key.method == method) for method in agenda.configuration.methods)
    left = generation._generate_authorized(artificial_geometry, original_agenda, original_budget, keys)
    right = generation._generate_authorized(protected_geometry, agenda, budget, keys)
    for a, b in zip(left.shared_fits, right.shared_fits, strict=True):
        assert _same(a.parameters, b.parameters) and a.parameters_sha256 != b.parameters_sha256
    for a, b in zip(left.flows, right.flows, strict=True):
        assert _same(a.proposals, b.proposals) and a.states == b.states and a.parent_rankings == b.parent_rankings
        assert a.observation.work == b.observation.work and a.raw_population == b.raw_population

    with pytest.raises(evaluation.PilotEvaluationError, match="^EVAL-INPUT$"):
        evaluation.evaluate_pilot(prepared, protected_geometry, agenda, right)
    r1, v1, vh1 = evaluation._input_records(previous, artificial_geometry, original_agenda)
    r2, v2, vh2 = evaluation._input_records(prepared, protected_geometry, agenda, protected=True)
    assert (r1, v1, vh1) == (r2, v2, vh2)
    a = evaluation._allocate(v1, artificial_geometry, 101, vh1)
    b = evaluation._allocate(v2, protected_geometry, 101, vh2)
    assert _same(a, b)
    c1 = evaluation._discriminate("negative", a, *(role.robust for role in a.roles[::2]), *(role.robust for role in a.roles[1::2]))
    c2 = evaluation._discriminate("negative", b, *(role.robust for role in b.roles[::2]), *(role.robust for role in b.roles[1::2]))
    assert _same(c1.evaluators, c2.evaluators)
    assert _same(evaluation._scenario(r1, artificial_geometry, 601), evaluation._scenario(r2, protected_geometry, 601))


def test_authorized_contract_preserves_explicit_native_tuple(admission, case, tmp_path):
    declaration, schema, _, base = admission
    reference = case[0].validation
    reference.records[0]["Nodule Centroid"] = tuple(reference.records[0]["Nodule Centroid"])
    view, receipt = _issue(schema, "validation", reference.records)
    raw = _payload(view)
    (base / "validation.json").write_bytes(raw)
    entry = {"receipt": archive.jsonable(receipt), "bytes_sha256": sha256(raw).hexdigest()}
    decoded, native_receipt = protected._load_view(tmp_path, SOURCE, "validation", entry, schema)
    assert type(decoded.records[0]["Nodule Centroid"]) is tuple and _same(decoded, view)
    ingress.validate_partition(decoded, native_receipt, schema)


def test_domains_and_exclusive_destinations_are_disjoint(tmp_path, monkeypatch):
    root = tmp_path / "designated"
    root.mkdir()
    monkeypatch.setattr(archive, "PROTECTED_ROOT", root)
    target = root / RUN
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-DESTINATION$"):
        archive._destination(root / "pilot-artificial-test", root)
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-DESTINATION$"):
        archive._destination(tmp_path / RUN, tmp_path, archive._PROTECTED)
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-DESTINATION$"):
        archive._destination(root / ".." / RUN, root, archive._PROTECTED)
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-PROFILE$"):
        archive._reserve_archive(target, root, {"version": archive.VERSION, "state": "STARTED", "act": {"origin": "artificial"}}, archive._PROTECTED)
    assert not target.exists()

    fixture_profile = archive._ArchiveProfile("custody-test-profile-v1", "fixture", archive._PROTECTED.name)
    started = {"version": fixture_profile.version, "state": "STARTED", "act": {"origin": fixture_profile.origin}}
    archive._reserve_archive(target, root, started, fixture_profile)
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-COLLISION$"):
        archive._reserve_archive(target, root, started, fixture_profile)
    receipt = archive._seal_archive(target, root, {"execution.json": {"fixture_stage": "prepared"}},
                                    {"stage": "preparation", "code": "fixture-interrupted"}, fixture_profile)
    assert receipt["status"] == "FAILED" and not (target / "generation.json").exists()
    assert receipt["failure"]["code"] == "fixture-interrupted"
    manifest = (target / "manifest.json").read_bytes()
    assert receipt["manifest_sha256"] == sha256(manifest).hexdigest()
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-NOT-COMPLETED$"):
        archive._open_archive(target, root, receipt["manifest_sha256"], False, fixture_profile)
    with pytest.raises(archive.PilotArchiveError, match="^ARCHIVE-NOT-COMPLETED$"):
        archive._open_archive(target, root, receipt["manifest_sha256"], False, archive._PROTECTED)


def test_hard_link_and_reparse_redirection_are_refused(tmp_path, monkeypatch):
    source = tmp_path / "source.json"
    source.write_bytes(b"fixture bytes")
    alias = tmp_path / "alias.json"
    try:
        os.link(source, alias)
    except PermissionError:  # Some Windows sandboxes prohibit constructing the fixture link.
        alias.write_bytes(b"fixture bytes")
        ordinary = archive._ordinary

        def linked(path, *, directory):
            metadata = ordinary(path, directory=directory)
            if path == alias:
                values = list(metadata)
                values[stat.ST_NLINK] = 2
                return os.stat_result(values)
            return metadata

        monkeypatch.setattr(archive, "_ordinary", linked)
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-PATH$"):
        protected._contained_read(tmp_path, Path("alias.json"))
    native_resolve = Path.resolve

    def redirected(self, *args, **kwargs):
        return source if self == alias else native_resolve(self, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", redirected)
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-PATH$"):
        protected._contained_read(tmp_path, Path("alias.json"))


def test_view_and_verify_require_distinct_pinned_operations(monkeypatch):
    document = dict(version=protected.GRANT_VERSION, authorization_id=GRANT_ID, issuer_id="fixture-authority", origin="real",
                    operation=protected.VIEW, run_name=RUN, valid_from="2030-01-01T00:00:00+00:00",
                    valid_until="2030-01-03T00:00:00+00:00", manifest_sha256="b" * 64)
    grant = _check(document, operation=protected.VIEW)
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-SCOPE$"):
        _check(document, operation=protected.VERIFY)
    monkeypatch.setattr(protected, "_load_grant", lambda identity, op: grant if op == protected.VIEW and identity == GRANT_ID else pytest.fail(op))
    monkeypatch.setattr(protected, "_live", lambda received: None if received is grant else pytest.fail("missing scope"))

    def opened(directory, root, pin, recalculate, profile):
        assert directory == root / RUN and pin == "b" * 64
        assert recalculate is False and profile is archive._PROTECTED
        return {"receipt": {"execution_sha256": "a" * 64, "manifest_sha256": pin},
                "verified": {"flows": 50}, "documents": {
                    "execution.json": {"agenda": {"configuration": {"population_size": 64}}, "private-act": "sensitive"},
                    "evaluation.json": {"quality": [], "allocations": [{"main_seed": 101, "roles": [{"name": "V1", "rows": ["raw-private-row"]}]}],
                                        "conditions": [], "paired_summary": {}, "ce": []},
                    "reference.json": {"rows": ["raw-private-row"]}}}

    monkeypatch.setattr(archive, "_open_archive", opened)
    report = protected.open_protected_archive(GRANT_ID)
    assert report["roles"] == [{"main_seed": 101, "sizes": {"V1": 1}}]
    assert report["counts"] == {"flows": 50}
    assert "private" not in json.dumps(report)
