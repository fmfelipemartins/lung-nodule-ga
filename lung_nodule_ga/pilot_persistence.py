"""Store and verify a sealed artificial pilot archive using canonical JSON."""

from bisect import bisect_left, bisect_right  # Recalculate AUC without the fitted classifier.
from collections import Counter  # Reconcile archive coverage and observed counts.
from dataclasses import dataclass, fields, is_dataclass  # Serialize the native evidence without losing nulls.
from hashlib import sha256  # Identify exact payload bytes and seal the inventory.
from math import isclose, isfinite  # Fix the numerical comparison independently of outcomes.
import os  # Recheck the opened file identity before reading.
from pathlib import Path  # Require an explicit local artificial destination.
import re  # Keep all filesystem names fixed or narrowly scoped.
from shutil import disk_usage  # Check free space before reserving custody.
from statistics import median  # Reconcile summaries at the main-seed level.
from time import perf_counter  # Time verification independently of generation.

from . import pilot_budget, pilot_evaluation as ev, pilot_geometry, pilot_plan  # Reuse the historical metric and agenda contracts.
from .artificial import energy  # Recalculate C-E directly from the persisted positions.
from .integrated_persistence import _bytes, _decode, _ordinary  # Reuse strict JSON and regular-path checks.
from .integrated_validation import IntegratedError  # Translate native archive boundary errors.
from .split import GROUP_BY, _digest  # Bind B8 metadata and allocation identities.

VERSION = "lung-nodule-ga-artificial-archive-v1"  # Identify this archive and its checksum convention.
FILES = ("started.json", "execution.json", "reference.json", "generation.json", "evaluation.json")  # Keep the payload inventory closed.
NAME = re.compile(r"pilot-artificial-[A-Za-z0-9_-]{1,48}")  # Restrict a run to a single child of its trusted root.
HASH = re.compile(r"[0-9a-f]{64}")  # Check SHA-256 declarations before using them.
LIMIT = 64 * 1024 * 1024  # Reserve a bounded local archive capacity.
REL_TOL, ABS_TOL = 1e-12, 1e-12  # Fix binary64 metric tolerances before any run.
_INFINITY = {"$float": "+inf"}  # Encode the legitimate crowding boundary without non-standard JSON.
_REPO = Path(__file__).resolve().parents[1]  # Identify the checkout solely to exclude it from custody.
PROTECTED_ROOT = _REPO.parent / "lung-nodule-ga-real-private"  # Provisioned separately by the custodian.


@dataclass(frozen=True, slots=True)
class _ArchiveProfile:
    version: str
    origin: str
    name: re.Pattern


_ARTIFICIAL = _ArchiveProfile(VERSION, "artificial", NAME)
_PROTECTED = _ArchiveProfile("lung-nodule-ga-protected-archive-v1", "real", re.compile(r"pilot-real-[A-Za-z0-9_-]{1,48}"))
_LOCAL = _ArchiveProfile(_PROTECTED.version, _PROTECTED.origin, _PROTECTED.name)
_COMMON_DECISIONS = {"contract": "CB4-19/R-GEO", "use": "local-R-GEO/train-validation", "custody": "protected-pilot-root"}
_LOCAL_DECISIONS = {"contract": "CB4-19/R-GEO", "custody": "protected-pilot-root",
                    "researcher": "researcher-accepted/A+C/R-GEO/exploratory"}
_PROTECTED_DECISION_SCOPES = (
    dict(_COMMON_DECISIONS, academic="A+C/R-GEO"),
    dict(_COMMON_DECISIONS, researcher="researcher-accepted/A+C/R-GEO/exploratory",
         ratification_applicability="internal-ratification-only/R-GEO/exploratory"),
)


def _protected_decision_scopes(decisions: object, *, local: bool = False) -> dict[str, str]:
    """Recognize one complete decision profile without mixing their evidence."""

    if type(decisions) is not dict:
        return {}
    profiles = (_LOCAL_DECISIONS,) if local else _PROTECTED_DECISION_SCOPES
    keys = decisions.keys() - {"use"} if local else decisions.keys()
    return next((scopes for scopes in profiles if keys == scopes.keys()), {})


class PilotArchiveError(ValueError):
    """Report a controlled archive refusal without exposing path contents."""


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise PilotArchiveError(code)


