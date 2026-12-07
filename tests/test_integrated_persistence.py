"""Testes de persistência artificial sem novas evoluções."""  # Exercitam cópias de agregados.
from copy import deepcopy  # Não modifica relatório original.
from hashlib import sha256  # Oráculos independentes.
from pathlib import Path  # Temporários.
import pytest  # Testes.
from lung_nodule_ga import integrated_persistence as persistence  # Fronteira de escrita.
from lung_nodule_ga.integrated_validation import IntegratedError  # Código fixo.


def reject(call):  # Recusa sanitizada.
    with pytest.raises(IntegratedError) as exc:  # Erro esperado.
        call()  # Operação.
    assert exc.value.code in ("INT-E007","INT-E008") and str(exc.value)==exc.value.code  # Sem conteúdo.


@pytest.mark.parametrize("name",["../escape","bad.name","bad name","não","x"*81])  # TI17.
def test_destination_invalid(tmp_path,name):  # Nome/traversal.
    path=tmp_path/name  # Não cria.
    reject(lambda:persistence.persist_integrated({},path,root=tmp_path,source_commit="a"*40))  # Recusa.
    assert not path.exists()  # Sem escrita.


def test_destination_existing(tmp_path):  # TI17.
    target=tmp_path/"existing"  # Temporário.
    target.mkdir()  # Destino anterior.
    marker=target/"prior.txt"  # Evidência anterior.
    marker.write_bytes(b"prior")  # Conteúdo inventado.
    reject(lambda:persistence.persist_integrated({},target,root=tmp_path,source_commit="a"*40))  # Não sobrescreve.
    assert marker.read_bytes()==b"prior" and {p.name for p in target.iterdir()}=={"prior.txt"}  # Preserva.


def test_destination_link(tmp_path):  # Link detectável.
    root=tmp_path/"target"  # Diretório fictício.
    root.mkdir()  # Cria.
    link=tmp_path/"alias"  # Link.
    try:  # Windows pode negar criação.
        link.symlink_to(root,target_is_directory=True)  # Teste local.
    except (OSError,NotImplementedError):  # Não simula sucesso.
        assert persistence._destination(root/"run",root=root)==root/"run"  # Teste de caminho regular.
        return  # Link não disponível; caso regular ainda validado.
    reject(lambda:persistence._destination(link/"run",root=link))  # Recusa alias.
    reject(lambda:persistence.verify_integrated(link,root=tmp_path))  # Recusa link final.


@pytest.mark.parametrize("data",[b'{"a":1,"a":2}\n',b'{"x":NaN}\n',b'{"x":Infinity}\n',b'{"x":1}',b'{"x":true,}\n',b'\xff'])  # TI17.
def test_json_invalid(data):  # Leitura estrita.
    with pytest.raises((IntegratedError,ValueError,UnicodeError)):  # Primitiva interna.
        persistence._decode(data)  # Recusa.


def test_size_bounds(tmp_path):  # TI16/17.
    blob=b"x"*persistence.MAX_FILE  # Tamanho exato.
    persistence._bounded({"a":blob,"b":blob,"c":blob,"d":blob})  # Total exato.
    reject(lambda:persistence._bounded({"a":blob+b"x"}))  # Arquivo excedente.
    reject(lambda:persistence._bounded({"a":blob,"b":blob,"c":blob,"d":blob,"e":b"x"}))  # Agregado.
    path=tmp_path/"large"  # Arquivo fictício.
    path.write_bytes(blob+b"x")  # Maior.
    reject(lambda:persistence._read(path))  # Recusa antes de leitura.


def test_invalid_envelope(tmp_path):  # TI18.
    reject(lambda:persistence.persist_integrated({"unexpected":1},tmp_path/"bad",root=tmp_path,source_commit="a"*40))  # Não cria.
    assert not (tmp_path/"bad").exists()  # Sem efeito.


