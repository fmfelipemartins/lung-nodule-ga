"""Prepare a strictly artificial geometry context from one approved reference."""  # Keep execution and evaluation outside this boundary.

from collections import Counter  # Reconcile patient multiplicities without repeating selection.
from dataclasses import dataclass  # Freeze authorization, evidence, and numerical results.
from math import isclose, isfinite  # Check inversion separately from identity and domain.
from typing import Literal  # Limit the declared emission outcomes.

from .geo_integration import GeoDomain, GeoError  # Reuse validated inclusive intervals.
from .integration import ContinuousTransform, IntegrationError, ReferenceEvidence, Row, _SPECS, _quantile  # Reuse R-GEO and its arithmetic.
from .loader import Diagnostic  # Check the historical frozen diagnostic fields.
from .pilot_input import (  # Bind the accepted input contract.
    ARTIFICIAL_PROTOCOL_ID, CONTRACT_VERSION as INPUT_VERSION, ORDERING_VERSION,  # Bind protocol and ordering to the historical identifiers.
    PreparedPilotInput, SelectionEvidence,  # Require the native context and derivation evidence.
)  # Import declarations without using the prior preparation facade.
from .split import GROUP_BY, PartitionReceipt, PartitionView, SplitError, _digest, _is_sha256, _partition_digest, _same  # Reuse B8 identity and metadata checks.

__all__ = (  # Identify the geometry boundary and its public contracts.
    "CONTRACT_VERSION", "PREPARE_GEOMETRY", "QUANTILE_CONVENTION",  # Name the local policy identifiers.
    "ArtificialGeometryAuthorization", "EmissionAdmission", "PilotGeometryContext",  # Expose immutable records.
    "PilotGeometryError", "prepare_pilot_geometry",  # Expose the controlled error and the sole preparation entry point.
)  # Keep historical imports outside the public contract.

CONTRACT_VERSION = "pilot-geometry-v0.1-candidate"  # Version the local geometry identity.
PREPARE_GEOMETRY = "prepare_pilot_geometry"  # Scope the independent act to one operation.
QUANTILE_CONVENTION = "type-7-binary64-weighted-endpoints"  # Identify the exact historical interpolation.
_GENES = ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume")  # Fix the approved R-GEO order.
_SPEC = _SPECS["R-GEO"]  # Share the frozen historical specification.
_REFERENCE_MIN, _REFERENCE_MAX = 512, 640  # Fix the public cardinality interval.
_LIMITATIONS = ("ING-W004", "ING-W005", "ING-W006")  # Preserve the unresolved B8 limitations.
_MESSAGES = {  # Provide fixed messages independent of input values.
    "PGE-E01": "Autorização geométrica ausente ou incompatível.",  # Refuse unrecognized operations or acts.
    "PGE-E02": "Origem ou protocolo artificial incompatível.",  # Keep the scope artificial.
    "PGE-E03": "Identidade ou evidência de referência incompatível.",  # Refuse inconsistent provenance.
    "PGE-E04": "Estrutura ou cardinalidade incompatível.",  # Reject malformed rows and envelopes.
    "PGE-E05": "Projeção bruta incompatível com a referência.",  # Reject changed projection values or localizers.
    "PGE-E06": "Valor não representável em binary64 conforme o contrato.",  # Reject loss, overflow, or nonfinite input.
    "PGE-E07": "Amplitude interquartil inválida ou degenerada.",  # Reject zero or invalid scale.
    "PGE-E08": "Transformação direta ou quantil inviável.",  # Reject uncontrolled forward arithmetic.
    "PGE-E09": "Inversão ou verificação de ida e volta inviável.",  # Reject incompatible numerical reconstruction.
    "PGE-E10": "Ordem numérica ou domínio geométrico inconsistente.",  # Refuse a context with lost distinctions.
}  # Keep failure messages free of values and localizers.


class PilotGeometryError(ValueError):  # Expose a stable error code without disclosing input.
    """Report a controlled failure of geometry preparation or numerical use."""  # Preserve unexpected programming errors.

    def __init__(self, code: str) -> None:  # Accept only a key from the local catalog.
        self.code = code  # Allow the caller to classify the failure.
        super().__init__(f"{code} {_MESSAGES[code]}")  # Avoid interpolating data.


