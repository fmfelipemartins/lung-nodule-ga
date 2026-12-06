"""Diagnóstico de reprodutibilidade do protocolo de nichos, sem alterar o motor."""  # Instrumenta somente dados artificiais.
from hashlib import sha256  # Calcula impressões digitais.
from json import dumps  # Serializa valores determinísticos.
from platform import python_version, platform  # Identifica ambiente.
from .artificial import fixture  # Reutiliza fixture.
from .evolution import Config, evolve, fit_scale  # Reutiliza motor intacto.
from .artificial_niches import NicheSurvival, logistic_scores  # Reutiliza variante e avaliador.
from .artificial_fidelity import sample_reference, scores_knn, discrimination_metrics  # Reutiliza protocolo.


def digest(value: object) -> str:  # Identifica conteúdo exato, sem tempos.
    return sha256(dumps(value,allow_nan=False,sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()  # Calcula hash JSON.


def inspect() -> dict:  # Reexecuta somente blocos afetados.
    ref = fixture()  # Gera referência determinística.
    scale = fit_scale(ref)  # Ajusta escalonamento.
    rz = tuple(scale.transform(r) for r in ref)  # Transforma referência.
    stages,populations = {},{}  # Registra etapas.
    for seed in (11,1011):  # Diagnostica teste e treino da seed afetada.
        selector = NicheSurvival(rz,64)  # Fixa nichos.
        result = evolve(ref,Config(seed=seed),survivor=selector)  # Reexecuta sem mudança de método.
        rows = tuple(p.genes for p in result.final)  # Recupera população completa.
        populations[seed] = rows  # Preserva ordem.
        stages[str(seed)] = {"centers":digest(selector.centers),"target":selector.target,"ids":[digest(ids) for ids in result.generations],"genes":[digest([result.proposals[i].genes for i in ids]) for ids in result.generations],"costs":[digest([result.proposals[i].costs for i in ids]) for ids in result.generations],"final_exact":digest(rows),"final_rounded12":digest([[round(x,12) for x in r] for r in rows])}  # Registra trajetória de hashes.
    rtrain,rtest = sample_reference(2011),sample_reference(3011)  # Reproduz referências.
    test = rtest+populations[11]  # Concatena classes na ordem original.
    knn = scores_knn(rtrain,populations[1011],test,scale)  # Reproduz kNN.
    logistic = logistic_scores(rtrain,populations[1011],test,scale)  # Reproduz logística.
    return {"python":python_version(),"platform":platform(),"fixture":digest(ref),"reference_train":digest(rtrain),"reference_test":digest(rtest),"stages":stages,"knn_scores":digest(knn),"logistic_scores":digest(logistic),"logistic_rounded12":digest([round(s,12) for s in logistic]),"knn":discrimination_metrics(knn[:64],knn[64:]),"logistic":discrimination_metrics(logistic[:64],logistic[64:])}  # Permite localizar primeira divergência, não inferir causa automaticamente.
