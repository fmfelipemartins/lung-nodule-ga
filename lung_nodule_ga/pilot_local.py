"""Prepare SG01 in private custody and run the unchanged 06.6 executor locally."""

from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re

from . import loader, pilot_execution, pilot_plan
from . import pilot_persistence as archive
from . import pilot_protected as protected
from .curation import CurationError, curate_records
from .expansion import ExpansionError, expand_records
from .integrated_persistence import _bytes, _decode, _ordinary
from .integrated_validation import IntegratedError
from .split import SplitConfig, SplitError, _digest, prepare_partition, split_records


VERSION = "lung-nodule-ga-local-pilot-v1"
_FIELDS = {"version", "authorization_id", "issuer_id", "valid_from", "valid_until", "run_name",
           "source_id", "source_commit", "private_root", "code_sha256", "csv_sha256",
           "historical_manifest_sha256"}
_SEAL_FIELDS = {"source_id", "csv_sha256", "sg01", "inputs"}


def _metadata() -> tuple[dict, dict]:
    code, environment = pilot_execution._metadata()
    for name in ("pilot_local.py", "loader.py", "expansion.py", "curation.py"):
        path = "lung_nodule_ga/" + name
        code[path] = sha256((protected._ROOT / path).read_bytes()).hexdigest()
    return code, environment


def local_code_sha256() -> str:
    """Fingerprint the current code and contracts without opening private files."""

    return _digest(_metadata()[0])


def _read_json(root: Path, member: Path, expected: str, code: str) -> dict:
    protected._require(protected._hash(expected), code)
    raw = protected._contained_read(root, member)
    protected._require(sha256(raw).hexdigest() == expected, code)
    try:
        return _decode(raw)
    except (IntegratedError, ValueError, RecursionError):
        raise protected.ProtectedPilotError(code) from None


def _authorize(root: Path, authorization_id: str, approval_sha256: str) -> protected._Grant:
    protected._require(protected._id(authorization_id) and protected._hash(approval_sha256), "PROTECTED-AUTHORITY")
    archive._destination(root / "pilot-real-local-check", root, archive._LOCAL)
    declaration = _read_json(root, Path("authority") / f"{authorization_id}.json", approval_sha256, "PROTECTED-AUTHORITY")
    # Earlier local records may retain a documentary reference.
    protected._require(type(declaration) is dict and declaration.keys() - {"use"} == _FIELDS, "PROTECTED-SCOPE")
    declared_run = declaration["run_name"]
    protected._require(declaration["version"] == VERSION and declaration["authorization_id"] == authorization_id
                       and declaration["private_root"] == str(root) and protected._id(declaration["issuer_id"])
                       and protected._id(declaration["source_id"]) and type(declared_run) is str
                       and archive._LOCAL.name.fullmatch(declared_run) is not None
                       and type(declaration["source_commit"]) is str
                       and re.fullmatch("[0-9a-f]{40}", declaration["source_commit"]) is not None
                       and all(protected._hash(declaration[key]) for key in ("code_sha256", "csv_sha256"))
                       and (declaration["historical_manifest_sha256"] is None
                            or protected._hash(declaration["historical_manifest_sha256"])), "PROTECTED-SCOPE")
    start, end = (protected._utc(declaration[key]) for key in ("valid_from", "valid_until"))
    protected._require(start <= datetime.now(timezone.utc) < end, "PROTECTED-TIME")
    return protected._Grant(declaration, approval_sha256, start, end)


def _contracts() -> tuple[dict, dict]:
    return tuple(json.loads((protected._ROOT / "docs" / "dados" / name).read_text(encoding="utf-8"))
                 for name in ("schema.json", "representacao_candidata.json"))