@dataclass(frozen=True, repr=False)  # Keep trusted identifiers out of routine representations.
class ArtificialGeometryAuthorization:  # Carry the independently recognized artificial act.
    """Bind an act supplied by the trusted environment to one source and R."""  # Require the act on each preparation call.

    authorization_id: str  # Match the caller's requested act to the authority's record.
    operation: str  # Restrict the act to artificial geometry preparation.
    origin: str  # Require explicitly artificial provenance.
    protocol_id: str  # Bind the act to the approved preparation protocol.
    source_id: str  # Identify the expected artificial source separately from the prepared object.
    parent_partition_sha256: str  # Anchor the declared authorized training parent without retrieving it.
    reference_partition_sha256: str  # Anchor the restricted R independently of its supplied evidence.


@dataclass(frozen=True, repr=False)  # Keep proposal values out of routine representations.
class EmissionAdmission:  # Preserve which membership checks were actually performed.
    """Describe a finite proposal's emission outcome in the applicable domains."""  # Use exceptions for structural or numerical errors.

    status: Literal["admitted", "outside_domain", "scale_disagreement"]  # Distinguish gate rejection from observed disagreement.
    raw_in_domain: bool | None  # Preserve an unchecked raw scale as unknown.
    robust_in_domain: bool | None  # Preserve an unchecked robust scale as unknown.
    raw: Row | None = None  # Return values only with a successful admission.
    robust: Row | None = None  # Keep the emitted representation in its approved scale.


@dataclass(frozen=True, repr=False)  # Hide reference contents and parameters in ordinary representations.
class PilotGeometryContext:  # Publish a complete frozen snapshot after all checks.
    """Expose the prepared geometry and separate numerical use from emission."""  # Serve future methods without fitting them.

    contract_version: str  # Identify the local geometry policy.
    quantile_convention: str  # Identify the type-7 arithmetic for audit.
    protocol_id: str  # Link the geometry to the accepted artificial input protocol.
    source_id: str  # Preserve the independently recognized source.
    authorization_id: str  # Record the geometry act for traceability.
    reference_partition_sha256: str  # Identify exactly the restricted R used for fitting.
    geometry_sha256: str  # Bind the transformation and both domains to R.
    genes: tuple[str, ...]  # Retain the fixed R-GEO order.
    reference_raw: tuple[Row, ...]  # Preserve the exact raw values, order, and multiplicities.
    reference_robust: tuple[Row, ...]  # Maintain the aligned transformed projection.
    localizers: tuple[tuple[int, int], ...]  # Link both projections to original annotations.
    transform: ContinuousTransform  # Reuse frozen centers, IQRs, and forward/inverse operations.
    raw_domain: GeoDomain  # Store the normative inclusive emission domain.
    robust_domain: GeoDomain  # Store the additional inclusive representation domain.
    selection_evidence: SelectionEvidence  # Retain the restricted reference derivation.
    projection_evidence: ReferenceEvidence  # Retain compatible B8 provenance and limitations.
    global_limitations: tuple[str, ...]  # Surface scientific limitations without recomputation.

    def to_robust(self, row: Row) -> Row:  # Convert a numerical observation with the frozen scale.
        """Transform a representable row independently of emission membership."""  # Allow future evaluation beyond R's extrema.
        return _apply(self.transform, _binary64(_row(row)))  # Check types and exact conversion before historical arithmetic.

    def to_raw(self, row: Row) -> Row:  # Invert a numerical observation with the frozen scale.
        """Invert a representable row independently of emission membership."""  # Support a purely numerical inverse.
        return _apply(self.transform, _binary64(_row(row)), inverse=True)  # Return finite reconstructed components.

    def admit_raw(self, row: Row) -> EmissionAdmission:  # Preserve an admissible raw proposal exactly.
        """Check the normative raw domain before conversion and robust checks."""  # Leave early exits in their observed scale.
        raw = _row(row)  # Reject malformed or nonfinite proposals before membership.
        if not _within(self.raw_domain, raw):  # Compare in the original numerical types.
            return EmissionAdmission("outside_domain", False, None)  # Leave the robust scale unchecked.
        robust = _apply(self.transform, _binary64(raw))  # Convert only an eligible raw proposal.
        if not self.robust_domain.contains(robust):  # Verify its finite transformed representation.
            return EmissionAdmission("scale_disagreement", True, False)  # Record both completed comparisons.
        return EmissionAdmission("admitted", True, True, raw, robust)  # Retain the input tuple and its image.

    def admit_robust(self, row: Row) -> EmissionAdmission:  # Verify an emission proposed in robust space.
        """Check robust membership, invert, and confirm raw and represented membership."""  # Enforce both closed intervals.
        robust = _row(row)  # Validate the original proposed coordinates.
        if not _within(self.robust_domain, robust):  # Test finite coordinates before conversion or inversion.
            return EmissionAdmission("outside_domain", None, False)  # Leave the raw scale unchecked.
        raw = _apply(self.transform, _binary64(robust), inverse=True)  # Recover a finite raw representation.
        if not _within(self.raw_domain, raw):  # Apply the normative raw domain.
            return EmissionAdmission("scale_disagreement", False, True)  # Record the observed difference.
        if not self.robust_domain.contains(_apply(self.transform, raw)):  # Ensure the recovered raw row also re-encodes within the closed robust domain.
            raise PilotGeometryError("PGE-E10")  # Refuse an inconsistent representation without changing the proposal.
        return EmissionAdmission("admitted", True, True, raw, robust)  # Keep the proposed robust coordinates unchanged.


