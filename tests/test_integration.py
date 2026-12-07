"""Testes de T3.2 com fixtures inteiramente inventadas, sem execução dos motores."""  # Delimita engenharia artificial.

import copy  # Verifica independência dos objetos.
import csv  # Escreve apenas fixture temporária.
import json  # Lê exclusivamente documentação.
from dataclasses import FrozenInstanceError, replace  # Simula alterações.
from pathlib import Path  # Localiza contratos.

import pytest  # Organiza casos parametrizados.

from lung_nodule_ga import integration as adapter  # Exercita interface pública.
from lung_nodule_ga.curation import curate_records  # Prepara cadeia artificial.
from lung_nodule_ga.expansion import expand_records  # Expande listas fictícias.
from lung_nodule_ga.loader import Diagnostic, load_records  # Preserva diagnósticos.
from lung_nodule_ga.provenance import read_schema  # Lê schema versionado.
from lung_nodule_ga.split import SplitConfig, prepare_partition, split_records  # Emite recibo fora do adaptador.

DOCS = Path(__file__).resolve().parents[1] / "docs" / "dados"  # Restringe leitura aos contratos.
FIELDS = tuple(f"Nodule {name}" for name in ("Diameter", "Surface Area", "Volume", "Subtlety", "Sphericity", "Margin", "Lobulation", "Spiculation", "Texture", "Internal Structure", "Calcification"))  # Fixa ordem esperada independentemente do código.
CONFIG = SplitConfig(712, (2, 1, 1))  # Cotas puramente inventadas.


@pytest.fixture  # Fornece contrato novo por caso.
def contracts():  # Não consulta CSV real.
    return read_schema(DOCS / "schema.json"), json.loads((DOCS / "representacao_candidata.json").read_text(encoding="utf-8"))  # Lê somente documentação.


def _chain(tmp_path, schema, *, name="fixture", change=None, metadata=False):  # Constrói cadeia de teste própria.
    path = tmp_path / f"{name}.csv"  # Escreve arquivo temporário fictício.
    records = []  # Acumula registros inventados.
    for source in range(1, 10):  # Cria oito pacientes e um registro adicional.
        patient = f"FAKE-P{min(source, 8)}"  # Mantém agrupamento repetido.
        row = dict(zip(schema["identifiers"], (patient, "FAKE-ALT-STUDY" if metadata else "FAKE-STUDY", "FAKE-ALT-SERIES" if metadata else "FAKE-SERIES", "FAKE-ALT-NODULE" if metadata else "FAKE-NODULE"), strict=True))  # Identidades fictícias.
        for field, spec in schema["annotation_fields"].items():  # Gera listas simultâneas.
            if field == FIELDS[0]:  # Define IQR zero não constante.
                values = [10, 10, 10, 10, 18]  # Mantém medidas fora de [-4,4].
            elif field == FIELDS[1]:  # Define constante.
                values = [40] * 5  # Testa fallback.
            elif field == FIELDS[2]:  # Define IQR conhecido.
                values = [20, 20, 24, 24, 28]  # Preserva duplicatas.
            elif spec["type"] == "vector3":  # Cria centroide fictício.
                values = [[700, 800, 900] if metadata else [1, 2, 3] for _ in range(5)]  # Campo excluído.
            elif field == "Nodule Malignancy":  # Mantém suspeita fora dos genes.
                values = [5 if metadata else 1] * 5  # Muda somente metadado.
            else:  # Cria categorias documentais válidas.
                values = [1, 1, 2, 2, 3]  # Mantém códigos inteiros e duplicatas.
            if change is not None and (source, field) == change[:2]:  # Altera uma posição artificial.
                values[0] = change[2]  # Não altera cardinalidade.
            row[field] = repr(values)  # Serializa lista.
        records.append(row)  # Mantém ordem original.
    with path.open("w", encoding="utf-8", newline="") as stream:  # Escreve somente arquivo temporário.
        writer = csv.DictWriter(stream, fieldnames=[*schema["identifiers"], *schema["annotation_fields"]], lineterminator="\n")  # Respeita contrato.
        writer.writeheader()  # Grava nomes.
        writer.writerows(records)  # Grava fixture.
    curated = curate_records(expand_records(load_records(path, schema), schema), schema)  # Executa Fundação artificial.
    result = split_records(curated, schema, CONFIG)  # Segrega grupos fictícios.
    view, receipt = prepare_partition(curated, result, schema, "train")  # Emite vínculo de treino.
    return curated, result, view, receipt  # Disponibiliza harness.


@pytest.fixture  # Prepara cadeia independente.
def prepared(tmp_path, contracts):  # Usa contratos versionados.
    return _chain(tmp_path, contracts[0])  # Não usa dados reais.


