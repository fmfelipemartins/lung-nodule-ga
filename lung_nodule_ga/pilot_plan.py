"""Declare the artificial pilot configuration and schedule without executing it."""  # Keep planning separate from authority and generation.

from dataclasses import dataclass, fields  # Freeze declarations and cover every scientific field in its identity.
from hashlib import sha256  # Provide the hash-to-integer primitive used by the fixed codec.
import json  # Serialize the exact six-field seed payload independently of B8.
from typing import Literal  # Name the semantic generation purposes and supported conversion orders.

from .split import _digest, _is_sha256, _same  # Reuse the repository's typed identity and strict metadata checks.

CONFIGURATION_CONTRACT = "ENT-06.4.2-B"  # Name the accepted scientific planning contract.
CONTRACT_REVISION = "0.3"  # Bind the configuration to the ratified addendum.
PLAN_VERSION = "pilot-plan-v0.2-candidate"  # Version the seeded implementation separately from the contract.
GEOMETRY_VERSION = "pilot-geometry-v0.1-candidate"  # Bind only the audited historical geometry declaration.
ARTIFICIAL_INPUT_PROTOCOL = "lung-nodule-ga-pilot-input-artificial-v0.2"  # Preserve the historical input protocol, without making it a seed namespace.
PROTECTED_INPUT_PROTOCOL = "lung-nodule-ga-pilot-input-protected-v1"  # Identify protected declarations independently of seed derivation.
SHA256_PREFIX_PRIMITIVE = "sha256-prefix-to-uint-v1"  # Distinguish the generic primitive from the contracted codec.
_CONFIG_DIGEST_DOMAIN = "lung-nodule-ga:pilot-configuration:v0.1"  # Separate the scientific digest from other B8 digests.
_DECLARATION_DIGEST_DOMAIN = "lung-nodule-ga:pilot-flow-declarations:v0.1"  # Identify ordered declarations without encoding seeds.
_FIT_DIGEST_DOMAIN = "lung-nodule-ga:pilot-shared-fit-plan:v0.1"  # Identify a fit plan separately from actual fitted parameters.
_SEEDED_AGENDA_DIGEST_DOMAIN = "lung-nodule-ga:pilot-seeded-agenda:v1"  # Bind the codec and seeded flows under a separate domain.
GENES = ("Nodule Diameter", "Nodule Surface Area", "Nodule Volume")  # Bind the approved R-GEO axes and their order.
Purpose = Literal["discriminator-fit", "discriminator-test"]  # Restrict the codec to its ratified purpose literals.
_METHODS = ("M01", "M02", "M03", "M04", "M05")  # Share the closed method universe across configuration and derivation.
_MAIN_SEEDS = (101, 203, 307, 409, 503)  # Share the five design labels and their declared order.
_PURPOSES: tuple[Purpose, ...] = ("discriminator-fit", "discriminator-test")  # Preserve the ratified declaration order.
ByteOrder = Literal["big", "little"]  # Make the policy argument of the SHA-256 utility explicit.
_UINT64_MAX = 2**64 - 1  # Preserve the full unsigned 64-bit range, including zero.
_SEED_PROTOCOL = "lung-nodule-ga-pilot"  # Separate the seed protocol from the artificial input envelope.
_SEED_VERSION = "v1"  # Fix the seed wire version for every flow.
_SEED_NAMESPACE = "generation"  # Keep the codec exclusive to the main generation flows.
_SEED_ENSURE_ASCII = True  # Make JSON escaping independent of any ambient settings.
_SEED_SEPARATORS = (",", ":")  # Keep the array compact with no inserted spaces.
_SEED_ALLOW_NAN = False  # Fix strict JSON number serialization.
_SEED_ENCODING = "ascii"  # Encode the JSON text without a BOM.
_SEED_PREFIX_BYTES = 8  # Use exactly the first 64 bits of SHA-256.
_SEED_BYTEORDER: ByteOrder = "big"  # Give the SHA-256 prefix its ratified byte order.
_SEED_CODEC_DESCRIPTOR = (  # Bind the exact 17 ordered pairs into the seeded agenda identity.
    ("codec_id", "lung-nodule-ga-pilot:seed:generation:v1"),  # Identify this complete codec.
    ("protocol", _SEED_PROTOCOL),  # Match the first wire field.
    ("version", _SEED_VERSION),  # Match the second wire field.
    ("namespace", _SEED_NAMESPACE),  # Match the third wire field.
    ("field_order", ("protocol", "version", "namespace", "main_seed", "method", "purpose")),  # Describe the array order.
    ("serialization", "json-array"),  # Identify the representation separately from B8.
    ("ensure_ascii", _SEED_ENSURE_ASCII),  # Bind JSON escaping.
    ("separators", _SEED_SEPARATORS),  # Bind the exact compact separators.
    ("allow_nan", _SEED_ALLOW_NAN),  # Bind strict JSON number handling.
    ("encoding", _SEED_ENCODING),  # Bind the final byte encoding.
    ("trailing_newline", False),  # Record the absence of a record terminator.
    ("bom", False),  # Record the absence of an encoding marker.
    ("purposes", _PURPOSES),  # Record both approved literals in order.
    ("hash_algorithm", "sha256"),  # Identify the reused hash primitive.
    ("prefix_bytes", _SEED_PREFIX_BYTES),  # Bind the number of hash bytes retained.
    ("byteorder", _SEED_BYTEORDER),  # Bind interpretation of those bytes.
    ("signed", False),  # Match the unsigned conversion in the primitive.
)  # Keep the codec fixed and free of caller-supplied parameters.