def _require(condition: bool, code: str) -> None:  # Apply a fixed diagnostic at each guard.
    if not condition:  # Stop before a partially prepared context can escape.
        raise PilotGeometryError(code)  # Report the specific failure without input values.


def _authorize(prepared: PreparedPilotInput, operation: str, authorization_id: str, authority: ArtificialGeometryAuthorization) -> None:  # Inspect only declarations.
    """Guard context, operation, act, artificial origin, and expected identities."""  # Read no reference row.
    _require(type(prepared) is PreparedPilotInput, "PGE-E04")  # Reject substitutes and instrumented subclasses.
    _require(_same(operation, PREPARE_GEOMETRY), "PGE-E01")  # Check the requested operation first.
    _require(type(authority) is ArtificialGeometryAuthorization, "PGE-E01")  # Reject the 06.4.1 authority and self-declared flags.
    _require(type(authorization_id) is str and bool(authorization_id), "PGE-E01")  # Require an explicit act lookup key.
    _require(_same((authority.authorization_id, authority.operation), (authorization_id, operation)), "PGE-E01")  # Match the independently recognized act.
    _require(type(prepared.authorization_id) is str and bool(prepared.authorization_id), "PGE-E03")  # Check the separate preparation identity.
    _require(prepared.authorization_id != authorization_id, "PGE-E01")  # Keep the two acts distinct.
    _require(_same((authority.origin, authority.protocol_id, prepared.protocol_id), ("artificial", ARTIFICIAL_PROTOCOL_ID, ARTIFICIAL_PROTOCOL_ID)), "PGE-E02")  # Enforce only the approved artificial protocol.
    _require(_same(prepared.contract_version, INPUT_VERSION), "PGE-E03")  # Require the compatible prepared result contract.
    _require(type(authority.source_id) is str and bool(authority.source_id), "PGE-E03")  # Require an independent source anchor.
    _require(_same(prepared.source_id, authority.source_id), "PGE-E03")  # Bind the prepared source to that anchor.
    parent_hash = authority.parent_partition_sha256  # Access only the expected training parent identity.
    reference_hash = authority.reference_partition_sha256  # Access only the independently expected R identity.
    _require(_is_sha256(parent_hash) and _is_sha256(reference_hash), "PGE-E03")  # Require canonical identity strings.
    evidence, selection = prepared.projection_evidence, prepared.selection_evidence  # Read frozen metadata before the view.
    _require(type(evidence) is ReferenceEvidence and type(selection) is SelectionEvidence, "PGE-E03")  # Reject substitutes before field access.
    _require(_same((selection.source_id, selection.protocol_id, selection.authorization_id), (authority.source_id, authority.protocol_id, prepared.authorization_id)), "PGE-E03")  # Bind preparation provenance.
    _require(_same((selection.parent_partition_sha256, selection.reference_partition_sha256, evidence.partition_sha256), (parent_hash, reference_hash, reference_hash)), "PGE-E03")  # Require the expected parent and R.
    _require(_same((evidence.partition, evidence.receipt_version, evidence.representation), ("train", "0.1-candidate", _SPEC.name)), "PGE-E03")  # Restrict the projected role and representation.


