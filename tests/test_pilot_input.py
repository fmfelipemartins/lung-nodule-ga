"""Validate the frozen pilot boundary using invented in-memory B8 inputs."""

from collections import Counter  # Counts original groups and diagnostics.
from copy import deepcopy  # Separates the source from the independent anchors.
from dataclasses import dataclass, replace  # Builds native B8 objects and controlled variants.
from datetime import datetime, timedelta, timezone  # Defines fixed authority-clock cases.
from hashlib import sha256  # Computes patient-order and content oracles independently.
import json  # Reads only versioned declarations and encodes the ordering oracle.
from pathlib import Path  # Anchors declaration reads in this checkout.
import re  # Removes only incidental addresses from representation checks.
import socket  # Places sentinels on network connection methods.
from typing import Any  # Describes heterogeneous native B8 objects.

import pytest  # Supplies parametrization, exception checks and local monkeypatches.

from lung_nodule_ga import demo_selection, geo_integration, integrated_validation, integration, pilot_input as pilot, split  # Exercises real interfaces.
from lung_nodule_ga.loader import Diagnostic  # Builds native artificial diagnostics.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Restricts fixture reads to versioned declarations.
GENES = ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume")  # Gives the expected raw column order.
PATIENT = "Patient ID"  # Identifies the contractual group key.
CENTROID = "Nodule Centroid"  # Identifies a mutable, non-genetic field.
MALIGNANCY = "Nodule Malignancy"  # Provides a documented warning fixture.
LIMITATIONS = ("ING-W004", "ING-W005", "ING-W006")  # Gives the inherited B8 limitations.
WARNING_CODES = ("ING-W001", "ING-W002", "ING-W003")  # Lists the B8 local warning slots.
START = datetime(2030, 1, 1, 10, tzinfo=timezone.utc)  # Starts the invented act.
END = START + timedelta(hours=1)  # Ends the invented act.
SOURCE = "FAKE-REGISTERED-SOURCE"  # Identifies a logical artificial source.
ISSUER = "FAKE-INDEPENDENT-ISSUER"  # Identifies the trusted issuer.
ACT = "FAKE-PREPARATION-ACT"  # Identifies the artificial scope.
PROTOCOL = "lung-nodule-ga-pilot-input-artificial-v0.2"  # Fixes the contract protocol independently.
ROLES = ("train", "validation")  # Fixes the only operational roles.
Record = dict[str, Any]  # Represents one artificial annotation.
Layout = tuple[tuple[str, int, int], ...]  # Specifies patient, logical number and annotation count.


def _oracle_order(patient: str, seed: int = 19) -> tuple[bytes, str]:  # Computes the expected order independently.
    fields = ["demo-patient-prefix-sha256-v0.1", seed, patient]  # Fixes the literal domain, seed and identifier.
    encoded = json.dumps(fields, ensure_ascii=True, separators=(",", ":")).encode("ascii")  # Encodes the approved key.
    return sha256(encoded).digest(), patient  # Applies the textual secondary key.


PATIENTS = tuple(sorted(("FAKE-A", "FAKE-á", "FAKE-Ω", "FAKE-z "), key=_oracle_order))  # Gives a known ordering with Unicode and whitespace.


def _layout(sizes: tuple[int, ...]) -> Layout:  # Maps expected prefix sizes to independently ordered patients.
    return tuple((patient, 10 + i, size) for i, (patient, size) in enumerate(zip(PATIENTS, sizes)))  # Fixes distinct source positions.


def _records(schema: dict, layout: Layout, warned: tuple[int, ...] = ()) -> list[Record]:  # Creates only invented rows.
    rows = []  # Preserves the fixture's explicit source order.
    for patient, number, count in layout:  # Builds each whole logical record.
        identity = dict(zip(schema["identifiers"], (patient, f"FAKE-STUDY-{number}", "FAKE-SERIES", "FAKE-NODULE"), strict=True))  # Makes logical keys distinct.
        for index in range(count):  # Emits one sample per annotation.
            row = {**identity, "source_record_number": number, "annotation_index": index}  # Retains independent locators.
            for name, spec in schema["annotation_fields"].items():  # Fills native fields using declarative types.
                if spec["type"] == "vector3":  # Creates a mutable non-gene field.
                    row[name] = [0, -1, 2.5]  # Uses distinctive artificial coordinates.
                elif spec["type"] == "integer":  # Creates categorical or ordinal data.
                    row[name] = spec["reference_domain"][0]  # Uses an allowed code from the declaration.
            row.update(zip(GENES, (10 + number, 100.25 + number, 1000.5 + number), strict=True))  # Uses independently known raw genes and types.
            if number in warned and index == 0:  # Inserts one documented warning for this record.
                row[MALIGNANCY] = 987  # Marks only this invented annotation as outside the reference domain.
            rows.append(row)  # Retains repeated genotypes with distinct localizers.
    return rows  # Gives the native B8 fixture payload.