__all__ = (  # Expose declarations and checks without an execution facade.
    "CONFIGURATION_CONTRACT", "CONTRACT_REVISION", "PLAN_VERSION", "GEOMETRY_VERSION",  # Name the identities available for audit.
    "ARTIFICIAL_INPUT_PROTOCOL", "SHA256_PREFIX_PRIMITIVE", "GENES", "Purpose",  # Expose stable local policy tags.
    "PilotPlanError", "PilotConfiguration", "GeometryBinding", "FlowKey",  # Publish typed planning inputs.
    "SharedFitPlan", "PilotFlow", "PilotAgenda",  # Publish immutable declarations.
    "build_pilot_agenda", "validate_pilot_agenda", "validate_seed_proposals", "sha256_prefix_seed", "derive_pilot_seed",  # Expose the contracted derivation alongside planning utilities.
)  # Keep internal encoding rules and validators private.

_MESSAGES = {  # Use fixed public messages without caller-supplied content.
    "PLN-E01": "Configuração científica incompatível.",  # Separate the closed configuration from declared metadata.
    "PLN-E02": "Versão contratual ou geométrica incompatível.",  # Flag version mismatches.
    "PLN-E03": "Protocolo artificial incompatível.",  # Restrict the existing input protocol.
    "PLN-E04": "Origem artificial incompatível.",  # Confine the planning boundary to artificial declarations.
    "PLN-E05": "Identidade ou metadados geométricos incompatíveis.",  # Refuse unusable bindings.
    "PLN-E06": "Semente principal incompatível.",  # Restrict the universe of prescribed main seeds.
    "PLN-E07": "Finalidade gerativa incompatível.",  # Restrict logical purposes to the two approved roles.
    "PLN-E08": "Método incompatível.",  # Refuse methods outside the selected panel.
    "PLN-E09": "Chave lógica duplicada.",  # Distinguish repeated logical keys from numeric collisions.
    "PLN-E10": "Semente ou parâmetros de conversão incompatíveis.",  # Reject malformed values, unsigned 64 violations or invalid primitive arguments.
    "PLN-E11": "Colisão de sementes entre chaves distintas.",  # Refuse a repeated value in either the agenda or the provisional table.
    "PLN-E12": "Agenda incompleta, incompatível ou fora da ordem declarativa.",  # Require every declared combination and limit.
    "PLN-E13": "Dependência declarativa de ajuste incompatível.",  # Reject invalid links to shared future fits.
    "PLN-E14": "Semente efetiva incompatível com a derivação da chave lógica.",  # Diagnose reconciliation separately from collision or type.
}  # Centralize expected failures in the planning layer.


