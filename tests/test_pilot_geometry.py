"""Validate the frozen geometry boundary against invented B8 inputs and independent oracles."""  # Keep the suite local to D1.

import builtins  # Instrument file access only within the geometry call.
from collections import Counter  # Verify multiplicities and count calls without a production ledger.
from copy import deepcopy  # Isolate fixture-owned receipts and source data.
from dataclasses import FrozenInstanceError, dataclass, fields, replace  # Build native fixture envelopes and controlled alterations.
from datetime import datetime, timedelta, timezone  # Anchor fixture authorization to a fixed clock.
from fractions import Fraction  # Evaluate rounding with exact representations of binary64 values.
from hashlib import sha256  # Build the independent B8 and geometry digest oracles.
from itertools import repeat  # Construct explicit frequency profiles.
import json  # Read versioned declarations and encode independently specified hash payloads.
from math import inf, isclose, nan, nextafter, ulp  # Construct adversarial finite values and exact neighbors.
from pathlib import Path  # Limit fixture file reads to declarative repository contracts.
import random  # Detect accidental RNG access along the preparation path.
import socket  # Place a scoped network sentinel after fixture construction.
from sys import float_info  # Use the largest finite binary64 endpoint.
from traceback import TracebackException  # Render ordinary errors without capturing local variables.
from types import SimpleNamespace  # Construct an untrusted structural lookalike.
from typing import Any, Callable  # Annotate heterogeneous B8 records and local wrappers.

import pytest  # Collect deterministic conformity and characterization scenarios.

from lung_nodule_ga import artificial_baselines, demo_selection, evolution, geo_evaluation, geo_integration  # Instrument prohibited historical paths.
from lung_nodule_ga import integrated_persistence, integration, loader, pilot_geometry as geo, pilot_input as pilot, split  # Exercise native contracts.
from lung_nodule_ga.loader import Diagnostic  # Issue plausible diagnostics for wholly invented input.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Read only the two versioned declarations used by the fixture.
GENES = ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume")  # Define the approved order independently.
PROTOCOL = "lung-nodule-ga-pilot-input-artificial-v0.2"  # Keep the artificial protocol explicit.
SOURCE = "D1-INVENTED-SOURCE"  # Give the trusted environment a controlled source key.
ISSUER = "D1-INVENTED-ISSUER"  # Fix the preparatory authority's fixture issuer.
PREP_ACT, GEO_ACT = "D1-INPUT-ACT", "D1-GEOMETRY-ACT"  # Separate the two operational acts.
OPERATION = "prepare_pilot_geometry"  # Specify the expected facade operation.
LIMITATIONS = ("ING-W004", "ING-W005", "ING-W006")  # Preserve the inherited documentary limitations.
START = datetime(2030, 1, 2, tzinfo=timezone.utc)  # Set a fixed interval for the historical preparation act.
STANDARD = (22, 10, 18, 14) * 128  # Set four frequencies of 128 in deliberately unsorted order.
REDACTED_MARKER = "D1-ARTIFICIAL-SANITIZATION-SENTINEL"  # Use an invented marker to distinguish visible exceptions.
Row = tuple[int | float, ...]  # Preserve original scalar types in the expected projection.
Record = dict[str, Any]  # Represent one native artificial annotation.


def _encoding(value: Any) -> list:  # Encode only the B8 types needed by the independent fixtures and payload oracle.
    if type(value) is dict:  # Canonicalize dict keys by their encoded representation.
        pairs = [(_encoding(key), _encoding(item)) for key, item in value.items()]  # Encode keys and values independently.
        return ["dict", sorted(pairs, key=lambda pair: _json(pair[0]))]  # Use the B8 ASCII key ordering.
    if type(value) in (list, tuple):  # Preserve the container kind and insertion order.
        return [type(value).__name__, [_encoding(item) for item in value]]  # Recurse only over the supported artificial data.
    if type(value) is str:  # Preserve bytes without normalizing text.
        return ["str", value.encode("utf-8", "surrogatepass").hex()]  # Use the specified hexadecimal text representation.
    if type(value) is int:  # Keep integer identities distinct from floats and booleans.
        return ["int", hex(value)]  # Follow the hexadecimal integer convention.
    if type(value) is float:  # Retain exact binary64 identity, including signed zero.
        return ["float", value.hex()]  # Follow the hexadecimal float convention.
    raise AssertionError("unexpected type in D1 identity oracle")  # Keep the oracle limited to fixture types.


def _json(value: Any) -> bytes:  # Fix the documented canonical ASCII settings.
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("ascii")  # Avoid locale or whitespace effects.


def _partition_oracle(records: list[Record]) -> str:  # Compute the independent native partition hash from explicit rows.
    lines = b"".join(_json(_encoding(record)) + b"\n" for record in records)  # Preserve the original record order.
    return sha256(b"lung-nodule-ga:partition:v0.1\n" + lines).hexdigest()  # Apply the documented B8 domain separator.


def _patient_key(patient: str) -> tuple[bytes, str]:  # Independently specify the historical prefix order.
    key = sha256(_json(["demo-patient-prefix-sha256-v0.1", 19, patient])).digest()  # Reproduce the declared ordering key.
    return key, patient  # Apply the textual tie breaker.


def _rows(schema: dict, patient: str, source: int, vectors: tuple[Row, ...]) -> list[Record]:  # Generate wholly invented annotations of one logical record.
    identity = dict(zip(schema["identifiers"], (patient, f"D1-STUDY-{source}", "D1-SERIES", "D1-NODULE"), strict=True))  # Give every record a unique logical key.
    records = []  # Preserve explicit source and annotation positions.
    for annotation, vector in enumerate(vectors):  # Keep the declared order even for repeated genotypes.
        row = {**identity, "source_record_number": source, "annotation_index": annotation}  # Fix B8 localizers.
        for name, spec in schema["annotation_fields"].items():  # Fill the remaining fields from their declared types.
            if spec["type"] == "vector3":  # Supply a mutable non-geometric field for the ownership case.
                row[name] = [0, -1, 2.5]  # Use invented coordinates.
            elif spec["type"] == "integer":  # Keep documentary category values valid.
                row[name] = spec["reference_domain"][0]  # Select the first declared code.
        row.update(zip(GENES, vector, strict=True))  # Insert the raw geometry exactly as specified by the test.
        records.append(row)  # Retain every generated annotation.
    return records  # Return the mutable fixture source for ownership tests.


def _issue(schema: dict, role: str, records: list[Record]) -> tuple[split.PartitionView, split.PartitionReceipt]:  # Issue legitimate native artificial B8 evidence.
    schema_hash = split._digest(schema)  # Use the historical implementation only for the schema receipt.
    view = split.PartitionView(role, records, "a" * 64, schema_hash, "b" * 64)  # Give both roles common artificial source anchors.
    lengths = Counter(record["source_record_number"] for record in records)  # Locate long logical records.
    diagnostics = tuple(Diagnostic("ING-W002", source) for source, size in lengths.items() if size > 4)  # Match the documented long-record diagnostic.
    receipt = split.PartitionReceipt(  # Bind native evidence to the artificial payload.
        "0.1-candidate", role, schema_hash, "a" * 64, "b" * 64, _partition_oracle(records),  # Use the independent partition digest.
        len(records), len(lengths), len({row["Patient ID"] for row in records}),  # Keep the three B8 cardinalities separate.
        {"ING-W001": 0, "ING-W002": len(diagnostics), "ING-W003": 0}, diagnostics, LIMITATIONS,  # Give all warning counts and limitations.
    )  # Publish the fixture envelope.
    return view, receipt  # Let the real input preparation validate these envelopes.


@dataclass(frozen=True)  # Bind expectations to the legitimate fixture before any controlled corruption.
class Scenario:  # Expose independent test expectations and the actual prepared input.
    prepared: pilot.PreparedPilotInput  # Use the real product of the historical preparation.
    authority: geo.ArtificialGeometryAuthorization  # Store independent expectations before constructing negatives.
    raw: tuple[Row, ...]  # Carry the exact invented vectors expected in R.
    localizers: tuple[tuple[int, int], ...]  # Carry independently specified source positions.
    training: split.PartitionView  # Keep the original artificial source available only to tests.
    validation: split.PartitionView  # Retain the original disjoint artificial observation.
    selected: list[Record]  # Keep original records for the independent hash oracle.