def _digest_rows(rows: list[Record]) -> str:  # Supplies an independent content oracle for the test fixture.
    def typed(value: Any) -> list:  # Encodes the native scalar and container types used by these fixtures.
        if type(value) is dict:  # Canonicalizes dictionary order independently of the module.
            keys = sorted(value, key=lambda key: json.dumps(typed(key), ensure_ascii=True, separators=(",", ":")))  # Orders encoded keys.
            return ["dict", [[typed(key), typed(value[key])] for key in keys]]  # Records each typed entry.
        if type(value) in (list, tuple):  # Preserves the list or tuple tag.
            return [type(value).__name__, [typed(item) for item in value]]  # Encodes each member in order.
        if type(value) is str:  # Preserves exact Unicode code points via UTF-8 bytes.
            return ["str", value.encode("utf-8", "surrogatepass").hex()]  # Uses the documented B8 string tag.
        if type(value) is int:  # Keeps integers distinct from floats.
            return ["int", hex(value)]  # Uses the documented hexadecimal integer form.
        if type(value) is float:  # Preserves values including the sign of zero.
            return ["float", value.hex()]  # Uses the documented binary float form.
        raise AssertionError("Tipo fora do oráculo da fixture artificial")  # Restricts the oracle to fixture data.

    digest = sha256(b"lung-nodule-ga:partition:v0.1\n")  # Applies the documented partition hash domain.
    for row in rows:  # Encodes rows in their actual order.
        digest.update(json.dumps(typed(row), ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("ascii") + b"\n")  # Delimits canonical rows.
    return digest.hexdigest()  # Returns the independent expected digest.


def _emit(schema: dict, role: str, rows: list[Record]) -> tuple[split.PartitionView, split.PartitionReceipt]:  # Issues native fixture evidence.
    schema_hash = split._digest(schema)  # Uses the historical schema identity only to assemble the fixture.
    view = split.PartitionView(role, rows, "a" * 64, schema_hash, "b" * 64)  # Gives both views common invented global links.
    sizes = Counter(row["source_record_number"] for row in rows)  # Counts annotations by original logical record.
    diagnostics = [Diagnostic("ING-W001", row["source_record_number"], MALIGNANCY, row["annotation_index"]) for row in rows if row[MALIGNANCY] == 987]  # Derives known warnings independently.
    diagnostics.extend(Diagnostic("ING-W002", number) for number, count in sizes.items() if count > 4)  # Adds one warning per long record.
    counts = Counter(item.code for item in diagnostics)  # Recounts only those invented occurrences.
    receipt = split.PartitionReceipt(  # Supplies a complete native receipt.
        "0.1-candidate", role, schema_hash, view.snapshot_sha256, view.manifest_sha256, _digest_rows(rows),  # Records shared and local identities.
        len(rows), len(sizes), len({row[PATIENT] for row in rows}),  # Counts the three units strictly.
        {code: counts[code] for code in WARNING_CODES}, tuple(diagnostics), LIMITATIONS,  # Preserves diagnostics and limits.
    )  # Finishes the fixture anchor.
    if rows:  # Checks that nonempty harness inputs are valid through real B8.
        split.validate_partition(view, receipt, schema)  # Verifies the fixture independently of the pilot.
    return view, receipt  # Supplies a local view and its receipt.


@dataclass  # Keeps the controlled resolver observable without global counters.
class Resolver:  # Returns exactly the artificial bundle supplied by the harness.
    bundle: pilot.AuthorizedPartitionBundle  # Allows fixture-only substitutions.
    calls: int = 0  # Counts actual resolution attempts.

    def __call__(self) -> pilot.AuthorizedPartitionBundle:  # Invokes the registered artificial source.
        self.calls += 1  # Records the attempt before returning.
        return self.bundle  # Provides the chosen payload only.


@dataclass  # Groups the test's independent inputs and spy.
class Scenario:  # Gives tests a small harness with isolated state.
    request: pilot.PreparationRequest  # Carries the declarative request.
    act: pilot.AuthorizationContext  # Carries the separate recognized act.
    source: pilot.ArtificialSource  # Carries independent complete anchors.
    authority: pilot.ArtificialPreparationAuthority  # Carries the registries and fixed clock.
    resolver: Resolver  # Tracks attempted resolution.

    def prepare(self) -> pilot.PreparedPilotInput:  # Calls the public preparation facade.
        return pilot.prepare_pilot_input(self.request, authority=self.authority)  # Uses only the artificial harness.


@pytest.fixture  # Supplies a fresh in-memory harness builder to each test.
def make_scenario():  # Loads only the versioned schema and representation, never the dataset.
    schema = json.loads((DOCS / "schema.json").read_text(encoding="utf-8"))  # Loads the declarative schema.
    representation = json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))  # Loads the declarative representation.

    def make(  # Creates one isolated candidate request.
        sizes: tuple[int, ...] = (250, 262, 7),  # Gives a reproducible train prefix and one excluded group.
        *, layout: Layout | None = None, validation: Layout = (("FAKE-VALIDATION", 90, 3),),  # Keeps independent roles by default.
        warned: tuple[int, ...] = (),  # Allows selected and excluded diagnostics.
    ) -> Scenario:  # Returns the complete artificial harness.
        local_schema = deepcopy(schema)  # Keeps the source schema mutable and isolated.
        train, train_receipt = _emit(local_schema, "train", _records(local_schema, _layout(sizes) if layout is None else layout, warned))  # Issues train evidence.
        valid, valid_receipt = _emit(local_schema, "validation", _records(local_schema, validation))  # Issues validation evidence.
        bundle = pilot.AuthorizedPartitionBundle(SOURCE, local_schema, train, train_receipt, valid, valid_receipt)  # Carries two operational views.
        resolver = Resolver(bundle)  # Counts attempts with no file resolution.
        source = pilot.ArtificialSource(SOURCE, train.schema_sha256, deepcopy(train_receipt), deepcopy(valid_receipt), deepcopy(representation), resolver)  # Owns the independent expectations.
        act = pilot.AuthorizationContext(ACT, ISSUER, "0.2-candidate", PROTOCOL, "prepare_pilot_input", "artificial", SOURCE, ROLES, (19, 512, 640), START, END, "active")  # Defines the separate act.
        authority = pilot.ArtificialPreparationAuthority(ISSUER, {ACT: act}, {SOURCE: source}, lambda: START + timedelta(minutes=30))  # Supplies fixed verification time.
        request = pilot.PreparationRequest("0.2-candidate", PROTOCOL, "prepare_pilot_input", ACT, SOURCE, "artificial", "R-GEO", ROLES, 19, 512, 640)  # Requests only preparation.
        return Scenario(request, act, source, authority, resolver)  # Keeps all trust boundaries visible.

    return make  # Lets tests choose only the input properties they need.


def _forbidden(*args: Any, **kwargs: Any) -> None:  # Acts as a no-call sentinel.
    pytest.fail("Fronteira artificial chamou um caminho que devia permanecer inacessível.")  # Fails on the first forbidden call.


def _reject(scenario: Scenario, code: str, *, resolutions: int = 0) -> pilot.PilotPreparationError:  # Checks failure at the intended phase.
    with pytest.raises(pilot.PilotPreparationError) as raised:  # Requires a contractual failure rather than a partial result.
        scenario.prepare()  # Exercises the real facade.
    assert raised.value.code == code  # Checks the exact contractual identifier.
    assert scenario.resolver.calls == resolutions  # Checks the number of independent resolution attempts.
    return raised.value  # Gives sanitization tests the actual error.


def _locators(rows: list[Record]) -> tuple[tuple[int, int], ...]:  # Calculates the expected original coordinates.
    return tuple((row["source_record_number"], row["annotation_index"]) for row in rows)  # Keeps source order and multiplicity.