class PilotPlanError(ValueError):  # Expose a specific error code using a fixed message.
    """Report a controlled failure within the declarative planning boundary."""  # Preserve ordinary traceback behavior for unexpected failures.

    def __init__(self, code: str) -> None:  # Check the requested code without converting arbitrary objects.
        self.code = code if type(code) is str and code in _MESSAGES else "PLN-UNKNOWN"  # Normalize only an unknown code to a fixed label.
        message = _MESSAGES.get(self.code, "Código de planejamento desconhecido.")  # Avoid a secondary error or interpolation of the caller's value.
        super().__init__(f"{self.code} {message}")  # Format only the recognized or fixed fallback diagnostic.


@dataclass(frozen=True, slots=True, repr=False)  # Store only immutable approved values in an ordinary validated instance.
class PilotConfiguration:  # Describe the complete set of parameters currently in the planning scope.
    """Identify the scientific pilot policy independently of a geometry or authorization act."""  # Keep the module version separate from scientific policy.

    contract: str = CONFIGURATION_CONTRACT  # Anchor the closed set to the accepted contract.
    revision: str = CONTRACT_REVISION  # Bind the scientific values to the ratified revision.
    representation: str = "R-GEO"  # Use the approved continuous representation.
    genes: tuple[str, ...] = GENES  # Keep the fixed gene order in the digest.
    reference_weight: str = "uniform-per-annotation"  # Weight each retained annotation equally.
    reference_seed: int = 19  # Preserve the independent deterministic selection seed.
    reference_target: int = 512  # Keep the minimum separate from the actual cardinality.
    reference_ceiling: int = 640  # Set the maximum without choosing an actual R size.
    reference_selection: str = "pilot-first-complete-prefix-v0.1"  # Identify the first complete-group prefix rule.
    reference_ordering: str = "demo-patient-prefix-sha256-v0.1"  # Preserve the accepted patient ordering policy.
    reference_scaling: str = "median-and-iqr-on-R"  # Declare one robust scale on the selected R.
    quantile_convention: str = "type-7-binary64-weighted-endpoints"  # Preserve the exact historical interpolation.
    degenerate_scale_policy: str = "reject"  # Block a zero or otherwise invalid IQR.
    emission_domain: str = "empirical-extrema-of-R"  # Use the frozen empirical limits of R.
    methods: tuple[str, ...] = _METHODS  # Preserve the approved panel and order.
    method_semantics: tuple[tuple[str, str], ...] = (  # Bind the method IDs to the approved model families.
        ("M01", "nsga-ii"), ("M02", "joint-empirical-resampling"), ("M03", "independent-empirical-marginals"),  # Describe the evolutionary and empirical alternatives.
        ("M04", "multivariate-gaussian"), ("M05", "diagonal-gmm"),  # Describe the deterministic fit families.
    )  # Keep methods declarative and engine-independent.
    main_seeds: tuple[int, ...] = _MAIN_SEEDS  # Preserve the prescribed ordered design labels.
    purposes: tuple[Purpose, ...] = _PURPOSES  # Preserve the two ratified generation purposes.
    population_size: int = 64  # Require a complete final population for each successful flow.
    generations_after_g0: int = 20  # Count the generations following initialization.
    support_neighbors: int = 5  # Bind the support objective to five nearest neighbors.
    crossover_probability: float = 0.9  # Preserve the crossover probability in binary64.
    mutation_probability: tuple[int, int] = (1, 3)  # Retain the exact rational per-gene probability.
    robust_mutation_sigma: float = 0.15  # Preserve the Gaussian mutation scale in binary64.
    gmm_components: int = 3  # Declare the approved diagonal mixture size.
    parametric_attempt_limit: int = 3200  # Apply this cap only to parametric generation.
    evolutionary_policy: tuple[str, ...] = (  # Version these semantic choices with the scientific configuration.
        "empirical-initialization-with-replacement", "binary-tournament", "pareto-ranking", "crowding",  # Bind initialization and parent selection.
        "arithmetic-crossover-common-coefficient", "independent-gaussian-mutation-per-gene", "elitist-survival",  # Bind variation and survival.
        "one-population-size-of-offspring-proposals-per-generation", "reject-without-clipping",  # Preserve generation cardinality and rejection.
        "no-replacement-for-rejected-offspring", "no-discriminator-in-fitness", "complete-final-population",  # Keep rejection and fitness responsibilities distinct.
        "no-automatic-repair", "no-candidate-fallback",  # Make the ratified emission restrictions explicit.
    )  # Avoid carrying executable operators.
    objectives: tuple[str, ...] = ("minimize-mean-distance-to-k-nearest-R", "minimize-negative-distance-to-nearest-R")  # Keep both objectives in minimization convention.
    fitness_representation: str = "robust-transform-of-admitted-raw"  # Preserve the accepted conditioning of future fitness.
    proposal_evidence: str = "retain-original-robust-proposal-separately"  # Keep the pre-admission proposal auditable.
    evaluation_pairing: str = "one-V1-V4-allocation-per-main-seed-shared-by-all-methods"  # Carry the deliberate reuse without computing the roles.

    def __post_init__(self) -> None:  # Refuse unapproved values at the public construction boundary.
        _validate_configuration(self)  # Compare to the accepted defaults of the concrete class.

    @property  # Calculate identity only when explicitly requested.
    def configuration_sha256(self) -> str:  # Bind all fields without cached identity or mutable state.
        _validate_configuration(self)  # Revalidate even if the instance was reconstructed outside normal construction.
        payload = tuple((field.name, getattr(self, field.name)) for field in fields(PilotConfiguration))  # Encode each field name and value in declaration order.
        return _digest((_CONFIG_DIGEST_DOMAIN, payload))  # Apply the canonical typed B8 encoding under a distinct domain.


