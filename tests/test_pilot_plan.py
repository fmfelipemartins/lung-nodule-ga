"""Exercise the frozen pilot plan with invented geometry and independent contract oracles."""  # Keep D2 local to planning.

from collections import Counter  # Check independent axis and fit multiplicities.
from dataclasses import fields, replace  # Inspect the public configuration and construct negative variants.
from hashlib import sha256  # Use only the standard library in the hash oracles.
from itertools import product  # Enumerate the approved keys without consulting the candidate.
import json  # Encode the codec and typed identity payloads.
from typing import Callable  # Describe calls expected to refuse a declaration.

import pytest  # Run the focused artificial validation and restore scoped patches.

from lung_nodule_ga import pilot_plan as plan  # Exercise only the authorized planning component.

METHODS = ("M01", "M02", "M03", "M04", "M05")  # Fix the canonical method axis from the contract.
MAIN_SEEDS = (101, 203, 307, 409, 503)  # Fix the design groups independently.
PURPOSES = ("discriminator-fit", "discriminator-test")  # Use only the ratified wire literals.
KEYS = tuple(product(METHODS, MAIN_SEEDS, PURPOSES))  # Materialize the independently ordered logical universe.
MAX_U64 = (1 << 64) - 1  # Set the mathematical limit independently of production.
GENES = ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume")  # Fix the R-GEO axis order.
PLAN_VERSION = "pilot-plan-v0.2-candidate"  # Use the ratified implementation identifier in the oracles.
GEOMETRY = (  # Invent all metadata without building or reading a reference.
    "pilot-geometry-v0.1-candidate", "lung-nodule-ga-pilot-input-artificial-v0.2", "artificial", "D2-INVENTED-SOURCE",  # Declare the synthetic scope.
    "a" * 64, "b" * 64, GENES, 512,  # Supply invented B8 links and the lower cardinality bound.
)  # Follow the contractual eight-element geometry payload.
LIMITS = {  # Fix expected limits before any planning execution.
    "M01": (64, 20, 64, None, None),  # Evolve twenty generations with a fixed descendant count.
    "M02": (64, None, None, 64, None),  # Draw exactly one empirical population of complete rows.
    "M03": (64, None, None, 64, None),  # Draw exactly one empirical population of marginal values.
    "M04": (64, None, None, None, 3200),  # Bound Gaussian sampling.
    "M05": (64, None, None, None, 3200),  # Bound diagonal mixture sampling.
}  # Keep inapplicable fields distinct from zero.
CONFIGURATION = (  # Use the approved ordered names and values as independent scientific evidence.
    ("contract", "ENT-06.4.2-B"), ("revision", "0.3"), ("representation", "R-GEO"), ("genes", GENES),  # Fix contract and chromosome order.
    ("reference_weight", "uniform-per-annotation"), ("reference_seed", 19), ("reference_target", 512), ("reference_ceiling", 640),  # Fix reference requirements.
    ("reference_selection", "pilot-first-complete-prefix-v0.1"), ("reference_ordering", "demo-patient-prefix-sha256-v0.1"),  # Fix both selection identifiers.
    ("reference_scaling", "median-and-iqr-on-R"), ("quantile_convention", "type-7-binary64-weighted-endpoints"),  # Fix geometry conventions.
    ("degenerate_scale_policy", "reject"), ("emission_domain", "empirical-extrema-of-R"), ("methods", METHODS),  # Fix limits and method order.
    ("method_semantics", (("M01", "nsga-ii"), ("M02", "joint-empirical-resampling"), ("M03", "independent-empirical-marginals"), ("M04", "multivariate-gaussian"), ("M05", "diagonal-gmm"))),  # Bind the five approved families.
    ("main_seeds", MAIN_SEEDS), ("purposes", PURPOSES), ("population_size", 64), ("generations_after_g0", 20),  # Fix the agenda design axes and nominal sizes.
    ("support_neighbors", 5), ("crossover_probability", 0.9), ("mutation_probability", (1, 3)), ("robust_mutation_sigma", 0.15),  # Preserve the exact mutation ratio and other parameters.
    ("gmm_components", 3), ("parametric_attempt_limit", 3200),  # Fix mixture size and parameterized sampling cap.
    ("evolutionary_policy", (  # Specify the approved selection, variation, and emission policies.
        "empirical-initialization-with-replacement", "binary-tournament", "pareto-ranking", "crowding",  # Fix initialization and ranking.
        "arithmetic-crossover-common-coefficient", "independent-gaussian-mutation-per-gene", "elitist-survival",  # Fix variation and survival.
        "one-population-size-of-offspring-proposals-per-generation", "reject-without-clipping", "no-replacement-for-rejected-offspring",  # Fix proposal and rejection rules.
        "no-discriminator-in-fitness", "complete-final-population", "no-automatic-repair", "no-candidate-fallback",  # Keep the approved emission restrictions.
    )),  # Close the ordered policy declaration.
    ("objectives", ("minimize-mean-distance-to-k-nearest-R", "minimize-negative-distance-to-nearest-R")),  # Preserve both objectives in minimization form.
    ("fitness_representation", "robust-transform-of-admitted-raw"), ("proposal_evidence", "retain-original-robust-proposal-separately"),  # Preserve emitted and proposed coordinates separately.
    ("evaluation_pairing", "one-V1-V4-allocation-per-main-seed-shared-by-all-methods"),  # Keep paired evaluation declared without allocating patients.
)  # Terminate the complete scientific payload.
CODEC_DESCRIPTOR = (  # Specify all seventeen pairs in the order ratified for B8.
    ("codec_id", "lung-nodule-ga-pilot:seed:generation:v1"), ("protocol", "lung-nodule-ga-pilot"), ("version", "v1"), ("namespace", "generation"),  # Fix the codec identity.
    ("field_order", ("protocol", "version", "namespace", "main_seed", "method", "purpose")),  # Bind all six array fields in order.
    ("serialization", "json-array"), ("ensure_ascii", True), ("separators", (",", ":")), ("allow_nan", False),  # Fix JSON options.
    ("encoding", "ascii"), ("trailing_newline", False), ("bom", False), ("purposes", PURPOSES),  # Fix byte details and purpose literals.
    ("hash_algorithm", "sha256"), ("prefix_bytes", 8), ("byteorder", "big"), ("signed", False),  # Fix digest interpretation.
)  # Keep the descriptor independent of candidate metadata.
Key = tuple[str, int, str]  # Represent a logical key without requiring candidate classes in the oracle.