def _reference(prepared, contracts, recorte="R-MIX"):  # Simplifica chamada válida.
    return adapter.prepare_reference(prepared[2], prepared[3], *contracts, recorte)  # Recebe somente seleção.


def _reject(call, code):  # Confere erro controlado.
    with pytest.raises(adapter.IntegrationError) as caught:  # Requer rejeição.
        call()  # Executa caso.
    assert caught.value.code == code  # Verifica código.
    assert "FAKE" not in str(caught.value) and "SECRET" not in str(caught.value)  # Evita exposição.
    assert caught.value.__cause__ is None  # Não propaga erro externo.
    return caught.value  # Permite inspeção de mensagem.


@pytest.mark.parametrize("recorte,fields", [("R-GEO", FIELDS[:3]), ("R-SEM", FIELDS[3:]), ("R-MIX", FIELDS)])  # TI03–05, TI11.
def test_projection(prepared, contracts, recorte, fields):  # Verifica ordem, valores e consumidor mínimo.
    reference, evidence = _reference(prepared, contracts, recorte)  # Projeta treino.
    view, receipt = prepared[2:]  # Recupera evidência de origem.
    assert tuple(g.name for g in reference.spec.genes) == fields  # Fixa ordem explícita.
    expected = tuple(tuple(row[field] for field in fields) for row in view.records)  # Projeção independente.
    assert reference.inspection_rows == expected == reference.generator_rows()  # Mantém população inteira.
    assert reference.ready_for_artificial_use and len(expected) == receipt.sample_count  # Confere cardinalidade.
    assert len(set(expected)) < len(expected)  # Não deduplica.
    assert evidence.localizers == tuple((r["source_record_number"], r["annotation_index"]) for r in view.records)  # Não renumera.
    assert evidence.partition_sha256 == receipt.partition_sha256 and evidence.manifest_sha256 == receipt.manifest_sha256  # Vincula origem.
    assert evidence.snapshot_sha256 == receipt.snapshot_sha256 and evidence.schema_sha256 == receipt.schema_sha256  # Vincula contratos.
    assert evidence.diagnostics == receipt.diagnostics and dict(evidence.warning_counts) == receipt.warning_counts  # Preserva avisos.
    assert evidence.global_limitations == receipt.global_limitations  # Preserva lacunas.
    assert not any((evidence.semantic_alignment_confirmed, evidence.geometry_units_confirmed, evidence.independent_observations_assumed, evidence.access_control_enforced, evidence.real_data_authorized))  # Não promove flags.
    assert all(type(row[i]) is int for row in expected for i, gene in enumerate(reference.spec.genes) if gene.nature != "continuous")  # Não converte categorias.
    assert all(type(row) is tuple for row in expected) and not hasattr(reference, "localizers")  # Mantém evidência separada.
    assert all(len(row) == len(reference.spec.genes) for row in reference.generator_rows())  # Simula consumidor mínimo, sem evolução.


@pytest.mark.parametrize("recorte", ["R-GEO", "R-SEM", "R-MIX"])  # TI03, TI07, TI08.
def test_transform(prepared, contracts, recorte):  # Confere ajuste conhecido.
    ref, _ = _reference(prepared, contracts, recorte)  # Projeta seleção.
    scale = adapter.fit_transform(ref)  # Ajusta só treino.
    if recorte == "R-SEM":  # Não há genes contínuos.
        assert scale.positions == scale.centers == scale.widths == scale.zero_iqr == ()  # Identidade explícita.
    else:  # Verifica quantis artificiais.
        assert scale.positions == (0, 1, 2) and scale.centers == (10.0, 40.0, 24.0)  # Medianas conhecidas.
        assert scale.widths == (1.0, 1.0, 4.0) and scale.zero_iqr == (True, True, False)  # Diferencia degeneração.
    for row in ref.generator_rows():  # Percorre população completa.
        encoded = scale.transform(row)  # Aplica ajuste congelado.
        assert scale.inverse(encoded) == pytest.approx(row, rel=1e-12, abs=1e-12)  # Confere round-trip.
        for i, gene in enumerate(ref.spec.genes):  # Confere discretos.
            if gene.nature != "continuous":  # Exclui transformação nominal e ordinal.
                assert encoded[i] == row[i] and type(encoded[i]) is int  # Preserva tipo.
    if recorte == "R-SEM":  # Verifica identidade exata.
        assert all(scale.transform(row) == row == scale.inverse(row) for row in ref.generator_rows())  # Não ajusta escala.