@dataclass(frozen=True, slots=True, repr=False)  # Carry only declared metadata rather than a prepared scientific object.
class GeometryBinding:  # Identify the geometry used by the future agenda.
    """Describe the minimum artificial geometry metadata needed for planning."""  # Treat metadata checks as local rather than authentication.

    version: str  # Identify the geometry contract actually used.
    protocol_id: str  # Preserve the input protocol from C1.
    origin: str  # Require the artificial origin as a declaration.
    source_id: str  # Carry the source identity without a resolver.
    reference_partition_sha256: str  # Point to the restricted prepared R.
    geometry_sha256: str  # Point to the existing transformation and domains.
    genes: tuple[str, ...]  # Confirm compatibility of representation order.
    reference_count: int  # Preserve the declared actual size separately from the target and ceiling.


@dataclass(frozen=True, slots=True, repr=False)  # Give each flow an immutable semantic key.
class FlowKey:  # Describe only the variable dimensions of the contracted codec.
    """Identify a generative flow within the fixed generation protocol."""  # Keep protocol, version and namespace outside caller control.

    method: str  # Identify one of the five approved methods.
    main_seed: int  # Identify the shared experimental design group.
    purpose: Purpose  # Identify future discriminative adjustment or test generation.


@dataclass(frozen=True, slots=True, repr=False)  # Identify a declarative dependency independently of any fitted model.
class SharedFitPlan:  # Link a deterministic fit plan to its future sampling flows.
    """Identify one shared parameter fit on the common configuration and geometry."""  # Keep model identity and execution evidence out of the plan.

    method: str  # Distinguish the Gaussian and diagonal mixture fits.
    plan_sha256: str  # Identify the declaration, without introducing a fictitious seed.


@dataclass(frozen=True, slots=True, repr=False)  # Describe one prospective population.
class PilotFlow:  # Bind method-specific limits to a key and common agenda identities.
    """Associate a mandatory effective seed with nominal limits and a logical key."""  # Keep generated state out of the declaration.

    key: FlowKey  # Preserve a logical identity independent of its list position.
    effective_seed: int  # Carry a required unsigned 64-bit seed in a validated agenda.
    output_size: int  # Declare the nominal complete population size.
    generations_after_g0: int | None  # Identify explicit M01 evolution semantics.
    offspring_per_generation: int | None  # Carry the fixed M01 proposal count per generation.
    proposals_per_population: int | None  # Specify exactly 64 proposals for each empirical flow.
    attempt_limit: int | None  # Specify the cap only for parametric sampling.
    shared_fit_sha256: str | None  # Bind parametric flows to one shared fit declaration.


