"""Admit and consume a protected pilot only through independently provisioned Windows grants.

The machine registry pins each canonical grant. A request supplies its ID only.
The custodial grant contains verified decision references, not a third partition.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re

from . import pilot_evaluation, pilot_execution, pilot_generation, pilot_geometry, pilot_input, pilot_plan
from . import pilot_persistence as archive
from .integrated_persistence import _decode, _ordinary
from .integrated_validation import IntegratedError
from .loader import Diagnostic
from .split import PartitionReceipt, PartitionView, _digest


GRANT_VERSION = "lung-nodule-ga-protected-grant-v1"
EXECUTE = "execute_protected_pilot"
VIEW = "view_protected_pilot"
VERIFY = "verify_protected_pilot"
_REGISTRY_KEY = r"SOFTWARE\LungNoduleGA\ProtectedPilot\Grants"
_ROOT = Path(__file__).resolve().parents[1]
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}")
_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(10)), *(f"LPT{i}" for i in range(10))}
_ROLES = ("train", "validation")
_CONFIG = (19, 512, 640)
_COMMON = {"version", "authorization_id", "issuer_id", "origin", "operation", "run_name", "valid_from", "valid_until"}
_ADMISSION = {"source_id", "source_commit", "code_sha256", "configuration_sha256", "schema_sha256", "representation_sha256",
              "semantic_alignment_confirmed", "decisions", "sg01", "preparation_id", "geometry_id", "generation_id", "inputs"}


class ProtectedPilotError(ValueError):
    """Issue fixed diagnostics outside private custody."""


@dataclass(frozen=True, slots=True, repr=False)
class _Grant:
    payload: dict
    sha256: str
    valid_from: datetime
    valid_until: datetime


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise ProtectedPilotError(code)


def _id(value: object) -> bool:
    return type(value) is str and _ID.fullmatch(value) is not None and value.upper() not in _RESERVED


def _hash(value: object) -> bool:
    return type(value) is str and archive.HASH.fullmatch(value) is not None


def _keys(value: object, fields: set[str], code: str) -> None:
    _require(type(value) is dict and set(value) == fields, code)


def _utc(value: str) -> datetime:
    try:
        instant = datetime.fromisoformat(value)
        _require(instant.tzinfo is not None and instant.utcoffset() == timezone.utc.utcoffset(instant), "PROTECTED-TIME")
        return instant
    except (ValueError, TypeError):
        raise ProtectedPilotError("PROTECTED-TIME") from None


def _machine_pin(authorization_id: str) -> str:
    """Read the machine-level pin installed by the independent authority."""

    _require(_id(authorization_id), "PROTECTED-AUTHORITY")
    try:
        import winreg  # Windows machine policy, with no user, environment or argument override.

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, _REGISTRY_KEY, 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:
            value, kind = winreg.QueryValueEx(key, authorization_id)
        _require(kind == winreg.REG_SZ and _hash(value), "PROTECTED-AUTHORITY")
    except (ImportError, OSError):
        raise ProtectedPilotError("PROTECTED-AUTHORITY") from None
    return value


def _contained_read(root: Path, relative: Path) -> bytes:
    """Read a fixed custody member after checking the whole local path."""

    _require(root.is_absolute() and not relative.is_absolute() and ".." not in relative.parts and bool(relative.parts), "PROTECTED-PATH")
    path = root / relative
    try:
        _require(root.resolve(strict=True) == root and path.resolve(strict=True) == path, "PROTECTED-PATH")
        _require(not root.is_relative_to(_ROOT) and not any(p.casefold() == "holdout" for p in root.parts), "PROTECTED-PATH")
        for parent in path.parents:
            _ordinary(parent, directory=True)
        return archive._read(path.parent, path.name)
    except (OSError, IntegratedError, archive.PilotArchiveError):
        raise ProtectedPilotError("PROTECTED-PATH") from None


def _decision(value: dict, scope: str) -> None:
    _keys(value, {"record_id", "sha256", "scope"}, "PROTECTED-EVIDENCE")
    _require(_id(value["record_id"]) and _hash(value["sha256"]) and value["scope"] == scope, "PROTECTED-EVIDENCE")


def _partition_receipt(value: dict, role: str) -> PartitionReceipt:
    _keys(value, set(PartitionReceipt.__dataclass_fields__), "PROTECTED-RECEIPT")
    _require(type(value["diagnostics"]) is list and type(value["global_limitations"]) is list, "PROTECTED-RECEIPT")
    diagnostics = []
    for item in value["diagnostics"]:
        _keys(item, set(Diagnostic.__dataclass_fields__), "PROTECTED-RECEIPT")
        diagnostics.append(Diagnostic(**item))
    receipt = PartitionReceipt(**dict(value, diagnostics=tuple(diagnostics), global_limitations=tuple(value["global_limitations"])))
    try:
        pilot_input._validate_anchor(receipt, role)
    except pilot_input.PilotPreparationError:
        raise ProtectedPilotError("PROTECTED-RECEIPT") from None
    return receipt


def _validate_admission(declaration: dict, *, local: bool = False) -> None:
    ids = tuple(declaration[k] for k in ("authorization_id", "preparation_id", "geometry_id", "generation_id"))
    _require(all(_id(v) for v in (*ids, declaration["source_id"])) and len(set(ids)) == 4, "PROTECTED-SCOPE")
    commit = declaration["source_commit"]
    _require(type(commit) is str and re.fullmatch(r"[0-9a-f]{40}", commit) is not None, "PROTECTED-SCOPE")
    _require(_hash(declaration["code_sha256"]) and declaration["configuration_sha256"] == pilot_plan.PilotConfiguration().configuration_sha256
             and _hash(declaration["schema_sha256"]) and _hash(declaration["representation_sha256"])
             and declaration["semantic_alignment_confirmed"] is False, "PROTECTED-SCOPE")

    decisions = declaration["decisions"]
    scopes = archive._protected_decision_scopes(decisions, local=local)
    _require(bool(scopes), "PROTECTED-EVIDENCE")
    for key, scope in scopes.items():
        _decision(decisions[key], scope)

    split = declaration["sg01"]
    _keys(split, {"state", "strategy", "seed", "weights", "group_by", "patient_overlap", "snapshot_sha256",
                  "manifest_sha256", "frozen_record"}, "PROTECTED-SPLIT")
    _require(split["state"] == "frozen" and split["strategy"] == "SG01-sha256-v0.1" and type(split["seed"]) is int
             and split["seed"] == 20261206 and type(split["weights"]) is list
             and all(type(x) is int for x in split["weights"]) and split["weights"] == [70, 15, 15]
             and split["group_by"] == "Patient ID" and type(split["patient_overlap"]) is int and split["patient_overlap"] == 0
             and _hash(split["snapshot_sha256"]) and _hash(split["manifest_sha256"]), "PROTECTED-SPLIT")
    _decision(split["frozen_record"], "SG01-frozen-and-disjoint")

    _keys(declaration["inputs"], set(_ROLES), "PROTECTED-RECEIPT")
    for role in _ROLES:
        entry = declaration["inputs"][role]
        _keys(entry, {"bytes_sha256", "receipt"}, "PROTECTED-RECEIPT")
        receipt = _partition_receipt(entry["receipt"], role)
        _require(_hash(entry["bytes_sha256"]) and receipt.schema_sha256 == declaration["schema_sha256"]
                 and receipt.snapshot_sha256 == split["snapshot_sha256"] and receipt.manifest_sha256 == split["manifest_sha256"],
                 "PROTECTED-RECEIPT")


def _validate_grant(raw: bytes, pin: str, authorization_id: str, operation: str, now: datetime) -> _Grant:
    _require(_hash(pin) and sha256(raw).hexdigest() == pin, "PROTECTED-AUTHORITY")
    try:
        declaration = _decode(raw)
    except (IntegratedError, ValueError, TypeError, RecursionError):
        raise ProtectedPilotError("PROTECTED-AUTHORITY") from None
    _require(operation in (EXECUTE, VIEW, VERIFY), "PROTECTED-SCOPE")
    _keys(declaration, _COMMON | (_ADMISSION if operation == EXECUTE else {"manifest_sha256"}), "PROTECTED-SCOPE")
    _require(declaration["version"] == GRANT_VERSION and declaration["origin"] == "real"
             and declaration["operation"] == operation and declaration["authorization_id"] == authorization_id
             and _id(authorization_id) and _id(declaration["issuer_id"]) and type(declaration["run_name"]) is str
             and archive._PROTECTED.name.fullmatch(declaration["run_name"]) is not None, "PROTECTED-SCOPE")
    start, end = _utc(declaration["valid_from"]), _utc(declaration["valid_until"])
    _require(start <= now < end, "PROTECTED-TIME")
    if operation == EXECUTE:
        _validate_admission(declaration)
    else:
        _require(_hash(declaration["manifest_sha256"]), "PROTECTED-SCOPE")
    return _Grant(declaration, pin, start, end)


def _load_grant(authorization_id: str, operation: str) -> _Grant:
    pin = _machine_pin(authorization_id)  # Refuse an absent authority before opening any custody file.
    raw = _contained_read(archive.PROTECTED_ROOT, Path("authority") / f"{authorization_id}.json")
    return _validate_grant(raw, pin, authorization_id, operation, datetime.now(timezone.utc))


def _live(grant: _Grant) -> None:
    _require(grant.valid_from <= datetime.now(timezone.utc) < grant.valid_until, "PROTECTED-TIME")
    _require(_machine_pin(grant.payload["authorization_id"]) == grant.sha256, "PROTECTED-AUTHORITY")


def _load_contracts(declaration: dict) -> tuple[dict, dict]:
    schema, representation = (json.loads((_ROOT / "docs" / "dados" / name).read_text(encoding="utf-8"))
                              for name in ("schema.json", "representacao_candidata.json"))
    _require(_digest(schema) == declaration["schema_sha256"] and _digest(representation) == declaration["representation_sha256"],
             "PROTECTED-CONTRACT")
    return schema, representation


def _load_view(root: Path, source_id: str, role: str, entry: dict, schema: dict) -> tuple[PartitionView, PartitionReceipt]:
    _require(_id(source_id) and role in _ROLES, "PROTECTED-SCOPE")
    receipt = _partition_receipt(entry["receipt"], role)
    path = Path("inputs") / source_id / receipt.snapshot_sha256 / f"{role}.json"
    raw = _contained_read(root, path)  # The pinned package is the only file addressed for this role.
    _require(sha256(raw).hexdigest() == entry["bytes_sha256"], "PROTECTED-RECEIPT")
    try:
        payload = _decode(raw)
        _keys(payload, {"role", "records"}, "PROTECTED-RECEIPT")
        _require(payload["role"] == role and type(payload["records"]) is list, "PROTECTED-RECEIPT")
        vector_fields = [name for name, spec in schema["annotation_fields"].items() if spec["type"] == "vector3"]
        for row in payload["records"]:
            _require(type(row) is dict, "PROTECTED-RECEIPT")
            for name in vector_fields:
                if type(row.get(name)) is dict:  # Restore explicitly tagged B8 tuples without changing native lists.
                    tag = row[name]
                    _keys(tag, {"$tuple"}, "PROTECTED-RECEIPT")
                    _require(type(tag["$tuple"]) is list, "PROTECTED-RECEIPT")
                    row[name] = tuple(tag["$tuple"])
    except (IntegratedError, RecursionError, KeyError, TypeError, ValueError) as error:
        if type(error) is ProtectedPilotError:
            raise
        raise ProtectedPilotError("PROTECTED-RECEIPT") from None
    return PartitionView(role, payload["records"], receipt.snapshot_sha256, receipt.schema_sha256, receipt.manifest_sha256), receipt


def _prepare_input(declaration: dict, source_root: Path, schema: dict, representation: dict) -> pilot_input.PreparedPilotInput:
    """Load the two pinned native views after the protected entry point has authorized access."""

    train, train_receipt = _load_view(source_root, declaration["source_id"], "train", declaration["inputs"]["train"], schema)
    validation, validation_receipt = _load_view(source_root, declaration["source_id"], "validation", declaration["inputs"]["validation"], schema)
    bundle = pilot_input.AuthorizedPartitionBundle(declaration["source_id"], schema, train, train_receipt, validation, validation_receipt)
    request = pilot_input.PreparationRequest(pilot_input.CONTRACT_VERSION, pilot_plan.PROTECTED_INPUT_PROTOCOL, "prepare_protected_input",
                                            declaration["preparation_id"], declaration["source_id"], "real", "R-GEO", _ROLES, *_CONFIG)
    return pilot_input._prepare_authorized_bundle(request, bundle, train_receipt, validation_receipt, representation)


def _prepare_geometry(prepared: pilot_input.PreparedPilotInput, authorization_id: str) -> pilot_geometry.PilotGeometryContext:
    _require(prepared.protocol_id == pilot_plan.PROTECTED_INPUT_PROTOCOL, "PROTECTED-PROVENANCE")
    return pilot_geometry._prepare_authorized_geometry(prepared, authorization_id, prepared.selection_evidence.reference_partition_sha256)


def protected_code_sha256() -> str:
    """Identify the code and contract inventory without accessing custody."""

    code, _ = pilot_execution._metadata()
    return _digest(code)


def execute_protected_pilot(authorization_id: str) -> dict:
    """Execute the declared run using its own machine-pinned grant and fixed custody paths."""

    grant = _load_grant(authorization_id, EXECUTE)
    return _execute_grant(grant, _live, archive.PROTECTED_ROOT, archive._PROTECTED)


def _execute_grant(grant: _Grant, live, root: Path, profile, *, metadata=None, source_proof=None, reuse_generation=None) -> dict:
    declared = grant.payload
    destination = root / declared["run_name"]
    archive._destination(destination, root, profile)
    metadata = pilot_execution._metadata() if metadata is None else metadata
    _require(_digest(metadata[0]) == declared["code_sha256"], "PROTECTED-CODE")
    schema, representation = _load_contracts(declared)
    live(grant)
    public_act = {key: declared[key] for key in ("authorization_id", "issuer_id", "operation", "origin", "source_id", "source_commit", "run_name")}
    public_act.update(protocol_id=pilot_plan.PROTECTED_INPUT_PROTOCOL, grant_sha256=grant.sha256)
    acts = {name: {"authorization_id": declared[f"{name}_id"]} for name in ("preparation", "geometry", "generation")}
    protection = dict(grant_sha256=grant.sha256, decisions=declared["decisions"], sg01=declared["sg01"],
                      input_files={role: declared["inputs"][role]["bytes_sha256"] for role in _ROLES}, semantic_alignment_confirmed=False)
    protection["code_sha256"] = declared["code_sha256"]
    if source_proof is not None:
        protection.update(source_proof)

    def current():
        try:
            live(grant)
        except ProtectedPilotError as error:
            raise pilot_execution.PilotExecutionError(str(error)) from None

    def prepare():
        current()  # Recheck the pin and validity immediately before opening the two inputs.
        try:
            prepared = _prepare_input(declared, root, schema, representation)
        except ProtectedPilotError as error:
            raise pilot_execution.PilotExecutionError(str(error)) from None
        record = dict(authorization_id=declared["preparation_id"], issuer_id=declared["issuer_id"], allowed_operation="prepare_protected_input",
                      status="active", allowed_origin="real", allowed_source_id=declared["source_id"], allowed_roles=_ROLES,
                      allowed_configuration=_CONFIG, valid_from=declared["valid_from"], valid_until=declared["valid_until"])
        return prepared, record

    def fit(prepared):
        current()
        return _prepare_geometry(prepared, declared["geometry_id"])

    def generate(prepared, geometry, agenda, budget):
        current()
        _require(agenda.geometry.origin == "real" and agenda.geometry.source_id == declared["source_id"]
                 and agenda.configuration.configuration_sha256 == declared["configuration_sha256"], "PROTECTED-PROVENANCE")
        pilot_generation._check_geometry(prepared, geometry, geometry.reference_partition_sha256)
        if reuse_generation is not None:
            return reuse_generation(prepared, geometry, agenda, budget)
        return pilot_generation._generate_authorized(geometry, agenda, budget)

    def evaluate(prepared, geometry, agenda, generated):
        current()
        return pilot_evaluation._evaluate_authorized(prepared, geometry, agenda, generated, protected=True)

    return pilot_execution._run_authorized(destination, root, public_act, acts, profile, prepare=prepare,
                                           fit=fit, generate=generate, evaluate=evaluate, protection=protection, metadata=metadata)


def _read_authorized_archive(authorization_id: str, operation: str) -> dict:
    grant = _load_grant(authorization_id, operation)
    _live(grant)
    root = archive.PROTECTED_ROOT
    return archive._open_archive(root / grant.payload["run_name"], root, grant.payload["manifest_sha256"],
                                 operation == VERIFY, archive._PROTECTED)


def verify_protected_archive(authorization_id: str) -> dict:
    """Recalculate an approved protected archive and return its identities and counts."""

    result = _read_authorized_archive(authorization_id, VERIFY)
    return {"receipt": result["receipt"], "verified": result["verified"]}


def _display_summary(result: dict) -> dict:
    """Project a verified archive into read-only aggregate notebook inputs."""

    execution = result["documents"]["execution.json"]
    evaluation = result["documents"]["evaluation.json"]
    comparisons = ("reference", "validation")
    quality = [
        {"method": q["method"], "main_seed": q["main_seed"], "population_size": q["population_size"],
         **{side: {k: q[side][k] for k in ("energy_v", "wasserstein", "spearman", "novelty_mean", "coverage_reverse_mean", "exact_match_rate")}
            for side in comparisons},
         "diversity": q["diversity"], "admissible": q["admissible"]}
        for q in evaluation["quality"]
    ]
    controls = [{"name": c["name"], "main_seed": c["main_seed"],
                 "evaluators": [{k: r[k] for k in ("name", "balanced_accuracy", "roc_auc", "gap_ba", "gap_auc", "diagnostic_met")}
                                for r in c["evaluators"]]}
                for c in evaluation["conditions"] if c["name"] in {"negative", "positive"}]
    return {"execution_sha256": result["receipt"]["execution_sha256"], "manifest_sha256": result["receipt"]["manifest_sha256"],
            "configuration": execution["agenda"]["configuration"], "counts": result["verified"], "quality": quality,
            "roles": [{"main_seed": a["main_seed"], "sizes": {r["name"]: len(r["rows"]) for r in a["roles"]}}
                      for a in evaluation["allocations"]], "discrimination": evaluation["paired_summary"], "controls": controls,
            "ce": [{k: item[k] for k in ("main_seed", "energy_v", "spearman", "changed_rows")} for item in evaluation["ce"]]}


def open_protected_archive(authorization_id: str) -> dict:
    """Open a pinned protected archive for local aggregate display, without computing metrics."""

    return _display_summary(_read_authorized_archive(authorization_id, VIEW))
