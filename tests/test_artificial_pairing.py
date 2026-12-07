"""Oráculos de pareamento intrarregistro exclusivamente artificial."""  # Sem evolução Pk.
from dataclasses import replace  # Adultera somente objetos fictícios.
import json  # Recibos de oráculos sanitizados.
from collections import Counter  # Multiconjuntos tipados.
from random import getstate  # RNG global.
import pytest  # Testes.
from lung_nodule_ga import artificial_pairing as p  # Mapas.
from lung_nodule_ga.artificial import spearman, wasserstein  # Oráculos históricos.
from lung_nodule_ga.integrated_validation import IntegratedError, SCHEMA_VERSION  # Erro sanitizado e versão.


def record(source,length,patient,partition):  # Registro de teste.
    continuous=(tuple(10+2*i for i in range(length)),tuple(50+2*i for i in range(length)),tuple(200+5*i for i in range(length)))  # Coordenadas fictícias.
    ordinals=(tuple(1+2*(i%3) for i in range(length)),)+(tuple(2 for _ in range(length)),)*5  # Repetições.
    nominals=(tuple(1 for _ in range(length)),tuple(2 if i%3<2 else 4 for i in range(length)))  # Códigos.
    return p.PairingRecord(source,(patient,"FAKE-STUDY","FAKE-SERIES","FAKE-NODULE"),partition,continuous+ordinals+nominals,tuple((1,2,3) for _ in range(length)),tuple(1 for _ in range(length)))  # Registro lógico.


@pytest.fixture  # Independente da nominal.
def records():  # Tamanhos e chaves repetidas.
    return (record(4,5,"FAKE-B","validation"),record(1,1,"FAKE-A","train"),record(2,2,"FAKE-A","train"),record(3,3,"FAKE-B","validation"))  # Ordem não crescente deliberada.


def plan(records,scenario="P1",seed=901):  # Agenda.
    return p.plan_pairing(records,scenario=scenario,anchor=p.ANCHOR,seed=seed,fields=p.FIELDS)  # Sem origem real.


def reject(call):  # Erro fixo.
    with pytest.raises(IntegratedError) as err:  # Recusa.
        call()  # Operação.
    assert err.value.code==str(err.value)=="INT-E006" and err.value.__cause__ is None  # Sanitização.


def _receipt(capsys,scenario,seed,records,*,manual=False,association=None):  # Evidência separada, somente agregados.
    receipt={"version":SCHEMA_VERSION,"scenario":scenario,"seed":seed,"records":len(records),"positions":sum(len(r.columns[0]) for r in records),"genes":len(p.FIELDS),"manual":manual,"marginal_invariant":True,"reversible":True,"association":association,"derived_partition_receipt":False}  # Oráculos concluídos, sem mapas.
    with capsys.disabled():  # Evidência explícita.
        print("INTEGRATION_PAIRING_V01 "+json.dumps(receipt,sort_keys=True,allow_nan=False))  # Recibo sanitizado.


def test_identity(records,capsys):  # TI13.
    mapping=plan(records,"P0")  # Identidade.
    derived=p.apply_pairing(records,mapping)  # Cópia.
    assert derived==records and derived is not records and p.invert_pairing(derived,mapping)==records  # P0.
    assert len({r.identifiers for r in records})==2 and len({r.source_record_number for r in records})==4  # Chaves repetidas não fundidas.
    assert tuple(r.source_record_number for r in derived)==tuple(r.source_record_number for r in records)  # Ordem.
    _receipt(capsys,"P0",901,records)  # Identidade e reversão já verificadas.


@pytest.mark.parametrize("scenario,seed",[("P1",901),("P2",902)])  # TI14.
def test_random_map(records,scenario,seed,capsys):  # Invariantes.
    state=getstate()  # RNG global.
    mapping=plan(records,scenario,seed)  # Mapa.
    assert mapping==plan(records,scenario,seed)==plan(tuple(reversed(records)),scenario,seed)  # Ordem de sorteio estável.
    derived=p.apply_pairing(records,mapping)  # Derivado.
    assert p.invert_pairing(derived,mapping)==records and getstate()==state  # Reversibilidade.
    assert records[1]==derived[1]  # Singleton.
    for old,new in zip(records,derived,strict=True):  # Registro.
        assert (old.source_record_number,old.identifiers,old.partition,old.centroid,old.malignancy)==(new.source_record_number,new.identifiers,new.partition,new.centroid,new.malignancy)  # Metadados.
        assert old.columns[0]==new.columns[0]  # Âncora.
        assert all(Counter((type(x),x) for x in a)==Counter((type(x),x) for x in b) for a,b in zip(old.columns,new.columns,strict=True))  # Marginais.
    assert all("FAKE" not in repr(x) for x in (mapping,*mapping.maps,*derived))  # Repr protegido.
    _receipt(capsys,scenario,seed,records)  # Invariantes verificadas.


