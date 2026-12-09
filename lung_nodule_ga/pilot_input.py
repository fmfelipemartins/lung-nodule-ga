"""Prepare a pilot input from controlled artificial sources only.

The authority and its callbacks are supplied by a trusted test environment.
They do not authenticate institutional acts, enforce OS access control, or
protect against hostile objects, concurrent mutation, or process compromise.
"""

from collections import Counter  # Counts complete patient groups.
from collections.abc import Callable, Mapping  # Defines trusted inputs.
from copy import deepcopy  # Separates snapshots from mutable callers.
from dataclasses import dataclass, replace  # Preserves historical B8 types.
from datetime import datetime, timedelta  # Checks explicit UTC offsets.
from typing import Any  # Represents the historical schema and records.

from .demo_selection import STRATEGY as ORDERING_VERSION, _patient_order  # Reuses the historical order.
from .integration import IntegrationError, ReferenceEvidence, prepare_reference  # Projects raw R-GEO.
from .loader import Diagnostic  # Uses the native diagnostic type without an ingestion call.
from .split import (  # Uses the local B8 interface and its canonical primitives.
    GROUP_BY,  # Preserves the exact patient identifier field.
    PartitionReceipt,  # Represents B8 evidence.
    PartitionView,  # Represents one authorized partition.
    SplitError,  # Identifies controlled B8 failures.
    _diagnostic_counts,  # Recounts derived diagnostics.
    _inspect_partition,  # Distinguishes structural failure from evidence mismatch.
    _is_sha256,  # Confirms B8 digest syntax.
    _partition_digest,  # Hashes derived rows using the B8 encoding.
    _same,  # Compares with the strict structural semantics of B8.
    validate_partition,  # Validates one view without the integral dataset.
)  # Completes the B8 imports.

CONTRACT_VERSION = "0.2-candidate"  # Identifies the preparation contract.
ARTIFICIAL_PROTOCOL_ID = "lung-nodule-ga-pilot-input-artificial-v0.2"  # Identifies only this artificial scope.
_OPERATION = "prepare_pilot_input"  # Limits the scope to preparation.
_ORIGIN = "artificial"  # Defines the only supported origin.
_ROLES = ("train", "validation")  # Excludes any holdout role.
_REPRESENTATION = "R-GEO"  # Fixes the authorized raw projection.
_CONFIGURATION = (19, 512, 640)  # Defines seed, target, and ceiling.
_SELECTION_RULE = "pilot-first-complete-prefix-v0.1"  # Versions the strict prefix rule.
_GENES = ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume")  # Fixes gene order.
_MESSAGES = {  # Provides stable messages without external values.
    "PREP-E01": "Autorização ausente ou incompatível.",  # Covers authority and scope failures.
    "PREP-E02": "Origem ou fonte não permitida.",  # Covers the artificial registry boundary.
    "PREP-E03": "Papel proibido ou desconhecido.",  # Rejects unexpected partition roles.
    "PREP-E04": "Identidade ou evidência incompatível.",  # Rejects divergence from trusted evidence.
    "PREP-E05": "Estrutura, tipo ou cardinalidade inválida.",  # Covers malformed input.
    "PREP-E06": "Sobreposição de pacientes ou registros.",  # Covers the complete partition check.
    "PREP-E07": "Grupo incompleto ou derivação inválida.",  # Rejects inconsistent derivation.
    "PREP-E08": "Referência insuficiente.",  # Rejects a valid but insufficient training view.
    "PREP-E09": "Primeiro prefixo acima do teto.",  # Blocks without trying another prefix.
    "PREP-E10": "Versão, operação ou configuração incompatível.",  # Rejects an unapproved request.
    "PREP-E11": "Projeção R-GEO incompatível.",  # Covers the raw projection boundary.
    "PREP-E12": "Evidência final inconsistente.",  # Prevents a partial or inconsistent result.
}  # Completes the diagnostic catalog.


class PilotPreparationError(ValueError):  # Exposes only a stable code and a generic message.
    """Signal a rejected preparation without reproducing the input."""

    def __init__(self, code: str) -> None:  # Receives a code chosen by the module.
        self.code = code  # Lets callers identify the contract failure.
        super().__init__(f"{code} {_MESSAGES[code]}")  # Keeps external values out of the message.