def _vectors(values: tuple[int | float, ...]) -> tuple[Row, ...]:  # Vary the first gene while keeping other axes independently well conditioned.
    return tuple((value, 21 + 8 * (idx % 4), 39 + 16 * (idx % 4)) for idx, value in enumerate(values))  # Provide distinct ranges on all axes.


@pytest.fixture(scope="module")  # Read the two declarative fixtures once, without using another test module.
def make_scenario() -> Callable[..., Scenario]:  # Construct legitimate artificial training and validation on demand.
    schema = json.loads((DOCS / "schema.json").read_text(encoding="utf-8"))  # Read the versioned schema only.
    representation = json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))  # Read the versioned representation only.
    patients = sorted(("D1-PATIENT-Á", "D1-PATIENT-B ", "D1-PATIENT-C"), key=_patient_key)  # Independently order whole groups.

    def make(values: tuple[int | float, ...] = STANDARD, *, first: int = 256, validation_value: int = 777) -> Scenario:  # Choose an exact reference size and independent validation.
        raw = _vectors(values)  # Define the expected R before building any historical object.
        left = _rows(schema, patients[1], 10, raw[:first])  # Put patient-order second first in source order.
        right = _rows(schema, patients[0], 30, raw[first:])  # Preserve the independently expected R annotation order.
        selected = left + right  # Keep the explicit reference partition.
        extra = _rows(schema, patients[2], 70, ((9191, 9292, 9393),) * 7)  # Add a complete train group outside the strict prefix.
        valid_rows = _rows(schema, "D1-VALIDATION", 90, ((validation_value, 777, 888),))  # Make validation disjoint.
        train, train_receipt = _issue(schema, "train", selected + extra)  # Bind the full authorized artificial train.
        validation, valid_receipt = _issue(schema, "validation", valid_rows)  # Bind the independent artificial validation.
        bundle = pilot.AuthorizedPartitionBundle(SOURCE, schema, train, train_receipt, validation, valid_receipt)  # Pass only the allowed roles.
        source = pilot.ArtificialSource(SOURCE, train.schema_sha256, deepcopy(train_receipt), deepcopy(valid_receipt), representation, lambda: bundle)  # Resolve just this invented source.
        act = pilot.AuthorizationContext(PREP_ACT, ISSUER, "0.2-candidate", PROTOCOL, "prepare_pilot_input", "artificial", SOURCE, ("train", "validation"), (19, 512, 640), START, START + timedelta(hours=1), "active")  # Form the historical preparatory act.
        trust = pilot.ArtificialPreparationAuthority(ISSUER, {PREP_ACT: act}, {SOURCE: source}, lambda: START)  # Supply independent expectations and a fixed clock.
        request = pilot.PreparationRequest("0.2-candidate", PROTOCOL, "prepare_pilot_input", PREP_ACT, SOURCE, "artificial", "R-GEO", ("train", "validation"), 19, 512, 640)  # Prepare only the approved artificial input.
        prepared = pilot.prepare_pilot_input(request, authority=trust)  # Use the real native facade to create R.
        authority = geo.ArtificialGeometryAuthorization(GEO_ACT, OPERATION, "artificial", PROTOCOL, SOURCE, _partition_oracle(train.records), _partition_oracle(selected))  # Anchor the expected R and parent independently of the prepared object.
        localizers = tuple((10, i) for i in range(len(left))) + tuple((30, i) for i in range(len(right)))  # Calculate expected localizers without the prepared evidence.
        return Scenario(prepared, authority, raw, localizers, train, validation, selected)  # Expose test-only inputs and expectations.

    return make  # Give callers fresh source ownership when they need it.


@pytest.fixture(scope="module")  # Share the immutable normal prepared fixture; mutation tests request a fresh source.
def scenario(make_scenario: Callable[..., Scenario]) -> Scenario:  # Use the exact even sample-size profile by default.
    return make_scenario()  # Prepare the normal authorized R once per test session.


def _prepare(scenario: Scenario) -> geo.PilotGeometryContext:  # Exercise the public geometry facade.
    return geo.prepare_pilot_geometry(scenario.prepared, operation=OPERATION, authorization_id=GEO_ACT, authority=scenario.authority)  # Require explicit trusted metadata.


@pytest.fixture(scope="module")  # Share a frozen normal geometry context between numerical tests.
def context(scenario: Scenario) -> geo.PilotGeometryContext:  # Obtain the nominal context through the public facade.
    return _prepare(scenario)  # Keep reduced tests separate from public preparation.


def _refuse(call: Callable[[], Any], code: str) -> geo.PilotGeometryError:  # Require the intended controlled error and exact catalog code.
    with pytest.raises(geo.PilotGeometryError) as caught:  # Treat an unexpected error or return as a failure.
        call()  # Execute the prespecified negative case.
    assert caught.value.code == code  # Verify diagnostic precedence and class.
    return caught.value  # Let message tests inspect the original object.


def _forbidden(*args: Any, **kwargs: Any) -> None:  # Fail only when the tested path reaches an explicitly blocked operation.
    pytest.fail("D1 reached a prohibited operation during geometry preparation")  # Keep the sentinels scoped and identifiable.


@pytest.mark.parametrize(("target", "field", "value", "code"), [  # Conformity T0642-07: refuse declarative incompatibilities before values.
    pytest.param("facade", "prepared", object(), "PGE-E04", id="wrong-context"),  # Reject an arbitrary object.
    pytest.param("facade", "prepared", SimpleNamespace(protocol_id=PROTOCOL), "PGE-E04", id="lookalike"),  # Reject structural substitutes.
    pytest.param("facade", "operation", "generate", "PGE-E01", id="wrong-operation"),  # Restrict the action.
    pytest.param("facade", "authority", None, "PGE-E01", id="absent-authority"),  # Require an independent act record.
    pytest.param("facade", "authority", object(), "PGE-E01", id="wrong-authority-type"),  # Reject unrelated authority values.
    pytest.param("facade", "authority", True, "PGE-E01", id="boolean-authority"),  # Reject a caller-declared flag.
    pytest.param("facade", "authorization_id", "", "PGE-E01", id="empty-act"),  # Require a recognized identifier.
    pytest.param("facade", "authorization_id", 5, "PGE-E01", id="wrong-act-type"),  # Reject coerced identifiers.
    pytest.param("facade", "authorization_id", "D1-OTHER-ACT", "PGE-E01", id="act-mismatch"),  # Require the independent act.
    pytest.param("authority", "operation", "prepare_pilot_input", "PGE-E01", id="prep-operation"),  # Reject the historical scope.
    pytest.param("authority", "origin", "real", "PGE-E02", id="wrong-origin"),  # Admit only the artificial origin.
    pytest.param("authority", "protocol_id", "D1-OTHER", "PGE-E02", id="wrong-authority-protocol"),  # Bind scope to the accepted protocol.
    pytest.param("prepared", "protocol_id", "D1-OTHER", "PGE-E02", id="wrong-prepared-protocol"),  # Check both protocol declarations.
    pytest.param("prepared", "contract_version", "0.0", "PGE-E03", id="wrong-input-version"),  # Require a compatible prepared result.
    pytest.param("authority", "source_id", "D1-OTHER", "PGE-E03", id="wrong-source"),  # Bind the registered source.
    pytest.param("authority", "reference_partition_sha256", "invalid", "PGE-E03", id="malformed-reference-digest"),  # Require canonical SHA-256 syntax.
    pytest.param("authority", "reference_partition_sha256", "1" * 64, "PGE-E03", id="reference-anchor"),  # Match the independent R digest.
    pytest.param("authority", "parent_partition_sha256", "2" * 64, "PGE-E03", id="parent-anchor"),  # Match the independent parent digest.
    pytest.param("selection", "source_id", "D1-OTHER", "PGE-E03", id="selection-source"),  # Refuse inconsistent selection evidence.
    pytest.param("evidence", "partition", "holdout", "PGE-E03", id="artificial-holdout-evidence"),  # Simulate only a forbidden metadata label.
    pytest.param("evidence", "representation", "R-MIX", "PGE-E03", id="wrong-representation"),  # Keep the geometry continuous.
    pytest.param("view", "partition", "validation", "PGE-E03", id="wrong-view-role"),  # Refuse before defensive copy.
    pytest.param("view", "snapshot_sha256", "3" * 64, "PGE-E03", id="view-header-link"),  # Reconcile native B8 headers.
    pytest.param("receipt", "receipt_version", "0.0", "PGE-E03", id="receipt-header-version"),  # Refuse an incompatible native receipt.
])  # Keep each refusal traceable to a guard.
def test_conformity_early_guard(scenario: Scenario, monkeypatch: pytest.MonkeyPatch, target: str, field: str, value: Any, code: str) -> None:  # Exercise early failures through the public facade.
    prepared = scenario.prepared  # Start from the legitimate fixture before arming sentinels.
    kwargs = dict(prepared=prepared, operation=OPERATION, authorization_id=GEO_ACT, authority=scenario.authority)  # Use explicit unrelated authorization anchors.
    if target == "facade":  # Change one public argument.
        kwargs[field] = value  # Leave all other inputs legitimate.
    elif target in ("prepared", "authority"):  # Change one native declaration.
        kwargs[target] = replace(kwargs[target], **{field: value})  # Preserve the other independently determined fields.
    else:  # Change exactly one nested metadata field.
        slot = {"selection": "selection_evidence", "evidence": "projection_evidence", "view": "_reference", "receipt": "_reference_receipt"}[target]  # Locate the native envelope.
        kwargs["prepared"] = replace(prepared, **{slot: replace(getattr(prepared, slot), **{field: value})})  # Reconstruct only the artificial bad header.
    with monkeypatch.context() as patch:  # Guard the calls that can see or copy raw data.
        patch.setattr(pilot.PreparedPilotInput, "projection", property(_forbidden), raising=False)  # Reject any early projection read.
        patch.setattr(pilot.PreparedPilotInput, "reference", property(_forbidden))  # Reject any early reference copy.
        patch.setattr(pilot.PreparedPilotInput, "reference_receipt", property(_forbidden))  # Reject any early receipt copy.
        patch.setattr(geo, "_fit_reference", _forbidden)  # Reject any early numerical pass.
        _refuse(lambda: geo.prepare_pilot_geometry(**kwargs), code)  # Require the original diagnostic and no capture.