def test_manual_oracle(capsys):  # TI13; associação.
    original=(record(3,3,"FAKE-A","train"),)  # Três posições.
    mapping=plan(original,"P1")  # Estrutura.
    m=mapping.maps[0]  # Mapa.
    permutations=((0,1,2),)*11  # Identidade.
    permutations=permutations[:3]+((2,0,1),)+permutations[4:10]+((2,1,0),)  # Ordinal e nominal repetido.
    mapping=replace(mapping,maps=(replace(m,permutations=permutations),))  # Oráculo independente do RNG.
    derived=p.apply_pairing(original,mapping)  # Deriva.
    assert derived[0].columns[3]==(5,1,3) and derived[0].columns[10]==(4,2,2)  # Valores.
    w1=wasserstein(list(original[0].columns[3]),list(derived[0].columns[3]))  # W1 marginal.
    rho0=spearman(list(original[0].columns[0]),list(original[0].columns[3]))  # P0.
    rhok=spearman(list(derived[0].columns[0]),list(derived[0].columns[3]))  # Pk.
    assert w1==0 and rho0==pytest.approx(1) and rhok==pytest.approx(-.5)  # Oráculo.
    assert p.invert_pairing(derived,mapping)==original  # Reversão por posições.
    assert all(Counter((type(x),x) for x in a)==Counter((type(x),x) for x in b) for a,b in zip(original[0].columns,derived[0].columns,strict=True))  # Todas as marginais.
    _receipt(capsys,"P1",901,original,manual=True,association={"rho_positional":rho0,"rho_alternative":rhok,"ordinal_w1":w1})  # Evidência medida.


@pytest.mark.parametrize("bad",["empty","unequal","float_ordinal","bool","duplicate","patient_partition","type"])  # TI15.
def test_invalid_records(records,bad):  # Recusas.
    r=records[0]  # Base.
    if bad=="empty":  # Vazio.
        invalid=(replace(r,columns=((),)*11),)  # Sem posições.
    elif bad=="unequal":  # Desigual.
        invalid=(replace(r,columns=(r.columns[0][:-1],)+r.columns[1:]),)  # Incompatível.
    elif bad in ("float_ordinal","bool"):  # Tipos.
        invalid=(replace(r,columns=r.columns[:3]+((1.0 if bad=="float_ordinal" else True,)*5,)+r.columns[4:]),)  # Coerção proibida.
    elif bad=="duplicate":  # Identidade.
        invalid=records+(r,)  # Duplicado.
    elif bad=="patient_partition":  # Grupo.
        invalid=records+(replace(r,source_record_number=99,partition="train"),)  # Cruzamento.
    else:  # Tipo.
        invalid=list(records)  # Fora do contrato.
    reject(lambda:plan(invalid))  # Não transforma.


@pytest.mark.parametrize("bad",["duplicate","missing","outside","bool","anchor","partition","identifier","missing_record","duplicate_record","p0"])  # TI15.
def test_invalid_maps(records,bad):  # Mapa malformado.
    mapping=plan(records)  # Base.
    m=mapping.maps[-1]  # Cinco posições.
    ps=list(m.permutations)  # Cópia.
    if bad in ("duplicate","missing","outside","bool","anchor"):  # Bijeção.
        ps[0 if bad=="anchor" else 1]={"duplicate":(0,0,2,3,4),"missing":(0,1,2,3),"outside":(0,1,2,3,5),"bool":(False,1,2,3,4),"anchor":(1,0,2,3,4)}[bad]  # Injeção.
        mapping=replace(mapping,maps=mapping.maps[:-1]+(replace(m,permutations=tuple(ps)),))  # Mapa.
    elif bad in ("partition","identifier"):  # Vínculo.
        m=replace(m,partition="train") if bad=="partition" else replace(m,identifiers=("FAKE-C",)+m.identifiers[1:])  # Altera grupo.
        mapping=replace(mapping,maps=mapping.maps[:-1]+(m,))  # Substitui.
    elif bad=="missing_record":  # Cobertura.
        mapping=replace(mapping,maps=mapping.maps[:-1])  # Falta.
    elif bad=="duplicate_record":  # Cobertura.
        mapping=replace(mapping,maps=mapping.maps[:-1]+(mapping.maps[0],))  # Duplicata.
    else:  # P0 não identidade.
        ps[1]=(1,0,2,3,4)  # Troca.
        mapping=replace(mapping,scenario="P0",maps=mapping.maps[:-1]+(replace(m,permutations=tuple(ps)),))  # Incompatível.
    reject(lambda:p.apply_pairing(records,mapping))  # Recusa integral.
    reject(lambda:p.invert_pairing(records,mapping))  # Inversa também.


def test_reserve_sentinel(records):  # Apenas rótulo, não seleção.
    sentinel=record(9,1,"FAKE-C","holdout")  # Inventado.
    original=records+(sentinel,)  # Atribuição fixa.
    mapping=plan(original)  # Sem partição materializada.
    assert p.apply_pairing(original,mapping)[-1]==sentinel  # Singleton.
    reject(lambda:p.apply_pairing(records+(replace(sentinel,partition="train"),),mapping))  # Não troca grupo.


@pytest.mark.parametrize("kwargs",[{"scenario":"P3"},{"anchor":"Nodule Volume"},{"seed":True},{"fields":p.FIELDS[:-1]}])  # TI15.
def test_plan_invalid(records,kwargs):  # Configuração.
    params={"scenario":"P1","anchor":p.ANCHOR,"seed":901,"fields":p.FIELDS}  # Base.
    params.update(kwargs)  # Adultera.
    reject(lambda:p.plan_pairing(records,**params))  # Recusa.