@dataclass(frozen=True, repr=False)  # Keeps declarative identifiers out of the default representation.
class PreparationRequest:  # Describes the scope requested by the caller.
    """Declare preparation parameters without paths, callbacks or authorization evidence."""

    contract_version: str  # Names the preparation contract.
    protocol_id: str  # Names the artificial protocol.
    operation: str  # Describes the requested operation.
    authorization_id: str  # References a trusted act without supplying it.
    source_id: str  # References a logical source registered by the authority.
    origin: str  # Must declare artificial origin.
    representation: str  # Must select R-GEO.
    roles: tuple[str, str]  # Lists train and validation in order.
    selection_seed: int  # Must match the approved seed.
    reference_target: int  # Must match the approved target.
    reference_maximum: int  # Must match the approved ceiling.


@dataclass(frozen=True, repr=False)  # Keeps authority metadata out of the default representation.
class AuthorizationContext:  # Describes an act supplied by the trusted environment.
    """Bind one preparation act to its issuer, scope and UTC validity."""

    authorization_id: str  # Identifies the recognized act.
    issuer_id: str  # Identifies the recognized artificial issuer.
    contract_version: str  # Binds the act to the versioned interface.
    protocol_id: str  # Binds the act to a protocol.
    allowed_operation: str  # Limits the act to the authorized operation.
    allowed_origin: str  # Limits the act to artificial origin.
    allowed_source_id: str  # Binds the act to one registered source.
    allowed_roles: tuple[str, str]  # Binds the permitted roles and their order.
    allowed_configuration: tuple[int, int, int]  # Binds seed, target, and ceiling.
    valid_from: datetime  # Sets the inclusive UTC start.
    valid_until: datetime  # Sets the exclusive UTC end.
    status: str  # Must be active to allow preparation.


@dataclass(frozen=True, repr=False)  # Avoids including rows and receipts in representations.
class AuthorizedPartitionBundle:  # Carries only the two operational views.
    """Carry the prepared artificial partitions, not their independent proof."""

    source_id: str  # Identifies the resolved bundle.
    schema: dict[str, Any]  # Provides the B8 schema for validation.
    train: PartitionView  # Provides the parent training view.
    train_receipt: PartitionReceipt  # Carries the supplied training receipt.
    validation: PartitionView  # Provides the validation view.
    validation_receipt: PartitionReceipt  # Carries the supplied validation receipt.


@dataclass(frozen=True, repr=False)  # Keeps source metadata and the callback out of representations.
class ArtificialSource:  # Belongs to the trusted environment, outside the request.
    """Bind a zero-argument artificial resolver to independent expected evidence."""

    source_id: str  # Names the source bound by the registry.
    schema_sha256: str  # Anchors the expected schema.
    train_receipt: PartitionReceipt  # Anchors the complete expected training receipt.
    validation_receipt: PartitionReceipt  # Anchors the complete expected validation receipt.
    representation: dict[str, Any]  # Supplies the trusted historical representation contract.
    resolve: Callable[[], AuthorizedPartitionBundle]  # Resolves only this registered source.


@dataclass(frozen=True, repr=False)  # Keeps the authority's registry out of representations.
class ArtificialPreparationAuthority:  # Is assembled by the controlled environment.
    """Supply independent authority records, source descriptors and verification time."""

    issuer_id: str  # Names the expected artificial issuer.
    authorizations: Mapping[str, AuthorizationContext]  # Maps IDs to trusted acts.
    sources: Mapping[str, ArtificialSource]  # Maps IDs to controlled artificial sources.
    clock: Callable[[], datetime]  # Provides UTC time independently of the request.


@dataclass(frozen=True, repr=False)  # Keeps identifiers, hashes and localizers out of representations.
class SelectionEvidence:  # Describes the derivation without transporting the parent view.
    """Link R to its parent, ordering, strict prefix and original localizers."""

    version: str  # Versions the evidence separately from B8 receipts.
    authorization_id: str  # Binds the derivation to the preparation act.
    source_id: str  # Binds the derivation to the artificial source.
    protocol_id: str  # Binds the derivation to the protocol.
    parent_partition_sha256: str  # Anchors the authorized training content.
    reference_partition_sha256: str  # Anchors the derived content.
    ordering_version: str  # Identifies the historical patient ordering.
    selection_rule: str  # Identifies the candidate prefix rule.
    seed: int  # Preserves the declared selection seed.
    target: int  # Preserves the minimum accepted cardinality.
    maximum: int  # Preserves the maximum accepted cardinality.
    patients: tuple[str, ...]  # Lists patients in selection order.
    group_sizes: tuple[int, ...]  # Aligns cardinalities to those patients.
    sample_count: int  # Records the effective size of R.
    localizers: tuple[tuple[int, int], ...]  # Links each row to its original annotation.
    global_limitations: tuple[str, ...]  # Preserves the inherited limitations.