def _check_reference_header(prepared: PreparedPilotInput, expected_hash: str) -> None:  # Guard the native envelopes before their defensive copies.
    """Read native R metadata without opening its record payload."""  # Exclude forbidden roles before capturing a view.
    view, receipt = prepared._reference, prepared._reference_receipt  # Inspect only these historical containers' headers.
    _require(type(view) is PartitionView and type(receipt) is PartitionReceipt, "PGE-E04")  # Require the native B8 shapes.
    _require(_same((view.partition, receipt.partition, receipt.receipt_version, view.access_control_enforced), ("train", "train", "0.1-candidate", False)), "PGE-E03")  # Check the roles and inherited access claim.
    _require(_same(receipt.partition_sha256, expected_hash), "PGE-E03")  # Guard the claimed digest before any copies.
    evidence = prepared.projection_evidence  # Use the previously checked evidence type.
    links = (evidence.schema_sha256, evidence.snapshot_sha256, evidence.manifest_sha256)  # Preserve the shared B8 chain.
    _require(all(_is_sha256(value) for value in links), "PGE-E03")  # Require canonical link identities.
    _require(_same((view.schema_sha256, view.snapshot_sha256, view.manifest_sha256), links), "PGE-E03")  # Verify the role's links.
    _require(_same((receipt.schema_sha256, receipt.snapshot_sha256, receipt.manifest_sha256), links), "PGE-E03")  # Verify the receipt's links.
    _require(type(view.records) is list and _REFERENCE_MIN <= len(view.records) <= _REFERENCE_MAX, "PGE-E04")  # Bound the capture using size metadata.
    _require(_same((receipt.sample_count, prepared.selection_evidence.sample_count), (len(view.records), len(view.records))), "PGE-E04")  # Reconcile declared counts before reading values.


def _check_evidence(prepared: PreparedPilotInput, receipt: PartitionReceipt) -> None:  # Reconcile shared metadata without a second B8 validation.
    """Ensure the shared projection and selection evidence have stable fields."""  # Preserve ordinary immutability of the resulting context.
    evidence, selection = prepared.projection_evidence, prepared.selection_evidence  # Read only metadata pertinent to R.
    flags = (evidence.semantic_alignment_confirmed, evidence.geometry_units_confirmed, evidence.independent_observations_assumed, evidence.access_control_enforced, evidence.real_data_authorized)  # Preserve historical limitations.
    _require(_same(flags, (False,) * 5) and _same(evidence.projected_domain_exceptions, ()), "PGE-E03")  # Require the three-continuous projection without promoted claims.
    _require(all(_same(limits, _LIMITATIONS) for limits in (prepared.global_limitations, selection.global_limitations, evidence.global_limitations, receipt.global_limitations)), "PGE-E03")  # Preserve the known B8 limitations.
    _require(_same((selection.version, selection.seed, selection.target, selection.maximum), ("0.1-candidate", 19, _REFERENCE_MIN, _REFERENCE_MAX)), "PGE-E03")  # Bind the known input selection contract.
    _require(_same((selection.ordering_version, selection.selection_rule), (ORDERING_VERSION, "pilot-first-complete-prefix-v0.1")), "PGE-E03")  # Preserve the accepted ordering and first-prefix rule identities.
    _require(type(selection.patients) is tuple and all(type(patient) is str for patient in selection.patients), "PGE-E03")  # Require stable declared patient identifiers.
    _require(type(selection.group_sizes) is tuple and len(selection.group_sizes) == len(selection.patients), "PGE-E03")  # Align selected groups and their sizes.
    _require(all(type(size) is int and size > 0 for size in selection.group_sizes), "PGE-E03")  # Reject coercions and empty selected groups.
    _require(type(receipt.warning_counts) is dict and all(type(key) is str and type(count) is int and count >= 0 for key, count in receipt.warning_counts.items()), "PGE-E03")  # Require stable scalar warning counts.
    _require(_same(evidence.warning_counts, tuple(sorted(receipt.warning_counts.items()))), "PGE-E03")  # Reconcile the immutable warning-count representation.
    _require(type(receipt.diagnostics) is tuple, "PGE-E03")  # Preserve diagnostic order.
    for item in receipt.diagnostics:  # Verify nested fields before sharing historical evidence.
        _require(type(item) is Diagnostic and type(item.code) is str and type(item.record_number) is int, "PGE-E03")  # Require the frozen diagnostic type and core fields.
        _require((item.attribute is None or type(item.attribute) is str) and (item.annotation_index is None or type(item.annotation_index) is int), "PGE-E03")  # Restrict optional fields to immutable scalar types.
    _require(_same(evidence.diagnostics, receipt.diagnostics), "PGE-E03")  # Match diagnostics strictly before sharing.