def _read_source(csv_path: Path, expected: str, limits: loader.IngestionLimits) -> bytes:
    """Open the original once, under the preparation call and outside derived partitions."""

    forbidden = {"holdout", "interim", "processed", "inputs", "custody", "artifacts", "results", "outputs"}
    protected._require(csv_path.is_absolute() and csv_path.suffix.casefold() == ".csv"
                       and not csv_path.drive.startswith("\\\\")
                       and not any(part.casefold() in forbidden or "holdout" in part.casefold()
                                   or part.casefold().startswith(("pilot-real-", "pilot-artificial-")) for part in csv_path.parts)
                       and (not csv_path.is_relative_to(protected._ROOT)
                            or csv_path.is_relative_to(protected._ROOT / "data" / "raw")), "LOCAL-CSV")
    try:
        protected._require(csv_path.resolve(strict=True) == csv_path, "LOCAL-CSV")
        for parent in csv_path.parents:
            _ordinary(parent, directory=True)
        protected._require(_ordinary(csv_path, directory=False).st_size <= limits.max_file_bytes, "LOCAL-CSV")
        raw = archive._read(csv_path.parent, csv_path.name)
    except (OSError, IntegratedError, archive.PilotArchiveError):
        raise protected.ProtectedPilotError("LOCAL-CSV") from None
    protected._require(sha256(raw).hexdigest() == expected, "LOCAL-CSV")
    return raw


def _store(root: Path, member: Path, data: bytes) -> None:
    """Allow a deterministic retry with identical bytes and refuse overwrites."""

    protected._require(len(data) <= archive.LIMIT, "LOCAL-CUSTODY")
    directory = root
    try:
        for part in member.parts[:-1]:
            directory /= part
            directory.mkdir(exist_ok=True)
            _ordinary(directory, directory=True)
        try:
            archive._write(directory, member.name, data)
        except FileExistsError:
            protected._require(protected._contained_read(root, member) == data, "LOCAL-CUSTODY")
    except (OSError, IntegratedError, archive.PilotArchiveError):
        raise protected.ProtectedPilotError("LOCAL-CUSTODY") from None


def _input_path(source_id: str, snapshot_sha256: str) -> Path:
    protected._require(protected._id(source_id) and protected._hash(snapshot_sha256), "PROTECTED-SPLIT")
    return Path("inputs") / source_id / snapshot_sha256


def prepare_local_inputs(root: Path, authorization_id: str, approval_sha256: str, csv_path: Path) -> dict:
    """Freeze the authorized SG01 and seal only the train and validation packages."""

    grant = _authorize(root, authorization_id, approval_sha256)
    approved = grant.payload
    protected._require(local_code_sha256() == approved["code_sha256"], "PROTECTED-CODE")
    schema, _ = _contracts()
    limits = loader.IngestionLimits()
    raw = _read_source(csv_path, approved["csv_sha256"], limits)
    try:
        loader._validate_contract(schema)
        ingestion = loader._parse_records(loader._decode_text(raw, limits), schema, limits)
        curated = curate_records(expand_records(ingestion, schema), schema)
        config = SplitConfig(20261206, (70, 15, 15))
        split = split_records(curated, schema, config)
        manifest = asdict(split.manifest)
        snapshot = split.manifest.snapshot_sha256
        manifest_sha256 = _digest(manifest)
        historical = approved["historical_manifest_sha256"]
        protected._require(historical is None or historical == manifest_sha256, "PROTECTED-SPLIT")
        overlap = sum(split.report.patient_overlap_counts.values())
        protected._require(overlap == 0 and split.report.complete_coverage, "PROTECTED-SPLIT")
        views = [prepare_partition(curated, split, schema, role) for role in protected._ROLES]
    except (loader.IngestionError, ExpansionError, CurationError, SplitError) as error:
        raise protected.ProtectedPilotError(f"LOCAL-PREPARATION-{error.code}") from None

    source = approved["source_id"]
    base = _input_path(source, snapshot)
    manifest["assignments"] = {str(number): role for number, role in split.manifest.assignments.items()}
    manifest_bytes = _bytes(manifest)
    sg01 = dict(state="frozen", strategy=config.strategy, seed=config.seed, weights=list(config.partition_weights),
                group_by=config.group_by, patient_overlap=overlap, snapshot_sha256=snapshot, manifest_sha256=manifest_sha256,
                frozen_record=dict(record_id="sg01", sha256=sha256(manifest_bytes).hexdigest(), scope="SG01-frozen-and-disjoint"))
    inputs = {}
    packages = {}
    vectors = [name for name, spec in schema["annotation_fields"].items() if spec["type"] == "vector3"]
    for view, receipt in views:
        records = [dict(row) for row in view.records]
        for row in records:
            for name in vectors:
                if type(row[name]) is tuple:
                    row[name] = {"$tuple": list(row[name])}
        packages[view.partition] = _bytes(dict(role=view.partition, records=records))
        inputs[view.partition] = dict(bytes_sha256=sha256(packages[view.partition]).hexdigest(), receipt=archive.jsonable(receipt))

    _authorize(root, authorization_id, approval_sha256)
    _store(root, Path("custody") / source / snapshot / "sg01.json", manifest_bytes)
    for role, data in packages.items():
        _store(root, base / f"{role}.json", data)
    sealed = _bytes(dict(source_id=source, csv_sha256=approved["csv_sha256"], sg01=sg01, inputs=inputs))
    _store(root, base / "seal.json", sealed)
    return dict(snapshot_sha256=snapshot, seal_sha256=sha256(sealed).hexdigest())