@dataclass(frozen=True, repr=False)  # Publishes only the scope and counts of this check.
class SegregationEvidence:  # Describes the checks on the two delivered views.
    """Record overlap checks without attesting to SG01 or a final reserve."""

    train_patient_count: int  # Counts patients across the full training view.
    validation_patient_count: int  # Counts patients across the full validation view.
    train_source_record_count: int  # Counts logical training records.
    validation_source_record_count: int  # Counts logical validation records.
    patient_overlap_count: int  # Records the checked overlap of the two views.
    source_record_overlap_count: int  # Records the checked logical-record overlap.


@dataclass(frozen=True, repr=False)  # Hides the internal snapshots from normal representations.
class PreparedPilotInput:  # Returns a stable preparation result without its full training view.
    """Expose immutable evidence and defensive copies of mutable B8 objects."""

    contract_version: str  # Identifies the preparation contract.
    protocol_id: str  # Identifies the artificial protocol.
    authorization_id: str  # Identifies the act for preparation only.
    source_id: str  # Identifies the registered artificial source.
    selection_evidence: SelectionEvidence  # Provides immutable derivation information.
    projection: tuple[tuple[int | float, ...], ...]  # Preserves raw numeric rows.
    projection_evidence: ReferenceEvidence  # Maps raw rows to localizers and B8 evidence.
    segregation_evidence: SegregationEvidence  # Limits the claim to train and validation.
    global_limitations: tuple[str, ...]  # Retains inherited scientific limitations.
    _schema: dict[str, Any]  # Holds the owned schema snapshot.
    _parent_receipt: PartitionReceipt  # Holds parent evidence instead of parent rows.
    _validation: PartitionView  # Holds the owned validation view.
    _validation_receipt: PartitionReceipt  # Holds the owned validation receipt.
    _reference: PartitionView  # Holds the owned derived training view.
    _reference_receipt: PartitionReceipt  # Holds the owned derived receipt.

    @property  # Exposes the schema without exposing internal dictionaries.
    def schema(self) -> dict[str, Any]:  # Preserves the historical dictionary contract.
        return deepcopy(self._schema)  # Gives the consumer an independent copy.

    @property  # Exposes parent provenance without exposing training rows.
    def parent_receipt(self) -> PartitionReceipt:  # Preserves the historical receipt contract.
        return deepcopy(self._parent_receipt)  # Protects nested receipt maps.

    @property  # Exposes validation only within the authorized role.
    def validation(self) -> PartitionView:  # Preserves the historical view contract.
        return deepcopy(self._validation)  # Protects the internal records.

    @property  # Exposes the receipt paired with validation.
    def validation_receipt(self) -> PartitionReceipt:  # Preserves the historical receipt contract.
        return deepcopy(self._validation_receipt)  # Protects nested receipt maps.

    @property  # Exposes R without exposing the full training view.
    def reference(self) -> PartitionView:  # Preserves the historical view contract.
        return deepcopy(self._reference)  # Protects the internal derived records.

    @property  # Exposes the independently recalculated receipt for R.
    def reference_receipt(self) -> PartitionReceipt:  # Preserves the historical receipt contract.
        return deepcopy(self._reference_receipt)  # Protects nested receipt maps.


def _require(condition: bool, code: str) -> None:  # Applies a fail-closed contract check.
    if not condition:  # Refuses instead of coercing or repairing.
        raise PilotPreparationError(code)  # Emits a stable, sanitized error.