def _assert_reference(result: pilot.PreparedPilotInput, bundle: pilot.AuthorizedPartitionBundle, patients: tuple[str, ...], count: int) -> None:  # Verifies a complete derived reference independently.
    expected = [row for row in bundle.train.records if row[PATIENT] in patients]  # Selects only the independently expected patients.
    actual = result.reference  # Obtains the defensive B8 view.
    receipt = result.reference_receipt  # Obtains the separately issued receipt.
    selection = result.selection_evidence  # Checks the independently auditable derivation.
    assert len(actual.records) == len(expected) == count == selection.sample_count == receipt.sample_count  # Reconciles cardinalities.
    assert actual.records == expected  # Preserves the source-order subsequence and all fields.
    assert selection.patients == patients  # Preserves selection order.
    assert selection.group_sizes == tuple(sum(row[PATIENT] == patient for row in expected) for patient in patients)  # Preserves complete groups.
    assert selection.localizers == result.projection_evidence.localizers == _locators(expected)  # Preserves the same ordered linkage in all evidence.
    assert receipt.partition_sha256 == selection.reference_partition_sha256 == _digest_rows(expected)  # Verifies native encoding using an independent digest.
    assert selection.parent_partition_sha256 == bundle.train_receipt.partition_sha256  # Links the original authenticated input.
    assert (selection.seed, selection.target, selection.maximum) == (19, 512, 640)  # Preserves the approved rule parameters.
    assert selection.ordering_version == "demo-patient-prefix-sha256-v0.1"  # Confirms the historical order identity.
    assert selection.selection_rule == "pilot-first-complete-prefix-v0.1"  # Identifies the relation even if content hashes coincide.
    assert tuple(result.projection) == tuple((10 + number, 100.25 + number, 1000.5 + number) for number, _ in _locators(expected))  # Checks raw values and column order.
    assert all(tuple(map(type, genes)) == (int, float, float) for genes in result.projection)  # Detects silent conversions.
    assert result.projection_evidence.semantic_alignment_confirmed is False  # Preserves the scientific limitation.
    assert result.global_limitations == selection.global_limitations == result.projection_evidence.global_limitations == LIMITATIONS  # Preserves the warnings about scope.
    split.validate_partition(actual, receipt, bundle.schema)  # Revalidates the derived pair directly under B8.


def test_t0641_01_percurso_completo(make_scenario, monkeypatch):  # Exercises integration and forbidden-call sentinels.
    for module, name in (  # Identifies representative prohibited entry points.
        (split, "validate_split"), (split, "select_partition"), (split, "prepare_partition"),  # Guards integral B7 operations.
        (integration, "fit_transform"), (geo_integration, "prepare_geo"), (geo_integration, "evolve_geo"),  # Guards adjustment and generation.
        (geo_integration, "sample_geo"), (integrated_validation, "prepare_integrated"),  # Guards sampling and integrated preparation.
        (socket, "create_connection"), (socket.socket, "connect"), (socket.socket, "connect_ex"),  # Guards common outbound socket calls.
    ):  # Completes the scoped sentinel list.
        monkeypatch.setattr(module, name, _forbidden)  # Keeps real B8 validation and raw projection available.
    scenario = make_scenario(warned=(10, 12))  # Builds both selected and excluded artificial warnings.
    bundle = scenario.resolver.bundle  # Holds the original source objects.
    before = deepcopy(bundle)  # Saves the full input before the facade is called.
    actual = scenario.prepare()  # Runs the actual preparation path.
    assert scenario.resolver.calls == 1  # Resolves one registered source exactly once.
    assert (actual.contract_version, actual.protocol_id, actual.authorization_id, actual.source_id) == ("0.2-candidate", PROTOCOL, ACT, SOURCE)  # Checks provenance and scope.
    assert actual.parent_receipt == before.train_receipt and actual.validation_receipt == before.validation_receipt  # Preserves the authorized receipts.
    assert actual.validation == before.validation and actual.schema == before.schema  # Preserves both authorized declarations.
    assert actual.selection_evidence.authorization_id == ACT and actual.selection_evidence.source_id == SOURCE  # Connects derivation to the trusted act.
    assert actual.projection_evidence.warning_counts == tuple(sorted(actual.reference_receipt.warning_counts.items()))  # Preserves projection diagnostics.
    assert not any(hasattr(actual, name) for name in ("train", "holdout", "population", "transform", "execution_authorization"))  # Restricts the output boundary.
    assert bundle == before  # Checks that preparation did not mutate the provided objects.
    _assert_reference(actual, before, PATIENTS[:2], 512)  # Checks an independent real-B8 and R-GEO result.


def test_t0641_01_estabilidade_aninhada(make_scenario):  # Verifies ownership after preparation and after public access.
    scenario = make_scenario(warned=(10, 90))  # Supplies warnings in both operational partitions.
    bundle = scenario.resolver.bundle  # Retains mutable originals.
    actual = scenario.prepare()  # Prepares the output before mutation.
    expected = (actual.schema, actual.reference, actual.reference_receipt, actual.parent_receipt, actual.validation, actual.validation_receipt)  # Saves detached public copies.
    bundle.schema["annotation_fields"][MALIGNANCY]["reference_domain"].clear()  # Mutates nested declaration data.
    bundle.train.records[0][CENTROID][0] = 999  # Mutates an original training vector.
    bundle.validation.records[0][CENTROID].clear()  # Mutates a validation vector.
    bundle.train_receipt.warning_counts.clear()  # Mutates a supplied receipt map.
    bundle.validation_receipt.warning_counts["ING-W001"] = 99  # Mutates the other supplied receipt map.
    scenario.source.train_receipt.warning_counts.clear()  # Mutates independent test-side evidence after use.
    scenario.source.validation_receipt.warning_counts.clear()  # Mutates the other independent expected receipt.
    scenario.source.representation["malignancy_reference_levels"].clear()  # Mutates the trusted representation after use.
    actual.schema["annotation_fields"].clear()  # Mutates a defensive schema copy.
    actual.reference.records[0][CENTROID].append(77)  # Mutates a defensive reference copy.
    actual.validation.records.clear()  # Mutates a defensive view copy.
    for receipt in (actual.reference_receipt, actual.parent_receipt, actual.validation_receipt):  # Obtains detached receipt copies.
        receipt.warning_counts.clear()  # Mutates their nested maps.
    observed = (actual.schema, actual.reference, actual.reference_receipt, actual.parent_receipt, actual.validation, actual.validation_receipt)  # Reads fresh copies.
    assert observed == expected  # Confirms stability against both mutation sources.
    assert actual.projection[0] == (20, 110.25, 1010.5)  # Confirms the immutable raw projection.