def test_conformity_required_arguments(scenario: Scenario) -> None:  # T0642-07: treat argument omission as Python signature validation.
    with pytest.raises(TypeError, match="required keyword-only"):  # Keep malformed invocation distinct from a complete refused request.
        geo.prepare_pilot_geometry(scenario.prepared)  # Omit the mandatory authorization arguments deliberately.


@pytest.mark.parametrize("case", ("operation-and-projection", "reused-act-and-degenerate", "holdout-and-poisoned-records"))  # Conformity T0642-07: establish precedence in combinations.
def test_conformity_guard_precedence(scenario: Scenario, make_scenario: Callable[..., Scenario], monkeypatch: pytest.MonkeyPatch, case: str) -> None:  # Anchor each refusal independently of the other defect.
    if case == "reused-act-and-degenerate":  # Obtain a legitimate R that would have a degenerate scale.
        scenario = make_scenario((10,) * 512)  # Let the input stage accept constant geometry.
    prepared, authority, operation, act = scenario.prepared, scenario.authority, OPERATION, GEO_ACT  # Start with separate expected metadata.
    if case == "operation-and-projection":  # Pair an invalid operation with a malformed projection.
        prepared, operation, code = replace(prepared, projection=()), "generate", "PGE-E01"  # The operation must win.
    elif case == "reused-act-and-degenerate":  # Pair a reused 06.4.1 act ID with an invalid scale.
        authority, act, code = replace(authority, authorization_id=PREP_ACT), PREP_ACT, "PGE-E01"  # Reuse must be rejected first.
    else:  # Model the forbidden role entirely in memory.
        class PoisonedRows(list):  # Detect copies, iteration and length queries of a forbidden role.
            __iter__ = __len__ = __deepcopy__ = _forbidden  # Refuse any inspection of this invented payload.
        prepared = replace(prepared, _reference=replace(prepared._reference, partition="holdout", records=PoisonedRows()))  # Supply only a fake envelope.
        code = "PGE-E03"  # The role precedes the record shape check.
    with monkeypatch.context() as patch:  # Watch the forbidden capture and numerical paths.
        patch.setattr(pilot.PreparedPilotInput, "reference", property(_forbidden))  # Prove no reference copy occurs.
        patch.setattr(geo, "_fit_reference", _forbidden)  # Prove no fit occurs.
        _refuse(lambda: geo.prepare_pilot_geometry(prepared, operation=operation, authorization_id=act, authority=authority), code)  # Require the first applicable diagnostic.


@pytest.mark.parametrize("size", (511, 641))  # Conformity T0642-01/07: enforce both bounds before capture.
def test_conformity_cardinality_guard(scenario: Scenario, monkeypatch: pytest.MonkeyPatch, size: int) -> None:  # Change only the fake native list size.
    original = scenario.prepared  # Preserve the legitimate anchor.
    records = (original.reference.records * 2)[:size]  # Produce a bounded invalid list without touching protected data.
    variant = replace(original, _reference=replace(original._reference, records=records))  # Submit an artificial bad header.
    monkeypatch.setattr(pilot.PreparedPilotInput, "reference", property(_forbidden))  # Ensure the guard uses only metadata.
    _refuse(lambda: _prepare(replace(scenario, prepared=variant)), "PGE-E04")  # Reject both invalid cardinalities.


@pytest.mark.parametrize(("case", "code"), [  # Conformity T0642-07: reject payload, typing and provenance divergences.
    ("value", "PGE-E05"), ("row-order", "PGE-E05"), ("gene-order", "PGE-E05"),  # Distinguish value and ordering changes.
    ("cardinality", "PGE-E04"), ("multiplicity", "PGE-E05"), ("missing-gene", "PGE-E04"),  # Distinguish structural and content changes.
    ("string-gene", "PGE-E04"), ("bool-gene", "PGE-E04"), ("int-as-float", "PGE-E05"),  # Reject invalid types and lossy raw identity.
    ("float-as-int", "PGE-E05"), ("positive-as-negative-zero", "PGE-E05"), ("negative-as-positive-zero", "PGE-E05"),  # Distinguish binary raw representations.
    ("different-localizer", "PGE-E05"), ("bool-localizer", "PGE-E04"),  # Require exact native position types.
    ("logical-count", "PGE-E03"), ("patient-count", "PGE-E03"), ("group-size", "PGE-E03"),  # Reject evidence count changes.
    ("duplicate-patient", "PGE-E03"), ("wrong-first-attainment", "PGE-E03"), ("coherent-record-tampering", "PGE-E03"),  # Reconcile local counts and the anchored digest.
], ids=lambda value: value)  # Include the named negative and its diagnostic in its identifier.
def test_conformity_identity_negative(scenario: Scenario, make_scenario: Callable[..., Scenario], case: str, code: str) -> None:  # Corrupt a copy only after setting legitimate anchors.
    if case in {"float-as-int", "positive-as-negative-zero", "negative-as-positive-zero"}:  # Materialize the intended legal scalar type in R.
        first = {"float-as-int": 22.0, "positive-as-negative-zero": 0.0, "negative-as-positive-zero": -0.0}[case]  # Select exact representation.
        scenario = make_scenario((first, *STANDARD[1:]))  # Anchor the original sign or type independently.
    if case == "wrong-first-attainment":  # Give the earlier patient three rows and the later one 512.
        scenario = make_scenario((22, 10, 18, 14) * 128 + (22, 10, 18), first=512)  # Both ordered groups are needed to reach the original target.
    prepared = scenario.prepared  # Keep the stable legitimate source.
    view, receipt, selection = prepared.reference, prepared.reference_receipt, prepared.selection_evidence  # Obtain copies of mutable B8 inputs.
    raw = list(prepared.projection)  # Work on a fresh projection container.
    first_value, *tail = raw[0]  # Hold the two unaffected coordinates.
    if case in {"value", "string-gene", "bool-gene", "int-as-float", "float-as-int", "positive-as-negative-zero", "negative-as-positive-zero"}:  # Change one scalar only.
        new_value = {"value": 999, "string-gene": "22", "bool-gene": True, "int-as-float": 22.0, "float-as-int": 22, "positive-as-negative-zero": -0.0, "negative-as-positive-zero": 0.0}[case]  # Supply the intended controlled type or sign.
        raw[0] = (new_value, *tail)  # Keep array shape unchanged.
    elif case == "row-order":  # Swap distinct annotations without changing counts.
        raw[0], raw[1] = raw[1], raw[0]  # Violate relative projection order.
    elif case == "gene-order":  # Reorder coordinates within one row.
        raw[0] = (tail[0], first_value, tail[1])  # Retain the same scalar multiset.
    elif case == "cardinality":  # Shorten only the projected rows.
        raw.pop()  # Keep native cardinality untouched.
    elif case == "multiplicity":  # Increase one genotype count at the expense of another.
        raw[0] = raw[1]  # Preserve total size.
    elif case == "missing-gene":  # Remove a declared coordinate from one native row.
        del view.records[0][GENES[0]]  # Trigger the structural gate.
    elif case == "different-localizer":  # Modify only the declared annotation linkage.
        selection = replace(selection, localizers=((10, 999), *selection.localizers[1:]))  # Keep record values intact.
    elif case == "bool-localizer":  # Supply a numerically comparable but invalid positional type.
        view.records[0]["annotation_index"] = False  # Reject bool independently of integer equality.
    elif case in {"logical-count", "patient-count"}:  # Change one denominator.
        field = "source_record_count" if case == "logical-count" else "patient_count"  # Distinguish the two units.
        receipt = replace(receipt, **{field: 99})  # Preserve the trusted row identity.
    elif case == "group-size":  # Keep group order while declaring the wrong sizes.
        selection = replace(selection, group_sizes=(255, 257))  # Preserve the claimed total.
    elif case == "duplicate-patient":  # Declare the same selected identifier twice.
        selection = replace(selection, patients=(selection.patients[0],) * 2)  # Keep both size entries.
    elif case == "wrong-first-attainment":  # Keep exact group counts but reverse the prefix order.
        selection = replace(selection, patients=selection.patients[::-1], group_sizes=selection.group_sizes[::-1])  # Force the target to have been reached earlier.
    else:  # Make raw rows and projection agree after changing content.
        view.records[0][GENES[0]] = 999  # Change an authorized value in the copied selection.
        raw[0] = (999, *tail)  # Keep the supplied projection internally consistent.
        assert _partition_oracle(view.records) != scenario.authority.reference_partition_sha256  # Keep the trusted anchor from the original fixture.
    variant = replace(prepared, _reference=view, _reference_receipt=receipt, projection=tuple(raw), selection_evidence=selection)  # Use controlled fixture-only construction.
    _refuse(lambda: _prepare(replace(scenario, prepared=variant)), code)  # Require refusal using the initial independent authority.