def _validate_request(request: PreparationRequest) -> None:  # Checks only declarative request fields.
    """Reject a malformed request before consulting the trusted environment."""
    _require(type(request) is PreparationRequest, "PREP-E05")  # Rejects mappings, extras and subclasses.
    text_fields = (  # Enumerates the scalar text fields of the request.
        request.contract_version, request.protocol_id, request.operation,  # Names the contract and operation.
        request.authorization_id, request.source_id, request.origin, request.representation,  # Names scope and origin.
    )  # Completes the strict text field check.
    _require(all(type(value) is str for value in text_fields), "PREP-E05")  # Rejects silent text conversion.
    _require(type(request.roles) is tuple and all(type(role) is str for role in request.roles), "PREP-E05")  # Checks the role structure.
    _require(all(type(value) is int for value in _requested_configuration(request)), "PREP-E05")  # Rejects booleans.
    _require((request.contract_version, request.operation) == (CONTRACT_VERSION, _OPERATION), "PREP-E10")  # Checks version and operation first.
    _require(request.origin == _ORIGIN, "PREP-E02")  # Rejects origins outside the artificial scope.
    _require(request.roles == _ROLES, "PREP-E03")  # Checks role identity and order.


def _requested_configuration(request: PreparationRequest) -> tuple[int, int, int]:  # Groups the approved numeric fields.
    return request.selection_seed, request.reference_target, request.reference_maximum  # Preserves the request's exact values.


def _source_identity(evidence: PartitionView | PartitionReceipt | ReferenceEvidence) -> tuple[str, str, str]:  # Collects shared B8 links.
    return evidence.schema_sha256, evidence.snapshot_sha256, evidence.manifest_sha256  # Keeps local content hashes separate.


def _is_utc(instant: datetime) -> bool:  # Applies an explicit common clock convention.
    return type(instant) is datetime and instant.utcoffset() == timedelta(0)  # Requires an aware instant with a zero UTC offset.


def _authorize(request: PreparationRequest, authority: ArtificialPreparationAuthority) -> ArtificialSource:  # Consults metadata only.
    """Validate scope and take an independent evidence snapshot before resolution."""
    _require(type(authority) is ArtificialPreparationAuthority and bool(request.authorization_id), "PREP-E01")  # Requires a recognized authority boundary.
    act = authority.authorizations.get(request.authorization_id)  # Looks up the act in the trusted registry.
    _require(type(act) is AuthorizationContext, "PREP-E01")  # Refuses missing or incompatible authority records.
    act = deepcopy(act)  # Captures the record before the resolver can run.
    _require(type(authority.issuer_id) is str and bool(authority.issuer_id), "PREP-E01")  # Requires a configured issuer.
    expected_act = (request.authorization_id, authority.issuer_id, "active")  # Names the recognized act, issuer and status.
    _require(_same((act.authorization_id, act.issuer_id, act.status), expected_act), "PREP-E01")  # Binds identity and active status.
    _require(_is_utc(act.valid_from) and _is_utc(act.valid_until), "PREP-E01")  # Rejects bounds without an explicit zero offset.
    _require(act.valid_from < act.valid_until, "PREP-E01")  # Refuses an empty or reversed interval.
    _require(callable(authority.clock), "PREP-E01")  # Requires time from the trusted environment.
    try:  # Treats a defined clock failure as unavailable authorization.
        now = authority.clock()  # Obtains verification time independently of the request.
    except (OSError, ValueError, TypeError):  # Refuses an unusable trusted clock.
        raise PilotPreparationError("PREP-E01") from None  # Does not expose clock details.
    _require(_is_utc(now) and act.valid_from <= now < act.valid_until, "PREP-E01")  # Enforces the half-open interval.

    source = authority.sources.get(request.source_id)  # Looks up metadata without resolving any partition.
    _require(bool(request.source_id) and type(source) is ArtificialSource, "PREP-E02")  # Rejects unknown registered origins.
    _require(_same(source.source_id, request.source_id) and callable(source.resolve), "PREP-E02")  # Rejects mismatched or unusable source metadata.
    expected_scope = (CONTRACT_VERSION, _OPERATION, _ORIGIN, request.source_id, _ROLES)  # Binds the scope to fixed values.
    act_scope = (act.contract_version, act.allowed_operation, act.allowed_origin, act.allowed_source_id, act.allowed_roles)  # Collects scope from the independent act.
    _require(_same(act_scope, expected_scope), "PREP-E01")  # Refuses mismatched fields with strict types.
    _require((request.protocol_id, request.representation) == (ARTIFICIAL_PROTOCOL_ID, _REPRESENTATION), "PREP-E10")  # Fixes the artificial protocol and recorte.
    _require(_requested_configuration(request) == _CONFIGURATION, "PREP-E10")  # Blocks alternate public configurations.
    _require(_same((act.protocol_id, act.allowed_configuration), (ARTIFICIAL_PROTOCOL_ID, _CONFIGURATION)), "PREP-E01")  # Requires the act to approve this exact configuration.

    _validate_anchor(source.train_receipt, "train")  # Checks the independent training receipt before resolution.
    _validate_anchor(source.validation_receipt, "validation")  # Checks the independent validation receipt before resolution.
    links = _source_identity(source.train_receipt)  # Takes the shared identities from the independent training receipt.
    _require(_same(links, _source_identity(source.validation_receipt)), "PREP-E04")  # Checks both origin anchors before resolution.
    _require(_same(links[0], source.schema_sha256), "PREP-E04")  # Checks the independent schema anchor.
    digests = (*links, source.train_receipt.partition_sha256, source.validation_receipt.partition_sha256)  # Includes both local content hashes.
    _require(all(_is_sha256(value) for value in digests), "PREP-E04")  # Checks canonical B8 hash syntax.
    _require(type(source.representation) is dict, "PREP-E11")  # Rejects an incompatible representation envelope.
    return replace(  # Snapshots independent metadata without copying or invoking the resolver.
        source,  # Keeps the recognized source and its original callback.
        train_receipt=deepcopy(source.train_receipt),  # Owns complete expected training evidence.
        validation_receipt=deepcopy(source.validation_receipt),  # Owns complete expected validation evidence.
        representation=deepcopy(source.representation),  # Owns the trusted representation contract.
    )  # Returns a descriptor ready for the guarded resolver call.