@pytest.mark.parametrize(("field", "value", "code"), [  # Covers distinct origin and source guards.
    pytest.param("origin", "real", "PREP-E02", id="real"),  # Blocks explicit real origin.
    pytest.param("origin", "unknown", "PREP-E02", id="origem-desconhecida"),  # Blocks unknown origin.
    pytest.param("origin", "", "PREP-E02", id="origem-vazia"),  # Blocks blank origin.
    pytest.param("origin", None, "PREP-E05", id="origem-tipo"),  # Rejects a structural error.
    pytest.param("source_id", "FAKE-UNKNOWN", "PREP-E02", id="fonte-desconhecida"),  # Blocks unregistered artificial sources.
    pytest.param("source_id", r"X:\FAKE-PRIVATE\fixture.csv", "PREP-E02", id="caminho-ficticio"),  # Treats a path only as an unregistered key.
    pytest.param("source_id", "FAKE-OTHER", "PREP-E01", id="fonte-registrada-fora-do-ato"),  # Blocks a known but unauthorized source.
    pytest.param("source_id", 1, "PREP-E05", id="fonte-tipo"),  # Rejects a non-string source.
])  # Completes the forbidden-origin cases.
def test_t0641_02_origem_e_fonte(make_scenario, field, value, code):  # Verifies denial without resolution.
    scenario = make_scenario()  # Starts from a valid independent act.
    scenario.authority.sources["FAKE-OTHER"] = replace(scenario.source, source_id="FAKE-OTHER")  # Registers a different source independently.
    scenario.request = replace(scenario.request, **{field: value})  # Changes only the declarative request.
    _reject(scenario, code)  # Requires zero calls to either registered resolver.


@pytest.mark.parametrize("roles", [  # Covers forbidden role values and ordering.
    pytest.param(("holdout",), id="reserva"),  # Requests an artificial sentinel role.
    pytest.param(("train", "validation", "holdout"), id="tres-papeis"),  # Tries to add a third role.
    pytest.param(("train", "FAKE-ROLE"), id="desconhecido"),  # Requests an unknown role.
    pytest.param(("train", "train"), id="duplicado"),  # Duplicates an allowed name.
    pytest.param(("validation", "train"), id="ordem"),  # Reverses the exact role order.
])  # Finishes the early-role cases.
def test_t0641_03_pedido_com_papel_proibido(make_scenario, roles):  # Checks rejection before resolution.
    scenario = make_scenario()  # Uses an otherwise valid harness.
    scenario.request = replace(scenario.request, roles=roles)  # Sends the prohibited declaration.
    _reject(scenario, "PREP-E03")  # Requires zero source calls.


@pytest.mark.parametrize("component", ["view", "receipt"])  # Checks both resolved role declarations.
def test_t0641_03_envelope_recusado_antes_das_linhas(make_scenario, component):  # Guards payload processing after resolution.
    class Untouchable(list):  # Stands for an entirely artificial inaccessible payload.
        __iter__ = _forbidden  # Fails if somebody traverses the supposed rows.
        __deepcopy__ = _forbidden  # Fails if somebody copies the supposed rows.

    scenario = make_scenario()  # Supplies legitimate anchors separately.
    bundle = scenario.resolver.bundle  # Retrieves the invented payload.
    view = replace(bundle.validation, partition="holdout" if component == "view" else "validation", records=Untouchable())  # Inserts a sentinel, not a reserve.
    receipt = replace(bundle.validation_receipt, partition="holdout" if component == "receipt" else "validation")  # Changes only the targeted role.
    scenario.resolver.bundle = replace(bundle, validation=view, validation_receipt=receipt)  # Returns the controlled incompatible envelope.
    _reject(scenario, "PREP-E03", resolutions=1)  # Counts resolution while proving the rows remain untouched.


@pytest.mark.parametrize(("scope", "field", "value", "code"), [  # Mutates authorization and request fields independently.
    pytest.param("request", "authorization_id", "", "PREP-E01", id="ato-ausente"),  # Blocks an empty act identifier.
    pytest.param("request", "authorization_id", "FAKE-SELF-DECLARED-ACT", "PREP-E01", id="ato-autodeclarado-desconhecido"),  # Blocks self-declaration.
    pytest.param("registry", "authorization_id", None, "PREP-E01", id="sem-registro"),  # Removes independent evidence.
    pytest.param("act", "issuer_id", "FAKE-FORGED-ISSUER", "PREP-E01", id="emissor"),  # Checks the configured issuer.
    pytest.param("act", "status", "revoked", "PREP-E01", id="estado"),  # Requires active status.
    pytest.param("act", "allowed_source_id", "FAKE-OTHER", "PREP-E01", id="outra-fonte"),  # Binds the permitted source.
    pytest.param("act", "allowed_operation", "execute", "PREP-E01", id="ato-operacao"),  # Binds the permitted operation.
    pytest.param("act", "allowed_origin", "real", "PREP-E01", id="ato-origem"),  # Binds artificial origin.
    pytest.param("act", "allowed_roles", ("train", "holdout"), "PREP-E01", id="ato-papeis"),  # Checks the independent role scope.
    pytest.param("act", "protocol_id", "FAKE-OLD-PROTOCOL", "PREP-E01", id="ato-protocolo"),  # Checks the independent protocol.
    pytest.param("act", "contract_version", "0.1", "PREP-E01", id="ato-versao"),  # Checks the independent version.
    pytest.param("act", "allowed_configuration", (19, 511, 640), "PREP-E01", id="ato-configuracao"),  # Checks the approved tuple.
    pytest.param("act", "allowed_configuration", (19.0, 512, 640), "PREP-E01", id="ato-configuracao-tipo"),  # Rejects numeric equivalence with a different type.
    pytest.param("request", "operation", "execute", "PREP-E10", id="pedido-operacao"),  # Refuses a different operation.
    pytest.param("request", "protocol_id", "FAKE-PROTOCOL", "PREP-E10", id="pedido-protocolo"),  # Fixes the artificial protocol identity.
    pytest.param("request", "contract_version", "0.1", "PREP-E10", id="pedido-versao"),  # Rejects unknown request versions.
    pytest.param("request", "representation", "R-MIX", "PREP-E10", id="pedido-recorte"),  # Fixes R-GEO.
    pytest.param("request", "selection_seed", 20, "PREP-E10", id="semente"),  # Rejects alternate seeds.
    pytest.param("request", "reference_target", 511, "PREP-E10", id="alvo"),  # Rejects an alternate target.
    pytest.param("request", "reference_maximum", 641, "PREP-E10", id="teto"),  # Rejects an alternate ceiling.
    pytest.param("request", "selection_seed", True, "PREP-E05", id="bool-semente"),  # Rejects booleans as numeric values.
    pytest.param("request", "reference_target", False, "PREP-E05", id="bool-alvo"),  # Rejects booleans for target.
    pytest.param("request", "reference_maximum", True, "PREP-E05", id="bool-teto"),  # Rejects booleans for ceiling.
])  # Completes scope and strict-type cases.
def test_t0641_04_vinculos(make_scenario, scope, field, value, code):  # Verifies that all incompatible values block resolution.
    scenario = make_scenario()  # Provides a fixed valid starting point.
    if scope == "request":  # Alters only the requester side.
        scenario.request = replace(scenario.request, **{field: value})  # Sends the incompatible field.
    elif scope == "act":  # Alters the independent act deliberately.
        scenario.authority.authorizations[ACT] = replace(scenario.act, **{field: value})  # Presents a known ID with the wrong scope.
    else:  # Removes the independent authorization completely.
        scenario.authority.authorizations.clear()  # Leaves the declared ID unverified.
    _reject(scenario, code)  # Proves zero calls at the failing boundary.