@pytest.mark.parametrize("field,value", [(FIELDS[9], 5), (FIELDS[10], 7), (FIELDS[3], 0)])  # TI06.
def test_domain_exception(tmp_path, prepared, contracts, field, value):  # Preserva ocorrência e bloqueia consumo.
    source = prepared[2].records[0]["source_record_number"]  # Escolhe treino artificial.
    affected = _chain(tmp_path, contracts[0], name="outside", change=(source, field, value))  # Reemite recibo válido.
    mixed, evidence = _reference(affected, contracts)  # Mantém projeção de inspeção.
    axis = FIELDS.index(field)  # Localiza atributo.
    assert mixed.inspection_rows[0][axis] == value and len(mixed.inspection_rows) == len(affected[2].records)  # Não corrige nem exclui.
    assert evidence.projected_domain_exceptions == ((0, field),) and not mixed.ready_for_artificial_use  # Sinaliza posição.
    _reject(mixed.generator_rows, "INT-E005")  # Bloqueia motor.
    _reject(lambda: adapter.fit_transform(mixed), "INT-E005")  # Bloqueia escala gerativa.
    geo, geo_evidence = _reference(affected, contracts, "R-GEO")  # Campo não projetado.
    assert geo.ready_for_artificial_use and geo_evidence.projected_domain_exceptions == ()  # Não invalida recorte não afetado.
    assert any(d.attribute == field for d in geo_evidence.diagnostics)  # Mantém diagnóstico original.
    sem, _ = _reference(affected, contracts, "R-SEM")  # Inclui atributo afetado.
    assert not sem.ready_for_artificial_use  # Bloqueia representação discreta.


@pytest.mark.parametrize("field,value", [(FIELDS[0], True), (FIELDS[0], float("nan")), (FIELDS[0], float("inf")), (FIELDS[0], "SECRET"), (FIELDS[9], 1.0), (FIELDS[9], True), (FIELDS[9], "1")])  # TI01, TI06.
def test_invalid_structure(prepared, contracts, field, value):  # Rejeita alterações estruturais.
    view, receipt = prepared[2:]  # Obtém seleção válida.
    rows = copy.deepcopy(view.records)  # Não modifica origem.
    rows[0][field] = value  # Adultera somente fixture.
    _reject(lambda: adapter.prepare_reference(replace(view, records=rows), receipt, *contracts, "R-MIX"), "INT-E003")  # Não retorna saída parcial.


@pytest.mark.parametrize("field,value", [("partition_sha256", "a"*64), ("snapshot_sha256", "b"*64), ("schema_sha256", "c"*64), ("manifest_sha256", "d"*64), ("sample_count", 999), ("source_record_count", 999), ("patient_count", 999), ("warning_counts", {}), ("diagnostics", (Diagnostic("ING-W003", 999),)), ("partition", "validation")])  # TI01.
def test_receipt_tamper(prepared, contracts, field, value):  # Rejeita evidência divergente.
    view, receipt = prepared[2:]  # Recupera vínculo.
    _reject(lambda: adapter.prepare_reference(view, replace(receipt, **{field: value}), *contracts, "R-GEO"), "INT-E003")  # Valida integralmente.


def test_order_and_duplicate_localizer(prepared, contracts):  # TI01, TI05.
    view, receipt = prepared[2:]  # Recupera seleção.
    for rows in (list(reversed(view.records)), [view.records[0], *view.records[:-1]]):  # Altera ordem ou repete posição.
        _reject(lambda: adapter.prepare_reference(replace(view, records=rows), receipt, *contracts, "R-GEO"), "INT-E003")  # Detecta divergência.


@pytest.mark.parametrize("partition", ["validation", "holdout", "SECRET"])  # TI02; apenas nomes/objetos fictícios.
def test_early_partition_rejection(prepared, contracts, monkeypatch, partition):  # Bloqueia antes de inspecionar registros.
    view, receipt = prepared[2:]  # Recupera seleção artificial.
    def forbidden(*args, **kwargs):  # Detecta chamada indevida.
        raise AssertionError("Validação não deveria ser chamada.")  # Interrompe teste.
    monkeypatch.setattr(adapter, "validate_partition", forbidden)  # Bloqueia validação da seleção.
    monkeypatch.setattr(adapter, "validate_representation", forbidden)  # Bloqueia leitura do contrato.
    _reject(lambda: adapter.prepare_reference(replace(view, partition=partition, records=None), receipt, *contracts, "R-MIX"), "INT-E001")  # Não toca registros.