def _validate_anchor(receipt: PartitionReceipt, role: str) -> None:  # Checks metadata available before resolving rows.
    """Reject malformed expected B8 evidence before the source is called."""
    _require(type(receipt) is PartitionReceipt, "PREP-E04")  # Requires a complete native receipt.
    _require(_same((receipt.receipt_version, receipt.partition), ("0.1-candidate", role)), "PREP-E04")  # Requires a compatible B8 version and role.
    counts = receipt.patient_count, receipt.source_record_count, receipt.sample_count  # Reads the three independent denominators.
    _require(all(type(value) is int for value in counts) and 0 < counts[0] <= counts[1] <= counts[2], "PREP-E04")  # Checks cardinalities without coercion.
    _require(type(receipt.diagnostics) is tuple, "PREP-E04")  # Requires ordered diagnostics.
    for item in receipt.diagnostics:  # Checks the authority's local diagnostic metadata.
        _require(type(item) is Diagnostic and type(item.code) is str and type(item.record_number) is int, "PREP-E04")  # Checks native type and core fields.
        _require(item.attribute is None or type(item.attribute) is str, "PREP-E04")  # Checks the optional attribute.
        _require(item.annotation_index is None or type(item.annotation_index) is int, "PREP-E04")  # Checks the optional position.
    _require(_same(receipt.warning_counts, _diagnostic_counts(receipt.diagnostics)), "PREP-E04")  # Reconciles known warning counts.
    _require(_same(receipt.global_limitations, ("ING-W004", "ING-W005", "ING-W006")), "PREP-E04")  # Requires the inherited B8 limitations.


def _capture(bundle: AuthorizedPartitionBundle, source: ArtificialSource) -> AuthorizedPartitionBundle:  # Owns the resolved payload.
    """Check the envelope and roles before copying any of its records."""
    _require(type(bundle) is AuthorizedPartitionBundle, "PREP-E05")  # Rejects integral or incompatible data objects.
    _require(type(bundle.schema) is dict, "PREP-E05")  # Preserves the schema's historical type.
    _require(type(bundle.train) is PartitionView and type(bundle.validation) is PartitionView, "PREP-E05")  # Requires prepared views.
    _require(type(bundle.train_receipt) is PartitionReceipt and type(bundle.validation_receipt) is PartitionReceipt, "PREP-E05")  # Requires receipts for both views.
    _require(_same((bundle.train.partition, bundle.validation.partition), _ROLES), "PREP-E03")  # Rejects forbidden payload roles before touching rows.
    _require(_same((bundle.train_receipt.partition, bundle.validation_receipt.partition), _ROLES), "PREP-E03")  # Checks the actual receipt roles as well.
    _require(_same(bundle.source_id, source.source_id), "PREP-E04")  # Rejects origin mismatch against the registry.
    try:  # Copies the exact snapshot that subsequent phases validate and consume.
        return deepcopy(bundle)  # Retains native B8 container types.
    except (TypeError, ValueError, RecursionError):  # Refuses payloads that cannot be represented safely.
        raise PilotPreparationError("PREP-E05") from None  # Suppresses payload details.