def _typed(value: object) -> list:  # Independently encode only the types needed by these B8 payloads.
    if value is None:  # Preserve absence as its own tag.
        return ["null"]  # Keep absent limits distinguishable from zero.
    kind = type(value)  # Dispatch by concrete type to detect coercions in observed values.
    if kind is bool:  # Preserve the Boolean tag independently of int.
        return ["bool", value]  # Keep the JSON Boolean value as typed.
    if kind is int:  # Apply B8 hexadecimal integer spelling.
        return ["int", hex(value)]  # Preserve the full seed without decimal conversion.
    if kind is float:  # Apply exact hexadecimal float spelling.
        return ["float", value.hex()]  # Preserve the binary representation.
    if kind is str:  # Apply UTF-8 hexadecimal text encoding.
        return ["str", value.encode("utf-8", "surrogatepass").hex()]  # Keep code points unnormalized.
    if kind is tuple:  # Preserve sequence type and ordering.
        return ["tuple", [_typed(item) for item in value]]  # Encode each field under its own tag.
    raise AssertionError("unsupported type in the D2 identity oracle")  # Detect unapproved data in the independent expectation.


def _json_bytes(payload: object) -> bytes:  # Serialize the two independent expectations using their shared JSON settings.
    return json.dumps(payload, ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode("ascii")  # Produce compact ASCII without BOM or terminator.


def _digest(payload: tuple) -> str:  # Specify the necessary B8 digest without importing the production encoder.
    return sha256(_json_bytes(_typed(payload))).hexdigest()  # Hash the explicit typed representation.


def _oracle_seed(key: Key) -> int:  # Derive the expected integer from ratified literals and standard-library operations.
    method, seed, purpose = key  # Read the logical dimensions independently of wire order.
    payload = _json_bytes(["lung-nodule-ga-pilot", "v1", "generation", seed, method, purpose])  # Bind seed, method and purpose in wire order.
    return int(sha256(payload).hexdigest()[:16], 16)  # Interpret the leading eight bytes through their hexadecimal spelling.


def _expected_fits(geometry_payload: tuple) -> tuple[tuple[str, str], ...]:  # Bind each planned fit to the independent scientific and geometry payloads.
    configuration = _digest(("lung-nodule-ga:pilot-configuration:v0.1", CONFIGURATION))  # Build the configuration digest from approved values.
    return tuple((method, _digest(("lung-nodule-ga:pilot-shared-fit-plan:v0.1", PLAN_VERSION, method, (configuration, geometry_payload)))) for method in ("M04", "M05"))  # Retain exactly the two deterministic declarations.


def _reject(operation: Callable[[], object], code: str) -> plan.PilotPlanError:  # Assert the specific controlled diagnostic and preserve it for inspection.
    with pytest.raises(plan.PilotPlanError) as captured:  # Reject accidental Python errors or an apparent success.
        operation()  # Exercise the one declared operation.
    assert captured.value.code == code  # Require the expected guard to take precedence.
    return captured.value  # Allow the sanitization checks to examine presentation.


def _with_flow(agenda: plan.PilotAgenda, **changes: object) -> plan.PilotAgenda:  # Adulterate exactly one declaration while preserving the fixture.
    return replace(agenda, flows=(replace(agenda.flows[0], **changes), *agenda.flows[1:]))  # Keep size, order, and all other fields unchanged.


@pytest.fixture(scope="module")  # Share immutable artificial planning input throughout the file.
def configuration() -> plan.PilotConfiguration:  # Construct the actual default configuration once.
    return plan.PilotConfiguration()  # Exercise the real constructor validation.


@pytest.fixture(scope="module")  # Reuse only the base declaration, with replacements for negative cases.
def agenda(configuration: plan.PilotConfiguration) -> plan.PilotAgenda:  # Build one seeded agenda with wholly invented metadata.
    return plan.build_pilot_agenda(configuration, plan.GeometryBinding(*GEOMETRY))  # Use the public planning facade.


@pytest.fixture(scope="module")  # Keep the expected values entirely in memory.
def oracle_table() -> dict[Key, int]:  # Cover all fifty keys independently of the production agenda order.
    return {key: _oracle_seed(key) for key in KEYS}  # Compute each expected integer directly from the ratified contract.


def test_t1_scientific_configuration(configuration: plan.PilotConfiguration) -> None:  # Reconcile every scientific field and its typed identity.
    observed = tuple((field.name, getattr(configuration, field.name)) for field in fields(configuration))  # Read actual field order and contents.
    assert _typed(observed) == _typed(CONFIGURATION)  # Check scientific values, strict types, and ordering.
    assert plan.PLAN_VERSION == PLAN_VERSION  # Check the independent implementation identifier.
    expected = _digest(("lung-nodule-ga:pilot-configuration:v0.1", CONFIGURATION))  # Compute the typed configuration identity from the independent declaration.
    assert configuration.configuration_sha256 == plan.PilotConfiguration().configuration_sha256 == expected  # Confirm replay without using production as the oracle.


@pytest.mark.parametrize(("field", "value", "code"), [  # Cover exact types, allowed values and versioning.
    pytest.param("population_size", 64.0, "PLN-E01", id="float-integer"),  # Reject numeric coercion even when the values compare equal.
    pytest.param("reference_seed", True, "PLN-E01", id="boolean-integer"),  # Reject bool as a scientific integer.
    pytest.param("mutation_probability", (1, 4), "PLN-E01", id="changed-ratio"),  # Keep the exact approved ratio.
    pytest.param("methods", METHODS[::-1], "PLN-E01", id="reordered-methods"),  # Refuse changes to approved order.
    pytest.param("main_seeds", (101, 101, 307, 409, 503), "PLN-E01", id="duplicate-design-label"),  # Refuse silent deduplication.
    pytest.param("crossover_probability", float("nan"), "PLN-E01", id="nan-probability"),  # Reject nonfinite values.
    pytest.param("revision", "0.2", "PLN-E02", id="old-contract"),  # Require the ratified revision.
])  # Keep each condition independently traceable.
def test_t1_rejects_incompatible_configuration(field: str, value: object, code: str) -> None:  # Exercise the public constructor without altering the default.
    _reject(lambda: plan.PilotConfiguration(**{field: value}), code)  # Change one field at a time.


@pytest.mark.parametrize("size", (512, 640))  # Accept both inclusive reference size boundaries.
def test_t2_artificial_geometry(configuration: plan.PilotConfiguration, size: int) -> None:  # Bind approved metadata without touching a reference.
    geometry = plan.GeometryBinding(*GEOMETRY[:-1], size)  # Substitute only the artificial cardinality.
    built = plan.build_pilot_agenda(configuration, geometry)  # Pass the actual public geometry guard.
    assert built.geometry == geometry and built.geometry.reference_count == size  # Preserve the independent binding and its size.


@pytest.mark.parametrize(("field", "value", "code"), [  # Exercise incompatible geometry metadata one field at a time.
    ("version", "pilot-geometry-v0.0", "PLN-E02"), ("protocol_id", "D2-OTHER", "PLN-E03"),  # Bind exact version and protocol identifiers.
    ("origin", "real", "PLN-E04"), ("genes", GENES[::-1], "PLN-E05"),  # Reject origin or reversed gene order without resolving anything.
    ("source_id", " ", "PLN-E05"), ("reference_partition_sha256", "a" * 63, "PLN-E05"),  # Require an opaque nonempty ID and a complete hash.
    ("geometry_sha256", "A" * 64, "PLN-E05"), ("geometry_sha256", "z" * 64, "PLN-E05"),  # Require lowercase hexadecimal identities.
    ("reference_count", 511, "PLN-E05"), ("reference_count", 641, "PLN-E05"),  # Enforce the closed cardinality interval.
    ("reference_count", 512.0, "PLN-E05"), ("reference_count", True, "PLN-E05"),  # Reject otherwise coercible cardinality types.
])  # Keep the structural scope independent of authentication.
def test_t2_rejects_geometry(configuration: plan.PilotConfiguration, field: str, value: object, code: str) -> None:  # Verify failures through the actual planning ingress.
    wrong = replace(plan.GeometryBinding(*GEOMETRY), **{field: value})  # Create a malformed artificial declaration only.
    _reject(lambda: plan.build_pilot_agenda(configuration, wrong), code)  # Check the intended diagnostic.


def test_t3_all_seeds_match_independent_oracle(oracle_table: dict[Key, int]) -> None:  # Prove replay, order independence and distinct effective values.
    assert _json_bytes(["lung-nodule-ga-pilot", "v1", "generation", 101, "M01", "discriminator-fit"]) == b'["lung-nodule-ga-pilot","v1","generation",101,"M01","discriminator-fit"]'  # Pin the documentary byte example.
    observed = {key: plan.derive_pilot_seed(plan.FlowKey(*key)) for key in KEYS}  # Evaluate the actual codec for every contracted input.
    replay = {key: plan.derive_pilot_seed(plan.FlowKey(*key)) for key in reversed(KEYS)}  # Request the same keys in reverse order.
    assert observed == replay == oracle_table  # Require exact agreement for all associations in both passes.
    distinct = len(set(observed.values()))  # Check separation across methods, purposes and main seeds.
    assert distinct == 50 and all(type(seed) is int and 0 <= seed <= MAX_U64 for seed in observed.values())  # Confirm the full concrete domain and uniqueness.
    for label, key in (("first", KEYS[0]), ("last", KEYS[-1])):  # Report only the documentary endpoints from the observed table.
        print(f"D2 {label} {key}: {observed[key]}")  # Let pytest retain the actual output as validation evidence.
    print(f"D2 exact associations: {len(observed)}/{len(oracle_table)}; distinct: {distinct}")  # Record the observed comparison without a seed file.


@pytest.mark.parametrize(("key", "code"), [  # Reject wrong keys, wire literals and coercible field types.
    pytest.param(("M06", 101, PURPOSES[0]), "PLN-E08", id="method"),  # Reject a method outside the panel.
    pytest.param((1, 101, PURPOSES[0]), "PLN-E08", id="method-type"),  # Reject even a method-like numeral.
    pytest.param(("M01", 19, PURPOSES[0]), "PLN-E06", id="selection-seed"),  # Keep the selection namespace separate.
    pytest.param(("M01", 101.0, PURPOSES[0]), "PLN-E06", id="float"),  # Refuse loss of integer identity.
    pytest.param(("M01", True, PURPOSES[0]), "PLN-E06", id="bool"),  # Refuse the Boolean integer subtype.
    pytest.param(("M01", "101", PURPOSES[0]), "PLN-E06", id="text"),  # Refuse numeric text.
    pytest.param(("M01", 101, "train"), "PLN-E07", id="historical-alias"),  # Reject the demonstrator's historical literal.
    pytest.param(("M01", 101, None), "PLN-E07", id="purpose-type"),  # Require a real purpose string.
])  # Bind the three diagnostic categories separately.
def test_t3_rejects_incompatible_key(key: tuple, code: str) -> None:  # Use a native key with exactly the specified invalid input.
    _reject(lambda: plan.derive_pilot_seed(plan.FlowKey(*key)), code)  # Require the applicable codec rejection.


def test_t3_rejects_untyped_key() -> None:  # The codec consumes a concrete FlowKey rather than a replacement tuple.
    _reject(lambda: plan.derive_pilot_seed(KEYS[0]), "PLN-E12")  # Refuse a structurally similar but unsupported input.


def test_t4_complete_agenda(agenda: plan.PilotAgenda, oracle_table: dict[Key, int]) -> None:  # Verify multiplicities, ordering and associations through the public builder.
    plan.validate_pilot_agenda(agenda)  # Exercise complete reconciliation of the ordinary product.
    keys = tuple((item.key.method, item.key.main_seed, item.key.purpose) for item in agenda.flows)  # Read direct logical identities in declaration order.
    seeds = tuple(item.effective_seed for item in agenda.flows)  # Read the actual values linked by the builder.
    assert len(agenda.flows) == len(set(keys)) == len(set(seeds)) == 50  # Distinguish total size, logical uniqueness, and numerical uniqueness.
    assert keys == KEYS and dict(zip(keys, seeds, strict=True)) == oracle_table  # Confirm order and all key–seed associations.
    for axis, expected in enumerate(({m: 10 for m in METHODS}, {s: 10 for s in MAIN_SEEDS}, {p: 25 for p in PURPOSES})):  # Reconcile each axis independently.
        assert Counter(key[axis] for key in keys) == expected  # Count exactly the approved number per axis value.


@pytest.mark.parametrize("method", METHODS)  # Check each method's limits in all ten associated declarations.
def test_t5_nominal_method_limits(agenda: plan.PilotAgenda, method: str) -> None:  # Examine plan metadata without invoking a method.
    actual = [(f.output_size, f.generations_after_g0, f.offspring_per_generation, f.proposals_per_population, f.attempt_limit) for f in agenda.flows if f.key.method == method]  # Extract all five nominal fields.
    assert _typed(tuple(actual)) == _typed((LIMITS[method],) * 10)  # Compare exact numbers and every inapplicable field.


def test_t6_shared_fits(agenda: plan.PilotAgenda) -> None:  # Reconcile dependencies independently of their production identifiers.
    expected = _expected_fits(GEOMETRY)  # Construct the two geometry-bound fit IDs from approved fields.
    assert tuple((fit.method, fit.plan_sha256) for fit in agenda.shared_fits) == expected  # Require exactly M04 then M05 in the plan.
    assert Counter(flow.shared_fit_sha256 for flow in agenda.flows) == {None: 30, expected[0][1]: 10, expected[1][1]: 10}  # Require ten uses per fit and 30 methods without a fit dependency.
    by_method = dict(expected)  # Map the independent plan digests to their proper consumers.
    assert all(flow.shared_fit_sha256 == by_method.get(flow.key.method) for flow in agenda.flows)  # Reject even symmetric switches between the two fit plans.


def test_t6_rejects_tampered_dependency(agenda: plan.PilotAgenda) -> None:  # Adulterate only the first parametric flow's fit link.
    index = 30  # M04 starts after three methods with ten flows each.
    flow = replace(agenda.flows[index], shared_fit_sha256=agenda.shared_fits[1].plan_sha256)  # Attach the valid M05 ID to M04.
    wrong = replace(agenda, flows=(*agenda.flows[:index], flow, *agenda.flows[index + 1:]))  # Preserve all other flow declarations.
    _reject(lambda: plan.validate_pilot_agenda(wrong), "PLN-E13")  # Require method-specific dependency rejection.


@pytest.mark.parametrize(("case", "code"), [  # Verify structural, numeric, and reconciliation refusals.
    ("omission", "PLN-E12"), ("duplicate", "PLN-E09"), ("order", "PLN-E12"),  # Separate coverage from ordering and duplication.
    ("swap", "PLN-E14"), ("collision", "PLN-E11"),  # Separate a permuted assignment from repeated effective values.
])  # Exercise each malformed table without altering its source.
def test_t7_rejects_agenda_structure(agenda: plan.PilotAgenda, case: str, code: str) -> None:  # Change the agenda or the first two associations.
    first, second, *rest = agenda.flows  # Identify two distinct logical keys and preserve the suffix.
    variants = {  # State exactly what each invalid scenario changes.
        "omission": (second, *rest), "duplicate": (first, first, *rest), "order": (second, first, *rest),  # Keep the intended structural failure.
        "swap": (replace(first, effective_seed=second.effective_seed), replace(second, effective_seed=first.effective_seed), *rest),  # Exchange values without changing the set of seeds.
        "collision": (replace(first, effective_seed=second.effective_seed), second, *rest),  # Create a duplicate value on different keys.
    }  # Keep all data invented and confined to this assertion.
    _reject(lambda: plan.validate_pilot_agenda(replace(agenda, flows=variants[case])), code)  # Check the exact refusal.


@pytest.mark.parametrize("seed", (-1, MAX_U64 + 1, True, 1.0, "1"), ids=("negative", "too-large", "bool", "float", "text"))  # Refuse invalid effective seeds at the agenda boundary.
def test_t7_rejects_effective_seed_type_or_range(agenda: plan.PilotAgenda, seed: object) -> None:  # Keep every key and limit valid.
    _reject(lambda: plan.validate_pilot_agenda(_with_flow(agenda, effective_seed=seed)), "PLN-E10")  # Check the first numerical guard.


def test_t7_rejects_unique_altered_seed_and_nominal_limit(agenda: plan.PilotAgenda) -> None:  # Test reconciled values after cardinality and collision checks.
    used = {flow.effective_seed for flow in agenda.flows}  # Preserve the actual set solely to choose a unique artificial mutation.
    unused = next(value for value in range(51) if value not in used)  # At least one value is absent from a set of size 50.
    _reject(lambda: plan.validate_pilot_agenda(_with_flow(agenda, effective_seed=unused)), "PLN-E14")  # Uniqueness cannot substitute for derivation.
    _reject(lambda: plan.validate_pilot_agenda(_with_flow(agenda, output_size=63)), "PLN-E12")  # Reject an otherwise coherent nominal declaration.


def test_t8_induced_collision_stops_construction(configuration: plan.PilotConfiguration, monkeypatch: pytest.MonkeyPatch) -> None:  # Induce a collision strictly within the test.
    calls: list[Key] = []  # Observe all derivations to distinguish a rejection from a retry.
    def collide(key: plan.FlowKey) -> int:  # Return a valid unsigned value that collides on every distinct key.
        calls.append((key.method, key.main_seed, key.purpose))  # Record actual requests without evaluating the real codec.
        return 0  # Use a valid value rather than a sentinel outside the domain.
    monkeypatch.setattr(plan, "derive_pilot_seed", collide)  # Restore normal derivation automatically after this case.
    _reject(lambda: plan.build_pilot_agenda(configuration, plan.GeometryBinding(*GEOMETRY)), "PLN-E11")  # Require a collision refusal during construction.
    assert tuple(calls) == KEYS  # Confirm detection before individual rederivation, retry or replacement.


@pytest.mark.parametrize(("width", "order"), tuple(product((1, 8, 32), ("big", "little"))))  # Give pytest a reusable collection of widths and byte orders.
def test_t9_sha256_primitive(width: int, order: str) -> None:  # Retain the primitive's flexibility independently of the codec.
    payload = b"independent D2 primitive fixture"  # Use a fixed byte sequence unrelated to an effective seed.
    digest_hex = sha256(payload).hexdigest()  # Calculate the independent digest once.
    pairs = [int(digest_hex[index:index + 2], 16) for index in range(0, width * 2, 2)]  # Read the selected digest bytes as hex pairs.
    least_first = pairs[::-1] if order == "big" else pairs  # Express the expectation as a weighted sum from the least significant octet.
    expected = sum(byte * 256**index for index, byte in enumerate(least_first))  # Avoid repeating the tested int.from_bytes conversion.
    assert plan.sha256_prefix_seed(payload, prefix_bytes=width, byteorder=order) == expected  # Compare the primitive against the independent result.


@pytest.mark.parametrize(("payload", "width", "order"), [  # Verify failure at each primitive argument boundary.
    ("not-bytes", 8, "big"), (bytearray(b"D2"), 8, "big"),  # Refuse text and mutable byte-like substitutes.
    (b"D2", 0, "big"), (b"D2", 33, "big"), (b"D2", True, "big"),  # Refuse out-of-domain or wrong-type widths.
    (b"D2", 8, "network"),  # Refuse ordering outside the explicit pair.
])  # Keep the primitive's diagnostic separate from a bad logical key.
def test_t9_rejects_primitive_arguments(payload: object, width: object, order: object) -> None:  # Submit the invalid inputs directly.
    _reject(lambda: plan.sha256_prefix_seed(payload, prefix_bytes=width, byteorder=order), "PLN-E10")  # Check the numeric argument diagnostic.


def _proposal_table(agenda: plan.PilotAgenda) -> tuple[tuple[plan.FlowKey, int], ...]:  # Generate deliberately provisional values, including both unsigned endpoints.
    return tuple((flow.key, value) for flow, value in zip(agenda.flows, (*range(49), MAX_U64), strict=True))  # Keep all fifty candidate values distinct.


def test_t9_proposal_bounds_do_not_certify_derivation(agenda: plan.PilotAgenda) -> None:  # Distinguish structural acceptance from the contractual association.
    proposals = _proposal_table(agenda)  # Include 0 and the maximum in the provisional table.
    assert (proposals[0][1], proposals[-1][1]) == (0, MAX_U64)  # Confirm the actual boundary fixtures.
    assert plan.validate_seed_proposals(agenda, proposals) is None  # Accept any coherent provisional input satisfying the diagnostic checks.
    altered = tuple(replace(flow, effective_seed=value) for flow, (_, value) in zip(agenda.flows, proposals, strict=True))  # Reuse the accepted proposed integers as claimed effective seeds.
    _reject(lambda: plan.validate_pilot_agenda(replace(agenda, flows=altered)), "PLN-E14")  # Require actual key-based derivation at the contractual boundary.


@pytest.mark.parametrize(("case", "code"), (("negative", "PLN-E10"), ("overflow", "PLN-E10"), ("duplicate-key", "PLN-E09"), ("collision", "PLN-E11")))  # Verify proposal refusals without treating proposals as effective seeds.
def test_t9_proposal_refusals(agenda: plan.PilotAgenda, case: str, code: str) -> None:  # Make a single invalid provisional entry.
    proposals = _proposal_table(agenda)  # Use an otherwise valid table of the full universe.
    key, value = proposals[0]  # Keep the first logical key and candidate value available.
    second_key, second_value = proposals[1]  # Choose a distinct key and seed for repetition cases.
    variants = {"negative": (key, -1), "overflow": (key, MAX_U64 + 1), "duplicate-key": (second_key, value), "collision": (key, second_value)}  # Change either the key or its value as directed.
    wrong = (variants[case], *proposals[1:])  # Keep expected cardinality fixed.
    _reject(lambda: plan.validate_seed_proposals(agenda, wrong), code)  # Verify the appropriate domain or uniqueness guard.


def _expected_agenda_digests(geometry_payload: tuple, oracle_table: dict[Key, int]) -> tuple[str, str]:  # Assemble both exact payloads without reading actual flow fields.
    configuration = _digest(("lung-nodule-ga:pilot-configuration:v0.1", CONFIGURATION))  # Calculate the scientific digest independently.
    fits = _expected_fits(geometry_payload)  # Calculate the two independent ordered plans.
    fit_by_method = dict(fits)  # Associate dependency only with the two applicable methods.
    declarations = tuple((key, *LIMITS[key[0]], fit_by_method.get(key[0])) for key in KEYS)  # Rebuild the complete declared content from the contract.
    seeded_flows = tuple((key, oracle_table[key], *limits) for key, *limits in declarations)  # Insert each independent seed as the second field.
    declared = _digest(("lung-nodule-ga:pilot-flow-declarations:v0.1", PLAN_VERSION, configuration, geometry_payload, fits, declarations))  # Exclude seed values from this identity.
    seeded = _digest(("lung-nodule-ga:pilot-seeded-agenda:v1", PLAN_VERSION, configuration, CODEC_DESCRIPTOR, geometry_payload, fits, seeded_flows))  # Encode all seven ratified fields in order.
    return declared, seeded  # Compare both identities without borrowing production serialization.


def test_t10_canonical_agenda_identities(agenda: plan.PilotAgenda, oracle_table: dict[Key, int]) -> None:  # Verify independent B8 identities, replay and geometry sensitivity.
    expected = _expected_agenda_digests(GEOMETRY, oracle_table)  # Calculate the two hashes from documented values alone.
    assert (agenda.declarations_sha256, agenda.seeded_agenda_sha256) == expected  # Compare the actual complete agenda to both independent payloads.
    replay = plan.build_pilot_agenda(agenda.configuration, agenda.geometry)  # Rebuild the immutable declaration from the same inputs.
    assert (replay.declarations_sha256, replay.seeded_agenda_sha256) == expected  # Check determinism across construction and validation.
    geometry_payload = (*GEOMETRY[:5], "d" * 64, *GEOMETRY[6:])  # Change only the artificial geometric identity.
    alternate = plan.build_pilot_agenda(agenda.configuration, plan.GeometryBinding(*geometry_payload))  # Rebuild with the same design and a different binding.
    alternate_expected = _expected_agenda_digests(geometry_payload, oracle_table)  # Recompute the independent payload with that single change.
    assert (alternate.declarations_sha256, alternate.seeded_agenda_sha256) == alternate_expected  # Reconcile the changed geometry and fit links.
    assert all(left != right for left, right in zip(expected, alternate_expected, strict=True))  # Require both agenda identities to reflect the changed geometry.
    assert alternate.configuration.configuration_sha256 == agenda.configuration.configuration_sha256  # Hold the scientific configuration fixed.
    assert tuple(flow.effective_seed for flow in alternate.flows) == tuple(flow.effective_seed for flow in agenda.flows)  # Prove derivation excludes the geometry.
    assert alternate.shared_fits != agenda.shared_fits  # Preserve the explicit geometry binding of both fit plans.


@pytest.mark.parametrize("identity", ("declarations_sha256", "seeded_agenda_sha256"))  # Both identity properties must refuse invalid seeded input before emission.
def test_t10_invalid_agenda_has_no_identity(agenda: plan.PilotAgenda, identity: str, monkeypatch: pytest.MonkeyPatch) -> None:  # Use a checked invalid seed type to stop before a digest.
    def forbidden(*args: object) -> None:  # Fail if the candidate hashes any payload before rejecting the agenda.
        pytest.fail("D2 invalid agenda reached identity hashing")  # Surface guard-order violations directly.
    monkeypatch.setattr(plan, "_digest", forbidden)  # Scope the guard observation to this candidate call.
    _reject(lambda: getattr(_with_flow(agenda, effective_seed=True), identity), "PLN-E10")  # Require validation before identity emission.


def test_t11_guard_precedence(agenda: plan.PilotAgenda) -> None:  # Combine faults to distinguish shape, type, collision and association.
    first, second, third, *rest = agenda.flows  # Use three separate keys in otherwise coherent fixtures.
    duplicate_key = (second, second, third, *rest)  # Duplicate both a key and its value.
    _reject(lambda: plan.validate_pilot_agenda(replace(agenda, flows=duplicate_key)), "PLN-E09")  # Diagnose a logical duplicate before a collision.
    collision = replace(second, effective_seed=third.effective_seed)  # Create a collision on distinct valid keys.
    mixed = replace(agenda, flows=(replace(first, effective_seed=-1), collision, third, *rest))  # Combine an invalid domain with the collision.
    _reject(lambda: plan.validate_pilot_agenda(mixed), "PLN-E10")  # Diagnose domain before examining collisions.
    _reject(lambda: plan.validate_pilot_agenda(replace(mixed, flows=(first, collision, third, *rest))), "PLN-E11")  # Detect collision even though one association is also incorrect.
    swapped = (replace(first, effective_seed=second.effective_seed, shared_fit_sha256="e" * 64), replace(second, effective_seed=first.effective_seed), third, *rest)  # Add an invalid dependency to a collision-free swap.
    _reject(lambda: plan.validate_pilot_agenda(replace(agenda, flows=swapped)), "PLN-E14")  # Reconcile seeds before rejecting dependencies.


@pytest.mark.parametrize("unknown", ("D2-PRIVATE-MARKER", ["D2-PRIVATE-MARKER"]))  # Cover an unknown text and a non-hashable object carrying it.
def test_t11_unknown_code_is_sanitized(unknown: object) -> None:  # Exercise exception construction rather than Python's default KeyError behavior.
    error = plan.PilotPlanError(unknown)  # Submit the artificial opaque marker.
    assert error.code == "PLN-UNKNOWN" and str(error) == "PLN-UNKNOWN Código de planejamento desconhecido."  # Require the fixed fallback.
    assert "D2-PRIVATE-MARKER" not in repr(error)  # Keep the supplied value out of ordinary diagnostics.
