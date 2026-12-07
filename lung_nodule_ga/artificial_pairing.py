"""Mapas reversíveis por registro lógico, somente oráculos artificiais."""  # Não reconstrói correspondência clínica.
from dataclasses import dataclass, replace  # Objetos imutáveis.
from random import Random  # RNG privado.
from collections import Counter  # Multiconjuntos.
from . import integration as adapter  # Ordem documental.
from .integrated_validation import IntegratedError, require, guard, integer, number  # Erros fixos.

FIELDS=tuple(g.name for g in adapter._SPECS["R-MIX"].genes)  # Ordem T3.2.
ANCHOR=FIELDS[0]  # Âncora artificial.


@dataclass(frozen=True,repr=False)  # Não exibe identificadores ou valores.
class PairingRecord:  # Registro lógico fictício, não partição.
    source_record_number: int  # Distingue chaves repetidas.
    identifiers: tuple[str,str,str,str]  # Chave composta.
    partition: str  # Atribuição congelada, reserva só sentinela.
    columns: tuple[tuple,...]  # Onze listas posicionais congeladas.
    centroid: tuple[tuple,...]  # Metadados excluídos.
    malignancy: tuple[int,...]  # Metadado excluído.


@dataclass(frozen=True,repr=False)  # Mapa nunca publicado.
class RecordMap:  # Um registro, sem trocas entre grupos.
    source_record_number: int  # Identidade lógica.
    identifiers: tuple[str,str,str,str]  # Chave.
    partition: str  # Atribuição fixa.
    permutations: tuple[tuple[int,...],...]  # Destino para origem.


@dataclass(frozen=True,repr=False)  # Evidência em memória.
class PairingPlan:  # Cenário separado.
    scenario: str  # P0/P1/P2.
    anchor: str  # Diâmetro.
    seed: int  # Semente explícita.
    fields: tuple[str,...]  # Ordem fixa.
    maps: tuple[RecordMap,...]  # Mapas por registro.


def _validate(records):  # Tipos e grupos.
    require(type(records) is tuple and bool(records),"INT-E006")  # Não aceita origem integral.
    sources=set()  # Identidades.
    patients={}  # Partições por paciente.
    for record in records:  # Registros lógicos.
        require(type(record) is PairingRecord and integer(record.source_record_number,1,2**64-1),"INT-E006")  # Tipo.
        require(record.source_record_number not in sources,"INT-E006")  # Sem fusão.
        sources.add(record.source_record_number)  # Registra.
        require(type(record.identifiers) is tuple and len(record.identifiers)==4 and all(type(v) is str and bool(v) for v in record.identifiers),"INT-E006")  # Chave.
        require(type(record.partition) is str and record.partition in ("train","validation","holdout"),"INT-E006")  # Rótulos fictícios.
        patient=record.identifiers[0]  # Grupo.
        require(patients.setdefault(patient,record.partition)==record.partition,"INT-E006")  # Não cruza.
        require(type(record.columns) is tuple and len(record.columns)==11 and all(type(c) is tuple and bool(c) for c in record.columns),"INT-E006")  # Listas não vazias.
        length=len(record.columns[0])  # Cardinalidade.
        require(all(len(c)==length for c in record.columns),"INT-E006")  # Alinhamento estrutural.
        for i,column in enumerate(record.columns):  # Tipos por gene.
            require(all(number(v) if i<3 else integer(v,1,5 if i<9 else 4 if i==9 else 6) for v in column),"INT-E006")  # Domínios documentais do oráculo.
        require(type(record.centroid) is tuple and len(record.centroid)==length and all(type(c) is tuple and len(c)==3 and all(number(v) for v in c) for c in record.centroid),"INT-E006")  # Metadado.
        require(type(record.malignancy) is tuple and len(record.malignancy)==length and all(integer(v,1,5) for v in record.malignancy),"INT-E006")  # Metadado.
    return records  # Sem mutação.