@dataclass(frozen=True, slots=True, repr=False)  # Hold an immutable agenda of declarations without execution credentials.
class PilotAgenda:  # Separate common bindings from the flow-specific fields.
    """Describe the ordered seeded flows under the fixed generation codec."""  # Keep both identities distinct from a reproduction manifest.

    configuration: PilotConfiguration  # Share scientific policy and its identity across all flows.
    geometry: GeometryBinding  # Share provenance, representation, R and geometry identities.
    shared_fits: tuple[SharedFitPlan, ...]  # Hold the two deterministic shared dependencies.
    flows: tuple[PilotFlow, ...]  # Hold the canonical local ordering of all semantic keys.

    @property  # Fingerprint the declaration only when explicitly requested.
    def declarations_sha256(self) -> str:  # Identify the declared content without the effective seed values.
        validate_pilot_agenda(self)  # Verify the entire seeded source while leaving seed values out of this payload.
        fit_payload = tuple((fit.method, fit.plan_sha256) for fit in self.shared_fits)  # Preserve the two independent fit declarations.
        flows = tuple(_flow_payload(flow) for flow in self.flows)  # Preserve the ratified order and all per-flow limits.
        return _digest((_DECLARATION_DIGEST_DOMAIN, PLAN_VERSION, self.configuration.configuration_sha256, _geometry_payload(self.geometry), fit_payload, flows))  # Avoid timestamps, results and authorization.

    @property  # Make integral identity available only for a valid seeded agenda.
    def seeded_agenda_sha256(self) -> str:  # Bind the exact codec and key–seed associations.
        validate_pilot_agenda(self)  # Apply the full precedence and reconciliation before the digest.
        return _digest((  # Encode the seven contracted values in order using B8.
            _SEEDED_AGENDA_DIGEST_DOMAIN, PLAN_VERSION, self.configuration.configuration_sha256,  # Bind the identity domain, implementation and scientific configuration.
            _SEED_CODEC_DESCRIPTOR, _geometry_payload(self.geometry),  # Bind the fixed codec and common geometry.
            tuple((fit.method, fit.plan_sha256) for fit in self.shared_fits),  # Keep the M04 then M05 plan ordering.
            tuple(_seeded_flow_payload(flow) for flow in self.flows),  # Identify every ordered logical key and effective seed with its declaration.
        ))  # Exclude authorization, timestamps and future results.


def _require(condition: bool, code: str) -> None:  # Reject invalid declarations without substituting values.
    if not condition:  # Stop at the first applicable guard.
        raise PilotPlanError(code)  # Avoid formatting the supplied declaration.


def _validate_configuration(configuration: PilotConfiguration) -> None:  # Compare to the approved class declaration.
    _require(type(configuration) is PilotConfiguration, "PLN-E01")  # Refuse lookalikes and subclasses before field access.
    _require(_same((configuration.contract, configuration.revision), (CONFIGURATION_CONTRACT, CONTRACT_REVISION)), "PLN-E02")  # Separate contract mismatch from field mismatch.
    for field in fields(PilotConfiguration):  # Include every declared value whether scalar or nested tuple.
        _require(_same(getattr(configuration, field.name), field.default), "PLN-E01")  # Reject coerced, reordered, nonfinite or otherwise unapproved values.


def _validate_geometry(geometry: GeometryBinding, configuration: PilotConfiguration) -> None:  # Validate only the supplied metadata envelope.
    _require(type(geometry) is GeometryBinding, "PLN-E05")  # Refuse a full context or an arbitrary lookalike.
    _require(_same(geometry.version, GEOMETRY_VERSION), "PLN-E02")  # Bind the supported frozen geometry version.
    protocols = {ARTIFICIAL_INPUT_PROTOCOL: "artificial", PROTECTED_INPUT_PROTOCOL: "real"}
    _require(type(geometry.protocol_id) is str and geometry.protocol_id in protocols, "PLN-E03")  # A declaration confers no access.
    _require(_same(geometry.origin, protocols[geometry.protocol_id]), "PLN-E04")  # Reject crossed provenance declarations.
    _require(type(geometry.source_id) is str and bool(geometry.source_id.strip()), "PLN-E05")  # Require an opaque nonempty source ID without rewriting it.
    _require(_is_sha256(geometry.reference_partition_sha256) and _is_sha256(geometry.geometry_sha256), "PLN-E05")  # Require canonical SHA-256 strings.
    _require(_same(geometry.genes, configuration.genes), "PLN-E05")  # Preserve the approved R-GEO order.
    _require(type(geometry.reference_count) is int and configuration.reference_target <= geometry.reference_count <= configuration.reference_ceiling, "PLN-E05")  # Reconcile the declared count within approved bounds.