def test_characterization_coherent_global_links(scenario: Scenario) -> None:  # T0642-07: characterize the limits of the local digest and trusted authority.
    prepared = scenario.prepared  # Start from an authorized artificial R.
    altered = {"schema_sha256": "c" * 64, "snapshot_sha256": "d" * 64, "manifest_sha256": "e" * 64}  # Alter only links outside the local hash coverage.
    variant = replace(prepared, _reference=replace(prepared.reference, **altered), _reference_receipt=replace(prepared.reference_receipt, **altered), projection_evidence=replace(prepared.projection_evidence, **altered))  # Keep all three native envelopes coherent.
    result = _prepare(replace(scenario, prepared=variant))  # Exercise the documented local coverage limit.
    assert all(getattr(result.projection_evidence, key) == digest for key, digest in altered.items())  # Observe that these coherent declarations survive.
    assert result.geometry_sha256 == _prepare(scenario).geometry_sha256  # Keep geometry identity separate from those global links.


def test_conformity_restricted_fit_and_accounting(scenario: Scenario, monkeypatch: pytest.MonkeyPatch) -> None:  # T0642-01/09/11: prove restricted preparation and count real calls.
    counts: Counter[str] = Counter()  # Keep all observations local to this test.
    def spy(owner: Any, name: str, key: str) -> None:  # Count a delegated operation exactly once at its boundary.
        original = getattr(owner, name)  # Preserve the actual geometry operation.
        def count(*args: Any, **kwargs: Any) -> Any:  # Wrap without replacing its semantics.
            counts[key] += 1  # Record the operation before delegation.
            if key == "fit":  # Verify the only data passed to the adjuster.
                assert len(args) == 1 and not kwargs and _encoding(args[0]) == _encoding(scenario.raw)  # Require only the independent restricted R projection.
            return original(*args, **kwargs)  # Preserve the production result.
        monkeypatch.setattr(owner, name, count)  # Install only for this test.

    for name, key in (("_fit_reference", "fit"), ("_quantile", "quantile"), ("ContinuousTransform", "constructor"), ("_partition_digest", "partition-digest"), ("_digest", "geometry-digest"), ("_binary64", "conversion-vector"), ("_same_raw", "match-row")):  # Enumerate observable operation boundaries.
        spy(geo, name, key)  # Keep wrappers on the candidate's own imports or functions.
    for name in ("transform", "inverse"):  # Observe both directions of the real arithmetic.
        spy(integration.ContinuousTransform, name, name)  # Delegate to the historical methods.
    for name in ("reference", "reference_receipt"):  # Count access to the public defensive-copy properties.
        getter = getattr(pilot.PreparedPilotInput, name).fget  # Preserve the actual native copy operation.
        def count_copy(instance: pilot.PreparedPilotInput, *, label: str = name, read: Callable = getter) -> Any:  # Bind each distinct property.
            counts[label] += 1  # Count the requested copy of the approved source.
            return read(instance)  # Retain native copy semantics.
        monkeypatch.setattr(pilot.PreparedPilotInput, name, property(count_copy))  # Replace only the descriptor for the duration of this test.

    forbidden_calls = (  # Guard reachable delegates after all fixture construction.
        (pilot, ("prepare_pilot_input", "_derive_reference", "_patient_order", "_capture")),  # Block any new source resolution, prefix selection or preparation.
        (demo_selection, ("prepare_demo_reference",)),  # Block the demonstration selection facade.
        (split, ("prepare_partition", "split_records", "select_partition")),  # Block whole-source segregation and partition reconstruction.
        (integration, ("prepare_reference", "fit_transform")),  # Block repeated B8 projection and fallback.
        (geo_integration, ("prepare_geo", "evolve_geo", "fit_geo_baselines", "sample_geo")),  # Block historical engines and baseline front doors.
        (artificial_baselines, ("_fit_gaussian_numeric", "_fit_mixture_numeric", "sample")),  # Block the approved future method families here.
        (evolution, ("evolve", "vary")),  # Block generation, selection and mutation.
        (geo_evaluation, ("evaluate_geo",)), (integrated_persistence, ("persist_integrated",)),  # Block evaluation and persistence.
        (loader, ("load_records",)), (random.Random, ("random",)),  # Block ingest and RNG use.
        (socket, ("create_connection",)), (socket.socket, ("connect", "connect_ex")),  # Block common network connection entry points.
    )  # Keep the sentinel coverage explicit.
    for owner, names in forbidden_calls:  # Install only the selected sentinels.
        for name in names:  # Fail on the first forbidden call.
            monkeypatch.setattr(owner, name, _forbidden)  # Leave pytest's infrastructure untouched outside the call.
    for name in ("validation", "validation_receipt", "parent_receipt", "schema"):  # Block access to unused prepared payload or metadata.
        monkeypatch.setattr(pilot.PreparedPilotInput, name, property(_forbidden))  # Activate after legitimate fixture preparation.
    with monkeypatch.context() as patch:  # Guard file I/O only during a direct geometry invocation.
        patch.setattr(builtins, "open", _forbidden)  # Detect common file access without disturbing collection.
        patch.setattr(Path, "open", _forbidden)  # Detect pathlib access within the same call.
        result = _prepare(scenario)  # Prepare the geometry with the real arithmetic and localized sentinels.
    n = len(scenario.raw)  # Count the independently known number of approved annotations.
    assert counts == {"fit": 1, "reference": 1, "reference_receipt": 1, "quantile": 9, "constructor": 1, "partition-digest": 1, "geometry-digest": 1, "conversion-vector": n + 2, "match-row": n, "transform": n + 2, "inverse": n}  # Reconcile each counted boundary.
    assert result.genes == GENES and result.localizers == scenario.localizers  # Preserve axes and annotation order.
    assert _encoding(result.reference_raw) == _encoding(scenario.raw)  # Check exact type, sign, sequence and multiplicity.
    assert Counter(row[0] for row in result.reference_raw) == {10: 128, 14: 128, 18: 128, 22: 128}  # Require all four artificial frequencies.
    assert result.transform.centers == (16, 33, 63) and result.transform.widths == (6, 12, 24)  # Check parameters against the algebraic frequency oracle.
    snapshot = counts.copy()  # Distinguish preparation costs from subsequent calls.
    raw, z = (16, 33, 63), (0, 0, 0)  # Set exact midpoints.
    assert result.to_robust(raw) == z and result.to_raw(z) == raw  # Exercise both standalone numerical methods.
    assert result.admit_raw(raw).status == result.admit_robust(z).status == "admitted"  # Exercise both emission methods.
    assert counts["fit"] == snapshot["fit"] and counts["quantile"] == snapshot["quantile"]  # Refuse any adjustment during consumption.