def _shuffle(length,rng):  # Fisher–Yates explícito.
    order=list(range(length))  # Mapa identidade.
    for i in range(length-1,0,-1):  # Desce.
        j=rng.randrange(i+1)  # Sorteio local.
        order[i],order[j]=order[j],order[i]  # Permuta.
    return tuple(order)  # Congela.


@guard("INT-E006")  # Fronteira.
def plan_pairing(records,*,scenario,anchor,seed,fields):  # Planeja sem modificar.
    _validate(records)  # Oráculos.
    require(type(scenario) is str and scenario in ("P0","P1","P2") and anchor==ANCHOR and type(fields) is tuple and fields==FIELDS and integer(seed,0,2**64-1),"INT-E006")  # Agenda.
    rng=Random(seed)  # Privado.
    maps=[]  # Mapas separados.
    for record in sorted(records,key=lambda x:x.source_record_number):  # Ordem de sorteio estável.
        length=len(record.columns[0])  # Tamanho.
        permutations=tuple(tuple(range(length)) if scenario=="P0" or field==anchor else _shuffle(length,rng) for field in fields)  # Independentes por gene.
        maps.append(RecordMap(record.source_record_number,record.identifiers,record.partition,permutations))  # Vínculo.
    return PairingPlan(scenario,anchor,seed,fields,tuple(maps))  # Sem efeitos.


def _checked_maps(records,plan):  # Revalida inclusive mapas manuais.
    _validate(records)  # Estrutura.
    require(type(plan) is PairingPlan and plan.scenario in ("P0","P1","P2") and plan.anchor==ANCHOR and plan.fields==FIELDS and type(plan.fields) is tuple and integer(plan.seed,0,2**64-1),"INT-E006")  # Identidade.
    require(type(plan.maps) is tuple and len(plan.maps)==len(records) and all(type(m) is RecordMap for m in plan.maps),"INT-E006")  # Cardinalidade.
    by_source={m.source_record_number:m for m in plan.maps}  # Índice.
    require(len(by_source)==len(records) and set(by_source)=={r.source_record_number for r in records},"INT-E006")  # Cobertura.
    for record in records:  # Cada vínculo.
        m=by_source[record.source_record_number]  # Registro.
        length=len(record.columns[0])  # Posições.
        require(type(m.source_record_number) is int and m.identifiers==record.identifiers and m.partition==record.partition and type(m.permutations) is tuple and len(m.permutations)==11,"INT-E006")  # Metadados.
        for i,p in enumerate(m.permutations):  # Bijeções.
            require(type(p) is tuple and len(p)==length and all(integer(v,0,length-1) for v in p) and len(set(p))==length,"INT-E006")  # Sem omissão.
            require((i!=0 and plan.scenario!="P0") or p==tuple(range(length)),"INT-E006")  # Âncora/P0.
    return by_source  # Mapas validados.


def _inverse(p):  # Inverte destino/origem.
    out=[0]*len(p)  # Índices.
    for destination,origin in enumerate(p):  # Bijeção.
        out[origin]=destination  # Inversa.
    return tuple(out)  # Congela.


def _apply(records,plan,reverse):  # Deriva cópia reversível.
    maps=_checked_maps(records,plan)  # Valida integral antes de copiar.
    output=[]  # Preserva ordem de entrada.
    for record in records:  # Sem cruzar registros.
        permutations=maps[record.source_record_number].permutations  # Mapa.
        columns=tuple(tuple(col[j] for j in (_inverse(p) if reverse else p)) for col,p in zip(record.columns,permutations,strict=True))  # Cópia.
        require(all(Counter((type(v),v) for v in a)==Counter((type(v),v) for v in b) for a,b in zip(record.columns,columns,strict=True)),"INT-E006")  # Marginais.
        output.append(replace(record,columns=columns))  # Metadados intactos.
    return tuple(output)  # Derivado.


@guard("INT-E006")  # Sanitiza.
def apply_pairing(records,plan):  # Aplica cenário.
    return _apply(records,plan,False)  # Sem editar original.


@guard("INT-E006")  # Sanitiza.
def invert_pairing(records,plan):  # Reverte cenário.
    return _apply(records,plan,True)  # Sem inferir por valor.