def _retained_generation(root, source, approved, sealed, seal_sha256, code):
    """Admit the generation of a sealed allocation failure without reopening the CSV."""

    identity, pin, manifest_sha256 = source
    previous = _authorize(root, identity, pin)
    directory = archive._destination(root / previous.payload["run_name"], root, archive._LOCAL)
    protected._require(protected._hash(manifest_sha256) and directory.name != approved["run_name"], "PROTECTED-REUSE")
    terminal = _decode(protected._contained_read(root, Path(directory.name) / "terminal.json"))
    protected._require(terminal["status"] == "FAILED" and terminal["audit"] is None and terminal["manifest_sha256"] == manifest_sha256
                       and terminal["failure"] == {"stage": "evaluation", "code": "EVAL-ROLE-SIZE"}, "PROTECTED-REUSE")
    manifest = _read_json(root, Path(directory.name) / "manifest.json", manifest_sha256, "PROTECTED-REUSE")
    names = set(archive.FILES) - {"evaluation.json"}
    protected._require(set(manifest["files"]) == names
                       and {p.name for p in directory.iterdir()} == names | {"manifest.json", "terminal.json"}, "PROTECTED-REUSE")
    payloads = {name: protected._contained_read(root, Path(directory.name) / name) for name in names}
    protected._require(manifest == archive._manifest(payloads, archive._LOCAL)
                       and terminal["execution_sha256"] == manifest["execution_sha256"]
                       and sum(map(len, payloads.values())) == terminal["payload_bytes"], "PROTECTED-REUSE")
    started, execution, reference, generation = (_decode(payloads[name]) for name in archive.FILES[:-1])
    proof = execution["protection"]
    affected = {f"lung_nodule_ga/{name}.py" for name in
                ("pilot_evaluation", "pilot_execution", "pilot_local", "pilot_persistence", "pilot_protected")}
    protected._require(execution["act"] == started["act"] and proof["grant_sha256"] == previous.sha256
                       and _digest(execution["code"]) == proof["code_sha256"] == previous.payload["code_sha256"]
                       and code.keys() == execution["code"].keys()
                       and all(code[path] == execution["code"][path] for path in code.keys() - affected)
                       and execution["act"]["origin"] == "real" and execution["act"]["source_id"] == approved["source_id"]
                       and proof["csv_sha256"] == approved["csv_sha256"] and proof["seal_sha256"] == seal_sha256
                       and proof["sg01"] == sealed["sg01"]
                       and proof["input_files"] == {role: data["bytes_sha256"] for role, data in sealed["inputs"].items()},
                       "PROTECTED-REUSE")

    def reuse(prepared, geometry, agenda, budget):
        identities = archive.jsonable(budget.identity)
        protected._require(archive.jsonable(agenda) == execution["agenda"] and archive.jsonable(budget) == execution["budget"]
                           and generation["observations"]["identity"] == identities
                           and reference["reference_sha256"] == prepared.reference_receipt.partition_sha256
                           and reference["validation_sha256"] == prepared.validation_receipt.partition_sha256
                           and archive.jsonable(pilot_execution._positions(prepared.reference)) == reference["records"]
                           and archive.jsonable(pilot_execution._positions(prepared.validation)) == reference["validation"]
                           and archive.jsonable(geometry.reference_robust) == reference["robust"], "PROTECTED-REUSE")
        old_geometry = execution["geometry"]
        archive._generation_evidence(generation, execution["agenda"], identities, geometry.transform.centers,
                                     geometry.transform.widths, len(geometry.reference_raw),
                                     (old_geometry["raw_domain"], old_geometry["robust_domain"]))
        return pilot_execution._restore_generation(generation, agenda, budget)

    return reuse, dict(manifest_sha256=manifest_sha256, execution_sha256=manifest["execution_sha256"],
                       generation_sha256=manifest["files"]["generation.json"]["sha256"])