def _geometry_payload(geometry: GeometryBinding) -> tuple:  # Name all metadata covered by declarative identities.
    return (  # Keep the ordering explicit and independent of memory identity.
        geometry.version, geometry.protocol_id, geometry.origin, geometry.source_id,  # Bind the declared source scope.
        geometry.reference_partition_sha256, geometry.geometry_sha256, geometry.genes, geometry.reference_count,  # Bind reference, geometry and actual size.
    )  # Transport only the approved metadata.


def _keys(configuration: PilotConfiguration) -> tuple[FlowKey, ...]:  # Materialize the approved semantic product on explicit planning calls.
    return tuple(  # Implement the ratified declaration order independently of seed encoding.
        FlowKey(method, seed, purpose)  # Keep each dimension directly addressable.
        for method in configuration.methods  # Take methods in the approved declaration order.
        for seed in configuration.main_seeds  # Preserve the declared order of main seeds.
        for purpose in configuration.purposes  # Use fit then test for each method and seed.
    )  # Avoid using ordinal positions as keys.


def _validate_key(key: FlowKey) -> None:  # Validate types and dimensions before using a key in a set or serializing it.
    _require(type(key) is FlowKey, "PLN-E12")  # Refuse unsupported envelopes.
    _require(type(key.method) is str and key.method in _METHODS, "PLN-E08")  # Check the same closed universe used by the configuration.
    _require(type(key.main_seed) is int and key.main_seed in _MAIN_SEEDS, "PLN-E06")  # Reject booleans and alternate seeds.
    _require(type(key.purpose) is str and key.purpose in _PURPOSES, "PLN-E07")  # Refuse undeclared purposes and aliases.


def _validate_keys(keys: tuple[FlowKey, ...], expected: tuple[FlowKey, ...]) -> None:  # Reconcile the ordered logical universe before considering seeds.
    for key in keys:  # Validate every key before forming a set.
        _validate_key(key)  # Diagnose incompatible axes before comparing complete combinations.
    _require(len(set(keys)) == len(keys), "PLN-E09")  # Distinguish duplication from a compensated omission.
    _require(keys == expected, "PLN-E12")  # Enforce exact coverage and the ratified order.


def _is_uint64_seed(value: object) -> bool:  # Share the strict domain between derivation, agenda and diagnostics.
    return type(value) is int and 0 <= value <= _UINT64_MAX  # Keep zero valid and reject coercion or truncation.


def _fit_declarations(configuration: PilotConfiguration, geometry: GeometryBinding) -> tuple[SharedFitPlan, ...]:  # Define the pair of geometry-bound future fits.
    binding = (configuration.configuration_sha256, _geometry_payload(geometry))  # Anchor each plan to the common inputs.
    return tuple(SharedFitPlan(method, _digest((_FIT_DIGEST_DOMAIN, PLAN_VERSION, method, binding))) for method in ("M04", "M05"))  # Identify each deterministic fit declaration independently.


def _flow(key: FlowKey, effective_seed: int, configuration: PilotConfiguration, fit_by_method: dict[str, str]) -> PilotFlow:  # Combine a derived seed and nominal limits for an approved key.
    size = configuration.population_size  # Preserve the common nominal output across all methods.
    if key.method == "M01":  # Treat the evolutionary flow separately from sampling calls.
        return PilotFlow(key, effective_seed, size, configuration.generations_after_g0, size, None, None, None)  # Declare exactly N offspring proposals per generation.
    if key.method in ("M02", "M03"):  # Keep the fixed proposals of empirical methods explicit.
        return PilotFlow(key, effective_seed, size, None, None, size, None, None)  # Set exact proposals without a parametric cap or fit.
    return PilotFlow(key, effective_seed, size, None, None, None, configuration.parametric_attempt_limit, fit_by_method[key.method])  # Tie parametric sampling to its shared fit.