def exercise_persistence(report,root,commit,monkeypatch):  # Chamado uma vez pelo ensaio integrado.
    original=deepcopy(report)  # Agregados apenas.
    directory=root/"complete"  # Destino novo.
    receipt=persistence.persist_integrated(report,directory,root=root,source_commit=commit)  # Uma persistência nominal.
    assert receipt==persistence.verify_integrated(directory,root=root) and receipt["files"]==5 and receipt["status"]=="completed"  # Releitura.
    assert report==original  # Não altera origem.
    assert receipt["manifest_sha256"]==sha256((directory/"manifest.json").read_bytes()).hexdigest()  # Hash independente.
    reject(lambda:persistence.persist_integrated(report,directory,root=root,source_commit=commit))  # Sem sobrescrita.
    assert receipt==persistence.verify_integrated(directory,root=root)  # Preservado.
    # Cópias de bytes do relatório já persistido: nenhuma nova execução de motor.
    payloads={p.name:p.read_bytes() for p in directory.iterdir()}  # Inventário.
    for name in ("configuration.json","metrics.json","resources.json","manifest.json","COMPLETED.json"):  # Adulterações isoladas.
        target=root/("tamper_"+name.split(".")[0])  # Destino separado.
        target.mkdir()  # Fictício.
        for filename,data in payloads.items():  # Copia.
            (target/filename).write_bytes(data+(b" " if filename==name else b""))  # Altera um.
        reject(lambda:persistence.verify_integrated(target,root=root))  # Detecta.
    for mode in ("missing","extra","both","duplicate","bad_commit","bad_schema","bad_size"):  # Inventário e conteúdo.
        target=root/mode  # Destino separado.
        target.mkdir()  # Fictício.
        values=payloads.copy()  # Bytes.
        if mode=="missing":  # Perda de marcador.
            del values["COMPLETED.json"]  # Incompleto.
        elif mode=="extra":  # Arquivo estranho.
            values["extra.json"]=b"{}\n"  # Extra.
        elif mode=="both":  # Marcadores incompatíveis.
            values["FAILED.json"]=b'{"status":"failed"}\n'  # Falha.
        elif mode=="duplicate":  # JSON duplicado mesmo com hash novo.
            values["metrics.json"]=b'{"nominal":[],"nominal":[]}\n'  # Duplicata.
        elif mode=="bad_commit":  # Identidade divergente.
            values["configuration.json"]=persistence._bytes(dict(report["configuration"],commit="b"*40))  # Outro commit.
        elif mode=="bad_schema":  # Campo inesperado com hashes atualizados.
            values["metrics.json"]=persistence._bytes(dict(report["metrics"],unexpected=1))  # Injeção.
        else:  # Arquivo acima do limite.
            values["metrics.json"]=b"x"*(persistence.MAX_FILE+1)  # Não trunca.
        if mode in ("duplicate","bad_commit","bad_schema","bad_size"):  # Recalcula integridade, sem autenticidade.
            values["manifest.json"]=persistence._bytes(persistence._manifest(values,commit))  # Manifesto consistente.
            values["COMPLETED.json"]=persistence._bytes({"status":"completed","manifest_sha256":sha256(values["manifest.json"]).hexdigest()})  # Marcador.
        for name,data in values.items():  # Copia.
            (target/name).write_bytes(data)  # Apenas temporário.
        reject(lambda:persistence.verify_integrated(target,root=root))  # Recusa.
    real_write=persistence._write  # Primitiva original.
    for phase in ("configuration.json","metrics.json","resources.json","manifest.json","COMPLETED.json"):  # Falhas antes/depois.
        for after in (False,True):  # Dois pontos de injeção.
            target=root/("failure_"+phase.split(".")[0]+("_after" if after else "_before"))  # Destino novo.
            def fail(path,data):  # Injeção controlada.
                if path.name==phase:  # Fase.
                    if after:  # Após escrita.
                        real_write(path,data)  # Parcial preservado.
                    raise OSError("simulated")  # Falha inventada.
                real_write(path,data)  # Outras fases.
            with monkeypatch.context() as patch:  # Isolado.
                patch.setattr(persistence,"_write",fail)  # Injeção.
                reject(lambda:persistence.persist_integrated(report,target,root=root,source_commit=commit))  # Sem sucesso.
            assert target.exists() and (target/"FAILED.json").exists()  # Parcial.
            reject(lambda:persistence.verify_integrated(target,root=root))  # Nunca sucesso.
    real_read=persistence._read  # Primitiva.
    target=root/"read_failure"  # Falha de releitura.
    def fail_read(path):  # Simula erro.
        if path.name=="manifest.json":  # Releitura.
            raise OSError("simulated")  # Falha.
        return real_read(path)  # Demais.
    with monkeypatch.context() as patch:  # Isolado.
        patch.setattr(persistence,"_read",fail_read)  # Falha.
        reject(lambda:persistence.persist_integrated(report,target,root=root,source_commit=commit))  # Recusa.
    assert (target/"FAILED.json").exists() and not (target/"COMPLETED.json").exists()  # Não declara sucesso.
    reject(lambda:persistence.verify_integrated(target,root=root))  # Falha preservada.
    target=root/"combined_failure"  # Falha após COMPLETED e antes de FAILED.
    def fail_both(path,data):  # Duas falhas controladas.
        if path.name=="FAILED.json":  # Bloqueia o registro de falha.
            raise OSError("simulated")  # Sem escrita.
        real_write(path,data)  # Preserva a escrita original.
        if path.name=="COMPLETED.json":  # Falha após conclusão aparente.
            raise OSError("simulated")  # Invalidação necessária.
    with monkeypatch.context() as patch:  # Injeção isolada.
        patch.setattr(persistence,"_write",fail_both)  # Sem motores.
        reject(lambda:persistence.persist_integrated(report,target,root=root,source_commit=commit))  # Recusa.
    assert not (target/"COMPLETED.json").exists() and not (target/"FAILED.json").exists()  # Não declara sucesso.
    assert (target/"INVALID_COMPLETED.json").read_bytes()==payloads["COMPLETED.json"]  # Preserva bytes.
    reject(lambda:persistence.verify_integrated(target,root=root))  # Não aceita falso sucesso.
    assert receipt==persistence.verify_integrated(directory,root=root) and report==original  # Original preservado.
    assert receipt["version"]==persistence.VERSION and set(receipt["inventory"])==set(payloads)  # Inventário fechado.
    assert receipt["bytes"]==sum(map(len,payloads.values()))  # Total independente.
    assert all(receipt["inventory"][name]=={"bytes":len(data),"sha256":sha256(data).hexdigest()} for name,data in payloads.items())  # Oráculo dos bytes.
    return receipt  # Sanitizado.