def _row(row: Row) -> Row:  # Validate shape and raw types without converting integers.
    _require(type(row) is tuple and len(row) == len(_GENES), "PGE-E04")  # Require the immutable three-gene format.
    _require(all(type(value) in (int, float) for value in row), "PGE-E04")  # Exclude bool, subclasses, and coercion.
    _require(all(type(value) is int or isfinite(value) for value in row), "PGE-E06")  # Treat mathematical integers as finite before binary64 conversion.
    return row  # Preserve the original scalar types and signs.


def _same_raw(actual: Row, expected: Row) -> bool:  # Match the B8 scalar tags without a second full serialization.
    return all(type(a) is type(b) and (a.hex() == b.hex() if type(a) is float else a == b) for a, b in zip(actual, expected, strict=True))  # Preserve signed zero and int/float distinctions.


def _capture_reference(prepared: PreparedPilotInput, expected_hash: str) -> tuple[Row, ...]:  # Restrict content inspection to R.
    """Reconcile the defensive R view and receipt with its raw projection."""  # Leave selection and segregation to the input stage.
    _check_reference_header(prepared, expected_hash)  # Refuse bad roles and incompatible metadata before copying.
    view, receipt = prepared.reference, prepared.reference_receipt  # Take each defensive copy once.
    _check_evidence(prepared, receipt)  # Check shared evidence without rebuilding the partition contract.
    selection, evidence = prepared.selection_evidence, prepared.projection_evidence  # Reuse the checked provenance records.
    projection = prepared.projection  # Access raw values only after authorization and header checks.
    records = view.records  # Use the one owned R snapshot throughout.
    _require(type(projection) is tuple and len(projection) == len(records), "PGE-E04")  # Require one projected row per annotation.
    localizers: list[tuple[int, int]] = []  # Reconstruct original logical and annotation positions.
    groups: Counter[str] = Counter()  # Reconcile the existing selection without ordering patients again.
    required_keys = (*_GENES, GROUP_BY, "source_record_number", "annotation_index")  # Read only fields needed for local checks.
    for record, projected in zip(records, projection, strict=True):  # Verify R in the original row order.
        _require(type(record) is dict and all(key in record for key in required_keys), "PGE-E04")  # Refuse missing geometry and provenance fields.
        expected = _row(tuple(record[gene] for gene in _GENES))  # Project the three declared columns without coercion.
        _require(_same_raw(_row(projected), expected), "PGE-E05")  # Check exact raw content and order.
        source, annotation = record["source_record_number"], record["annotation_index"]  # Read the two original positions.
        _require(type(source) is int and source > 0 and type(annotation) is int and annotation >= 0, "PGE-E04")  # Preserve native localizer types.
        localizers.append((source, annotation))  # Keep the position aligned to the projection.
        patient = record[GROUP_BY]  # Use the registered grouping field only to check local multiplicities.
        _require(type(patient) is str and bool(patient), "PGE-E04")  # Require an opaque artificial group identifier.
        groups[patient] += 1  # Retain every annotation in the group count.
    ordered_localizers = tuple(localizers)  # Freeze alignment for strict evidence comparison.
    _require(_same(evidence.localizers, ordered_localizers) and _same(selection.localizers, ordered_localizers), "PGE-E05")  # Require exact localizers in both pieces of evidence.
    counts = (len({source for source, _ in localizers}), len(groups))  # Derive the two remaining B8 denominators.
    _require(_same((receipt.source_record_count, receipt.patient_count), counts), "PGE-E03")  # Reconcile both receipt counts.
    declared = dict(zip(selection.patients, selection.group_sizes, strict=True))  # Align groups to the retained selection evidence.
    _require(len(declared) == len(selection.patients) and groups == Counter(declared) and sum(selection.group_sizes[:-1]) < _REFERENCE_MIN, "PGE-E03")  # Preserve whole-group counts and the declared first attainment.
    try:  # Recompute only the native digest of these R records.
        observed_hash = _partition_digest(records)  # Preserve all typed B8 values, original localizers, and record order.
    except (SplitError, RecursionError):  # Translate unsupported or cyclic record encodings.
        raise PilotGeometryError("PGE-E04") from None  # Keep encoding details outside the error.
    _require(observed_hash == expected_hash, "PGE-E03")  # Refuse content even if supplied evidence agrees with itself.
    return projection  # Share only the reconciled tuple of immutable scalar tuples.