def _flow_payload(flow: PilotFlow) -> tuple:  # Keep declaration identity independent of a derived seed or array position.
    return (  # Use typed primitives compatible with B8 canonical hashing.
        (flow.key.method, flow.key.main_seed, flow.key.purpose), flow.output_size,  # Bind the semantic key and declared output.
        flow.generations_after_g0, flow.offspring_per_generation, flow.proposals_per_population,  # Bind evolution and empirical limits.
        flow.attempt_limit, flow.shared_fit_sha256,  # Bind parametric sampling limits and its dependency.
    )  # Keep the declared content separate from future results.


def _seeded_flow_payload(flow: PilotFlow) -> tuple:  # Extend the declaration encoding with the seed at the mandated position.
    key, *limits = _flow_payload(flow)  # Reuse the existing field order for all seven declaration elements.
    return (key, flow.effective_seed, *limits)  # Produce the eight-element tuple required by the seeded identity.


def build_pilot_agenda(configuration: PilotConfiguration, geometry: GeometryBinding) -> PilotAgenda:  # Prepare a seeded agenda on explicit request.
    """Build and reconcile the fifty artificial flows with their effective seeds."""  # Keep execution and authorization outside the product.
    _validate_configuration(configuration)  # Establish the sanctioned fixed design.
    _validate_geometry(geometry, configuration)  # Reconcile metadata without accessing the geometry's payload.
    fits = _fit_declarations(configuration, geometry)  # Specify one future fit per parametric method.
    fit_by_method = {fit.method: fit.plan_sha256 for fit in fits}  # Use a local map only during construction.
    flows = tuple(_flow(key, derive_pilot_seed(key), configuration, fit_by_method) for key in _keys(configuration))  # Associate each key with the fixed derivation.
    agenda = PilotAgenda(configuration, geometry, fits, flows)  # Hold the intermediate declaration until reconciliation.
    validate_pilot_agenda(agenda)  # Refuse a collision or any other contract mismatch before returning.
    return agenda  # Publish only the fully reconciled agenda.


def validate_pilot_agenda(agenda: PilotAgenda) -> None:  # Validate a previously assembled declarative envelope.
    """Reconcile all ordered declarations and their expected key–seed associations."""  # Check collisions before checking individual derivations.
    _require(type(agenda) is PilotAgenda, "PLN-E12")  # Require the native envelope.
    configuration = agenda.configuration  # Use the one common scientific policy.
    _validate_configuration(configuration)  # Reject a forged or different scientific profile.
    _validate_geometry(agenda.geometry, configuration)  # Validate the public geometry metadata.
    expected_keys = _keys(configuration)  # Reconstruct the independent canonical universe from approved values.
    _require(type(agenda.flows) is tuple and len(agenda.flows) == len(expected_keys) == 50, "PLN-E12")  # Check shape and explicit total.
    _require(all(type(flow) is PilotFlow for flow in agenda.flows), "PLN-E12")  # Refuse incompatible envelopes before consuming their attributes.
    _validate_keys(tuple(flow.key for flow in agenda.flows), expected_keys)  # Check all key types and order before numerical validation.
    observed_seeds = tuple(flow.effective_seed for flow in agenda.flows)  # Keep the supplied values aligned to the checked keys.
    _require(all(_is_uint64_seed(seed) for seed in observed_seeds), "PLN-E10")  # Diagnose invalid values before collisions or rederivation.
    _require(len(set(observed_seeds)) == len(observed_seeds), "PLN-E11")  # Detect collisions only among distinct generation keys.
    expected_seeds = tuple(derive_pilot_seed(key) for key in expected_keys)  # Recompute from the approved keys, without using the supplied values.
    _require(observed_seeds == expected_seeds, "PLN-E14")  # Refuse changed or exchanged values even if all are unique.
    expected_fits = _fit_declarations(configuration, agenda.geometry)  # Recompute only two declaration identities.
    _require(_same(agenda.shared_fits, expected_fits), "PLN-E13")  # Reject missing, swapped or incompatible fit declarations.
    fit_by_method = {fit.method: fit.plan_sha256 for fit in expected_fits}  # Verify links against the independent common binding.
    for flow, key, seed in zip(agenda.flows, expected_keys, expected_seeds, strict=True):  # Reconcile limits only after the complete seed check.
        expected = _flow(key, seed, configuration, fit_by_method)  # Rebuild the admissible declaration from the canonical inputs.
        _require(_same(flow.shared_fit_sha256, expected.shared_fit_sha256), "PLN-E13")  # Diagnose links separately from counts.
        _require(_same(flow, expected), "PLN-E12")  # Check strict output, proposal and generation counts and their absence where inapplicable.