def test_valid_nontrain_and_swapped_receipt(prepared, contracts):  # TI01–02; partições exclusivamente inventadas.
    curated, result, train, receipt = prepared  # Mantém origem no harness.
    for partition in ("validation", "holdout"):  # Cria apenas seleção artificial.
        view, other = prepare_partition(curated, result, contracts[0], partition)  # Emite recibo fictício válido.
        _reject(lambda: adapter.prepare_reference(view, other, *contracts, "R-GEO"), "INT-E001")  # Rejeita mesmo com recibo.
        _reject(lambda: adapter.prepare_reference(train, other, *contracts, "R-GEO"), "INT-E003")  # Rejeita troca.


@pytest.mark.parametrize("recorte", [None, True, "R-UNKNOWN", "SECRET"])  # TI03.
def test_unknown_representation(prepared, contracts, recorte):  # Exige recorte explícito.
    _reject(lambda: _reference(prepared, contracts, recorte), "INT-E002")  # Não infere representação.


def test_wrong_input_and_contract(prepared, contracts):  # TI02, TI03.
    curated, result, view, receipt = prepared  # Mantém origem fora do adaptador.
    for wrong in (curated, result, "SECRET", view.records):  # Simula tipos incompatíveis.
        _reject(lambda: adapter.prepare_reference(wrong, receipt, *contracts, "R-GEO"), "INT-E001")  # Rejeita origem integral.
    _reject(lambda: adapter.fit_transform(view), "INT-E001")  # Não ajusta partição diretamente.
    representation = copy.deepcopy(contracts[1])  # Copia declaração.
    representation["real_data_authorized"] = True  # Simula promoção indevida.
    _reject(lambda: adapter.prepare_reference(view, receipt, contracts[0], representation, "R-GEO"), "INT-E002")  # Não aceita autorização alterada.


def test_reordered_contract(prepared, contracts):  # TI03.
    schema, representation = contracts  # Recupera declarações.
    reordered = copy.deepcopy(representation)  # Copia configuração.
    reordered["candidate_attributes"] = dict(reversed(tuple(representation["candidate_attributes"].items())))  # Reordena chaves.
    assert _reference(prepared, (schema, reordered))[0] == _reference(prepared, contracts)[0]  # Preserva ordem explícita.


@pytest.mark.parametrize("partition", ["validation", "holdout"])  # TI09; somente dados externos fictícios.
def test_external_invariance(tmp_path, prepared, contracts, partition):  # Verifica independência informacional.
    result = prepared[1]  # Recupera manifesto artificial.
    source = next(s for s, p in result.manifest.assignments.items() if p == partition)  # Escolhe registro fictício externo.
    changed = _chain(tmp_path, contracts[0], name="external", change=(source, FIELDS[0], 987654))  # Altera somente partição não usada.
    assert changed[1].manifest.assignments == result.manifest.assignments  # Mantém atribuição.
    ref, evidence = _reference(prepared, contracts)  # Projeta treino original.
    ref2, evidence2 = _reference(changed, contracts)  # Projeta treino correspondente.
    assert ref == ref2 and adapter.fit_transform(ref) == adapter.fit_transform(ref2)  # Não usa dados externos.
    assert evidence.partition_sha256 == evidence2.partition_sha256 and evidence.snapshot_sha256 != evidence2.snapshot_sha256  # Distingue vínculo local e global.
    assert evidence.manifest_sha256 != evidence2.manifest_sha256  # Vincula snapshot alterado.


def test_metadata_invariance(tmp_path, prepared, contracts):  # TI04, TI07.
    changed = _chain(tmp_path, contracts[0], name="metadata", metadata=True)  # Altera IDs não agrupadores, centroide e malignidade.
    ref, evidence = _reference(prepared, contracts)  # Projeta entrada inicial.
    other, other_evidence = _reference(changed, contracts)  # Projeta entrada alterada.
    assert ref == other and adapter.fit_transform(ref) == adapter.fit_transform(other)  # Genes e parâmetros não mudam.
    assert evidence.partition_sha256 != other_evidence.partition_sha256  # Vínculo preserva diferença.


def test_no_integral_or_io_calls(prepared, contracts, monkeypatch):  # TI02, TI08.
    def forbidden(*args, **kwargs):  # Simula origem indisponível.
        raise AssertionError("Operação proibida.")  # Detecta acesso.
    with monkeypatch.context() as patch:  # Limita interceptação ao adaptador.
        for target in ("lung_nodule_ga.split.validate_split", "lung_nodule_ga.split.select_partition", "lung_nodule_ga.split.prepare_partition", "lung_nodule_ga.loader.load_records", "lung_nodule_ga.eda.describe_records", "builtins.open", "pathlib.Path.open"):  # Bloqueia rotas integrais e arquivos.
            patch.setattr(target, forbidden)  # Não acessa origem.
        reference, _ = _reference(prepared, contracts)  # Deve aceitar seleção independente.
        assert adapter.fit_transform(reference).positions == (0, 1, 2)  # Ajusta sem I/O.


