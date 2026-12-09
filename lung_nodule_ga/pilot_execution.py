"""Compose the existing artificial pilot behind an explicit local execution act."""

from dataclasses import dataclass  # Declare the trusted executor scope separately from the three native acts.
from datetime import datetime, timezone  # Record the observed start and the environment clock.
from hashlib import sha256  # Identify actual code bytes and published contracts.
from importlib.metadata import PackageNotFoundError, version  # Record installed distribution versions without resolving or installing.
from pathlib import Path  # Require a local custody location explicitly.
from platform import python_implementation, python_version, system  # Record runtime data without host identifiers.
import re  # Validate the declared commit before it is recorded.
import sys  # Identify virtual environment isolation without storing the executable path.
from time import perf_counter  # Separate stage durations.

from . import pilot_budget, pilot_evaluation, pilot_generation, pilot_geometry, pilot_input, pilot_plan  # Compose the existing operations.
from . import pilot_persistence as custody  # Keep persistence and metric audit independent of the executor.
from .pilot_observation import FitObservation, FlowObservation, reconcile_observations
from .split import GROUP_BY  # Preserve grouped reference and validation evidence.

OPERATION = "execute_artificial_pilot"  # Keep this act separate from source, geometry and generation permissions.
_REPO = Path(__file__).resolve().parents[1]  # Resolve only the trusted implementation checkout.
_CODE = (
    "artificial.py", "artificial_baselines.py", "artificial_fidelity.py", "artificial_niches.py",
    "artificial_pairing.py", "demo_selection.py", "evolution.py", "geo_evaluation.py", "geo_integration.py",
    "integrated_persistence.py", "integrated_validation.py", "integration.py", "pilot_budget.py", "pilot_evaluation.py",
    "pilot_execution.py", "pilot_generation.py", "pilot_geometry.py", "pilot_input.py", "pilot_observation.py",
    "pilot_persistence.py", "pilot_plan.py", "pilot_protected.py", "split.py",
)  # Fingerprint the implemented pipeline and reused numerical and evidence boundaries.


class PilotExecutionError(ValueError):
    """Refuse a missing, inconsistent or out-of-scope execution act."""


@dataclass(frozen=True, slots=True, repr=False)
class ArtificialExecutionAuthorization:
    """Bind a recognized executor act to one artificial source and one local destination."""

    authorization_id: str
    operation: str
    origin: str
    protocol_id: str
    source_id: str
    fixture_id: str
    source_commit: str
    archive_root: Path
    run_name: str


def _authorize(act, request, preparation, geometry, generation) -> None:
    if (type(act) is not ArtificialExecutionAuthorization
            or type(request) is not pilot_input.PreparationRequest
            or type(preparation) is not pilot_input.ArtificialPreparationAuthority
            or type(geometry) is not pilot_geometry.ArtificialGeometryAuthorization
            or type(generation) is not pilot_generation.ArtificialGenerationAuthorization):
        raise PilotExecutionError("EXEC-AUTHORITY")
    if (act.origin, request.origin, geometry.origin, generation.origin) != ("artificial",) * 4:
        raise PilotExecutionError("EXEC-ORIGIN")  # Fail before touching the destination or resolving a source.
    if (act.operation != OPERATION or request.operation != "prepare_pilot_input"
            or geometry.operation != pilot_geometry.PREPARE_GEOMETRY or generation.operation != pilot_generation.GENERATE_PILOT
            or request.roles != ("train", "validation")
            or (act.protocol_id, request.protocol_id, geometry.protocol_id, generation.protocol_id) != (pilot_input.ARTIFICIAL_PROTOCOL_ID,) * 4
            or (request.source_id, geometry.source_id, generation.source_id) != (act.source_id,) * 3):
        raise PilotExecutionError("EXEC-SCOPE")
    ids = (act.authorization_id, request.authorization_id, geometry.authorization_id, generation.authorization_id)
    if (not all(type(s) is str and bool(s) for s in (*ids, act.fixture_id, act.source_id))
            or len(set(ids)) != 4 or not isinstance(act.archive_root, Path)
            or type(act.run_name) is not str or custody.NAME.fullmatch(act.run_name) is None
            or type(act.source_commit) is not str or re.fullmatch(r"[0-9a-f]{40}", act.source_commit) is None):
        raise PilotExecutionError("EXEC-IDENTITY")


def _metadata() -> tuple[dict, dict]:
    paths = [f"lung_nodule_ga/{name}" for name in _CODE]
    paths.extend(("pyproject.toml", "uv.lock", ".python-version", "docs/dados/schema.json", "docs/dados/representacao_candidata.json"))
    code = {name: sha256((_REPO / name).read_bytes()).hexdigest() for name in paths}  # Read only explicit source and contract files.
    versions = {}
    for name in ("pytest", "pandas", "numpy", "matplotlib", "nbformat", "nbclient", "ipykernel", "jupyter_client"):
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = None  # Distinguish missing dependencies from unmeasured values.
    environment = dict(platform=system(), python=python_version(), implementation=python_implementation(),
                       venv_isolated=sys.prefix != sys.base_prefix, distributions=versions)
    return code, environment