def validate_seed_proposals(agenda: PilotAgenda, proposals: tuple[tuple[FlowKey, int], ...]) -> None:  # Check provisional values separately from the contractual derivation.
    """Detect duplicate keys and numeric collisions in a provisional seed table."""  # Yield no effective seed plan or proof of correct derivation.
    validate_pilot_agenda(agenda)  # Establish the full eligible universe before checking a table.
    _require(type(proposals) is tuple and len(proposals) == len(agenda.flows), "PLN-E12")  # Require exactly one proposed entry per flow.
    _require(all(type(item) is tuple and len(item) == 2 for item in proposals), "PLN-E10")  # Refuse malformed entries before unpacking.
    _validate_keys(tuple(key for key, _ in proposals), tuple(flow.key for flow in agenda.flows))  # Check coverage and order independently of seed values.
    proposed_seeds = tuple(seed for _, seed in proposals)  # Treat proposed values as input to the diagnostics only.
    _require(all(_is_uint64_seed(seed) for seed in proposed_seeds), "PLN-E10")  # Check both unsigned 64-bit bounds without coercion.
    _require(len(set(proposed_seeds)) == len(proposed_seeds), "PLN-E11")  # Detect collisions without certifying correct derivation.


def sha256_prefix_seed(payload: bytes, *, prefix_bytes: int, byteorder: ByteOrder) -> int:  # Keep the generic primitive independent of the fixed codec.
    """Interpret a SHA-256 prefix using explicitly supplied primitive arguments."""  # Keep the flexibility of the primitive outside the fixed derive interface.
    _require(type(payload) is bytes, "PLN-E10")  # Require an already serialized byte string without coercion.
    _require(type(prefix_bytes) is int and 1 <= prefix_bytes <= 32, "PLN-E10")  # Bound the prefix by SHA-256's digest width.
    _require(type(byteorder) is str and byteorder in ("big", "little"), "PLN-E10")  # Require an explicit recognized byte order.
    return int.from_bytes(sha256(payload).digest()[:prefix_bytes], byteorder=byteorder, signed=False)  # Use a single hash and no RNG, timing or reseed.


def derive_pilot_seed(key: FlowKey) -> int:  # Apply the ratified generator codec to one validated key.
    """Derive an unsigned 64-bit seed from the fixed six-field ASCII JSON array."""  # Expose no codec parameters or ambient sources of state.
    _validate_key(key)  # Check the shared closed configuration dimensions before serializing.
    payload = [_SEED_PROTOCOL, _SEED_VERSION, _SEED_NAMESPACE, key.main_seed, key.method, key.purpose]  # Fix the exact array field order and keep the integer in JSON decimal form.
    encoded = json.dumps(  # Serialize the array independently of the typed identity codec.
        payload, ensure_ascii=_SEED_ENSURE_ASCII, separators=_SEED_SEPARATORS, allow_nan=_SEED_ALLOW_NAN,  # Fix escaping, spacing and number handling.
    ).encode(_SEED_ENCODING)  # Encode ASCII with no BOM, newline or normalization.
    seed = sha256_prefix_seed(encoded, prefix_bytes=_SEED_PREFIX_BYTES, byteorder=_SEED_BYTEORDER)  # Use the first eight SHA-256 bytes, unsigned big-endian.
    _require(_is_uint64_seed(seed), "PLN-E10")  # Preserve the complete expected numerical domain at the public boundary.
    return seed  # Keep the effective seed independent of position or earlier calls.