@pytest.mark.parametrize(("seconds", "allowed"), [  # Runs the six fixed temporal oracles.
    pytest.param(-1, False, id="095959"), pytest.param(0, True, id="100000"),  # Covers the inclusive start.
    pytest.param(1800, True, id="103000"), pytest.param(3599, True, id="105959"),  # Covers active instants.
    pytest.param(3600, False, id="110000"), pytest.param(3601, False, id="110001"),  # Covers the exclusive end.
])  # Completes the authority-clock cases.
def test_t0641_04_limites_utc(make_scenario, seconds, allowed):  # Uses only the authority's controlled clock.
    scenario = make_scenario()  # Obtains a valid artificial act.
    scenario.authority = replace(scenario.authority, clock=lambda: START + timedelta(seconds=seconds))  # Supplies the explicit test instant.
    if allowed:  # Expects admission only under an active act.
        assert scenario.prepare().authorization_id == ACT and scenario.resolver.calls == 1  # Confirms actual admission.
    else:  # Covers instants outside the half-open interval.
        _reject(scenario, "PREP-E01")  # Denies without resolution.


@pytest.mark.parametrize("case", ["vazio", "invertido", "relogio-sem-fuso", "relogio-offset", "limite-sem-fuso", "limite-offset"])  # Covers invalid temporal representations.
def test_t0641_04_intervalo_ou_instante_invalido(make_scenario, case):  # Tests explicit UTC and interval validation.
    scenario = make_scenario()  # Creates fresh authority data.
    if case.startswith("relogio"):  # Changes only the trusted clock value.
        tz = None if case.endswith("sem-fuso") else timezone(timedelta(hours=1))  # Selects a disallowed representation.
        scenario.authority = replace(scenario.authority, clock=lambda: START.replace(tzinfo=tz))  # Injects the incompatible instant.
    else:  # Changes only the independent act's boundary.
        ends = {"vazio": START, "invertido": START - timedelta(seconds=1), "limite-sem-fuso": END.replace(tzinfo=None), "limite-offset": END.replace(tzinfo=timezone(timedelta(hours=1)))}  # Defines independent cases.
        scenario.authority.authorizations[ACT] = replace(scenario.act, valid_until=ends[case])  # Registers the malformed act.
    _reject(scenario, "PREP-E01")  # Confirms rejection before resolution.


@pytest.mark.parametrize(("case", "code", "calls"), [  # Covers integrity failures at their actual gates.
    pytest.param("schema-estrutura", "PREP-E05", 1), pytest.param("schema-identidade", "PREP-E04", 1),  # Separates schema structure from identity.
    pytest.param("hash", "PREP-E04", 1), pytest.param("recibo-outra-visao", "PREP-E04", 1),  # Rejects unrelated receipts.
    pytest.param("snapshot", "PREP-E04", 1), pytest.param("manifesto", "PREP-E04", 1),  # Rejects altered global links.
    pytest.param("papel", "PREP-E03", 1), pytest.param("cardinalidade", "PREP-E04", 1),  # Checks role and denominator.
    pytest.param("bool-cardinalidade", "PREP-E04", 1), pytest.param("diagnostico-multiplicidade", "PREP-E04", 1),  # Checks strict types and multiplicities.
    pytest.param("limitacoes", "PREP-E04", 1), pytest.param("conteudo-apos-recibo", "PREP-E04", 1),  # Checks alterations after issue.
    pytest.param("ancora-estrutura", "PREP-E04", 0), pytest.param("ancora-hash", "PREP-E04", 0),  # Checks anchors before resolution.
    pytest.param("ancora-snapshot-incompativel", "PREP-E04", 0), pytest.param("fonte-resolvida", "PREP-E04", 1),  # Checks common and source identities.
])  # Completes the ordinary integrity-error matrix.
def test_t0641_05_integridade(make_scenario, case, code, calls):  # Exercises payload or independent-anchor conflicts.
    scenario = make_scenario(warned=(10,))  # Supplies known diagnostic metadata.
    bundle = scenario.resolver.bundle  # Gets the genuine artificial payload.
    receipt = bundle.train_receipt  # Supplies a base receipt for mutations.
    if case.startswith("ancora"):  # Alters only independent expected metadata.
        changes = {  # Defines malformed expected receipts.
            "ancora-estrutura": {"sample_count": True},  # Rejects bool and invalid independent counts.
            "ancora-hash": {"partition_sha256": "FAKE-BAD-HASH"},  # Rejects invalid digest syntax.
            "ancora-snapshot-incompativel": {"snapshot_sha256": "c" * 64},  # Breaks common origin between anchors.
        }  # Completes the anchor cases.
        scenario.authority.sources[SOURCE] = replace(scenario.source, train_receipt=replace(receipt, **changes[case]))  # Changes no payload.
    elif case.startswith("schema"):  # Alters only the resolved schema.
        bundle.schema["schema_version" if case == "schema-estrutura" else "dataset_id"] = "FAKE-OTHER-DECLARATION"  # Distinguishes shape and digest.
    elif case == "conteudo-apos-recibo":  # Alters content while keeping every receipt in place.
        bundle.train.records[0][GENES[0]] += 1  # Changes one invented raw value.
    elif case == "fonte-resolvida":  # Alters the returned source identity.
        scenario.resolver.bundle = replace(bundle, source_id="FAKE-OTHER")  # Keeps the descriptor unchanged.
    elif case == "recibo-outra-visao":  # Provides an unrelated but natively typed receipt.
        scenario.resolver.bundle = replace(bundle, train_receipt=replace(bundle.validation_receipt, partition="train"))  # Forces the local identity comparison.
    else:  # Alters one returned receipt field.
        changes = {  # Defines material changes using safe artificial markers.
            "hash": {"partition_sha256": "f" * 64}, "snapshot": {"snapshot_sha256": "c" * 64},  # Alters local and global links.
            "manifesto": {"manifest_sha256": "d" * 64}, "papel": {"partition": "holdout"},  # Alters split identity or role.
            "cardinalidade": {"sample_count": receipt.sample_count + 1}, "bool-cardinalidade": {"patient_count": True},  # Alters count or type.
            "diagnostico-multiplicidade": {"diagnostics": (*receipt.diagnostics, receipt.diagnostics[0])},  # Adds an invented repeated warning.
            "limitacoes": {"global_limitations": ("FAKE-LIMIT",)},  # Removes mandatory inherited limitations.
        }  # Completes the receipt cases.
        scenario.resolver.bundle = replace(bundle, train_receipt=replace(receipt, **changes[case]))  # Keeps the expected anchor untouched.
    _reject(scenario, code, resolutions=calls)  # Requires the correct first failing gate.