def _validate_received(view: PartitionView, receipt: PartitionReceipt, schema: dict[str, Any], expected: PartitionReceipt) -> None:  # Checks one owned view.
    """Retain B8 validation and compare the complete receipt to its independent anchor."""
    _require(type(view.records) is list and bool(view.records), "PREP-E05")  # Distinguishes an empty view from a short valid one.
    try:  # Uses B8 to recalculate structure, diagnostics and local identities.
        validate_partition(view, receipt, schema)  # Validates the owned payload only.
    except SplitError as error:  # B8 groups structure and receipt failures under SPL-E010.
        if error.code != "SPL-E010":  # Other B8 errors here concern schema or limits.
            raise PilotPreparationError("PREP-E05") from None  # Reports an invalid structure.
        try:  # Classifies the refusal without retrying preparation or accepting evidence.
            _inspect_partition(view.records, schema)  # Checks only the row structure.
        except (SplitError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):  # Catches structural validation failures.
            raise PilotPreparationError("PREP-E05") from None  # Keeps row details private.
        raise PilotPreparationError("PREP-E04") from None  # Rows are structural, so B8 refused their evidence or identity.
    _require(_same(receipt, expected), "PREP-E04")  # Compares all fields, including diagnostic order and strict types.


def _segregation(train: PartitionView, validation: PartitionView) -> SegregationEvidence:  # Compares both full authorized views.
    """Check patient and logical-record overlap before selecting any subset."""
    train_patients = {row[GROUP_BY] for row in train.records}  # Uses the full training view.
    validation_patients = {row[GROUP_BY] for row in validation.records}  # Uses the full validation view.
    train_records = {row["source_record_number"] for row in train.records}  # Retains original logical identities.
    validation_records = {row["source_record_number"] for row in validation.records}  # Retains validation logical identities.
    patient_overlap = len(train_patients & validation_patients)  # Counts shared patients.
    record_overlap = len(train_records & validation_records)  # Counts shared logical records.
    _require(patient_overlap == 0 and record_overlap == 0, "PREP-E06")  # Refuses any overlap.
    return SegregationEvidence(  # Returns counts scoped to the two available views.
        len(train_patients), len(validation_patients), len(train_records), len(validation_records),  # Records complete-view cardinalities.
        patient_overlap, record_overlap,  # Confirms only the checked overlap.
    )  # Carries no individual identity or reserve statement.


def _first_prefix(ordered: tuple[str, ...], counts: Counter[str], target: int, maximum: int) -> tuple[str, ...]:  # Selects only an initial segment.
    """Accept the first whole-patient prefix reaching the target or fail."""
    total = 0  # Tracks all annotations in the chosen prefix.
    for length, patient in enumerate(ordered, 1):  # Visits groups in their historical order.
        total += counts[patient]  # Includes the entire next patient.
        if total >= target:  # Stops at the first prefix reaching the target.
            _require(total <= maximum, "PREP-E09")  # Rejects an over-ceiling prefix without searching.
            return ordered[:length]  # Retains every group and admissible excess.
    raise PilotPreparationError("PREP-E08")  # Rejects insufficient stock without a partial reference.


def _localizers(view: PartitionView) -> tuple[tuple[int, int], ...]:  # Projects stable source positions from a view.
    return tuple((row["source_record_number"], row["annotation_index"]) for row in view.records)  # Preserves order without renumbering.


