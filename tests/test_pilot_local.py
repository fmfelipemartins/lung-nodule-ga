"""Exercise local approval and SG01 with an invented CSV and no scientific run."""

from hashlib import sha256
from pathlib import Path

import pytest

from lung_nodule_ga import pilot_local as local, pilot_persistence as archive, pilot_protected as protected
from lung_nodule_ga.integrated_persistence import _bytes, _decode
from test_split import _make


ID = "fixture-local"
RUN = "pilot-real-fixture-local"


@pytest.fixture
def setup(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    schema, _ = local._contracts()
    _make(source, schema)
    csv = source / "artificial.csv"
    root = tmp_path / "pilot-local"
    (root / "authority").mkdir(parents=True)
    authorization = dict(version=local.VERSION, authorization_id=ID, issuer_id="fixture-issuer", run_name=RUN,
                         private_root=str(root), valid_from="2000-01-01T00:00:00+00:00", valid_until="2099-01-01T00:00:00+00:00",
                         source_id="fixture-source", source_commit="a" * 40, code_sha256=local.local_code_sha256(),
                         csv_sha256=sha256(csv.read_bytes()).hexdigest(), historical_manifest_sha256=None)

    def no_machine(*args):
        pytest.fail("The local path contacted the registry")

    monkeypatch.setattr(protected, "_machine_pin", no_machine)
    return root, csv, authorization


def approve(root, declaration):
    raw = _bytes(declaration)
    (root / "authority" / f"{ID}.json").write_bytes(raw)
    return sha256(raw).hexdigest()


def test_seals_sg01_without_a_holdout_package_and_reuses_identical_bytes(setup):
    root, csv, declaration = setup
    pin = approve(root, declaration)
    original = csv.read_bytes()
    status = local.prepare_local_inputs(root, ID, pin, csv)
    assert local.prepare_local_inputs(root, ID, pin, csv) == status
    assert csv.read_bytes() == original
    base = root / "inputs" / declaration["source_id"] / status["snapshot_sha256"]
    assert {p.name for p in base.iterdir()} == {"train.json", "validation.json", "seal.json"}
    sealed = _decode((base / "seal.json").read_bytes())
    assert sealed["csv_sha256"] == declaration["csv_sha256"]
    assert sealed["sg01"]["weights"] == [70, 15, 15]
    assert sealed["sg01"]["group_by"] == "Patient ID"
    assert sealed["sg01"]["patient_overlap"] == 0
    full_manifest = root / "custody" / declaration["source_id"] / status["snapshot_sha256"] / "sg01.json"
    assert sha256(full_manifest.read_bytes()).hexdigest() == sealed["sg01"]["frozen_record"]["sha256"]
    assert set(_decode(full_manifest.read_bytes())["assignments"].values()) == {"train", "validation", "holdout"}
    declaration["historical_manifest_sha256"] = sealed["sg01"]["manifest_sha256"]
    assert local.prepare_local_inputs(root, ID, approve(root, declaration), csv) == status


@pytest.mark.parametrize("fault,code", [
    ("approval", "PROTECTED-AUTHORITY"), ("extra-field", "PROTECTED-SCOPE"),
    ("root", "PROTECTED-SCOPE"), ("code", "PROTECTED-CODE"),
    ("expired", "PROTECTED-TIME"), ("csv", "LOCAL-CSV"), ("historical", "PROTECTED-SPLIT"),
])
def test_refuses_bad_bindings_before_writing_private_packages(setup, fault, code):
    root, csv, declaration = setup
    if fault == "extra-field":
        declaration["unexpected"] = True
    elif fault == "root":
        declaration["private_root"] = str(root.parent / "unknown-root")
    elif fault == "code":
        declaration["code_sha256"] = "0" * 64
    elif fault == "expired":
        declaration["valid_until"] = "2000-01-02T00:00:00+00:00"
    elif fault == "csv":
        declaration["csv_sha256"] = "0" * 64
    elif fault == "historical":
        declaration["historical_manifest_sha256"] = "0" * 64
    pin = approve(root, declaration)
    with pytest.raises(protected.ProtectedPilotError, match=f"^{code}$"):
        local.prepare_local_inputs(root, ID, "0" * 64 if fault == "approval" else pin, csv)
    assert not (root / "inputs").exists()
    assert not (root / "custody").exists()


@pytest.mark.parametrize("historical_reference", [False, True])
def test_dispatch_reads_only_fabricated_train_validation_and_never_the_raw_csv(setup, monkeypatch, historical_reference):
    root, csv, declaration = setup
    if historical_reference:
        declaration["use"] = {"record_id": "absent-fixture-document"}
    pin = approve(root, declaration)
    seal = local.prepare_local_inputs(root, ID, pin, csv)
    original_read = protected._contained_read
    observed = []

    def contained(path, relative):
        assert relative.parts[0] != "custody"
        assert relative.name in {f"{ID}.json", "seal.json", "train.json", "validation.json"}
        observed.append(relative.name)
        return original_read(path, relative)

    def dispatch(grant, live, path, profile, *, metadata, source_proof):
        assert path == root and profile is archive._LOCAL
        assert grant.sha256 == pin
        live(grant)
        assert source_proof == dict(csv_sha256=declaration["csv_sha256"], seal_sha256=seal["seal_sha256"])
        payload = grant.payload
        assert set(payload["decisions"]) == {"contract", "custody", "researcher"}
        schema, _ = local._contracts()
        patient_sets = []
        for role, entry in payload["inputs"].items():
            view, _ = protected._load_view(root, payload["source_id"], role, entry, schema)
            patient_sets.append({row["Patient ID"] for row in view.records})
        assert patient_sets[0].isdisjoint(patient_sets[1])
        return {"fabricated": True}

    csv.unlink()
    monkeypatch.setattr(protected, "_contained_read", contained)
    monkeypatch.setattr(protected, "_execute_grant", dispatch)
    assert local.execute_local_pilot(root, ID, pin, **seal) == {"fabricated": True}
    assert observed[-2:] == ["train.json", "validation.json"]
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-RECEIPT$"):
        local.execute_local_pilot(root, ID, pin, **dict(seal, seal_sha256="0" * 64))


def test_open_local_archive_checks_hash_and_approval_before_projecting(setup, monkeypatch):
    root, _, declaration = setup
    pin = approve(root, declaration)
    manifest = "b" * 64
    proof = {"grant_sha256": pin, "csv_sha256": declaration["csv_sha256"]}

    def open_archive(directory, expected_root, expected_manifest, recalculate, profile):
        assert (directory, expected_root, expected_manifest, recalculate, profile) == (root / RUN, root, manifest, False, archive._LOCAL)
        return {"documents": {"execution.json": {"protection": proof}}}

    monkeypatch.setattr(archive, "_open_archive", open_archive)
    monkeypatch.setattr(protected, "_display_summary", lambda result: {"aggregate": True})
    assert local.open_local_archive(root, ID, pin, manifest) == {"aggregate": True}
    proof["grant_sha256"] = "0" * 64
    with pytest.raises(protected.ProtectedPilotError, match="^PROTECTED-RECEIPT$"):
        local.open_local_archive(root, ID, pin, manifest)