@pytest.mark.parametrize("case", ["novo-conteudo", "int-float", "lista-tupla", "zero-com-sinal", "ordem-diagnosticos"])  # Covers locally coherent substitutions.
def test_t0641_05_adulteracao_autoconsistente(make_scenario, case):  # Proves that a valid B8 pair is insufficient to replace the trusted pair.
    scenario = make_scenario(warned=(10,))  # Issues the legitimate independent anchor.
    bundle = scenario.resolver.bundle  # Retrieves the original artificial views.
    if case == "zero-com-sinal":  # Makes positive zero part of the trusted starting point.
        bundle.train.records[0][GENES[0]] = 0.0  # Sets the exact type and sign for the legitimate fixture.
        train, receipt = _emit(bundle.schema, "train", bundle.train.records)  # Issues a valid positive-zero pair.
        bundle = replace(bundle, train=train, train_receipt=receipt)  # Updates the genuine source.
        scenario.authority.sources[SOURCE] = replace(scenario.source, train_receipt=deepcopy(receipt))  # Anchors positive zero independently.
    rows = deepcopy(bundle.train.records)  # Builds alternative content without changing the trusted receipt.
    if case == "novo-conteudo":  # Alters one raw value.
        rows[0][GENES[0]] += 333  # Keeps the altered value valid for B8.
    elif case == "int-float":  # Changes the type without its numeric magnitude.
        rows[0][GENES[0]] = float(rows[0][GENES[0]])  # Tests strict numerical representation.
    elif case == "lista-tupla":  # Changes a native container type accepted by B8.
        rows[0][CENTROID] = tuple(rows[0][CENTROID])  # Preserves the component values.
    elif case == "zero-com-sinal":  # Changes only the binary sign of zero.
        rows[0][GENES[0]] = -0.0  # Preserves ordinary numeric equality.
    train, receipt = _emit(bundle.schema, "train", rows)  # Builds an independently encoded local pair.
    if case == "ordem-diagnosticos":  # Alters only a field allowed by B8's multiset comparison.
        receipt = replace(receipt, diagnostics=tuple(reversed(receipt.diagnostics)))  # Reverses distinct artificial diagnostics.
        assert receipt.diagnostics != bundle.train_receipt.diagnostics  # Proves the order actually changed.
        assert receipt.partition_sha256 == bundle.train_receipt.partition_sha256  # Confirms unchanged underlying rows.
    else:  # The content is intentionally different in type, sign or value.
        assert receipt.partition_sha256 != bundle.train_receipt.partition_sha256  # Verifies distinct canonical hashes.
    if case == "zero-com-sinal":  # Separates structural scalar equality and encoded identity.
        assert split._same(train.records, bundle.train.records)  # Documents the actual B8 scalar equality behavior.
    split.validate_partition(train, receipt, bundle.schema)  # Demonstrates local B8 validity separately from anchor validation.
    scenario.resolver.bundle = replace(bundle, train=train, train_receipt=receipt)  # Delivers the locally coherent substitute.
    _reject(scenario, "PREP-E04", resolutions=1)  # Requires denial relative to the independent anchor.


@pytest.mark.parametrize("case", ["paciente-em-r", "paciente-fora-de-r", "registro-e-paciente", "registro-com-pacientes-distintos"])  # Exercises full-view overlap.
def test_t0641_06_intersecoes(make_scenario, monkeypatch, case):  # Ensures overlap blocks selection.
    aliases = {  # Places the artificial overlap on the intended dimension.
        "paciente-em-r": (PATIENTS[0], 90, 3), "paciente-fora-de-r": (PATIENTS[2], 90, 3),  # Disjoins logical sources.
        "registro-e-paciente": (PATIENTS[0], 10, 3), "registro-com-pacientes-distintos": ("FAKE-VALIDATION", 10, 3),  # Reuses source positions.
    }  # Completes the intersection layouts.
    scenario = make_scenario(validation=(aliases[case],))  # Issues valid individual pairs and consistent independent anchors.
    monkeypatch.setattr(pilot, "_derive_reference", _forbidden)  # Fails if selection is reached.
    _reject(scenario, "PREP-E06", resolutions=1)  # Requires the explicit segregation code.


def test_t0641_06_disjuncao_valida(make_scenario):  # Confirms both checked dimensions for the valid case.
    scenario = make_scenario()  # Builds an internally complete, disjoint artificial pair.
    evidence = scenario.prepare().segregation_evidence  # Reads the scoped product evidence.
    assert (evidence.train_patient_count, evidence.validation_patient_count) == (3, 1)  # Includes the patient omitted from R.
    assert (evidence.train_source_record_count, evidence.validation_source_record_count) == (3, 1)  # Counts all logical sources.
    assert (evidence.patient_overlap_count, evidence.source_record_overlap_count) == (0, 0)  # Confirms both actual intersections.


@pytest.mark.parametrize("sizes", [pytest.param((512, 12), id="grupo-512"), pytest.param((250, 262, 12), id="250-262")])  # Gives two exact first prefixes plus an unused group.
def test_t0641_07_alvo_exato(make_scenario, sizes):  # Checks exactly 512 annotations and the independent reference.
    scenario = make_scenario(sizes)  # Builds the chosen known layout.
    _assert_reference(scenario.prepare(), scenario.resolver.bundle, PATIENTS[:len(sizes) - 1], 512)  # Expects no additional group.


