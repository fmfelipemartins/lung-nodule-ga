"""Persistência explícita de agregados artificiais de T3.5."""  # Não autentica origem nem garante ACL.
import json  # JSON estrito.
import re  # Nomes fechados.
import stat  # Links/reparse detectáveis.
from hashlib import sha256  # Integridade.
from pathlib import Path  # Temporário explícito.
from tempfile import gettempdir  # Restringe custódia artificial.
from .integrated_validation import FIXTURE, RECORTES, METHODS, TOTALS, SCHEMA_VERSION, resource_summary, require, guard, keys, integer, IntegratedError  # Validação.

VERSION=SCHEMA_VERSION  # Esquema comum.
FILES=("configuration.json","metrics.json","resources.json")  # Inventário fixo.
MAX_FILE=2*1024*1024  # Limite por arquivo.
MAX_TOTAL=8*1024*1024  # Limite de execução.
NAME=re.compile(r"[A-Za-z0-9_-]{1,80}")  # Nome de execução.
COMMIT=re.compile(r"[0-9a-f]{40}")  # SHA declarado.
HASH=re.compile(r"[0-9a-f]{64}")  # SHA-256.


def _configuration(source_commit):  # Configuração aprovada.
    require(type(source_commit) is str and COMMIT.fullmatch(source_commit),"INT-E007")  # Commit.
    return {"version":VERSION,"fixture":FIXTURE,"scenario":"P0","recortes":list(RECORTES),"methods":{r:list(m) for r,m in zip(RECORTES,METHODS,strict=True)},"seeds":[17,31],"population":16,"generations":4,"k":5,"commit":source_commit}  # Campos.


