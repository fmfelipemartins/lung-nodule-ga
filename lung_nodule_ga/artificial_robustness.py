"""F7: robustez e síntese exclusivamente artificiais, sem entrada de dataset."""  # Delimita escopo.
from dataclasses import asdict  # Serializa ledger.
from hashlib import sha256  # Verifica integridade.
from json import loads  # Lê artefatos próprios.
from pathlib import Path  # Delimita saída.
from platform import platform, python_version  # Registra ambiente.
from re import fullmatch  # Valida nomes.
from statistics import mean, median, stdev  # Resume blocos.
from .artificial import fixture, describe, strict_json  # Reutiliza métricas A3.
from .artificial_mixed import mixed_fixture, evolve_mixed, describe_mixed  # Reutiliza M5.
from .artificial_comparison import study as compare, mixed_reference, mixed_evaluate  # Reutiliza F6.
from .artificial_niches import NicheSurvival  # Preserva variante histórica.
from .artificial_repro import digest  # Reutiliza hashes.
from .artificial_study import current_commit, _write_exclusive  # Reutiliza custódia.
from .evolution import Config, evolve, fit_scale  # Reutiliza motor.

SEEDS=(61,73,89,107,131)  # Pré-especifica novos blocos.
PROTOCOL="F7-ROBUST-v0.1"  # Identifica protocolo.


def summarize(rows: list[dict]) -> list[dict]:  # Resume variabilidade descritiva sem agregar espaços.
    groups=sorted({(r["space"],r["arm"]) for r in rows})  # Identifica braços.
    output=[]  # Acumula resumo.
    for space,arm in groups:  # Percorre condições.
        subset=[r for r in rows if r["space"]==space and r["arm"]==arm]  # Seleciona blocos.
        metrics={k:[r[k] for r in subset] for k in ("energy_v","energy_independent","novelty","reverse_nearest_mean","exact_match","violations") if k in subset[0]}  # Retém métricas gerativas.
        metrics.update({m+"_"+k:[r[m][k] for r in subset] for m in ("knn","logistic") for k in ("balanced_accuracy","roc_auc")})  # Retém discriminação.
        output.append({"space":space,"arm":arm,"n":len(subset),"metrics":{k:{"mean":mean(v),"sd":stdev(v),"min":min(v),"max":max(v)} for k,v in metrics.items()}})  # Não trata indivíduos como réplicas.
    return output  # Entrega variabilidade.


def sensitivity(rows: list[dict]) -> tuple:  # Isola sigma mantendo parâmetros e sementes.
    a,m=fixture(),mixed_fixture()  # Cria referências.
    scale=fit_scale(a)  # Ajusta escala.
    records,ledgers=[],[]  # Retém evidências.
    for seed in SEEDS:  # Percorre mesmos blocos novos.
        for space,arm in (("A3","nsga2"),("M5","mixed_nsga2")):  # Investiga motores originais.
            config=Config(seed=seed,sigma=.075,mutation=1/3 if space=="A3" else .2)  # Altera somente sigma.
            original=next(r for r in rows if r["space"]==space and r["arm"]==arm and r["seed"]==seed)  # Recupera controle F6.
            if space=="A3":  # Executa contínuo.
                result=evolve(a,config)  # Evolui com sigma reduzido.
                q=describe(a,tuple(p.genes for p in result.final),scale)  # Avalia população completa.
                novelty=median(q["nearest"])  # Calcula novidade.
                ledger={"proposals":[asdict(p) for p in result.proposals],"history":result.generations,"seconds":result.evolution_seconds,"rejected":result.rejected}  # Preserva trajetória.
            else:  # Executa misto.
                result=evolve_mixed(config)  # Evolui com sigma reduzido.
                q=describe_mixed(m,result["final"])  # Avalia população completa.
                novelty=q["novelty_mixed_median"]  # Calcula novidade.
                ledger={"proposals":[asdict(p) for p in result["ledger"]],"history":result["history"],"seconds":result["seconds"],"rejected":result["rejected"]}  # Preserva trajetória.
            records.append({"space":space,"seed":seed,"original_energy":original["energy_v"],"reduced_energy":q["energy_v"],"original_novelty":original["novelty"],"reduced_novelty":novelty,"violations":q["domain_violations"],"proposals":len(ledger["proposals"])})  # Registra par.
            ledgers.append({"space":space,"config":asdict(config),**ledger})  # Retém ledger.
    return records,ledgers  # Entrega resultados.


def evaluator_diagnostic() -> list[dict]:  # Investiga apenas orçamento logístico no controle.
    rows=[]  # Acumula pares.
    for seed in SEEDS:  # Percorre blocos novos.
        rt,re=mixed_reference(seed+2000),mixed_reference(seed+3000)  # Gera referência independente.
        nt,ne=mixed_reference(seed+4000),mixed_reference(seed+5000)  # Gera controle nulo.
        for arm,gt,ge in (("negative",nt,ne),("positive",tuple((r[0]+2,)+r[1:] for r in nt),tuple((r[0]+2,)+r[1:] for r in ne))):  # Mantém deslocamento de F6.
            for steps in (400,4000):  # Altera apenas orçamento.
                q=mixed_evaluate(rt,gt,re,ge,steps=steps)  # Ajusta avaliador sem usar teste.
                rows.append({"seed":seed,"arm":arm,"steps":steps,**q})  # Retém ambos os avaliadores.
    return rows  # Não escolhe orçamento vencedor.