@pytest.mark.parametrize(("sizes", "expected"), [  # Covers inclusive and intermediate excesses.
    pytest.param((513,), 513, id="513"), pytest.param((640,), 640, id="640"),  # Covers both inclusive excess limits.
    pytest.param((250, 263), 513, id="250-263"), pytest.param((500, 140), 640, id="500-140"),  # Covers whole final groups.
    pytest.param((510, 20), 530, id="510-20"),  # Covers a prefix above a smaller near miss.
])  # Completes the accepted-excess oracles.
def test_t0641_08_excedentes_e_hash_legitimo(make_scenario, sizes, expected):  # Exercises complete selection including legitimate equal hashes.
    scenario = make_scenario(sizes)  # Makes all patients eligible for the final prefix.
    actual = scenario.prepare()  # Executes the real facade and raw adapter.
    _assert_reference(actual, scenario.resolver.bundle, PATIENTS[:len(sizes)], expected)  # Checks all rows, ordering and genuine B8 receipt.
    assert actual.reference_receipt.partition_sha256 == actual.parent_receipt.partition_sha256  # Accepts coincident digests for equal content.
    assert len(set(actual.projection)) < len(actual.projection)  # Confirms preservation of repeated genotypes.


@pytest.mark.parametrize("sizes", [pytest.param((641,), id="641"), pytest.param((500, 141), id="500-141"), pytest.param((500, 141, 12), id="sem-salto-12")])  # Gives the required over-ceiling oracles.
def test_t0641_09_primeiro_prefixo_excede_teto(make_scenario, monkeypatch, sizes):  # Ensures no search, retry or projection.
    scenario = make_scenario(sizes)  # Provides valid B8 inputs even when selection is infeasible.
    seen = []  # Logs calls to historical ordering without changing it.
    historical = pilot._patient_order  # Holds the unwrapped historical function.
    def key(patient, seed):  # Observes the key call and delegates once.
        seen.append((patient, seed))  # Records the actual candidate seed.
        return historical(patient, seed)  # Preserves the real code path.
    monkeypatch.setattr(pilot, "_patient_order", key)  # Allows detecting alternative-seed searches.
    monkeypatch.setattr(pilot, "prepare_reference", _forbidden)  # Blocks projection if rejection fails.
    _reject(scenario, "PREP-E09", resolutions=1)  # Requires the ceiling failure with no partial result.
    assert Counter(seen) == Counter((patient, 19) for patient in PATIENTS[:len(sizes)])  # Proves only one ordering per group at seed 19.


@pytest.mark.parametrize("sizes", [pytest.param((250, 261), id="511"), pytest.param((1, 2), id="abaixo-de-511")])  # Tests valid but short views.
def test_t0641_10_estoque_insuficiente(make_scenario, monkeypatch, sizes):  # Distinguishes insufficient stock from invalid structure.
    scenario = make_scenario(sizes)  # Builds valid native evidence.
    monkeypatch.setattr(pilot, "prepare_reference", _forbidden)  # Detects any partial projection.
    _reject(scenario, "PREP-E08", resolutions=1)  # Requires the shortage diagnostic.


def test_t0641_10_envelope_vazio(make_scenario, monkeypatch):  # Exercises an empty resolved view against a legitimate anchor.
    scenario = make_scenario()  # Retains the genuine independent authorization and receipt.
    bundle = scenario.resolver.bundle  # Obtains the valid payload envelope.
    scenario.resolver.bundle = replace(bundle, train=replace(bundle.train, records=[]))  # Empties the returned view without forging an empty anchor.
    monkeypatch.setattr(pilot, "_derive_reference", _forbidden)  # Protects the eligibility boundary.
    _reject(scenario, "PREP-E05", resolutions=1)  # Requires early structural rejection.


def test_t0641_11_grupos_nao_contiguos_e_diagnosticos(make_scenario):  # Exercises derivation through two logical records of one patient.
    pa, pb, pc = PATIENTS[:3]  # Uses independently ordered labels.
    layout = ((pa, 10, 125), (pc, 11, 5), (pa, 12, 125), (pb, 13, 262))  # Separates a chosen patient's logical records in the view.
    scenario = make_scenario(layout=layout, warned=(10, 11, 12))  # Includes selected and excluded warnings.
    actual = scenario.prepare()  # Executes the native derivation.
    _assert_reference(actual, scenario.resolver.bundle, (pa, pb), 512)  # Checks whole groups and the full original order.
    receipt = actual.reference_receipt  # Reads the recalculated evidence.
    assert (receipt.patient_count, receipt.source_record_count) == (2, 3)  # Recounts distinct patients and logical records.
    assert receipt.warning_counts == {"ING-W001": 2, "ING-W002": 3, "ING-W003": 0}  # Checks selected diagnostics independently.
    assert receipt.diagnostics == (Diagnostic("ING-W001", 10, MALIGNANCY, 0), Diagnostic("ING-W001", 12, MALIGNANCY, 0), *(Diagnostic("ING-W002", n) for n in (10, 12, 13)))  # Preserves exact selected locations and order.
    assert actual.projection_evidence.diagnostics == receipt.diagnostics  # Links diagnostic evidence to raw projection.


@pytest.mark.parametrize("case", ["duplicado", "lacuna"])  # Alters only the localizer sequence.
def test_t0641_11_localizadores_invalidos(make_scenario, case):  # Exercises the real structural validation.
    scenario = make_scenario()  # Supplies valid independent receipts.
    scenario.resolver.bundle.train.records[1]["annotation_index"] = 0 if case == "duplicado" else 99  # Alters an original locator.
    _reject(scenario, "PREP-E05", resolutions=1)  # Requires the structural error rather than a partial reference.


def test_t0641_11_defensivo_grupo_fragmentado(make_scenario, monkeypatch):  # Induces a defensive failure in a copied derivation.
    scenario = make_scenario()  # Keeps source and anchors legitimate.
    def fragment(value):  # Allows capture but induces an internal copying fault for the selected row list.
        copied = deepcopy(value)  # Performs the genuine copy otherwise.
        if type(value) is list and len(value) == 512:  # Targets only the selected prefix.
            copied.pop()  # Omits one annotation artificially.
        return copied  # Returns the deliberately damaged derivation.
    monkeypatch.setattr(pilot, "deepcopy", fragment)  # Limits the fault to the tested module.
    _reject(scenario, "PREP-E07", resolutions=1)  # Requires the derivation guard to fire.