def _environment(environment):  # Não aceita identificadores de máquina.
    keys(environment,"platform python pytest")  # Campos.
    require(type(environment["platform"]) is str and environment["platform"] in ("Linux","Windows","Darwin"),"INT-E008")  # Plataforma.
    require(all(type(environment[k]) is str and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",environment[k]) for k in ("python","pytest")),"INT-E008")  # Versões.


@guard("INT-E008")  # Construção sem I/O.
def build_report(nominal,scale,*,source_commit,environment):  # Envelopa agregados.
    _environment(environment)  # Metadados fechados.
    totals=resource_summary(nominal,scale)  # Valida todos os registros.
    require(all(r["platform"]==environment["platform"] and r["python"]==environment["python"] for r in nominal+scale if r["kind"] in ("metadata","scale_metadata")),"INT-E008")  # Ambiente coerente.
    return {"configuration":_configuration(source_commit),"metrics":{"nominal":nominal},"resources":{"scale":scale,"observed":totals,"planned":dict(TOTALS),"environment":environment}}  # Não persiste.


def _validate(report,commit):  # Revalida envelope.
    keys(report,"configuration metrics resources")  # Campos.
    config=report["configuration"]  # Configuração.
    require(type(config) is dict and config==_configuration(commit),"INT-E007")  # Identidade.
    require(all(type(config[k]) is int for k in ("population","generations","k")) and all(type(s) is int for s in config["seeds"]),"INT-E007")  # Não aceita bool.
    keys(report["metrics"],"nominal")  # Agregados.
    resources=report["resources"]  # Recursos.
    keys(resources,"scale observed planned environment")  # Campos.
    _environment(resources["environment"])  # Versões.
    require(type(resources["planned"]) is dict and resources["planned"]==dict(TOTALS) and all(type(v) is int for v in resources["planned"].values()),"INT-E007")  # Tetos.
    observed=resource_summary(report["metrics"]["nominal"],resources["scale"])  # Reconcilia.
    require(all(r["platform"]==resources["environment"]["platform"] and r["python"]==resources["environment"]["python"] for r in report["metrics"]["nominal"]+resources["scale"] if r["kind"] in ("metadata","scale_metadata")),"INT-E007")  # Ambiente coerente.
    require(type(resources["observed"]) is dict and resources["observed"]==observed and all(type(v) is int for v in resources["observed"].values()),"INT-E007")  # Contadores.


def _bytes(obj):  # Formato único.
    return (json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode("utf-8")  # LF.


def _unique(pairs):  # Recusa chaves duplicadas.
    out={}  # Dicionário.
    for key,value in pairs:  # Ordem.
        require(key not in out,"INT-E007")  # Duplicata.
        out[key]=value  # Valor.
    return out  # Estrutura.


def _constant(_):  # JSON não finito.
    raise IntegratedError("INT-E007")  # Não aceita NaN/Inf.


def _decode(data):  # Exige formato canônico.
    obj=json.loads(data.decode("utf-8"),object_pairs_hook=_unique,parse_constant=_constant)  # Estrito.
    require(_bytes(obj)==data,"INT-E007")  # Não aceita formatação divergente.
    return obj  # Conteúdo.


def _ordinary(path,*,directory):  # Detecta links e reparse.
    mode=path.lstat()  # Não segue link final.
    require(not stat.S_ISLNK(mode.st_mode) and not getattr(mode,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",1024),"INT-E007")  # Links/junction.
    require(stat.S_ISDIR(mode.st_mode) if directory else stat.S_ISREG(mode.st_mode),"INT-E007")  # Tipo.
    return mode  # Metadados.


def _destination(directory,*,root):  # Valida raiz explicitamente controlada pelo harness.
    require(isinstance(root,Path) and root.is_absolute() and ".." not in root.parts,"INT-E007")  # Raiz independente.
    require(isinstance(directory,Path) and directory.is_absolute() and NAME.fullmatch(directory.name) and ".." not in directory.parts and directory.parent==root,"INT-E007")  # Filho direto da raiz autorizada.
    temp=Path(gettempdir()).resolve(strict=True)  # Limite de escopo.
    resolved=root.resolve(strict=True)  # Sem raiz inventada.
    require(resolved==root and resolved.is_relative_to(temp) and resolved!=temp,"INT-E007")  # Temporário dedicado.
    for ancestor in (root,*root.parents):  # Detecta links/reparse em ancestrais.
        if ancestor==temp.parent:  # Fora da raiz temporária.
            break  # Não investiga exterior.
        _ordinary(ancestor,directory=True)  # Tipo.
    return directory  # Não cria nada.


def _bounded(payloads):  # Limites antes de escrita.
    require(all(type(v) is bytes and len(v)<=MAX_FILE for v in payloads.values()) and sum(map(len,payloads.values()))<=MAX_TOTAL,"INT-E007")  # Não trunca.


def _read(path):  # Leitura limitada.
    metadata=_ordinary(path,directory=False)  # Tipo.
    require(metadata.st_size<=MAX_FILE,"INT-E007")  # Antes de ler.
    with path.open("rb") as stream:  # Leitura explícita.
        data=stream.read(MAX_FILE+1)  # Teto.
    require(len(data)==metadata.st_size and len(data)<=MAX_FILE,"INT-E007")  # Detecta divergência.
    return data  # Bytes.


def _write(path,data):  # Exclusividade.
    require(type(data) is bytes and len(data)<=MAX_FILE,"INT-E007")  # Limite.
    with path.open("xb") as stream:  # Nunca sobrescreve.
        require(stream.write(data)==len(data),"INT-E007")  # Completo.
    require(_read(path)==data,"INT-E007")  # Releitura.


def _manifest(payloads,commit):  # Inventário dos três conteúdos.
    return {"version":VERSION,"commit":commit,"files":{name:{"bytes":len(payloads[name]),"sha256":sha256(payloads[name]).hexdigest()} for name in FILES}}  # SHA-256.


@guard("INT-E007")  # Verificador sem execução.
def verify_integrated(directory,*,root):  # Exige sucesso completo na raiz autorizada.
    directory=_destination(directory,root=root)  # Contenção.
    _ordinary(directory,directory=True)  # Diretório regular.
    expected=set(FILES)|{"manifest.json","COMPLETED.json"}  # Inventário.
    require({p.name for p in directory.iterdir()}==expected,"INT-E007")  # Extras/ausentes/FAILED.
    require(sum(_ordinary(directory/name,directory=False).st_size for name in expected)<=MAX_TOTAL,"INT-E007")  # Antes de ler tudo.
    payloads={name:_read(directory/name) for name in expected}  # Bytes limitados.
    _bounded(payloads)  # Total.
    manifest=_decode(payloads["manifest.json"])  # Estrito.
    keys(manifest,"version commit files")  # Campos.
    commit=manifest["commit"]  # Declarado.
    require(type(commit) is str and COMMIT.fullmatch(commit),"INT-E007")  # SHA.
    require(type(manifest["files"]) is dict and set(manifest["files"])==set(FILES),"INT-E007")  # Inventário.
    for f in manifest["files"].values():  # Tipos estritos.
        keys(f,"bytes sha256")  # Campos.
        require(integer(f["bytes"],0,MAX_FILE) and type(f["sha256"]) is str and HASH.fullmatch(f["sha256"]),"INT-E007")  # Tipos.
    require(manifest==_manifest(payloads,commit),"INT-E007")  # Verifica hashes e tamanhos.
    digest=sha256(payloads["manifest.json"]).hexdigest()  # Vínculo.
    marker=_decode(payloads["COMPLETED.json"])  # Marcador.
    require(marker=={"status":"completed","manifest_sha256":digest},"INT-E007")  # Sucesso.
    report={name.removesuffix(".json"):_decode(payloads[name]) for name in FILES}  # Conteúdo.
    _validate(report,commit)  # Valida esquema e contabilidade.
    inventory={name:{"bytes":len(payloads[name]),"sha256":sha256(payloads[name]).hexdigest()} for name in sorted(expected)}  # Inventário verificado artificial.
    return {"version":VERSION,"status":"completed","commit":commit,"manifest_sha256":digest,"files":5,"bytes":sum(map(len,payloads.values())),"inventory":inventory}  # Recibo sanitizado.


@guard("INT-E007")  # Persistência explícita.
def persist_integrated(report,directory,*,root,source_commit):  # Não roda motores.
    directory=_destination(directory,root=root)  # Contenção.
    require(not directory.exists() and not directory.is_symlink(),"INT-E007")  # Novo.
    _validate(report,source_commit)  # Antes de criar.
    payloads={name:_bytes(report[name.removesuffix(".json")]) for name in FILES}  # Conteúdo.
    payloads["manifest.json"]=_bytes(_manifest(payloads,source_commit))  # Manifesto.
    payloads["COMPLETED.json"]=_bytes({"status":"completed","manifest_sha256":sha256(payloads["manifest.json"]).hexdigest()})  # Marcador.
    _bounded(payloads)  # Teto integral.
    directory.mkdir(exist_ok=False)  # Criação exclusiva.
    try:  # Preserva parcial.
        for name in (*FILES,"manifest.json"):  # Conteúdo antes de sucesso.
            _write(directory/name,payloads[name])  # Exclusivo e relido.
        for name in (*FILES,"manifest.json"):  # Reconfere antes do marcador.
            require(_read(directory/name)==payloads[name],"INT-E007")  # Não simula sucesso.
        _write(directory/"COMPLETED.json",payloads["COMPLETED.json"])  # Último.
        return verify_integrated(directory,root=root)  # Verificação integral.
    except Exception:  # Falha após criação; não apaga.
        try:  # Melhor esforço.
            _write(directory/"FAILED.json",_bytes({"status":"failed","code":"INT-E007"}))  # Nunca sobrescreve.
        except Exception:  # Falha de marcador também é falha.
            try:  # Invalida marcador recém-criado se a gravação de FAILED falhar.
                completed=directory/"COMPLETED.json"  # Somente a execução atual.
                invalid=directory/"INVALID_COMPLETED.json"  # Preserva bytes, sem sobrescrita.
                if completed.exists() and not invalid.exists() and not invalid.is_symlink():  # Escopo não adversarial.
                    completed.rename(invalid)  # Inventário não poderá ser aceito.
            except OSError:  # Sem garantia diante de falhas adicionais do sistema de arquivos.
                pass  # Erro da operação continua explícito.
        raise IntegratedError("INT-E007") from None  # Erro fixo.