@pytest.mark.parametrize(("size", "first"), ((513, 256), (640, 320)), ids=("odd-513", "inclusive-640"))  # Conformity T0642-01/03: test odd and maximum-size legitimate envelopes.
def test_conformity_legal_reference_sizes(make_scenario: Callable[..., Scenario], size: int, first: int) -> None:  # Prepare the full facade at both selected sizes.
    values = tuple((22, 10, 18, 14)[index % 4] for index in range(size))  # Preserve the intended width and input order.
    scenario = make_scenario(values, first=first)  # Keep both groups below the first attainment individually.
    result = _prepare(scenario)  # Exercise the unchanged public size guards.
    assert len(result.reference_raw) == len(result.reference_robust) == size  # Require full, aligned cardinality.
    assert result.localizers == scenario.localizers  # Preserve the original selected annotation order.
    if size == 513:  # The median is the 257th value of the sorted odd profile.
        assert result.transform.centers[0] == 18 and result.transform.widths[0] == 8  # Positions 128 and 384 are exactly 14 and 22.


def test_conformity_validation_does_not_affect_geometry(scenario: Scenario, make_scenario: Callable[..., Scenario]) -> None:  # T0642-01: change only disjoint legitimate validation.
    changed = make_scenario(validation_value=1789)  # Reissue both parties' artificial evidence before preparation.
    assert changed.validation.records != scenario.validation.records  # Confirm the intended independent variation.
    left, right = _prepare(scenario), _prepare(changed)  # Prepare two authorized geometries.
    assert left.reference_raw == right.reference_raw and left.geometry_sha256 == right.geometry_sha256  # Require equal geometry from the same R.
    assert left.transform.centers == right.transform.centers and left.transform.widths == right.transform.widths  # Compare the fixed adjustment explicitly.


def test_conformity_ordinary_ownership(make_scenario: Callable[..., Scenario]) -> None:  # T0642-01/07: verify isolated mutability and frozen result members.
    scenario = make_scenario()  # Keep the source original private to this case.
    result = _prepare(scenario)  # Publish a stable candidate snapshot.
    original = (result.geometry_sha256, _encoding(result.reference_raw), result.reference_robust, result.localizers, result.transform.centers, result.transform.widths)  # Record independent before/after expectations.
    scenario.prepared.reference.records[0][GENES[0]] = 913  # Mutate only a defensive copy.
    scenario.prepared.reference_receipt.warning_counts["ING-W002"] = 999  # Mutate only a copied receipt.
    scenario.training.records[0]["Nodule Centroid"][0] = 927  # Change mutable original data after ownership transfer.
    scenario.training.records[0][GENES[0]] = 929  # Change a raw value in the fixture source.
    for target, attr in ((result, "geometry_sha256"), (result.transform, "widths"), (result.raw_domain, "lower"), (result.robust_domain, "upper"), (result.selection_evidence, "sample_count"), (result.projection_evidence.diagnostics[0], "code")):  # Exercise ordinary reassignment at multiple levels.
        with pytest.raises(FrozenInstanceError):  # Require the normal Python immutability guarantee.
            setattr(target, attr, None)  # Avoid adversarial bypasses of dataclass freezing.
    assert all(type(row) is tuple and all(type(value) in (int, float) for value in row) for row in result.reference_raw)  # Check nested raw content types.
    assert all(type(row) is tuple and all(type(value) is float for value in row) for row in result.reference_robust)  # Check nested robust content types.
    assert all(type(localizer) is tuple for localizer in result.localizers)  # Check immutable position pairs.
    assert all(not isinstance(getattr(result, field.name), (split.PartitionView, split.PartitionReceipt, pilot.PreparedPilotInput)) for field in fields(result))  # Refuse native mutable envelopes in the product.
    assert all("validation" not in field.name and "holdout" not in field.name for field in fields(result))  # Keep excluded roles outside the context fields.
    assert result.projection_evidence.semantic_alignment_confirmed is False and result.global_limitations == LIMITATIONS  # Preserve the scientific limitation.
    assert result.to_robust((16, 33, 63)) == (0, 0, 0)  # Use the still-frozen parameters.
    rebuilt = _prepare(scenario)  # Reuse the already owned input after mutating fixture originals.
    for candidate in (result, rebuilt):  # Check both the existing output and replay of the stable input.
        assert (candidate.geometry_sha256, _encoding(candidate.reference_raw), candidate.reference_robust, candidate.localizers, candidate.transform.centers, candidate.transform.widths) == original  # Require ordinary stability.


def test_conformity_independent_identities(scenario: Scenario, make_scenario: Callable[..., Scenario], context: geo.PilotGeometryContext) -> None:  # T0642-07: verify both native and local versioned digests independently.
    expected_r = _partition_oracle(scenario.selected)  # Use the fixture-selected records, not the supplied evidence.
    assert expected_r == context.reference_partition_sha256 == scenario.authority.reference_partition_sha256  # Reconcile the three identities.
    assert split._partition_digest(scenario.selected) == expected_r  # Separately verify interoperability with B8.
    expected_payload = (  # Construct all twelve fields from the documented contract and the analytical fixture.
        "pilot-geometry-v0.1-candidate", expected_r, "R-GEO", "0.1-candidate", GENES, "type-7-binary64-weighted-endpoints",  # Identify version, R and sequence.
        (16.0, 33.0, 63.0), (6.0, 12.0, 24.0), (10, 21, 39), (22, 45, 87), (-1.0, -1.0, -1.0), (1.0, 1.0, 1.0),  # Fix the independently derived parameter and bound values.
    )  # Keep the payload separate from the act and runtime results.
    assert len(expected_payload) == 12  # Record the corrected documented field count.
    expected_geo = sha256(_json(_encoding(expected_payload))).hexdigest()  # Apply the independent typed geometry oracle.
    assert context.geometry_sha256 == expected_geo and split._digest(expected_payload) == expected_geo  # Compare both the candidate and the historical encoder.
    other_act = "D1-OTHER-INDEPENDENT-GEOMETRY-ACT"  # Define a distinct, compatible controlled act.
    repeated = geo.prepare_pilot_geometry(scenario.prepared, operation=OPERATION, authorization_id=other_act, authority=replace(scenario.authority, authorization_id=other_act))  # Verify the digest is independent of act identity.
    assert repeated.geometry_sha256 == expected_geo and repeated.authorization_id != context.authorization_id  # Keep scope and geometry identities distinct.
    changed = _prepare(make_scenario(tuple(value + 1 for value in STANDARD)))  # Make a legitimate reference with shifted centers and content.
    assert changed.reference_partition_sha256 != expected_r and changed.geometry_sha256 != expected_geo  # Require a changed covered identity.


def test_conformity_type7_reduced() -> None:  # T0642-03: reduced unit oracle for both quartiles and the frozen transform.
    rows = tuple((x, 2 * x + 1, 4 * x - 1) for x in (10, 14, 18, 22))  # Set independent affine axes.
    fitted, columns = geo._fit_reference(rows)  # Exercise only the numerical primitive on four values.
    assert fitted.centers == (16, 33, 63) and fitted.widths == (6, 12, 24)  # Give the analytic medians and differences.
    assert integration._quantile(columns[0], 0.25) == 13 and integration._quantile(columns[0], 0.75) == 19  # Verify both type-7 quartiles separately.
    expected = (-1.0, -1.0 / 3.0, 1.0 / 3.0, 1.0)  # Set algebraic images before any transformation.
    assert tuple(fitted.transform(row) for row in rows) == tuple((z, z, z) for z in expected)  # Check direct arithmetic on all axes.
    assert tuple(fitted.inverse((z, z, z)) for z in expected) == rows  # Check inverses against the original rows.