def test_immutability_and_repr(prepared, contracts, capsys):  # TI05, TI10.
    view, receipt = prepared[2:]  # Recupera seleção.
    before = copy.deepcopy(view.records)  # Guarda estado inicial.
    ref, evidence = _reference(prepared, contracts)  # Projeta seleção.
    scale = adapter.fit_transform(ref)  # Ajusta escala.
    assert view.records == before  # Não altera origem.
    rows, localizers, warnings = ref.inspection_rows, evidence.localizers, evidence.warning_counts  # Guarda saída.
    view.records[0][FIELDS[0]] = 999999  # Altera entrada posteriormente.
    receipt.warning_counts.clear()  # Simula mutação de dicionário original.
    assert ref.inspection_rows == rows and ref.inspection_rows[0][0] == before[0][FIELDS[0]]  # Não cria alias.
    assert evidence.localizers == localizers and evidence.warning_counts == warnings  # Preserva evidências.
    for obj, attribute in ((ref, "inspection_rows"), (evidence, "localizers"), (scale, "widths")):  # Tenta reatribuição.
        with pytest.raises(FrozenInstanceError):  # Exige congelamento.
            setattr(obj, attribute, ())  # Tenta alterar objeto.
        assert "FAKE" not in repr(obj) and evidence.partition_sha256 not in repr(obj) and "inspection_rows=" not in repr(obj) and "centers=" not in repr(obj)  # Não expõe valores.
    assert capsys.readouterr() == ("", "")  # Sem saída padrão.


@pytest.mark.parametrize("row", [(1, 2), [1, 2, 3], (True, 2, 3), (float("nan"), 2, 3), (float("inf"), 2, 3)])  # TI07.
def test_bad_transform_row(prepared, contracts, row):  # Rejeita forma ou valores.
    scale = adapter.fit_transform(_reference(prepared, contracts, "R-GEO")[0])  # Ajusta escala válida.
    _reject(lambda: scale.transform(row), "INT-E004")  # Não corrige entrada.
    _reject(lambda: scale.inverse(row), "INT-E004")  # Não corrige inversa.


@pytest.mark.parametrize("width", [0.0, -1.0, float("inf"), float("nan"), True])  # TI07.
def test_invalid_transform_parameters(prepared, contracts, width):  # Rejeita parâmetro forjado.
    ref, _ = _reference(prepared, contracts, "R-GEO")  # Projeta treino.
    scale = replace(adapter.fit_transform(ref), widths=(width, 1.0, 4.0))  # Adultera largura.
    _reject(lambda: scale.transform(ref.inspection_rows[0]), "INT-E006")  # Não divide por parâmetro inválido.


def test_numeric_limits(prepared, contracts):  # TI06–08.
    ref, _ = _reference(prepared, contracts, "R-GEO")  # Obtém especificação legítima.
    artificial = adapter.TrainingReference(ref.spec, ((-1e308, 1, 2), (1e308, 1, 2)))  # Magnitudes inventadas.
    assert artificial.ready_for_artificial_use  # Finitude estrutural não impõe limites clínicos.
    # O ajuste pode preservar IQR finito, mas uma inversa extrema deve falhar quando há overflow.
    scale = adapter.fit_transform(ref)  # Ajusta referência ordinária fictícia.
    _reject(lambda: scale.inverse((0, 0, 1e308)), "INT-E006")  # Detecta overflow na inversa.
    wide = adapter.TrainingReference(ref.spec, ((-1.7e308, 1, 2), (-1.7e308, 1, 2), (1.7e308, 1, 2), (1.7e308, 1, 2)))  # IQR excede float.
    _reject(lambda: adapter.fit_transform(wide), "INT-E006")  # Não retorna escala parcial.


def test_forbidden_discrete_transform(prepared, contracts):  # TI06–07.
    ref, _ = _reference(prepared, contracts, "R-MIX")  # Obtém genes tipados.
    scale = adapter.fit_transform(ref)  # Ajusta contínuos.
    row = ref.generator_rows()[0]  # Obtém linha artificial.
    invalid = row[:9] + (5,) + row[10:]  # Inclui categoria desconhecida.
    _reject(lambda: scale.transform(invalid), "INT-E005")  # Não transforma referência bloqueada.
    invalid_type = row[:9] + (1.0,) + row[10:]  # Simula coerção nominal.
    _reject(lambda: scale.transform(invalid_type), "INT-E004")  # Não trata código como real.