def _positions(view) -> list:
    return [(row["source_record_number"], row["annotation_index"], row[GROUP_BY],
             tuple(row[gene] for gene in pilot_plan.GENES)) for row in view.records]  # Preserve only authorized positions and R-GEO attributes.


def _generation(result) -> dict:
    return dict(
        observations=result.observations, shared_fits=result.shared_fits, binding_direct_transforms=result.binding_direct_transforms,
        flows=[dict(observation=f.observation, proposals=f.proposals, states=f.states,
                    final_ids=None if f.final is None else tuple(p.id for p in f.final), operations=f.operations,
                    failure=f.failure, parent_rankings=f.parent_rankings) for f in result.flows],
    )  # Store each proposal once, with complete final populations linked by ID.


def _restore_generation(document: dict, agenda, budget):
    """Restore typed observations and trace objects from already verified generation bytes."""

    identity = budget.identity
    fits = []
    for item in document["shared_fits"]:
        observation = FitObservation(**dict(item["observation"], identity=identity))
        fits.append(pilot_generation.FitResult(
            **{name: custody._typed_payload(value) for name, value in item.items() if name != "observation"},
            observation=observation,
        ))
    flows = []
    for item in document["flows"]:
        stored = item["observation"]
        observation = FlowObservation(**dict(stored, identity=identity, key=pilot_plan.FlowKey(**stored["key"]),
                                             work=pilot_budget.WorkCounts(**stored["work"])))
        proposals = tuple(pilot_generation.ProposalTrace(**{name: custody._typed_payload(value) for name, value in p.items()})
                          for p in item["proposals"])
        final = None if item["final_ids"] is None else tuple(proposals[i] for i in item["final_ids"])
        rankings = tuple((generation, tuple((i, front, float("inf") if crowding == {"$float": "+inf"} else crowding)
                                           for i, front, crowding in ranks)) for generation, ranks in item["parent_rankings"])
        flows.append(pilot_generation.FlowResult(observation, proposals, custody._typed_payload(item["states"]), final,
                                                 custody._typed_payload(item["operations"]), item["failure"], rankings))
    observations = reconcile_observations(agenda, tuple(f.observation for f in flows), tuple(f.observation for f in fits))
    result = pilot_generation.PilotGenerationResult(observations, tuple(flows), tuple(fits), document["binding_direct_transforms"])
    custody._require(custody._bytes(document) == custody._bytes(custody.jsonable(_generation(result))),
                     "ARCHIVE-GENERATION-RESTORE")
    return result


def execute_pilot(request, *, preparation_authority, geometry_authority, generation_authority, execution_authority) -> dict:
    """Run the authorized artificial agenda once, retain partial evidence, and return the terminal receipt."""

    act = execution_authority
    _authorize(act, request, preparation_authority, geometry_authority, generation_authority)
    directory = act.archive_root / act.run_name
    public_act = {name: getattr(act, name) for name in ("authorization_id", "operation", "origin", "protocol_id", "source_id", "fixture_id", "source_commit", "run_name")}
    acts = dict(preparation=request, geometry=geometry_authority, generation=generation_authority)

    def prepare():
        prepared = pilot_input.prepare_pilot_input(request, authority=preparation_authority)
        original = preparation_authority.authorizations[request.authorization_id]
        return prepared, _preparation_record(original)

    def fit(prepared):
        return pilot_geometry.prepare_pilot_geometry(prepared, operation=geometry_authority.operation,
                                                       authorization_id=geometry_authority.authorization_id, authority=geometry_authority)

    def generate(prepared, geometry, agenda, budget):
        return pilot_generation.generate_pilot(prepared, geometry, agenda, budget, authorization_id=generation_authority.authorization_id,
                                               authority=generation_authority)

    return _run_authorized(directory, act.archive_root, public_act, acts, custody._ARTIFICIAL,
                           prepare=prepare, fit=fit, generate=generate, evaluate=pilot_evaluation.evaluate_pilot)


def _preparation_record(act) -> dict:
    record = {name: getattr(act, name) for name in ("authorization_id", "issuer_id", "status", "allowed_operation",
              "allowed_origin", "allowed_source_id", "allowed_roles", "allowed_configuration")}
    return dict(record, valid_from=act.valid_from.isoformat(), valid_until=act.valid_until.isoformat())