def _derive_reference(bundle: AuthorizedPartitionBundle, request: PreparationRequest) -> tuple[PartitionView, PartitionReceipt, SelectionEvidence]:  # Derives R from validated training.
    """Build and reconcile a B8 derivation using complete patient groups."""
    seed, target, maximum = _CONFIGURATION  # Uses only the approved configuration.
    train, parent = bundle.train, bundle.train_receipt  # Reads the validated, owned parent.
    counts = Counter(row[GROUP_BY] for row in train.records)  # Includes every annotation regardless of contiguity.
    ordered = tuple(sorted(counts, key=lambda patient: _patient_order(patient, seed)))  # Reuses the exact historical order and tie break.
    patients = _first_prefix(ordered, counts, target, maximum)  # Applies the separately versioned strict rule.
    chosen = set(patients)  # Filters in source order rather than hash order.
    group_sizes = tuple(counts[patient] for patient in patients)  # Keeps cardinalities aligned to selection order.
    parent_rows = [row for row in train.records if row[GROUP_BY] in chosen]  # Reconstructs the expected subsequence of the parent.
    reference = replace(train, records=deepcopy(parent_rows))  # Copies all rows while retaining B8 links.
    records = reference.records  # Uses the owned derived payload throughout validation.
    sources = {row["source_record_number"] for row in records}  # Collects selected logical identifiers.
    diagnostics = tuple(item for item in parent.diagnostics if item.record_number in sources)  # Preserves order and diagnostic multiplicity.
    receipt = replace(  # Issues a distinct B8 receipt for the derived content.
        parent,  # Preserves version, train role, shared identities and limitations.
        partition_sha256=_partition_digest(records),  # Hashes the derived payload using the canonical B8 algorithm.
        sample_count=len(records),  # Records all selected annotations.
        source_record_count=len(sources),  # Records distinct original logical records.
        patient_count=len(chosen),  # Records selected complete groups.
        warning_counts=_diagnostic_counts(diagnostics),  # Recounts all local warnings.
        diagnostics=diagnostics,  # Retains warnings of selected logical records only.
    )  # Completes evidence for the actual reference content.
    evidence = SelectionEvidence(  # Separately identifies the parent-to-derived relationship.
        "0.1-candidate", request.authorization_id, bundle.source_id, request.protocol_id,  # Identifies contract and scope.
        parent.partition_sha256, receipt.partition_sha256, ORDERING_VERSION, _SELECTION_RULE,  # Anchors content and both algorithm identities.
        seed, target, maximum, patients, group_sizes, len(records), _localizers(reference), parent.global_limitations,  # Records selection and provenance.
    )  # Keeps only the necessary derivation evidence.

    _require(patients == ordered[:len(patients)], "PREP-E07")  # Checks the deterministic prefix.
    _require(sum(group_sizes[:-1]) < target <= sum(group_sizes) <= maximum, "PREP-E07")  # Checks first attainment of the target within the ceiling.
    expected_group_counts = {patient: counts[patient] for patient in patients}  # Retains every annotation count from the parent.
    _require(Counter(row[GROUP_BY] for row in records) == expected_group_counts, "PREP-E07")  # Verifies whole groups and excludes unselected patients.
    _require(_same(records, parent_rows) and receipt.partition_sha256 == _partition_digest(parent_rows), "PREP-E07")  # Checks strict content, numerical encoding and original order.
    try:  # Revalidates the derived receipt independently of the parent verification.
        validate_partition(reference, receipt, bundle.schema)  # Applies the B8 contract to R itself.
    except SplitError:  # Treats a derived B8 inconsistency as a failed derivation.
        raise PilotPreparationError("PREP-E07") from None  # Keeps values and hashes out of the error.
    return reference, receipt, evidence  # Returns only reconciled derived components.


def _project(  # Projects without scaling.
    reference: PartitionView,  # Uses the verified derived view.
    receipt: PartitionReceipt,  # Uses the new B8 receipt for R.
    schema: dict[str, Any],  # Uses the authorized schema snapshot.
    representation: dict[str, Any],  # Uses the declaration from the trusted source registry.
    selection: SelectionEvidence,  # Carries the derivation for reconciliation.
) -> tuple[tuple[tuple[int | float, ...], ...], ReferenceEvidence]:  # Returns raw rows with historical evidence.
    """Reuse raw R-GEO, then reconcile its row order and evidence with R."""
    try:  # Uses the historical raw adapter.
        raw, evidence = prepare_reference(reference, receipt, schema, representation, _REPRESENTATION)  # Requests the exact three-gene recorte.
    except IntegrationError:  # Translates a controlled projection failure.
        raise PilotPreparationError("PREP-E11") from None  # Suppresses underlying details.
    rows = raw.inspection_rows  # Reads raw tuples without fitting or invoking a motor.
    _require(tuple(gene.name for gene in raw.spec.genes) == _GENES and raw.spec.name == _REPRESENTATION, "PREP-E11")  # Checks fixed gene order and identity.
    _require(selection.target <= len(rows) == selection.sample_count == receipt.sample_count <= selection.maximum, "PREP-E12")  # Reconciles all reference counts.
    expected_rows = tuple(tuple(row[name] for name in _GENES) for row in reference.records)  # Reads the same fields in the fixed order.
    _require(_same(rows, expected_rows), "PREP-E12")  # Verifies raw values, types and row order.
    _require(_same(_source_identity(evidence), _source_identity(receipt)), "PREP-E12")  # Reconciles schema, snapshot and manifest.
    _require(evidence.partition_sha256 == receipt.partition_sha256 == selection.reference_partition_sha256, "PREP-E12")  # Links the projection to the validated R content.
    _require(evidence.localizers == selection.localizers and evidence.global_limitations == selection.global_limitations, "PREP-E12")  # Preserves row mapping and limitations.
    expected_metadata = (receipt.partition, receipt.receipt_version, tuple(sorted(receipt.warning_counts.items())), receipt.diagnostics)  # Builds the expected projection evidence.
    observed_metadata = (evidence.partition, evidence.receipt_version, evidence.warning_counts, evidence.diagnostics)  # Reads the adapter's evidence.
    _require(_same(observed_metadata, expected_metadata), "PREP-E12")  # Preserves receipt identity and diagnostics.
    _require(evidence.semantic_alignment_confirmed is False, "PREP-E12")  # Preserves the unresolved semantic alignment.
    return rows, evidence  # Returns the raw tuples and immutable historical evidence.