def replay() -> dict:  # Rastreia divergência sem modificar algoritmo histórico.
    reference=fixture()  # Gera fixture.
    scale=fit_scale(reference)  # Ajusta escala.
    rz=tuple(scale.transform(r) for r in reference)  # Escalona.
    result=evolve(reference,Config(seed=1011),survivor=NicheSurvival(rz,64))  # Reexecuta treino afetado.
    ledger=[asdict(p) for p in result.proposals]  # Retém propostas integrais.
    fields=("parents","alpha","mask","genes","costs","unchanged","rejection")  # Separa estágios.
    stages=[]  # Registra diagnóstico por geração.
    for g,ids in enumerate(result.generations):  # Percorre todas as gerações.
        batch=ledger[g*64:(g+1)*64]  # Inclui propostas rejeitadas.
        stages.append({"generation":g,"survivors":digest(ids),"fields":{k:digest([p[k] for p in batch]) for k in fields},"proposal_hashes":[digest(p)[:16] for p in batch]})  # Localiza diferenças sem confundir causa.
    return {"seed":1011,"scale":asdict(scale),"stages":stages,"ledger":ledger,"history":result.generations}  # Entrega evidência integral.


def study() -> dict:  # Executa somente protocolo fixo.
    robust=compare(seeds=SEEDS)  # Executa F6 em novas sementes.
    pairs,ledgers=sensitivity(robust["rows"])  # Executa redução isolada.
    return {"protocol":PROTOCOL,"environment":{"python":python_version(),"platform":platform()},"seeds":SEEDS,"robustness":robust,"summary":summarize(robust["rows"]),"sensitivity":pairs,"sensitivity_ledgers":ledgers,"evaluator":evaluator_diagnostic(),"replay":replay()}  # Retém evidência.


def verify_saved(directory: Path) -> dict:  # Audita artefatos artificiais.
    if (directory/"FAILED.json").exists():  # Recusa parcial.
        raise ValueError("F7_FAILED")  # Sinaliza falha.
    marker=loads((directory/"COMPLETED.json").read_bytes())  # Recupera marcador.
    raw=(directory/"manifest.json").read_bytes()  # Lê manifesto.
    if marker!={"status":"F7_ARTIFICIAL_PERSISTED","manifest_sha256":sha256(raw).hexdigest()}:  # Confere marcador.
        raise ValueError("F7_MANIFEST")  # Rejeita divergência.
    manifest=loads(raw)  # Interpreta manifesto.
    if manifest.get("protocol")!=PROTOCOL or set(manifest.get("files",{}))!={"study.json","summary.json"}:  # Restringe inventário.
        raise ValueError("F7_INVENTORY")  # Recusa nomes arbitrários.
    for name,expected in manifest["files"].items():  # Percorre saídas.
        if sha256((directory/name).read_bytes()).hexdigest()!=expected:  # Confere hash.
            raise ValueError("F7_HASH")  # Detecta alteração.
    return marker  # Confirma integridade.


def save_study(directory: Path,commit: str) -> dict:  # Persiste uma execução nova.
    if not isinstance(commit,str) or not fullmatch("[0-9a-f]{40}",commit):  # Valida identificação.
        raise ValueError("F7_COMMIT")  # Recusa proveniência inválida.
    directory.mkdir(exist_ok=False)  # Não sobrescreve.
    try:  # Preserva parcial em falha.
        report=study()  # Executa apenas fixtures.
        report["source_commit"]=commit  # Registra commit declarado.
        files={"study.json":_write_exclusive(directory/"study.json",strict_json(report).encode("utf-8")),"summary.json":_write_exclusive(directory/"summary.json",strict_json({k:report[k] for k in ("protocol","environment","seeds","summary","sensitivity","evaluator")}).encode("utf-8"))}  # Grava relatório e resumo.
        manifest=_write_exclusive(directory/"manifest.json",strict_json({"protocol":PROTOCOL,"source_commit":commit,"files":files}).encode("utf-8"))  # Grava inventário.
        _write_exclusive(directory/"COMPLETED.json",strict_json({"status":"F7_ARTIFICIAL_PERSISTED","manifest_sha256":manifest}).encode("utf-8"))  # Marca conclusão.
        return verify_saved(directory)  # Reconfere bytes.
    except Exception as error:  # Preserva falha.
        try:  # Tenta registrar marcador.
            _write_exclusive(directory/"FAILED.json",strict_json({"status":"F7_FAILED","error_type":type(error).__name__}).encode("utf-8"))  # Não expõe mensagem.
        except OSError:  # Não mascara falha.
            pass  # Preserva exceção.
        raise  # Propaga erro.


def main() -> None:  # Oferece CLI sem dados de entrada.
    from argparse import ArgumentParser  # Importa parser.
    parser=ArgumentParser(description="F7 exclusivamente artificial")  # Define escopo.
    parser.add_argument("--run-name",required=True)  # Exige slug.
    args=parser.parse_args()  # Interpreta argumento.
    if not fullmatch("[A-Za-z0-9][A-Za-z0-9_-]{0,63}",args.run_name):  # Restringe nome.
        parser.error("run-name inválido")  # Recusa caminho.
    commit=current_commit()  # Confere HEAD e arquivos rastreados.
    parent=Path(__file__).resolve().parents[1]/"outputs"/"f7_artificial"  # Define saída ignorada.
    if parent.resolve()!=parent:  # Recusa redirecionamento.
        raise ValueError("F7_OUTPUT")  # Protege destino.
    parent.mkdir(parents=True,exist_ok=True)  # Cria pasta.
    print(strict_json(save_study(parent/args.run_name,commit)))  # Executa e verifica.


if __name__=="__main__":  # Executa somente por chamada explícita.
    main()  # Inicia F7.