def jsonable(value):
    """Convert immutable observations into open JSON values, preserving nulls."""

    if is_dataclass(value):
        return {f.name: jsonable(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, dict):
        return {key: jsonable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [jsonable(item) for item in value]
    if type(value) is bytes:
        return value.decode("ascii")  # Seed payloads are already canonical ASCII.
    if type(value) is float and not isfinite(value):
        _require(value == float("inf"), "ARCHIVE-NONFINITE")
        return dict(_INFINITY)  # Legitimate only in observed parent rankings.
    return value


def _destination(directory: Path, root: Path, profile: _ArchiveProfile = _ARTIFICIAL) -> Path:
    """Require a contained, regular, dedicated custody directory."""

    _require(isinstance(root, Path) and isinstance(directory, Path) and root.is_absolute() and directory.parent == root,
             "ARCHIVE-DESTINATION")
    _require(".." not in root.parts and profile.name.fullmatch(directory.name) is not None, "ARCHIVE-DESTINATION")
    if profile is _ARTIFICIAL:
        _require(not root.is_relative_to(PROTECTED_ROOT), "ARCHIVE-DESTINATION")
    elif profile is _PROTECTED:
        _require(root == PROTECTED_ROOT, "ARCHIVE-DESTINATION")
    elif profile is _LOCAL:
        _require(not _REPO.is_relative_to(root) and not root.drive.startswith("\\\\"), "ARCHIVE-DESTINATION")
    _require(not root.is_relative_to(_REPO) and not any(p.casefold() in {"data", "holdout", "private", "protected"} for p in root.parts), "ARCHIVE-DESTINATION")
    try:
        _require(root.resolve(strict=True) == root and root != Path(root.anchor), "ARCHIVE-DESTINATION")
        for parent in (root, *root.parents):
            _ordinary(parent, directory=True)  # Reject symlinks and reparse points along the destination chain.
    except (OSError, IntegratedError):
        raise PilotArchiveError("ARCHIVE-DESTINATION") from None
    return directory


def _write(directory: Path, name: str, data: bytes) -> None:
    with (directory / name).open("xb") as stream:  # Never overwrite a payload, manifest or receipt.
        _require(stream.write(data) == len(data), "ARCHIVE-WRITE")


def _read(directory: Path, name: str) -> bytes:
    path = directory / name  # The caller supplies only a name from the fixed inventory.
    before = _ordinary(path, directory=False)
    _require(before.st_nlink == 1 and before.st_size <= LIMIT, "ARCHIVE-FILE")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        _require(os.path.samestat(before, opened) and opened.st_nlink == 1 and path.resolve(strict=True) == path, "ARCHIVE-FILE")
        result = stream.read(LIMIT + 1)
    _require(len(result) == before.st_size, "ARCHIVE-FILE")
    return result


def reserve_archive(directory: Path, *, root: Path, started: dict) -> None:
    """Reserve an unused directory and preserve the declared start immediately."""

    _reserve_archive(directory, root, started, _ARTIFICIAL)


def _reserve_archive(directory: Path, root: Path, started: dict, profile: _ArchiveProfile) -> None:
    _destination(directory, root, profile)
    _require(started.get("version") == profile.version and started.get("state") == "STARTED"
             and started.get("act", {}).get("origin") == profile.origin, "ARCHIVE-PROFILE")
    _require(disk_usage(root).free >= LIMIT, "ARCHIVE-SPACE")
    try:
        directory.mkdir(exist_ok=False)  # The exclusive reservation happens before source resolution.
    except FileExistsError:
        raise PilotArchiveError("ARCHIVE-COLLISION") from None
    _write(directory, "started.json", _bytes(started))


def _manifest(payloads: dict[str, bytes], profile: _ArchiveProfile = _ARTIFICIAL) -> dict:
    files = {name: {"bytes": len(raw), "sha256": sha256(raw).hexdigest()} for name, raw in payloads.items()}
    identity = sha256(_bytes({"version": profile.version, "files": files})).hexdigest()  # Bind every file without a receipt cycle.
    return {"version": profile.version, "execution_sha256": identity, "files": files}


def _verified_files(directory: Path, *, terminal: bool, profile: _ArchiveProfile = _ARTIFICIAL) -> tuple[dict, str, dict]:
    """Verify the closed manifest and every byte before parsing evidence."""

    expected = set(FILES) | {"manifest.json"} | ({"terminal.json"} if terminal else set())
    _require({p.name for p in directory.iterdir()} == expected, "ARCHIVE-INVENTORY")
    manifest_raw = _read(directory, "manifest.json")
    manifest = _decode(manifest_raw)
    _require(type(manifest) is dict and set(manifest) == {"version", "execution_sha256", "files"}
             and type(manifest["files"]) is dict and set(manifest["files"]) == set(FILES), "ARCHIVE-MANIFEST")
    total = sum(_ordinary(directory / name, directory=False).st_size for name in expected)
    _require(total <= LIMIT, "ARCHIVE-SPACE")
    payloads = {name: _read(directory, name) for name in FILES}
    _require(manifest == _manifest(payloads, profile), "ARCHIVE-HASH")
    return manifest, sha256(manifest_raw).hexdigest(), {name: _decode(data) for name, data in payloads.items()}


def _key(key: dict) -> tuple[str, int, str]:
    return key["method"], key["main_seed"], key["purpose"]


def _rows(rows) -> tuple:
    result = tuple(tuple(row) for row in rows)
    _require(all(len(r) == 3 and all(type(x) in (int, float) and isfinite(x) for x in r) for r in result), "ARCHIVE-ROW")
    return result


def _typed_payload(value):
    """Restore tuple shape for a historical B8 digest of fit parameters."""

    return tuple(map(_typed_payload, value)) if type(value) is list else value


def _match(expected, actual, code: str = "ARCHIVE-RECALC") -> None:
    """Compare discrete values exactly and numeric metrics with fixed tolerance."""

    if isinstance(expected, dict):
        _require(isinstance(actual, dict) and expected.keys() == actual.keys(), code)
        for key in expected:
            _match(expected[key], actual[key], code)
    elif isinstance(expected, (tuple, list)):
        _require(isinstance(actual, (tuple, list)) and len(expected) == len(actual), code)
        for left, right in zip(expected, actual, strict=True):
            _match(left, right, code)
    elif type(expected) is float:
        _require(type(actual) in (int, float) and isclose(expected, actual, abs_tol=ABS_TOL, rel_tol=REL_TOL), code)
    else:
        _require(type(expected) is type(actual) and expected == actual, code)


def _ledger(flow: dict, declaration: dict, centres: tuple, widths: tuple, reference_count: int, domains: tuple) -> tuple[tuple, tuple]:
    """Reconcile one completed population with the observed proposal and ranking events."""

    observation = flow["observation"]
    declared = declaration["key"]
    _require(observation["key"] == declared and observation["effective_seed"] == declaration["effective_seed"]
             and observation["shared_fit_sha256"] == declaration["shared_fit_sha256"] and observation["status"] == "completed", "ARCHIVE-FLOW")
    proposals, final = flow["proposals"], flow["final_ids"]
    _require(len(proposals) == observation["work"]["proposals"] and [p["id"] for p in proposals] == list(range(len(proposals))), "ARCHIVE-PROPOSALS")
    _require(len(final) == len(set(final)) == observation["final_size"] == declaration["output_size"] and all(type(i) is int and 0 <= i < len(proposals) for i in final), "ARCHIVE-FINAL")
    _require(observation["admissions"] == sum(p["raw"] is not None for p in proposals)
             and observation["rejections"] == sum(p["rejection"] is not None for p in proposals), "ARCHIVE-PROPOSALS")
    for proposal in proposals:
        _require(not proposal["failure"] and ((proposal["raw"] is None) == (proposal["rejection"] is not None))
                 and ((proposal["raw"] is None) == (proposal["robust"] is None)), "ARCHIVE-PROPOSALS")
        _require(all(type(i) is int and 0 <= i < reference_count for i in proposal["sources"]), "ARCHIVE-PROPOSALS")
        if proposal["raw"] is not None:
            emitted, z = _rows((proposal["raw"],)), _rows((proposal["robust"],))
            _match(_transform(emitted, centres, widths), z, "ARCHIVE-SCALE")
            for row, limits in zip((emitted[0], z[0]), domains, strict=True):
                _require(all(lo <= x <= hi for x, lo, hi in zip(row, limits["lower"], limits["upper"], strict=True)), "ARCHIVE-ADMISSION")
        if proposal["parents"] is not None:
            _require(len(proposal["parents"]) == 2 and all(type(i) is int and 0 <= i < proposal["id"] for i in proposal["parents"])
                     and len(proposal["mutation_mask"]) == 3 and all(type(flag) is bool for flag in proposal["mutation_mask"]), "ARCHIVE-GENEALOGY")
            alpha = proposal["crossover_alpha"]
            _require(alpha is None or type(alpha) is float and 0 <= alpha < 1, "ARCHIVE-GENEALOGY")
    states, rankings = flow["states"], flow["parent_rankings"]
    if declared["method"] == "M01":
        _require(len(states) == 1 + len(rankings) == 1 + declaration["generations_after_g0"] and states[-1] == final, "ARCHIVE-STATES")
        for generation, (state, ranking) in enumerate(zip(states[:-1], rankings, strict=True), 1):
            label, keys = ranking
            _require(label == generation and [key[0] for key in keys] == state and len(state) == len(set(state)) == len(final), "ARCHIVE-RANKING")
            for index, rank, crowding in keys:
                _require(type(index) is int and 0 <= index < len(proposals) and proposals[index]["costs"] is not None
                         and type(rank) is int and rank >= 0 and (crowding == _INFINITY or type(crowding) in (int, float) and isfinite(crowding) and crowding >= 0), "ARCHIVE-RANKING")
        for proposal in proposals:
            if proposal["parents"] is not None:
                generation = proposal["generation"]
                _require(type(generation) is int and 1 <= generation < len(states) and set(proposal["parents"]).issubset(states[generation - 1]), "ARCHIVE-GENEALOGY")
    else:
        _require(not states and not rankings, "ARCHIVE-STATES")
    raw, robust = _rows(proposals[i]["raw"] for i in final), _rows(proposals[i]["robust"] for i in final)
    _match(_transform(raw, centres, widths), robust, "ARCHIVE-SCALE")
    return raw, robust


def _transform(rows: tuple, centres: tuple, widths: tuple) -> tuple:
    """Apply persisted robust parameters without fitting or emission filtering."""

    return tuple(tuple((float(x) - c) / w for x, c, w in zip(row, centres, widths, strict=True)) for row in rows)


def _score_metrics(scores: list, labels: list) -> dict:
    """Recover binary diagnostics from explicit labels by an independent rank count."""

    negative = sorted(score for score, label in zip(scores, labels, strict=True) if label == 0)
    positive = [score for score, label in zip(scores, labels, strict=True) if label == 1]
    _require(bool(negative) and bool(positive), "ARCHIVE-SCORES")
    tn, tp = bisect_left(negative, .5), sum(x >= .5 for x in positive)
    ba = (tn / len(negative) + tp / len(positive)) / 2
    wins2 = sum(bisect_left(negative, x) + bisect_right(negative, x) for x in positive)
    auc = wins2 / (2 * len(positive) * len(negative))  # Treat each tied pair as half a win.
    return dict(balanced_accuracy=ba, roc_auc=auc, gap_ba=abs(ba - .5), gap_auc=abs(auc - .5),
                confusion=[[tn, len(negative) - tn], [len(positive) - tp, tp]])


def _classifier(report: dict, fit: list, test: list, control: str, *, recalculate: bool) -> None:
    scores, labels = report["scores"], report["labels"]
    _require(len(scores) == sum(test) and labels == [0] * test[0] + [1] * test[1] and all(type(x) is int for x in labels)
             and all(type(x) in (int, float) and 0 <= x <= 1 for x in scores), "ARCHIVE-SCORES")
    expected = {"threshold": ev.THRESHOLD}
    if report["name"] == "knn":
        expected["k"] = ev.K
        _require(report["coefficients"] is None, "ARCHIVE-CLASSIFIER")
    else:
        expected.update(steps=ev.STEPS, rate=ev.RATE, l2=ev.L2, class_fit_weight=.5)
        _require(len(report["coefficients"]) == 10 and all(type(x) in (int, float) and isfinite(x) for x in report["coefficients"]), "ARCHIVE-CLASSIFIER")
    _match(expected, dict(report["settings"]), "ARCHIVE-CLASSIFIER")
    _require(all(n > 0 for n in (*fit, *test)), "ARCHIVE-SCORES")
    _match([int(x >= ev.THRESHOLD) for x in scores], report["predictions"], "ARCHIVE-PREDICTIONS")
    if recalculate:
        metrics = _score_metrics(scores, labels)
        _match(metrics, {key: report[key] for key in metrics})
        diagnostic = None
        if control == "negative":
            diagnostic = metrics["gap_ba"] <= .15 and metrics["gap_auc"] <= .15
        elif control == "positive":
            diagnostic = metrics["balanced_accuracy"] >= .8 and metrics["roc_auc"] >= .8
        _match(diagnostic, report["diagnostic_met"])


def _roles(evaluation: dict, reference: dict, centres: tuple, widths: tuple, *, policy=None) -> dict:
    _require(policy in (None, ev.ROLE_POLICY), "ARCHIVE-ALLOCATION")
    allocations = {a["main_seed"]: a for a in evaluation["allocations"]}
    _require(len(allocations) == len(evaluation["allocations"]) == 5, "ARCHIVE-ALLOCATION")
    validation = {(r[0], r[1]): (r[2], r[3]) for r in reference["validation"]}
    _require(len(validation) == len(reference["validation"]), "ARCHIVE-ALLOCATION")
    groups = Counter(patient for patient, _ in validation.values())
    ref_patients = {row[2] for row in reference["records"]}
    ref_sources = {row[0] for row in reference["records"]}
    _require(not (set(groups) & ref_patients) and not ({s for s, _ in validation} & ref_sources), "ARCHIVE-OVERLAP")
    for seed, allocation in allocations.items():
        roles = allocation["roles"]
        _require(tuple(r["name"] for r in roles) == ev.ROLE_NAMES and allocation["validation_sha256"] == reference["validation_sha256"]
                 and allocation["geometry_sha256"] == evaluation["geometry_sha256"], "ARCHIVE-ALLOCATION")
        ordered = sorted(groups, key=lambda patient: ev._patient_key(seed, patient))
        seen = set()
        used = []
        for role in roles:
            n = len(role["rows"])
            patients = role["patients"]
            ceiling = 80 if policy is None else ev._role_ceiling(groups[p] for p in ordered[len(used):])
            _require(ev.ROLE_MIN <= n <= ceiling and bool(patients) and patients == ordered[len(used):len(used) + len(patients)]
                     and sum(groups[p] for p in patients[:-1]) < ev.ROLE_MIN <= sum(groups[p] for p in patients) == n, "ARCHIVE-ALLOCATION")
            used.extend(patients)
            expected = sorted(loc for loc, (patient, _) in validation.items() if patient in patients)
            actual = list(map(tuple, role["localizers"]))
            _require(actual == expected and not (seen & set(actual)), "ARCHIVE-OVERLAP")
            seen.update(actual)
            _match([validation[loc][1] for loc in actual], role["rows"], "ARCHIVE-ALLOCATION")
            _match(_transform(_rows(role["rows"]), centres, widths), role["robust"], "ARCHIVE-SCALE")
        _require(allocation["unused_patients"] == len(groups) - len(used)
                 and allocation["unused_annotations"] == len(validation) - len(seen), "ARCHIVE-ALLOCATION")
        preimage = (ev.VERSION, "allocation", reference["validation_sha256"], evaluation["geometry_sha256"], seed,
                    tuple((role["name"], tuple(role["patients"]), tuple(map(tuple, role["localizers"]))) for role in roles))
        _require(_digest(preimage) == allocation["sha256"], "ARCHIVE-ALLOCATION")
    expected_reuse = []
    seed_order = list(allocations)
    for index, seed in enumerate(seed_order):
        current = {p for r in allocations[seed]["roles"] for p in r["patients"]}
        for following in seed_order[index + 1:]:
            shared = {p for r in allocations[following]["roles"] for p in r["patients"]}
            expected_reuse.append([seed, following, len(current & shared)])
    _match(expected_reuse, evaluation["reuse"], "ARCHIVE-ALLOCATION")
    return allocations


def _ce(evaluation: dict, reference: dict, raw: tuple, robust: tuple, centres: tuple, widths: tuple, *, recalculate: bool) -> None:
    _require(tuple(item["main_seed"] for item in evaluation["ce"]) == ev.CE_SEEDS, "ARCHIVE-CE")
    if not recalculate:
        return  # The notebook checks sealed identities and coverage without recomputing evaluation.
    records = [{"source_record_number": source, "annotation_index": annotation, GROUP_BY: patient,
                **dict(zip(pilot_plan.GENES, values, strict=True))} for source, annotation, patient, values in reference["records"]]
    for item in evaluation["ce"]:
        payload = ev._payload("ce", item["main_seed"])
        _require(payload.decode("ascii") == item["payload"] and item["effective_seed"] == int.from_bytes(sha256(payload).digest()[:8], "big"), "ARCHIVE-CE")
        maps = tuple(ev.RecordPermutation(m["source_record"], m["patient"], tuple(map(tuple, m["localizers"])),
                                         tuple(m["area"]), tuple(m["volume"])) for m in item["maps"])
        alternative = ev._permuted(records, maps)  # Replay positions only, with no random draws.
        shifted = [dict(r, **dict(zip(pilot_plan.GENES, row, strict=True))) for r, row in zip(records, alternative, strict=True)]
        _match(raw, ev._permuted(shifted, maps, inverse=True), "ARCHIVE-CE")
        _match(ev._correlations(raw, alternative), item["spearman"])
        _match(energy(robust, _transform(alternative, centres, widths)), item["energy_v"])
        _match(sum(a != b for a, b in zip(raw, alternative, strict=True)), item["changed_rows"])
        _match(3 * len(raw) ** 2, item["distance_evaluations"])


def _audit(documents: dict, *, recalculate: bool, profile: _ArchiveProfile = _ARTIFICIAL) -> dict:
    """Reconcile all required evidence and optionally recompute the scientific metrics."""

    started, execution, reference, generation, evaluation = (documents[name] for name in FILES)
    _require(started["version"] == profile.version and started["state"] == "STARTED" and started["act"]["origin"] == profile.origin
             and execution["act"] == started["act"] and execution["code"] and execution["environment"]["python"], "ARCHIVE-EXECUTION")
    act_ids = (started["act"]["authorization_id"], *(execution["acts"][name]["authorization_id"] for name in ("preparation", "geometry", "generation")))
    _require(len(set(act_ids)) == 4, "ARCHIVE-EXECUTION")
    preparation = execution["preparation_authorization"]
    _require(preparation["authorization_id"] == act_ids[1] and preparation["allowed_origin"] == profile.origin
             and preparation["allowed_roles"] == ["train", "validation"] and preparation["status"] == "active", "ARCHIVE-EXECUTION")
    _match(dict(relative_tolerance=REL_TOL, absolute_tolerance=ABS_TOL), execution["verification"], "ARCHIVE-EXECUTION")
    geometry, agenda = execution["geometry"], execution["agenda"]
    config = pilot_plan.PilotConfiguration()
    _match(jsonable(config), agenda["configuration"], "ARCHIVE-CONFIGURATION")
    binding = dict(agenda["geometry"], genes=tuple(agenda["geometry"]["genes"]))
    rebuilt = pilot_plan.build_pilot_agenda(config, pilot_plan.GeometryBinding(**binding))
    _require(rebuilt.geometry.origin == profile.origin, "ARCHIVE-PROFILE")
    _match(jsonable(rebuilt), agenda, "ARCHIVE-AGENDA")
    _match(jsonable(pilot_budget.build_pilot_budget(rebuilt)), execution["budget"], "ARCHIVE-BUDGET")
    identities = dict(configuration_sha256=config.configuration_sha256, seeded_agenda_sha256=rebuilt.seeded_agenda_sha256, geometry_sha256=geometry["geometry_sha256"])
    _require(generation["observations"]["identity"] == identities and evaluation["configuration_sha256"] == identities["configuration_sha256"]
             and evaluation["agenda_sha256"] == identities["seeded_agenda_sha256"] and evaluation["geometry_sha256"] == identities["geometry_sha256"]
             and evaluation["reference_sha256"] == reference["reference_sha256"] == geometry["reference_partition_sha256"] == rebuilt.geometry.reference_partition_sha256
             and rebuilt.geometry.geometry_sha256 == identities["geometry_sha256"], "ARCHIVE-IDENTITY")
    centres, widths = tuple(geometry["transform"]["centers"]), tuple(geometry["transform"]["widths"])
    _require(len(centres) == len(widths) == 3 and all(isfinite(c) for c in centres) and all(isfinite(w) and w > 0 for w in widths), "ARCHIVE-SCALE")
    raw_domain, robust_domain = geometry["raw_domain"], geometry["robust_domain"]
    geometry_payload = (rebuilt.geometry.version, reference["reference_sha256"], pilot_geometry._SPEC.name, pilot_geometry._SPEC.version,
                        rebuilt.geometry.genes, geometry["quantile_convention"], centres, widths, tuple(raw_domain["lower"]),
                        tuple(raw_domain["upper"]), tuple(robust_domain["lower"]), tuple(robust_domain["upper"]))
    _require(_digest(geometry_payload) == geometry["geometry_sha256"] and geometry["genes"] == list(rebuilt.geometry.genes), "ARCHIVE-SCALE")
    receipts = execution["receipts"]
    _require(receipts["reference"]["partition_sha256"] == reference["reference_sha256"]
             and receipts["validation"]["partition_sha256"] == reference["validation_sha256"]
             and receipts["parent"]["partition_sha256"] == execution["selection"]["parent_partition_sha256"], "ARCHIVE-REFERENCE")
    if profile.origin == "real":
        proof, split = execution["protection"], execution["protection"]["sg01"]
        decisions = proof["decisions"]
        scopes = _protected_decision_scopes(decisions, local=profile is _LOCAL)
        _require(proof["grant_sha256"] == started["act"]["grant_sha256"] and HASH.fullmatch(proof["grant_sha256"]) is not None
                 and bool(scopes) and all(decisions[key]["scope"] == scope for key, scope in scopes.items())
                 and set(proof["input_files"]) == {"train", "validation"}
                 and _digest(execution["code"]) == proof["code_sha256"], "ARCHIVE-AUTHORITY")
        if profile is _LOCAL:
            _require(all(type(proof.get(key)) is str and HASH.fullmatch(proof[key]) is not None
                         for key in ("csv_sha256", "seal_sha256")), "ARCHIVE-AUTHORITY")
            if "generation_source" in proof:
                source = proof["generation_source"]
                _require(type(source) is dict and set(source) == {"manifest_sha256", "execution_sha256", "generation_sha256"}
                         and all(type(value) is str and HASH.fullmatch(value) is not None for value in source.values())
                         and source["generation_sha256"] == sha256(_bytes(generation)).hexdigest(), "ARCHIVE-GENERATION-SOURCE")
        _require(split["state"] == "frozen" and split["patient_overlap"] == 0 and proof["semantic_alignment_confirmed"] is False
                 and all(receipt["snapshot_sha256"] == split["snapshot_sha256"]
                         and receipt["manifest_sha256"] == split["manifest_sha256"] for receipt in receipts.values()), "ARCHIVE-REFERENCE")
    raw, robust = _rows(reference["raw"]), _rows(reference["robust"])
    _require(len(raw) == len(robust) == rebuilt.geometry.reference_count == len(reference["records"])
             and len({(r[0], r[1]) for r in reference["records"]}) == len(raw), "ARCHIVE-REFERENCE")
    _match(raw, _rows(row[3] for row in reference["records"]), "ARCHIVE-REFERENCE")
    _match(_transform(raw, centres, widths), robust, "ARCHIVE-SCALE")
    populations, by_key = _generation_evidence(generation, agenda, identities, centres, widths, len(raw), (raw_domain, robust_domain))
    flows = generation["flows"]
    policy = execution["evaluation_policy"].get("allocation")
    allocations = _roles(evaluation, reference, centres, widths, policy=policy)
    methods, seeds = config.methods, config.main_seeds
    _require(tuple(allocations) == seeds, "ARCHIVE-ALLOCATION")
    if policy == ev.ROLE_POLICY:
        limits = ev._evaluation_limits((tuple(len(r["rows"]) for r in a["roles"]) for a in allocations.values()),
                                       len(raw), config.population_size, len(methods))
        _match(limits, evaluation["work_limits"], "ARCHIVE-BUDGET")
        _require(all(evaluation["work"][unit] <= maximum for unit, maximum in limits.items()), "ARCHIVE-BUDGET")
    quality = {(q["method"], q["main_seed"]): q for q in evaluation["quality"]}
    _require(len(quality) == len(evaluation["quality"]) and set(quality) == {(m, s) for m in methods for s in seeds}, "ARCHIVE-QUALITY")
    conditions = {(c["name"], c["main_seed"]): c for c in evaluation["conditions"]}
    _require(len(conditions) == len(evaluation["conditions"]) and set(conditions) == {(m, s) for m in (*methods, "negative", "positive") for s in seeds}, "ARCHIVE-CONDITIONS")
    work = Counter()
    for (method, seed), cond in conditions.items():
        allocation = allocations[seed]
        v1, v2, v3, v4 = allocation["roles"]
        _require(cond["status"] == "evaluated" and cond["allocation_sha256"] == allocation["sha256"], "ARCHIVE-CONDITIONS")
        if method in methods:
            fk, tk = (method, seed, "discriminator-fit"), (method, seed, "discriminator-test")
            _match([by_key[fk]["observation"], by_key[tk]["observation"]], cond["generation"], "ARCHIVE-FLOW")
            fit, test = [len(v1["rows"]), len(populations[fk][0])], [len(v2["rows"]), len(populations[tk][0])]
            q = quality[method, seed]
            _require(q["observation"] == by_key[tk]["observation"] and q["allocation_sha256"] == allocation["sha256"]
                     and q["population_size"] == q["admissible"] == test[1] and q["domain_violations"] == 0, "ARCHIVE-QUALITY")
            if recalculate:
                p, pz = populations[tk]
                _match(ev._compare(raw, robust, p, pz), q["reference"])
                _match(ev._compare(_rows(v2["rows"]), _rows(v2["robust"]), p, pz), q["validation"])
                _match(ev._diversity(p, pz), q["diversity"])
                if method == "M01":
                    flow = by_key[tk]
                    g0 = tuple(flow["proposals"][i] for i in flow["states"][0])
                    g, gz = _rows(t["raw"] for t in g0), _rows(t["robust"] for t in g0)
                    _match(ev._compare(raw, robust, g, gz), q["genealogy"]["g0_vs_reference"])
                    _match(ev._compare(g, gz, p, pz), q["genealogy"]["final_vs_g0"])
                    _match(ev._diversity(g, gz), q["genealogy"]["g0_diversity"])
        else:
            _require(not cond["generation"], "ARCHIVE-CONTROL")
            fit, test = [len(v1["rows"]), len(v3["rows"])], [len(v2["rows"]), len(v4["rows"])]
        _match(fit, cond["fit_sizes"], "ARCHIVE-CLASSES")
        _match(test, cond["test_sizes"], "ARCHIVE-CLASSES")
        _require([r["name"] for r in cond["evaluators"]] == ["knn", "logistic"], "ARCHIVE-CLASSIFIER")
        for report in cond["evaluators"]:
            _classifier(report, fit, test, method, recalculate=recalculate)
        observed = dict(knn_distances=sum(fit) * sum(test), optimization_steps=ev.STEPS, gradient_terms=ev.STEPS * 10 * sum(fit),
                        auc_pairs=2 * test[0] * test[1], test_scores=2 * sum(test), discriminator_metric_sets=2)
        _match(observed, cond["work"], "ARCHIVE-COUNTS")
        work.update(observed)
    _ce(evaluation, reference, raw, robust, centres, widths, recalculate=recalculate)
    if recalculate:
        _summaries(evaluation, conditions, methods, seeds)
    work.update(conditions_evaluated=len(conditions), quality_reports=len(quality), quality_comparisons=2 * len(quality),
                ce_scenarios=len(evaluation["ce"]), emission_checks=sum(len(p[0]) for p in populations.values()),
                genealogy_comparisons=2 * sum(q["genealogy"] is not None for q in quality.values()),
                ce_distances=sum(s["distance_evaluations"] for s in evaluation["ce"]),
                quality_distances=sum(q["quality_distances"] for q in quality.values()),
                genealogy_distances=sum(q["genealogy_distances"] for q in quality.values()))
    _match(dict(work), evaluation["work"], "ARCHIVE-COUNTS")
    return dict(work, population_rows=sum(len(p[0]) for p in populations.values()), reference_rows=len(raw), flows=len(flows))


def _generation_evidence(generation, agenda, identities, centres, widths, reference_size, domains):
    fits = generation["shared_fits"]
    _require(len(fits) == len(agenda["shared_fits"]) == 2
             and [f["observation"] for f in fits] == generation["observations"]["shared_fits"], "ARCHIVE-FITS")
    for fit, declared in zip(fits, agenda["shared_fits"], strict=True):
        obs = fit["observation"]
        _require(obs["status"] == "completed" and obs["identity"] == identities and obs["method"] == declared["method"]
                 and obs["plan_sha256"] == declared["plan_sha256"] and obs["adjustments"] == 1 and bool(fit["parameters"]), "ARCHIVE-FITS")
        _require(fit["parameters_sha256"] == _digest((declared["plan_sha256"], _typed_payload(fit["parameters"]))), "ARCHIVE-FITS")
        if obs["method"] == "M05":
            _require(bool(fit["log_likelihood"]) and obs["responsibilities"] == len(fit["log_likelihood"]) * reference_size * len(fit["parameters"][0]), "ARCHIVE-FITS")
        else:
            _require(fit["log_likelihood"] is None, "ARCHIVE-FITS")
    flows = generation["flows"]
    declared = {_key(f["key"]): f for f in agenda["flows"]}
    _require(len(flows) == len(declared) == 50 and generation["observations"]["unreported_flows"] == 0
             and [item["observation"] for item in flows] == generation["observations"]["flows"], "ARCHIVE-FLOW")
    populations, by_key = {}, {}
    for flow in flows:
        obs = flow["observation"]
        key = _key(obs["key"])
        _require(key not in by_key and key in declared and obs["identity"] == identities, "ARCHIVE-FLOW")
        populations[key] = _ledger(flow, declared[key], centres, widths, reference_size, domains)
        by_key[key] = flow
    return populations, by_key


def _summaries(evaluation: dict, conditions: dict, methods: tuple, seeds: tuple) -> None:
    values = ("balanced_accuracy", "roc_auc", "gap_ba", "gap_auc")
    _require(set(evaluation["paired_summary"]) == set(methods), "ARCHIVE-SUMMARY")
    for method in methods:
        for index, name in enumerate(("knn", "logistic")):
            rows = [conditions[method, seed]["evaluators"][index] for seed in seeds]
            individual = [[seed, *(row[k] for k in values)] for seed, row in zip(seeds, rows, strict=True)]
            medians = [median(row[k] for row in rows) for k in values]
            paired = [[seed, *(row[k] - conditions["M01", seed]["evaluators"][index][k] for k in values[:2])]
                      for seed, row in zip(seeds, rows, strict=True)]
            _match(dict(by_seed=individual, medians=medians, paired_differences_vs_m01=paired), evaluation["paired_summary"][method][name])


def seal_archive(directory: Path, *, root: Path, documents: dict, failure: dict | None = None) -> dict:
    """Write available evidence and set COMPLETED only after the full audit."""

    return _seal_archive(directory, root, documents, failure, _ARTIFICIAL)


def _seal_archive(directory: Path, root: Path, documents: dict, failure: dict | None, profile: _ArchiveProfile) -> dict:
    _destination(directory, root, profile)
    _ordinary(directory, directory=True)
    manifest_hash = identity = payload_bytes = None
    audit = None
    failure_reason = failure
    try:
        started_bytes = _read(directory, "started.json")
        _require(set(documents).issubset(FILES[1:]), "ARCHIVE-INVENTORY")
        payloads = {"started.json": started_bytes, **{name: _bytes(jsonable(value)) for name, value in documents.items()}}
        _require(sum(map(len, payloads.values())) < LIMIT - 65536, "ARCHIVE-SPACE")
        for name, data in payloads.items():
            if name != "started.json":
                _write(directory, name, data)
        manifest = _manifest(payloads, profile)
        manifest_bytes = _bytes(manifest)
        _write(directory, "manifest.json", manifest_bytes)
        manifest_hash, identity = sha256(manifest_bytes).hexdigest(), manifest["execution_sha256"]
        payload_bytes = sum(map(len, payloads.values()))
        if failure_reason is None:
            start = perf_counter()
            _, _, loaded = _verified_files(directory, terminal=False, profile=profile)
            audit = _audit(loaded, recalculate=True, profile=profile)  # Re-read the on-disk evidence without the original Python objects.
            audit["seconds"] = perf_counter() - start
    except (OSError, ValueError, TypeError, KeyError, IndexError, ArithmeticError, IntegratedError) as error:
        code = str(error) if type(error) is PilotArchiveError else "ARCHIVE-VERIFY"
        failure_reason = {"stage": "custody", "code": code, "prior": failure}
    status = "COMPLETED" if failure_reason is None and audit is not None else "FAILED"
    receipt = {"version": profile.version, "status": status, "execution_sha256": identity, "manifest_sha256": manifest_hash, "payload_bytes": payload_bytes,
               "audit": audit, "failure": failure_reason}
    _write(directory, "terminal.json", _bytes(receipt))  # Seal the state once; a storage failure leaves the STARTED marker.
    return receipt


def open_archive(directory: Path, *, root: Path, expected_manifest: str | None = None, recalculate: bool = False) -> dict:
    """Open an explicitly selected, completed archive, optionally repeating only metric arithmetic."""

    return _open_archive(directory, root, expected_manifest, recalculate, _ARTIFICIAL)


def _open_archive(directory: Path, root: Path, expected_manifest: str | None, recalculate: bool, profile: _ArchiveProfile) -> dict:
    _destination(directory, root, profile)
    try:
        _ordinary(directory, directory=True)
        receipt = _decode(_read(directory, "terminal.json"))
        _require(receipt["version"] == profile.version and receipt["status"] == "COMPLETED" and receipt["audit"] is not None
                 and receipt["failure"] is None, "ARCHIVE-NOT-COMPLETED")
        manifest, digest, files = _verified_files(directory, terminal=True, profile=profile)
        _require(digest == receipt["manifest_sha256"] and manifest["execution_sha256"] == receipt["execution_sha256"], "ARCHIVE-RECEIPT")
        _require(receipt["payload_bytes"] == sum(f["bytes"] for f in manifest["files"].values()), "ARCHIVE-RECEIPT")
        _require(expected_manifest is None or HASH.fullmatch(expected_manifest) is not None and digest == expected_manifest, "ARCHIVE-SELECTION")
        audited = _audit(files, recalculate=recalculate, profile=profile)
        _match(audited, {key: receipt["audit"][key] for key in audited}, "ARCHIVE-RECEIPT")
    except PilotArchiveError:
        raise
    except (OSError, ValueError, TypeError, KeyError, IndexError, ArithmeticError, IntegratedError):
        raise PilotArchiveError("ARCHIVE-READ") from None
    return {"manifest": manifest, "receipt": receipt, "documents": files, "verified": audited}