def execute_local_pilot(root: Path, authorization_id: str, approval_sha256: str, *, snapshot_sha256: str,
                        seal_sha256: str, generation_source: tuple[str, str, str] | None = None) -> dict:
    """Use a locally approved seal and pass only the two pinned packages to the executor."""

    grant = _authorize(root, authorization_id, approval_sha256)
    approved = grant.payload
    metadata = _metadata()
    protected._require(_digest(metadata[0]) == approved["code_sha256"], "PROTECTED-CODE")
    base = _input_path(approved["source_id"], snapshot_sha256)
    sealed = _read_json(root, base / "seal.json", seal_sha256, "PROTECTED-RECEIPT")
    protected._keys(sealed, _SEAL_FIELDS, "PROTECTED-RECEIPT")
    protected._require((sealed["source_id"], sealed["csv_sha256"]) == (approved["source_id"], approved["csv_sha256"]),
                       "PROTECTED-RECEIPT")
    schema, representation = _contracts()
    scopes = archive._LOCAL_DECISIONS
    decisions = {name: dict(record_id=authorization_id, sha256=approval_sha256, scope=scopes[name])
                 for name in ("researcher", "custody")}
    decisions["contract"] = dict(record_id="CB4-19", sha256=_digest(representation), scope=scopes["contract"])
    declared = {key: approved[key] for key in ("authorization_id", "issuer_id", "run_name", "source_id", "source_commit",
                                                "code_sha256", "valid_from", "valid_until")}
    act_ids = {f"{name}_id": f"local-{name}" for name in ("preparation", "geometry", "generation")}
    declared.update(origin="real", operation=protected.EXECUTE, schema_sha256=_digest(schema),
                    representation_sha256=_digest(representation), configuration_sha256=pilot_plan.PilotConfiguration().configuration_sha256,
                    semantic_alignment_confirmed=False, decisions=decisions, sg01=sealed["sg01"], inputs=sealed["inputs"], **act_ids)
    protected._validate_admission(declared, local=True)
    historical = approved["historical_manifest_sha256"]
    protected._require(declared["sg01"]["snapshot_sha256"] == snapshot_sha256
                       and (historical is None or declared["sg01"]["manifest_sha256"] == historical), "PROTECTED-SPLIT")
    admitted = protected._Grant(declared, grant.sha256, grant.valid_from, grant.valid_until)

    def current(act):
        _authorize(root, act.payload["authorization_id"], act.sha256)

    source_proof = dict(csv_sha256=approved["csv_sha256"], seal_sha256=seal_sha256)
    options = {}
    if generation_source is not None:
        reuse, provenance = _retained_generation(root, generation_source, approved, sealed, seal_sha256, metadata[0])
        source_proof["generation_source"] = provenance
        options["reuse_generation"] = reuse
    return protected._execute_grant(admitted, current, root, archive._LOCAL, metadata=metadata,
                                    source_proof=source_proof, **options)


def open_local_archive(root: Path, authorization_id: str, approval_sha256: str, manifest_sha256: str) -> dict:
    """Return aggregate notebook inputs from the completed, locally approved run."""

    grant = _authorize(root, authorization_id, approval_sha256)
    protected._require(protected._hash(manifest_sha256), "PROTECTED-RECEIPT")
    result = archive._open_archive(root / grant.payload["run_name"], root, manifest_sha256, False, archive._LOCAL)
    proof = result["documents"]["execution.json"]["protection"]
    protected._require(proof["grant_sha256"] == grant.sha256 and proof["csv_sha256"] == grant.payload["csv_sha256"],
                       "PROTECTED-RECEIPT")
    return protected._display_summary(result)