def test_reparse_metadata(tmp_path,monkeypatch):  # Oráculo independente de privilégios de symlink.
    import stat  # Flag.
    from types import SimpleNamespace  # Metadado inventado.
    path=tmp_path/"regular"  # Caminho de teste.
    original=Path.lstat  # Primitiva.
    def metadata(self):  # Injeção de reparse detectável.
        return SimpleNamespace(st_mode=stat.S_IFDIR,st_file_attributes=getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",1024)) if self==path else original(self)  # Não toca disco.
    monkeypatch.setattr(Path,"lstat",metadata)  # Simula metadado Windows.
    reject(lambda:persistence._ordinary(path,directory=True))  # Recusa.


def test_authorized_root(tmp_path):  # Dois diretórios temporários distintos não são intercambiáveis.
    authorized=tmp_path/"authorized"  # Raiz declarada.
    other=tmp_path/"other"  # Região não autorizada.
    authorized.mkdir()  # Prepara raiz.
    other.mkdir()  # Outro diretório regular.
    target=other/"run"  # Nome admissível, pai inválido.
    reject(lambda:persistence.persist_integrated({},target,root=authorized,source_commit="a"*40))  # Bloqueia antes de escrita.
    reject(lambda:persistence.verify_integrated(target,root=authorized))  # Mesma fronteira para leitura.
    reject(lambda:persistence._destination(authorized/"nested"/"run",root=authorized))  # Não aceita neto.
    assert not target.exists() and not tuple(authorized.iterdir()) and not tuple(other.iterdir())  # Sem efeito.