def test_t0641_12_oraculo_e_repeticao(make_scenario):  # Compares full-path output with an independent ordering oracle.
    layout = tuple((patient, 30 + i, 260) for i, patient in enumerate(reversed(PATIENTS[:3])))  # Makes source order differ from hash order.
    scenario = make_scenario(layout=layout)  # Supplies enough groups for a strict subset.
    expected = tuple(sorted((patient for patient, _, _ in layout), key=_oracle_order))[:2]  # Computes the expected prefix independently.
    first, second = scenario.prepare(), scenario.prepare()  # Repeats identical authorized inputs.
    _assert_reference(first, scenario.resolver.bundle, expected, 520)  # Checks values, localizers and order against independent evidence.
    assert first.selection_evidence == second.selection_evidence and first.reference == second.reference  # Confirms repeatability after checking the oracle.
    assert scenario.resolver.calls == 2  # Counts exactly two intentional preparations.


def test_t0641_12_desempate_induzido(make_scenario, monkeypatch):  # Forces hash ties while preserving historical key logic.
    layout = (("FAKE-Z", 40, 512), ("FAKE-A", 41, 512))  # Makes lexical order differ from source order.
    scenario = make_scenario(layout=layout)  # Supplies two eligible artificial groups.
    class TiedDigest:  # Supplies only the digest surface the order function uses.
        def digest(self):  # Returns identical bytes for every requested label.
            return b"\x00" * 32  # Forces textual tie-breaking.
    monkeypatch.setattr(demo_selection, "sha256", lambda payload: TiedDigest())  # Replaces only the historical digest dependency.
    _assert_reference(scenario.prepare(), scenario.resolver.bundle, ("FAKE-A",), 512)  # Checks the textual tie oracle.


def test_t0641_13_regras_historica_e_nova(make_scenario):  # Preserves the important difference between the two selectors.
    scenario = make_scenario((510, 20))  # Supplies a valid historical and candidate example.
    bundle = scenario.resolver.bundle  # Reuses the same fully valid native view.
    assert demo_selection.MAX_REFERENCE == 607  # Preserves the historical maximum.
    with pytest.raises(demo_selection.DemoSelectionError, match="DEM-S001"):  # Checks the real ceiling guard.
        demo_selection.DemoSelectionConfig(19, 512, 640)  # Attempts to apply the candidate ceiling to the historical config.
    config = demo_selection.DemoSelectionConfig(19, 512, 607)  # Uses a configuration allowed historically.
    historic, receipt, evidence = demo_selection.prepare_demo_reference(bundle.train, bundle.train_receipt, bundle.schema, config)  # Exercises the old selection.
    assert len(historic.records) == receipt.sample_count == evidence.sample_count == 510  # Preserves closest prefix below target.
    split.validate_partition(historic, receipt, bundle.schema)  # Preserves B8 interoperability.
    _assert_reference(scenario.prepare(), bundle, PATIENTS[:2], 530)  # Requires both complete groups in the candidate.


def test_t0641_05_projecao_incompativel(make_scenario):  # Exercises the real adapter's incompatibility handling.
    scenario = make_scenario()  # Starts with proper authority and B8 evidence.
    scenario.authority.sources[SOURCE] = replace(scenario.source, representation={})  # Supplies a malformed declaration.
    _reject(scenario, "PREP-E11", resolutions=1)  # Requires a controlled projection refusal.


def test_t0641_05_defensivo_evidencia_final_inconsistente(make_scenario, monkeypatch):  # Induces an adapter evidence mismatch explicitly.
    scenario = make_scenario()  # Keeps all ordinary checks valid.
    original = integration.prepare_reference  # Retains the real projection.
    def inconsistent(*args, **kwargs):  # Mutates only the returned localizers defensively.
        projection, evidence = original(*args, **kwargs)  # Uses the genuine adapter.
        return projection, replace(evidence, localizers=tuple(reversed(evidence.localizers)))  # Deliberately conflicts with R.
    monkeypatch.setattr(pilot, "prepare_reference", inconsistent)  # Limits the injected fault to the candidate.
    _reject(scenario, "PREP-E12", resolutions=1)  # Exercises the final reconciliation guard.


def test_t0641_02_erro_de_resolucao_sanitizado(make_scenario, capsys):  # Tests a translated ordinary source failure.
    scenario = make_scenario()  # Provides fully valid declarations.
    marker = r"X:\FAKE-PRIVATE\FAKE-SOURCE-VALUE.csv"  # Provides a purely fictitious sensitive-looking marker.
    def broken():  # Mimics a controlled resolver error without I/O.
        scenario.resolver.calls += 1  # Records the attempted resolution.
        raise OSError(marker)  # Provides untrusted details to the exception translator.
    scenario.authority.sources[SOURCE] = replace(scenario.source, resolve=broken)  # Installs the controlled failing source.
    error = _reject(scenario, "PREP-E02", resolutions=1)  # Obtains the sanitized contract failure.
    assert all(text not in str(error) + repr(error) for text in (marker, "FAKE-PRIVATE", "FAKE-SOURCE-VALUE"))  # Checks ordinary string representations.
    assert error.__cause__ is None and error.__suppress_context__ is True  # Confirms the original cause is not rendered normally.
    assert capsys.readouterr() == ("", "")  # Confirms no ordinary diagnostic output.


def test_t0641_01_representacoes_publicas_sanitizadas(make_scenario, capsys):  # Checks the valid envelope and result representations.
    scenario = make_scenario(warned=(10,))  # Includes invented diagnostic and identifier markers.
    actual = scenario.prepare()  # Obtains the valid product.
    values = (scenario.request, scenario.act, scenario.authority, scenario.source, scenario.resolver.bundle, actual, actual.selection_evidence, actual.projection_evidence, actual.segregation_evidence)  # Selects ordinary envelopes.
    rendered = "\n".join(repr(value) for value in values)  # Exercises the public representation boundary.
    rendered = re.sub(r" at 0x[0-9a-fA-F]+>", ">", rendered)  # Avoids mistaking incidental address digits for fixture values.
    for marker in (SOURCE, ISSUER, ACT, PATIENTS[0], "FAKE-STUDY-10", "987", "source_record_number", actual.parent_receipt.partition_sha256, "110.25"):  # Names artificial identity and content markers.
        assert marker not in rendered  # Requires representations to omit every selected marker.
    assert capsys.readouterr() == ("", "")  # Confirms preparation emitted no ordinary output.