def test_conformity_type7_integral(scenario: Scenario, context: geo.PilotGeometryContext) -> None:  # T0642-03: assert the analytic integral reference profile through the facade.
    assert Counter(row[0] for row in scenario.raw) == {10: 128, 14: 128, 18: 128, 22: 128}  # Confirm the exact quartile-boundary frequencies.
    assert context.transform.centers == (16, 33, 63) and context.transform.widths == (6, 12, 24)  # Verify all three independently scaled axes.
    expected = {10: -1.0, 14: -1.0 / 3.0, 18: 1.0 / 3.0, 22: 1.0}  # Define expected images from the contract.
    observed = [row[0] for row in context.reference_robust]  # Preserve the actual returned annotation sequence.
    assert observed == [expected[row[0]] for row in scenario.raw]  # Require correct mapping and natural multiplicities.
    assert [expected[x] for x in sorted(expected)] == sorted(set(observed))  # Check the expected strictly increasing distinct coordinates.


@pytest.mark.parametrize("profile", ("constant", "plateau", "overflow"))  # Conformity T0642-02: reject naturally invalid IQRs.
def test_conformity_degenerate_no_fallback(make_scenario: Callable[..., Scenario], monkeypatch: pytest.MonkeyPatch, profile: str) -> None:  # Verify priority before construction, domains and audit.
    profiles = {"constant": (16,) * 512, "plateau": (10,) + (16,) * 510 + (22,), "overflow": (-float_info.max,) * 256 + (float_info.max,) * 256}  # Specify the three independent conditions.
    scenario = make_scenario(profiles[profile])  # Prepare a legitimate artificial but geometrically invalid R.
    for name in ("ContinuousTransform", "_domains", "_audit_reference", "PilotGeometryContext"):  # Detect partial publication or downstream checks.
        monkeypatch.setattr(geo, name, _forbidden)  # Establish the first invalid IQR as the stopping point.
    monkeypatch.setattr(integration, "fit_transform", _forbidden)  # Ensure historical unit fallback is never used here.
    _refuse(lambda: _prepare(scenario), "PGE-E07")  # Require a controlled degeneracy diagnostic.


def test_conformity_historical_fallback_preserved() -> None:  # T0642-02/11: verify the distinct historical contract on a reduced artificial fixture.
    rows = ((10, 30, 50),) * 4  # Use identical native continuous rows.
    old = integration.TrainingReference(integration._SPECS["R-GEO"], rows)  # Construct a reduced historical reference only.
    historical = integration.fit_transform(old)  # Exercise its authorized legacy unit fallback.
    assert historical.widths == (1, 1, 1) and historical.zero_iqr == (True, True, True)  # Observe fallback exactly as specified.
    _refuse(lambda: geo._fit_reference(rows), "PGE-E07")  # The reduced strict primitive must reject the same geometry.


@pytest.mark.parametrize("sign", (1, -1), ids=("positive", "negative"))  # Conformity T0642-03: exercise both signs without imposing a source range.
@pytest.mark.parametrize(("offset", "exact"), ((-1, True), (0, True), (1, False), (2, True), (3, False), (4, True)), ids=("below", "boundary", "odd-1", "even-2", "odd-3", "even-4"))  # Use the binary64 spacing oracle.
def test_conformity_binary64_integer(offset: int, exact: bool, sign: int) -> None:  # Exercise the reduced numeric primitive independently of R size.
    value = sign * ((1 << 53) + offset)  # Construct the exact mathematical integer before conversion.
    if exact:  # Assert exact round-trip to an integer without fuzzy comparison.
        assert int(geo._binary64((value, 0, 0))[0]) == value  # Confirm representability for each expected even case.
    else:  # Refuse when conversion would change the mathematical value.
        _refuse(lambda: geo._binary64((value, 0, 0)), "PGE-E06")  # Verify the controlled precision diagnostic.


class NumericSubclass(float):  # Supply a well-defined float subclass to the strict input guard.
    """Model a numerically equal value with the wrong native type."""  # Keep the test boundary explicit.


@pytest.mark.parametrize(("row", "code"), [  # Conformity T0642-03/07: verify representation and structural refusals through the public interface.
    pytest.param((1 << 2048, 0, 0), "PGE-E06", id="int-overflow"),  # Exceed binary64 conversion capacity.
    pytest.param((nan, 0, 0), "PGE-E06", id="nan"),  # Reject unordered floating input.
    pytest.param((inf, 0, 0), "PGE-E06", id="positive-infinity"),  # Reject positive infinity.
    pytest.param((-inf, 0, 0), "PGE-E06", id="negative-infinity"),  # Reject negative infinity.
    pytest.param((True, 0, 0), "PGE-E04", id="bool"),  # Reject the integer subclass bool.
    pytest.param(("10", 0, 0), "PGE-E04", id="numeric-string"),  # Reject coercion.
    pytest.param((NumericSubclass(10), 0, 0), "PGE-E04", id="float-subclass"),  # Require the exact scalar type.
    pytest.param([10, 0, 0], "PGE-E04", id="list"),  # Reject a mutable vector container.
    pytest.param((10, 0), "PGE-E04", id="width"),  # Require exactly three genes.
])  # Keep malformed and numerical errors separately traceable.
def test_conformity_numerical_input_refusals(context: geo.PilotGeometryContext, row: Any, code: str) -> None:  # Test the independent forward interface.
    _refuse(lambda: context.to_robust(row), code)  # Match the declared guard outcome.


def test_conformity_signed_zero_and_numeric_equality(make_scenario: Callable[..., Scenario]) -> None:  # T0642-03/07: distinguish raw identity without creating artificial geometric separation.
    scenario = make_scenario((0.0, -0.0, 10, 10.0, *STANDARD[4:]))  # Introduce two numerically equal pairs in legitimate R.
    result = _prepare(scenario)  # Accept unchanged mathematical coincidences.
    assert _encoding(result.reference_raw) == _encoding(scenario.raw)  # Preserve both integer/float identity and the sign bit.
    assert result.reference_robust[0][0] == result.reference_robust[1][0]  # Allow signed zeros to occupy the same coordinate.
    assert result.reference_robust[2][0] == result.reference_robust[3][0]  # Allow equal numeric values of different raw types.


def test_conformity_subnormal_and_forward_overflow(make_scenario: Callable[..., Scenario]) -> None:  # T0642-03: prove viable subnormal geometry and refusal of a nonfinite forward image.
    unit = ulp(0.0)  # Define the smallest positive binary64 subnormal.
    profile = tuple(value for n in (8, 12, 16, 20) for value in repeat(n * unit, 128))  # Use hand-computable quartiles.
    result = _prepare(make_scenario(profile))  # Prepare through the legitimate full reference path.
    assert result.transform.centers[0] == 14 * unit and result.transform.widths[0] == 6 * unit  # Check the exact subnormal scale.
    assert result.raw_domain.lower[0] == 8 * unit and result.robust_domain.lower[0] == -1  # Verify domain construction remains valid.
    assert result.to_raw((-1.0, 0.0, 0.0))[0] == 8 * unit  # Reconstruct the subnormal extreme.
    _refuse(lambda: result.to_robust((float_info.max, 33, 63)), "PGE-E08")  # The finite external observation overflows division.


def _rounded_oracle(x: float, center: float, width: float) -> tuple[float, float, Fraction]:  # T0642-03: derive each binary64 rounding from exactly represented operands.
    fx, fm, fs = map(Fraction, (x, center, width))  # Convert exact binary inputs, without decimal-string approximation.
    d = float(fx - fm)  # Round the exact difference once to nearest binary64.
    z = float(Fraction(d) / fs)  # Round the exact scaled difference.
    p = float(Fraction(z) * fs)  # Round only after the exact inverse product.
    recovered = float(Fraction(p) + fm)  # Round the exact final addition.
    half = Fraction(1, 2)  # Compute the theoretical error bound without binary64 underflow.
    bound = half * (Fraction(ulp(d)) + fs * Fraction(ulp(z)) + Fraction(ulp(p)) + Fraction(ulp(recovered)))  # Evaluate the documented four-term sum exactly.
    return z, recovered, bound  # Separate the analytic bound from productive tolerance.