def _binary64(row: Row) -> tuple[float, ...]:  # Keep conversion separate from raw identity and membership.
    converted = []  # Collect numeric coordinates for historical arithmetic.
    for value in row:  # Apply the same exactness rule to each dimension.
        try:  # Catch overflow while converting even very large integers.
            number = float(value)  # Use the CPython binary64 representation.
        except OverflowError:  # Avoid exposing the rejected numerical value.
            raise PilotGeometryError("PGE-E06") from None  # Refuse conversion overflow explicitly.
        _require(isfinite(number) and (type(value) is float or int(number) == value), "PGE-E06")  # Accept large integers only when exactly representable.
        converted.append(number)  # Preserve finite floats including the sign of zero.
    return tuple(converted)  # Keep the original row separate and untouched.


def _apply(transform: ContinuousTransform, row: Row, *, inverse: bool = False) -> Row:  # Use the frozen historical operation without fitting.
    try:  # Keep the historical arithmetic and its output finitude check.
        return transform.inverse(row) if inverse else transform.transform(row)  # Preserve multiply-plus or subtract-then-divide order.
    except IntegrationError:  # Distinguish which direction failed.
        raise PilotGeometryError("PGE-E09" if inverse else "PGE-E08") from None  # Report a fixed message.


def _fit_reference(rows: tuple[Row, ...]) -> tuple[ContinuousTransform, tuple[list[float], ...]]:  # Accept only the reconciled raw R projection.
    """Fit the three type-7 medians and positive IQRs a single time."""  # Keep the sorted columns for the order audit.
    numeric = tuple(_binary64(row) for row in rows)  # Convert every coordinate before any order statistics.
    ordered = tuple(sorted(column) for column in zip(*numeric, strict=True))  # Sort each column once including multiplicities.
    centers, widths = [], []  # Collect parameters only after strict checks.
    for column in ordered:  # Weight each annotation equally within its gene.
        try:  # Reuse the approved weighted-endpoint interpolation.
            width = _quantile(column, 0.75) - _quantile(column, 0.25)  # Compute the binary64 interquartile span.
        except IntegrationError:  # Treat a failed endpoint as an unusable IQR.
            raise PilotGeometryError("PGE-E07") from None  # Keep any arithmetic detail private.
        _require(isfinite(width) and width > 0.0, "PGE-E07")  # Block degeneracy before constructing any transform.
        widths.append(width)  # Retain the exact IQR without substitution.
    for column in ordered:  # Calculate medians only after all scales pass.
        try:  # Use the same primitive for the center.
            centers.append(_quantile(column, 0.50))  # Require a finite median through the historical primitive.
        except IntegrationError:  # Keep an invalid center distinct from a degenerate IQR.
            raise PilotGeometryError("PGE-E08") from None  # Refuse a nonfinite quantile.
    transform = ContinuousTransform(_SPEC, (0, 1, 2), tuple(centers), tuple(widths), (False, False, False))  # Freeze all-continuous strict parameters.
    return transform, ordered  # Reuse the same prepared order during the audit.


def _within(domain: GeoDomain, row: Row) -> bool:  # Compare validated coordinates without conversion.
    return all(low <= value <= high for low, value, high in zip(domain.lower, row, domain.upper, strict=True))  # Avoid the historical membership helper's early int-to-float check.


def _domains(rows: tuple[Row, ...], transform: ContinuousTransform) -> tuple[GeoDomain, GeoDomain]:  # Use only R and its frozen transform.
    raw_columns = tuple(zip(*rows, strict=True))  # Preserve original types when choosing extrema.
    lower = tuple(min(column) for column in raw_columns)  # Take the original value at each minimum.
    upper = tuple(max(column) for column in raw_columns)  # Take the original value at each maximum.
    try:  # Use historical validation for both closed intervals.
        raw = GeoDomain(lower, upper)  # Freeze the normative raw domain.
        robust = GeoDomain(_apply(transform, _binary64(lower)), _apply(transform, _binary64(upper)))  # Derive the additional bounds from the same extrema.
    except GeoError:  # Translate a degenerate or invalid domain.
        raise PilotGeometryError("PGE-E10") from None  # Refuse unusable extrema without widening them.
    return raw, robust  # Keep both domains tied to the same R.