def prepare_pilot_input(request: PreparationRequest, *, authority: ArtificialPreparationAuthority) -> PreparedPilotInput:  # Exposes one preparation facade.
    """Prepare R from authorized artificial views; grant no execution permission."""
    _validate_request(request)  # Refuses malformed declarations before authority lookup.
    source = _authorize(request, authority)  # Checks all available authority and source metadata first.
    try:  # Resolves one registered source only after approval.
        resolved = source.resolve()  # Calls the controlled resolver exactly once.
    except (OSError, LookupError, ValueError, TypeError):  # Refuses normal source failures without exposing details.
        raise PilotPreparationError("PREP-E02") from None  # Suppresses source paths and values.
    bundle = _capture(resolved, source)  # Checks roles and takes ownership before validation.
    return _prepare_authorized_bundle(request, bundle, source.train_receipt, source.validation_receipt, source.representation)


def _prepare_authorized_bundle(request: PreparationRequest, bundle: AuthorizedPartitionBundle, train_anchor: PartitionReceipt,
                               validation_anchor: PartitionReceipt, representation: dict) -> PreparedPilotInput:
    """Reconcile an owned two-view bundle after the caller has authorized its retrieval."""

    _validate_received(bundle.train, bundle.train_receipt, bundle.schema, train_anchor)  # Validates and anchors training.
    _validate_received(bundle.validation, bundle.validation_receipt, bundle.schema, validation_anchor)  # Validates and anchors validation.
    expected_identity = _source_identity(train_anchor)  # Uses the independent common identity.
    _require(_same(_source_identity(bundle.train), expected_identity) and _same(_source_identity(bundle.validation), expected_identity), "PREP-E04")  # Reconciles both full views with the expected origin.
    segregation = _segregation(bundle.train, bundle.validation)  # Checks patient and logical-record disjunction before any selection.
    reference, receipt, selection = _derive_reference(bundle, request)  # Builds and validates the strict prefix.
    rows, projection_evidence = _project(reference, receipt, bundle.schema, representation, selection)  # Produces raw R-GEO under the trusted representation.
    _require(selection.parent_partition_sha256 == bundle.train_receipt.partition_sha256, "PREP-E12")  # Anchors final evidence to the authorized parent.
    return PreparedPilotInput(  # Returns a complete product only after all checks.
        contract_version=CONTRACT_VERSION, protocol_id=request.protocol_id,  # Preserves identity of contract and protocol.
        authorization_id=request.authorization_id, source_id=bundle.source_id,  # Preserves preparation scope only.
        selection_evidence=selection, projection=rows, projection_evidence=projection_evidence,  # Carries the reference and raw evidence.
        segregation_evidence=segregation, global_limitations=receipt.global_limitations,  # Preserves local disjunction and inherited limits.
        _schema=bundle.schema, _parent_receipt=bundle.train_receipt,  # Retains owned schema and parent evidence without parent rows.
        _validation=bundle.validation, _validation_receipt=bundle.validation_receipt,  # Retains the owned validation pair.
        _reference=reference, _reference_receipt=receipt,  # Retains the owned derived pair.
    )  # Completes preparation without producing an execution context.