def test_conformity_natural_collapsed_distinction(make_scenario: Callable[..., Scenario]) -> None:  # T0642-03: construct the prescribed natural collapse without monkeypatch.
    neighbor = nextafter(1.0, inf)  # Construct the next binary64 value independently.
    profile = (1.0, neighbor) + (2.0,) * 126 + (4.0,) * 256 + (6.0,) * 128  # Fix Q1=3.5, median=4, and Q3=4.5.
    first, first_roundtrip, _ = _rounded_oracle(1.0, 4.0, 1.0)  # Evaluate the expected first image before calling the candidate.
    second, second_roundtrip, _ = _rounded_oracle(neighbor, 4.0, 1.0)  # Independently evaluate its distinct neighbor.
    assert 1.0 < neighbor and first == second == -3.0  # Require the prespecified natural collapse.
    assert isclose(1.0, first_roundtrip, rel_tol=1e-12, abs_tol=1e-12) and isclose(neighbor, second_roundtrip, rel_tol=1e-12, abs_tol=1e-12)  # Establish the monotonicity guard should be reached.
    scenario = make_scenario(profile)  # Route the legitimate artificial profile through the public facade.
    _refuse(lambda: _prepare(scenario), "PGE-E10")  # Distinguish loss of order from inversion failure.


def test_conformity_incompatible_roundtrip(make_scenario: Callable[..., Scenario]) -> None:  # T0642-03: exercise a natural cancellation failure with valid nonzero IQR.
    center = 10**16  # Define an exactly representable median.
    profile = (1,) + (center - 16,) * 127 + (center,) * 256 + (center + 16,) * 128  # Fix Q1=m−4, Q3=m+4 and IQR=8 analytically.
    _, recovered, _ = _rounded_oracle(1.0, float(center), 8.0)  # Compute the expected inverse independently.
    assert recovered == 0 and not isclose(1.0, recovered, rel_tol=1e-12, abs_tol=1e-12)  # Prove the sample violates the productive tolerance.
    scenario = make_scenario(profile)  # Validate the artificial source through the historical input facade.
    _refuse(lambda: _prepare(scenario), "PGE-E09")  # Require rejection before publication.


@pytest.mark.parametrize("raw", ((10.125, 22.2, 85.25), (21.9, 40.375, 45.375), (27.25, 9.5, 100.75)))  # Conformity T0642-03: include distinct axes and an external observation.
def test_conformity_ulp_oracle(context: geo.PilotGeometryContext, raw: Row) -> None:  # Compare productive binary64 arithmetic to an independent exact rational model.
    expected = tuple(_rounded_oracle(x, center, width) for x, center, width in zip(raw, (16.0, 33.0, 63.0), (6.0, 12.0, 24.0), strict=True))  # Use analytic fixture parameters and finite intermediates.
    robust = context.to_robust(raw)  # Exercise the real direct operation.
    reconstructed = context.to_raw(robust)  # Apply the same frozen parameters in reverse.
    for x, z, xr, (want_z, want_xr, bound) in zip(raw, robust, reconstructed, expected, strict=True):  # Check every gene against the oracle.
        assert (z, xr) == (want_z, want_xr)  # Require the prescribed operation sequence in binary64.
        assert abs(Fraction(x) - Fraction(xr)) <= bound  # Verify the independent analytical rounding bound.
        assert isclose(x, xr, rel_tol=1e-12, abs_tol=1e-12)  # Check historical inversion tolerance separately.


@pytest.mark.parametrize(("raw", "robust"), (((10, 21, 39), (-1.0, -1.0, -1.0)), ((22, 45, 87), (1.0, 1.0, 1.0)), ((16.0, 33, 63), (0.0, 0.0, 0.0))), ids=("lower", "upper", "interior"))  # Conformity T0642-04: exercise exact inclusive bounds and a raw float.
def test_conformity_domains_and_admissions(context: geo.PilotGeometryContext, raw: Row, robust: Row) -> None:  # Verify direct correspondence to independently derived extremes.
    assert context.raw_domain.lower == (10, 21, 39) and context.raw_domain.upper == (22, 45, 87)  # Reconcile minima and maxima in gene order.
    assert context.robust_domain.lower == (-1, -1, -1) and context.robust_domain.upper == (1, 1, 1)  # Check images of the declared raw extremes.
    raw_result, robust_result = context.admit_raw(raw), context.admit_robust(robust)  # Verify enclosure in both directions.
    for result in (raw_result, robust_result):  # Require complete membership and both values on acceptance.
        assert (result.status, result.raw_in_domain, result.robust_in_domain) == ("admitted", True, True)  # Preserve explicit statuses.
        assert result.raw == raw and result.robust == robust  # Compare analytic raw and robust values.
    assert _encoding(raw_result.raw) == _encoding(raw)  # Require the original types in a raw admission.


@pytest.mark.parametrize(("scale", "proposed", "membership"), [  # Conformity T0642-04: reject exact exterior neighbors and giant finite integers before arithmetic.
    pytest.param("raw", (nextafter(10.0, -inf), 33, 63), (False, None), id="raw-one-gene"),  # Reject just below one raw lower bound.
    pytest.param("raw", (nextafter(22.0, inf), 33, nextafter(87.0, inf)), (False, None), id="raw-two-genes"),  # Reject two raw upper neighbors.
    pytest.param("robust", (nextafter(-1.0, -inf), 0.0, 0.0), (None, False), id="robust-one-gene"),  # Reject just below one robust lower bound.
    pytest.param("robust", (nextafter(1.0, inf), 0.0, nextafter(1.0, inf)), (None, False), id="robust-two-genes"),  # Reject two robust upper neighbors.
    pytest.param("raw", ((1 << 53) + 1, 33, 63), (False, None), id="raw-outside-inexact"),  # Reject an inexact integer before conversion.
    pytest.param("robust", (1 << 2048, 0, 0), (None, False), id="robust-outside-finite-int"),  # Reject a finite integer before inversion or overflow.
])  # Pin the intended membership before running any transform.
def test_conformity_outside_before_arithmetic(context: geo.PilotGeometryContext, monkeypatch: pytest.MonkeyPatch, scale: str, proposed: Row, membership: tuple) -> None:  # Verify zero numerical calls on early domain refusal.
    monkeypatch.setattr(geo, "_binary64", _forbidden)  # Any explicit conversion would violate guard order.
    monkeypatch.setattr(geo, "_apply", _forbidden)  # Neither direction should be needed.
    result = getattr(context, f"admit_{scale}")(proposed)  # Exercise the requested independent scale.
    assert result.status == "outside_domain" and (result.raw_in_domain, result.robust_in_domain) == membership  # Keep the other scale unchecked.
    assert result.raw is None and result.robust is None  # Never present rejected values as emitted.


def test_conformity_inexact_integer_inside_domain(make_scenario: Callable[..., Scenario]) -> None:  # T0642-03/04: refuse representability after a valid domain check.
    midpoint = 1 << 53  # Use a region where even integer spacing matters.
    scenario = make_scenario((midpoint - 8,) * 256 + (midpoint + 8,) * 256)  # Give an exactly representable interval around the boundary.
    result = _prepare(scenario)  # Prepare an otherwise admissible large-coordinate domain.
    assert result.raw_domain.lower[0] < midpoint + 1 < result.raw_domain.upper[0]  # Prove containment independently from conversion.
    _refuse(lambda: result.admit_raw((midpoint + 1, 33, 63)), "PGE-E06")  # Reject the finite but nonrepresentable interior value.


def test_conformity_outside_transform_independent(context: geo.PilotGeometryContext) -> None:  # T0642-04: transform a finite external observation without expanding either domain.
    raw, expected_z = (28, 33, 63), (2.0, 0.0, 0.0)  # Fix expected values using the analytic scale.
    before = (context.geometry_sha256, context.transform.centers, context.transform.widths, context.raw_domain, context.robust_domain)  # Capture the original parameters and intervals.
    assert context.to_robust(raw) == expected_z and context.to_raw(expected_z) == raw  # Verify both independent numerical directions.
    assert context.admit_raw(raw).status == context.admit_robust(expected_z).status == "outside_domain"  # Require emission to keep both original domains.
    assert before == (context.geometry_sha256, context.transform.centers, context.transform.widths, context.raw_domain, context.robust_domain)  # Prove no mutation or widening.