def _run_authorized(directory, root, public_act, acts, profile, *, prepare, fit, generate, evaluate, protection=None, metadata=None):
    """Share sequencing and evidence capture after the entry point admits the operation."""

    started = dict(version=profile.version, state="STARTED", utc=datetime.now(timezone.utc).isoformat(), act=public_act)
    custody._reserve_archive(directory, root, started, profile)
    times = {}
    documents: dict = {}
    stage, failure = "environment", None
    at = perf_counter()
    try:
        code, environment = _metadata() if metadata is None else metadata
        execution = dict(act=public_act, code=code, environment=environment, durations_seconds=times,
                         acts=acts,
                         evaluation_policy=dict(version=pilot_evaluation.VERSION, roles=pilot_evaluation.ROLE_NAMES,
                                                allocation=pilot_evaluation.ROLE_POLICY,
                                                positive_control_diameter_robust_offset=8, ce_seeds=pilot_evaluation.CE_SEEDS,
                                                ranking_scope="observed-parent-tournament-keys"),
                         verification=dict(relative_tolerance=custody.REL_TOL, absolute_tolerance=custody.ABS_TOL))
        documents["execution.json"] = execution
        if protection is not None:
            execution["protection"] = protection
        times[stage] = perf_counter() - at

        stage, at = "preparation", perf_counter()
        prepared, execution["preparation_authorization"] = prepare()  # The profile-specific boundary owns any data retrieval.
        execution["selection"] = prepared.selection_evidence
        execution["projection"] = prepared.projection_evidence
        execution["segregation"] = prepared.segregation_evidence
        reference, validation = prepared.reference_receipt, prepared.validation_receipt
        execution["receipts"] = dict(parent=prepared.parent_receipt, reference=reference, validation=validation)
        records = documents["reference.json"] = dict(reference_sha256=reference.partition_sha256, validation_sha256=validation.partition_sha256,
                                                     records=_positions(prepared.reference), validation=_positions(prepared.validation), raw=prepared.projection)
        times[stage] = perf_counter() - at

        stage, at = "geometry", perf_counter()
        geometry = fit(prepared)
        records["robust"] = geometry.reference_robust
        execution["geometry"] = dict(geometry_sha256=geometry.geometry_sha256, reference_partition_sha256=geometry.reference_partition_sha256,
                                     quantile_convention=geometry.quantile_convention, genes=geometry.genes, raw_domain=geometry.raw_domain,
                                     robust_domain=geometry.robust_domain, transform=dict(centers=geometry.transform.centers, widths=geometry.transform.widths))
        times[stage] = perf_counter() - at

        stage, at = "planning", perf_counter()
        binding = pilot_plan.GeometryBinding(geometry.contract_version, geometry.protocol_id, profile.origin, geometry.source_id,
                                             geometry.reference_partition_sha256, geometry.geometry_sha256, geometry.genes, len(geometry.reference_raw))
        agenda = pilot_plan.build_pilot_agenda(pilot_plan.PilotConfiguration(), binding)
        budget = pilot_budget.build_pilot_budget(agenda)
        execution["agenda"], execution["budget"] = agenda, budget  # Capture the unmodified scientific ceilings and actual scope.
        times[stage] = perf_counter() - at

        stage, at = "generation", perf_counter()
        generated = generate(prepared, geometry, agenda, budget)
        documents["generation.json"] = _generation(generated)
        times[stage] = perf_counter() - at
        states = {f.observation.status for f in generated.flows} | {f.observation.status for f in generated.shared_fits}
        if "interrupted" in states:
            failure = dict(stage=stage, code="EXEC-GENERATION-INTERRUPTED")  # Seal the observed prefix on interruption.
        else:
            stage, at = "evaluation", perf_counter()
            evaluation = evaluate(prepared, geometry, agenda, generated)
            documents["evaluation.json"] = evaluation
            times[stage] = perf_counter() - at
            if states != {"completed"} or any(item.status != "evaluated" for item in evaluation.conditions):
                failure = dict(stage=stage, code="EXEC-INCOMPLETE")  # Keep all observed failures and unavailable conditions.
    except KeyboardInterrupt:
        times[stage] = perf_counter() - at
        failure = dict(stage=stage, code="EXEC-INTERRUPTED")
    except Exception as error:  # Record a bounded diagnostic and retain every document already captured.
        times[stage] = perf_counter() - at
        known = (pilot_input.PilotPreparationError, pilot_geometry.PilotGeometryError, pilot_generation.PilotGenerationError)
        code = error.code if type(error) in known else "EXEC-STAGE-FAILED"
        if type(error) in (pilot_evaluation.PilotEvaluationError, PilotExecutionError):
            code = str(error)  # Both boundaries issue fixed internal codes.
        failure = dict(stage=stage, code=code)
    return custody._seal_archive(directory, root, documents, failure, profile)