def _audit_reference(rows: tuple[Row, ...], transform: ContinuousTransform, ordered: tuple[list[float], ...], raw: GeoDomain, robust: GeoDomain) -> tuple[Row, ...]:  # Verify the frozen geometry without refitting.
    images = []  # Append each accepted image in reference order.
    for row in rows:  # Check the numerical path on every annotation.
        image = _apply(transform, row)  # Reuse raw values already verified exactly representable during fitting.
        recovered = _apply(transform, image, inverse=True)  # Invert the aligned image with the same parameters.
        _require(all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(row, recovered, strict=True)), "PGE-E09")  # Apply the historical tolerance solely to R's reconstruction.
        _require(_within(raw, row) and robust.contains(image), "PGE-E10")  # Ensure R lies within both closed domains.
        images.append(image)  # Keep the actual finite image rather than a reconstructed input.
    for axis, column in enumerate(ordered):  # Reuse the existing sorted order for strict monotonicity.
        image_by_value = {row[axis]: image[axis] for row, image in zip(rows, images, strict=True)}  # Map numerically equal raw representations to the same coordinate.
        for left, right in zip(column, column[1:]):  # Compare adjacent order statistics only.
            if left < right:  # Skip equal values and natural multiplicities.
                _require(image_by_value[left] < image_by_value[right], "PGE-E10")  # Refuse collapse or order reversal.
    return tuple(images)  # Freeze the transformed projection.


def prepare_pilot_geometry(  # Expose one public admission and fitting entry point.
    prepared: PreparedPilotInput,  # Require the native artificial input context.
    *,  # Require explicit names for all authorization arguments.
    operation: str,  # Check the requested action before any R access.
    authorization_id: str,  # Require the requested act rather than adopting one by default.
    authority: ArtificialGeometryAuthorization,  # Obtain independent trusted authorization metadata.
) -> PilotGeometryContext:  # Return only a complete context.
    """Authorize and prepare one frozen geometry using only the restricted artificial R."""  # Grant no authority to generate or evaluate.
    _authorize(prepared, operation, authorization_id, authority)  # Refuse unauthorized context before any content is captured.
    return _prepare_authorized_geometry(prepared, authorization_id, authority.reference_partition_sha256)


def _prepare_authorized_geometry(prepared: PreparedPilotInput, authorization_id: str, reference_hash: str) -> PilotGeometryContext:
    """Fit the already authorized reference with the shared numerical implementation."""

    rows = _capture_reference(prepared, reference_hash)  # Reconcile all local evidence before numerical preparation.
    transform, ordered = _fit_reference(rows)  # Fit once on the restricted projection only.
    raw, robust = _domains(rows, transform)  # Freeze both domains from R and the strict parameters.
    images = _audit_reference(rows, transform, ordered, raw, robust)  # Require invertibility, domain coherence, and preserved order.
    geometry_hash = _digest((  # Use the historical typed encoding with a distinct geometry version tag.
        CONTRACT_VERSION, reference_hash, _SPEC.name, _SPEC.version, _GENES, QUANTILE_CONVENTION,  # Bind the reference, order, version, and arithmetic.
        transform.centers, transform.widths, raw.lower, raw.upper, robust.lower, robust.upper,  # Bind the actual parameters and both domains.
    ))  # Exclude transient execution and runtime state.
    return PilotGeometryContext(  # Publish only after the full set of guards completes.
        CONTRACT_VERSION, QUANTILE_CONVENTION, prepared.protocol_id, prepared.source_id, authorization_id,  # Preserve local and authorization traceability.
        reference_hash, geometry_hash, _GENES, rows, images, prepared.projection_evidence.localizers,  # Keep the two aligned projections.
        transform, raw, robust, prepared.selection_evidence, prepared.projection_evidence, prepared.global_limitations,  # Retain frozen parameters and reconciled evidence.
    )  # Preserve the complete snapshot for subsequent authorized consumers.