@pytest.mark.parametrize(("case", "expected_calls"), (("raw-accept", (1, 0)), ("robust-accept", (1, 1)), ("raw-divergence", (1, 0)), ("robust-divergence", (0, 1)), ("reencoded-outside", (1, 1))))  # T0642-04/09: exercise both regular and intentionally injected branches.
def test_characterization_admission_calls(context: geo.PilotGeometryContext, monkeypatch: pytest.MonkeyPatch, case: str, expected_calls: tuple[int, int]) -> None:  # Distinguish observed membership from arithmetic or simulated inconsistencies.
    delegate = geo._apply  # Keep the real operation on ordinary paths.
    counted: Counter[bool] = Counter()  # Separate direct and inverse calls.
    def observed(transform: integration.ContinuousTransform, row: Row, *, inverse: bool = False) -> Row:  # Instrument only the admission under examination.
        counted[inverse] += 1  # Count one complete arithmetic application.
        if case in ("raw-divergence", "reencoded-outside") and not inverse:  # Intentionally force a finite, incompatible forward image.
            return (2.0, 0.0, 0.0)  # Exercise the target branch without asserting natural occurrence.
        if case == "robust-divergence" and inverse:  # Simulate a raw reconstruction that exceeds one limit.
            return (28.0, 33.0, 63.0)  # Keep the simulated result finite.
        return delegate(transform, row, inverse=inverse)  # Preserve real arithmetic elsewhere.
    monkeypatch.setattr(geo, "_apply", observed)  # Apply the local numerical sentinel.
    monkeypatch.setattr(geo, "_fit_reference", _forbidden)  # Reject any post-publication fit.
    if case == "reencoded-outside":  # Both initial proposals pass but consistency is violated on re-encoding.
        _refuse(lambda: context.admit_robust((0.0, 0.0, 0.0)), "PGE-E10")  # Characterize the simulated consistency failure.
    else:  # Exercise a regular result or the simulated cross-scale outcome.
        result = context.admit_raw((16, 33, 63)) if case.startswith("raw") else context.admit_robust((0.0, 0.0, 0.0))  # Choose the path with an internal initial proposal.
        expected = {"raw-accept": ("admitted", True, True), "robust-accept": ("admitted", True, True), "raw-divergence": ("scale_disagreement", True, False), "robust-divergence": ("scale_disagreement", False, True)}  # Declare expected memberships independently of wrapper output.
        assert (result.status, result.raw_in_domain, result.robust_in_domain) == expected[case]  # Keep the two observed scales visible.
        if case.endswith("divergence"):  # Never publish vectors on an ordinary refusal.
            assert result.raw is None and result.robust is None  # Require an empty rejected result.
    assert (counted[False], counted[True]) == expected_calls  # Reconcile the exact direct and inverse accounting.


def test_characterization_proposed_vs_emitted_robust(make_scenario: Callable[..., Scenario]) -> None:  # T0642-04, C1-05 and R1-04: establish the documented rounding discrepancy naturally.
    mid = 1 << 54  # Use the R1 center exactly.
    profile = (mid - 8,) * 256 + (mid + 8,) * 256  # Define the IQR of 16 and robust domain of ±0.5.
    result = _prepare(make_scenario(profile))  # Exercise the legitimate public facade with all three genes.
    robust_proposed = (0.01, 0.0, 0.0)  # Choose a strictly interior robust coordinate.
    candidate_raw = float(Fraction(mid) + 16 * Fraction(robust_proposed[0]))  # Independently round exact reconstruction to binary64.
    robust_emitted = float((Fraction(candidate_raw) - mid) / 16)  # Independently encode the emitted raw coordinate.
    assert result.transform.centers[0] == mid and result.transform.widths[0] == 16  # Confirm the prescribed analytic fixture.
    assert result.robust_domain.lower[0] == -0.5 and result.robust_domain.upper[0] == 0.5  # Confirm the exact closed robust interval.
    assert -0.5 < robust_proposed[0] < 0.5 and mid - 8 <= candidate_raw <= mid + 8  # Check both mathematical memberships.
    assert candidate_raw == mid and robust_emitted == 0.0 != robust_proposed[0]  # Demonstrate the rounding discrepancy before examining the admission fields.
    admission = result.admit_robust(robust_proposed)  # Record the unmodified candidate's behavior.
    assert admission.status == "admitted" and admission.raw == (candidate_raw, 33.0, 63.0)  # Confirm actual emitted raw coordinates.
    assert _encoding(admission.robust) == _encoding(robust_proposed)  # Characterize the stored original proposal.
    assert result.to_robust(admission.raw) == (robust_emitted, 0.0, 0.0)  # Preserve separate evidence for future fitness integration.


def test_conformity_inverse_overflow(context: geo.PilotGeometryContext) -> None:  # T0642-03/04: distinguish numerical inverse failure from domain rejection.
    proposal = (float_info.max, 0.0, 0.0)  # Set finite input whose inverse multiplication overflows.
    _refuse(lambda: context.to_raw(proposal), "PGE-E09")  # Translate historical inversion overflow.
    assert context.admit_robust(proposal).status == "outside_domain"  # The emission path legitimately stops before that inverse.


@pytest.mark.parametrize(("target", "kind", "code"), [  # T0642-02/03/07: inject known historical failures at their true boundaries.
    ("partition", "split", "PGE-E04"), ("partition", "recursion", "PGE-E04"),  # Exercise B8 encoding failures.
    ("quantile", "integration", "PGE-E07"), ("median", "integration", "PGE-E08"),  # Distinguish quartile from center failure.
    ("domain", "geo", "PGE-E10"), ("direct", "integration", "PGE-E08"), ("inverse", "integration", "PGE-E09"),  # Verify domain and arithmetic translations.
], ids=("split-encoding", "recursion-encoding", "quartile", "median", "domain", "direct", "inverse"))  # Keep injected failures explicitly labeled.
def test_conformity_controlled_sanitization(scenario: Scenario, monkeypatch: pytest.MonkeyPatch, target: str, kind: str, code: str) -> None:  # Exercise diagnostic translation without weakening the expected candidate.
    errors = {"split": split.SplitError("SPL-E009"), "recursion": RecursionError(), "integration": integration.IntegrationError("INT-E006"), "geo": geo_integration.GeoError("GEO-E002")}  # Use documented historical rejection types.
    original_error = errors[kind]  # Supply only one controlled cause to the target.
    original_error.args = (REDACTED_MARKER,)  # Make illicit disclosure detectable in public rendering.
    def fail(*args: Any, **kwargs: Any) -> Any:  # Simulate the pertinent delegate failure.
        raise original_error  # Preserve its independently supplied marker.
    if target == "median":  # Allow valid IQRs before injecting a center error.
        original = geo._quantile  # Retain the true quantile on the quartile probabilities.
        def selective(column: list[float], probability: float) -> float:  # Block only the intended median.
            return fail() if probability == 0.5 else original(column, probability)  # Preserve all prior arithmetic.
        monkeypatch.setattr(geo, "_quantile", selective)  # Inject one center-specific incompatibility.
    elif target in {"direct", "inverse"}:  # Replace one direction only.
        attr = "transform" if target == "direct" else "inverse"  # Use the real historical method boundary.
        monkeypatch.setattr(integration.ContinuousTransform, attr, fail)  # Leave all other validation intact.
    else:  # Inject a failed partition digest, quartile, or constructor.
        monkeypatch.setattr(geo, {"partition": "_partition_digest", "quantile": "_quantile", "domain": "GeoDomain"}[target], fail)  # Reach the contractual translation path.
    exc = _refuse(lambda: _prepare(scenario), code)  # Require a controlled, specific failure.
    rendered = "".join(TracebackException.from_exception(exc, capture_locals=False).format())  # Inspect the ordinary visible traceback.
    assert all(REDACTED_MARKER not in text for text in (str(exc), repr(exc), rendered))  # Keep the marker out of ordinary diagnostics.
    assert exc.__cause__ is None and exc.__suppress_context__ and exc.__context__ is original_error  # Distinguish suppressed presentation from retained Python internals.


def test_characterization_unexpected_exception(scenario: Scenario, monkeypatch: pytest.MonkeyPatch) -> None:  # T0642-07 and R1-05: expose the controlled simulation of an unexpected failure.
    def unexpected(rows: tuple[Row, ...]) -> str:  # Inject a noncatalog programming exception at a relevant boundary.
        raise RuntimeError(REDACTED_MARKER)  # Give the error an invented identifiable message.
    monkeypatch.setattr(geo, "_partition_digest", unexpected)  # Preserve candidate behavior outside this isolated simulation.
    with pytest.raises(RuntimeError) as caught:  # Document the absence of a general sanitization boundary.
        _prepare(scenario)  # Exercise the real capture sequence.
    assert REDACTED_MARKER in str(caught.value)  # Report ordinary exposure in the simulated unexpected path.
