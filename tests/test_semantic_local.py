"""Pré-verificação SEM9 usando apenas CSVs inventados pela fixture."""  # Nunca carrega a origem real.
import json  # Contrato.
from pathlib import Path  # Arquivos temporários.
from dataclasses import replace  # Planos reduzidos.

import pytest  # Testes.
from lung_nodule_ga import semantic_local as local, semantic_pilot as pilot, typed_integration as typed  # Interfaces.
from lung_nodule_ga.provenance import read_schema  # Schema versionado.

PLAN = pilot.SemanticPlan(seeds=(101,),population=8,generations=2,reference_target=32,reference_maximum=36,mixture_iterations=10)  # Piloto reduzido.
BUDGET = typed.TypedBudget()  # Tetos.


@pytest.fixture  # Origem artificial separada.
def fixture_csv(tmp_path):  # Nunca usa arquivo da pesquisa.
    docs = Path(__file__).resolve().parents[1]/"docs/dados"  # Contratos.
    schema = read_schema(docs/"schema.json")  # Schema.
    representation = json.loads((docs/"representacao_candidata.json").read_text(encoding="utf-8"))  # Representação.
    source = tmp_path/"fake.csv"  # Origem inventada.
    pilot._fixture(source,schema,80,PLAN.fixture_seed)  # 320 anotações.
    return source.read_bytes(),schema,representation  # Bytes artificiais.


def test_local_preflight_artificial(fixture_csv):  # Mesmo preparo do piloto local.
    raw,schema,rep = fixture_csv  # Não lê CSV real.
    audit,inputs = local._prepare(raw,schema,rep,PLAN,BUDGET)  # Pré-verificação.
    assert audit["state"]=="READY" and audit["annotations"]==320 and audit["patients"]==80  # Contagens.
    assert audit["domain_checks"]["reference"]["annotations"]==32 and audit["reference_patients"]==8  # R fixa.
    assert audit["patient_overlap"]==0 and not audit["holdout_materialized_for_evaluation"]  # Segregação.
    assert audit["role_sizes"][0]["annotations"]==(8,8,8,8) and audit["role_ceiling"]==11  # Grupos inteiros.
    assert inputs[0].partition=="train" and inputs[2].partition=="validation"  # Não entrega reserva.
    result = pilot.run_semantic_pilot(*inputs,plan=PLAN,budget=BUDGET)  # Reutilização real do executor em dados artificiais.
    assert result["flow_count"]==10 and result["final_individual_count"]==80 and not result["holdout_used"]  # Cinco braços.


def test_local_domain_block(fixture_csv):  # Código inválido preservado e bloqueado.
    import csv  # Manipula somente fixture artificial.
    from io import StringIO  # CSV em memória.
    raw,schema,rep = fixture_csv  # Origem inventada.
    reader = csv.DictReader(StringIO(raw.decode("utf-8")))  # Campos artificiais.
    out = StringIO()  # Cópia alterada.
    writer = csv.DictWriter(out,fieldnames=reader.fieldnames)  # Mesmo cabeçalho.
    writer.writeheader()  # Cabeçalho.
    for row in reader:  # Garante exceção em qualquer seleção.
        row["Nodule Internal Structure"] = "[5, 1, 1, 1]"  # Código 5 fora do domínio.
        writer.writerow(row)  # Preserva cardinalidade.
    audit,inputs = local._prepare(out.getvalue().encode("utf-8"),schema,rep,PLAN,BUDGET)  # Sem geração.
    assert audit["state"]=="BLOCKED" and audit["blocking_reason"]=="SEM-L-DOMAIN" and inputs is None  # Bloqueia.
    assert audit["domain_checks"]["reference"]["invalid_annotations"]==8  # Um por paciente de R.
    assert audit["domain_checks"]["reference"]["invalid_codes_by_gene"]=={"Nodule Internal Structure":{"5":8}}  # Evidência sem correção.


def test_local_ci_guard(monkeypatch,tmp_path):  # Proíbe entrada local em CI.
    monkeypatch.setenv("GITHUB_ACTIONS","true")  # Ambiente declarado.
    def forbidden(*args,**kwargs):  # Não pode acessar origem.
        raise AssertionError("leitura proibida")  # Detecta acesso indevido.
    monkeypatch.setattr(local,"_read_source",forbidden)  # Protege fonte.
    with pytest.raises(typed.TypedError,match="SEM-L001"):  # Antes de abrir CSV.
        local.run_local(tmp_path/"fake.csv",tmp_path/"pilot-real-fake",execute=True)  # Entrada fictícia.
    assert not (tmp_path/"pilot-real-fake").exists()  # Sem escrita.


def test_local_destination(tmp_path):  # Custódia fora do checkout.
    with pytest.raises(ValueError,match="ARCHIVE-DESTINATION"):  # Caminho do repo não permitido.
        local._destination(local.ROOT/"pilot-real-fake")  # Não cria arquivos.
    destination = tmp_path/"pilot-real-sem9-fake"  # Destino novo.
    local._destination(destination)  # Verificação sem criação.
    destination.mkdir()  # Simula execução anterior.
    with pytest.raises(typed.TypedError,match="SEM-L002"):  # Não sobrescreve.
        local._destination(destination)  # Recusa.


def test_local_insufficient_roles(fixture_csv):  # Sem geração antes da alocação.
    raw,schema,rep = fixture_csv  # Origem artificial.
    with pytest.raises(typed.TypedError,match="SEM-P003"):  # Validação tem 48 anotações.
        local._prepare(raw,schema,rep,replace(PLAN,population=16),BUDGET)  # Quatro papéis de 16 são inviáveis.


def test_local_full_reference(fixture_csv):  # Preflight artificial, nenhum CSV real.
    raw,schema,rep = fixture_csv  # Origem inventada.
    plan = replace(PLAN,reference_mode="full")  # Modalidade integral.
    audit,inputs = local._prepare(raw,schema,rep,plan,pilot.budget_for_plan(plan))  # Recibo nativo.
    assert audit["state"]=="READY" and audit["domain_checks"]["reference"]==audit["domain_checks"]["train"]  # Integral.
    assert audit["reference_sha256"]==inputs[1].partition_sha256 and audit["reference_patients"]==audit["train_patients"]  # Identidade.
    assert audit["plan"]["reference_mode"]=="full" and audit["patient_overlap"]==0  # Configuração e segregação.
    assert not audit["holdout_materialized_for_evaluation"]  # Reserva preservada.
