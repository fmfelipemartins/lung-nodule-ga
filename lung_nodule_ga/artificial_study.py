"""Piloto F3/F2/F4 exclusivamente artificial, sem entrada de dados."""  # Delimita a trilha tecnológica.
from dataclasses import asdict, replace  # Permite ablação isolada.
from hashlib import sha256  # Identifica artefatos.
from json import loads  # Revalida serialização.
from pathlib import Path  # Delimita a custódia.
from re import fullmatch  # Valida identificadores.
from statistics import mean, median  # Resume métricas por população.
from subprocess import run as subprocess_run  # Identifica somente o commit Git.
from time import perf_counter  # Mede avaliação adicional.

from .artificial import describe, fixture, run, spearman, strict_json  # Reutiliza o motor integrado.
from .evolution import Config, Scale  # Recupera configuração e escala.

SEEDS = (11, 23, 47)  # Pré-especifica as três sementes artificiais.
ARMS = ("empirical", "independent_marginals", "nsga2", "nsga2_no_mutation")  # Define comparadores e ablação.
PROTOCOL = "A3-CONTROLS-v0.1"  # Identifica o desenho exploratório.


def _summary(metrics: dict) -> dict:  # Resume uma população inteira.
    return {"energy_v": metrics["energy_v"], "wasserstein_mean": mean(metrics["wasserstein"]), "nearest_median": median(metrics["nearest"]), "exact_match_rate": metrics["exact_match_rate"], "domain_violations": metrics["domain_violations"]}  # Preserva indicadores separados.


def _trajectory(report: dict, reference: tuple) -> list[dict]:  # Calcula diagnósticos de G0 e gerações subsequentes.
    ledger = report["proposals"]  # Recupera ledger completo.
    scale = Scale(**report["scale"])  # Reutiliza escala fixa.
    trajectory = []  # Acumula indicadores por geração.
    for generation, ids in enumerate(report["survival"]):  # Percorre todas as populações sobreviventes.
        members = [ledger[i] for i in ids]  # Identifica população completa.
        support = [p["costs"][0] for p in members]  # Recupera suporte.
        novelty = [-p["costs"][1] for p in members]  # Recupera novidade.
        trajectory.append({"generation": generation, "support_mean": mean(support), "novelty_mean": mean(novelty), "support_novelty_spearman": spearman(support, novelty), "unique_genes": len({tuple(p["genes"]) for p in members})})  # Resume sem realimentar o fitness.
    for generation in (0, len(trajectory) - 1):  # Avalia fidelidade nos dois extremos.
        genes = tuple(tuple(ledger[i]["genes"]) for i in report["survival"][generation])  # Recupera todos os genes.
        trajectory[generation]["quality"] = _summary(describe(reference, genes, scale))  # Calcula qualidade externa.
    return trajectory  # Entrega trajetória descritiva.


def study() -> dict:  # Executa protocolo fixo sem argumento de dados.
    start = perf_counter()  # Mede tempo do estudo.
    reference = fixture()  # Constrói referência matemática.
    runs = []  # Acumula cada bloco pareado.
    for seed in SEEDS:  # Mantém todas as sementes planejadas.
        baseline = Config(seed=seed)  # Usa configuração integrada.
        original = run(baseline)  # Executa referência evolutiva.
        no_mutation = run(replace(baseline, mutation=0.0))  # Altera exclusivamente a probabilidade de mutação.
        if original["survival"][0] != no_mutation["survival"][0] or original["proposals"][:baseline.population] != no_mutation["proposals"][:baseline.population]:  # Confere G0 pareada.
            raise ArithmeticError("F3_G0_DIVERGENTE")  # Interrompe comparação incoerente.
        if original["comparators"] != no_mutation["comparators"]:  # Confere controles iguais por bloco.
            raise ArithmeticError("F3_CONTROLES_DIVERGENTES")  # Rejeita comparação inconsistente.
        summary = {name: _summary(original["comparator_metrics"][name]) for name in ARMS[:2]}  # Resume controles.
        summary.update(nsga2=_summary(original["metrics"]), nsga2_no_mutation=_summary(no_mutation["metrics"]))  # Resume dois braços evolutivos.
        trajectories = {"nsga2": _trajectory(original, reference), "nsga2_no_mutation": _trajectory(no_mutation, reference)}  # Calcula trajetória externa.
        runs.append({"seed": seed, "summary": summary, "evolutions": {"nsga2": original, "nsga2_no_mutation": no_mutation}, "trajectories": trajectories})  # Retém resultados completos.
    return {"status": "ARTIFICIAL_COMPLETED", "protocol": PROTOCOL, "seeds": SEEDS, "arms": ARMS, "runs": runs, "study_seconds": perf_counter() - start}  # Identifica escopo e custo.


def summary_rows(result: dict) -> list[dict]:  # Constrói tabela de resultados por bloco.
    return [{"seed": block["seed"], "arm": arm, **block["summary"][arm], **({"evaluated": block["evolutions"][arm]["evaluated"], "rejected": block["evolutions"][arm]["rejected"]} if arm in block["evolutions"] else {})} for block in result["runs"] for arm in ARMS]  # Não trata métricas como replicações.


def _write_exclusive(path: Path, payload: bytes) -> str:  # Persiste bytes sem sobrescrever.
    with path.open("xb") as handle:  # Exige arquivo novo.
        handle.write(payload)  # Grava integralmente.
    if path.read_bytes() != payload:  # Reconfere o conteúdo recém-criado.
        raise IOError("F3_PERSISTENCIA")  # Não certifica escrita divergente.
    return sha256(payload).hexdigest()  # Retorna impressão dos bytes.


def save_study(directory: Path, commit: str) -> dict:  # Cria saída exclusiva para um estudo novo.
    if not isinstance(commit, str) or not fullmatch(r"[0-9a-f]{40}", commit):  # Exige identificador Git completo.
        raise ValueError("F3_COMMIT")  # Não inventa proveniência.
    directory.mkdir(exist_ok=False, parents=False)  # Recusa reutilizar qualquer diretório.
    try:  # Registra sucesso somente após todos os artefatos.
        result = study()  # Executa exclusivamente a fixture interna.
        result["source_commit"] = commit  # Registra commit declarado pelo chamador.
        payload = strict_json(result).encode("utf-8")  # Serializa ledger integral.
        if loads(payload)["status"] != "ARTIFICIAL_COMPLETED":  # Confere estado serializado.
            raise ArithmeticError("F3_STATUS")  # Rejeita resultado incompleto.
        files = {"study.json": _write_exclusive(directory / "study.json", payload)}  # Persiste estudo completo.
        summary = strict_json(summary_rows(result)).encode("utf-8")  # Serializa tabela derivada.
        files["summary.json"] = _write_exclusive(directory / "summary.json", summary)  # Persiste resumo.
        manifest = {"protocol": PROTOCOL, "source_commit": commit, "files_sha256": files}  # Registra inventário.
        manifest_sha = _write_exclusive(directory / "manifest.json", strict_json(manifest).encode("utf-8"))  # Persiste inventário.
        marker = {"status": "ARTIFICIAL_PERSISTED", "manifest_sha256": manifest_sha}  # Define marcador posterior.
        _write_exclusive(directory / "COMPLETED.json", strict_json(marker).encode("utf-8"))  # Marca conclusão.
        return marker  # Retorna somente após conferência.
    except Exception as error:  # Preserva falha e artefatos parciais.
        try:  # Tenta registrar falha sem mensagem potencialmente sensível.
            _write_exclusive(directory / "FAILED.json", strict_json({"status": "ARTIFICIAL_FAILED", "error_type": type(error).__name__}).encode("utf-8"))  # Sinaliza falha.
        except OSError:  # Não mascara erro original se disco indisponível.
            pass  # Mantém exceção principal.
        raise  # Propaga erro.


def verify_saved(directory: Path) -> dict:  # Audita exclusivamente o diretório artificial escolhido.
    if (directory / "FAILED.json").exists():  # Recusa execução marcada como falha.
        raise ValueError("F3_SAIDA_FALHA")  # Não interpreta parcial como sucesso.
    marker = loads((directory / "COMPLETED.json").read_bytes())  # Lê marcador de conclusão.
    manifest_bytes = (directory / "manifest.json").read_bytes()  # Lê inventário.
    if marker.get("status") != "ARTIFICIAL_PERSISTED" or sha256(manifest_bytes).hexdigest() != marker.get("manifest_sha256"):  # Confere marcador.
        raise ValueError("F3_MANIFESTO")  # Rejeita divergência.
    manifest = loads(manifest_bytes)  # Interpreta inventário.
    if manifest.get("protocol") != PROTOCOL or set(manifest.get("files_sha256", {})) != {"study.json", "summary.json"}:  # Restringe arquivos esperados.
        raise ValueError("F3_INVENTARIO")  # Evita caminhos arbitrários.
    for name, expected in manifest["files_sha256"].items():  # Verifica os dois artefatos.
        if sha256((directory / name).read_bytes()).hexdigest() != expected:  # Confere identidade.
            raise ValueError("F3_HASH")  # Rejeita alteração.
    return marker  # Confirma integridade, não autenticidade externa.


def current_commit() -> str:  # Identifica checkout sem ler dados de pesquisa.
    root = Path(__file__).resolve().parents[1]  # Ancora no repositório.
    result = subprocess_run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True, timeout=10)  # Consulta apenas HEAD.
    status = subprocess_run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=root, capture_output=True, text=True, check=True, timeout=10)  # Confere alterações rastreadas.
    if status.stdout.strip():  # Recusa execução com código rastreado modificado.
        raise ValueError("F3_CHECKOUT_MODIFICADO")  # Preserva atribuição ao commit.
    return result.stdout.strip()  # Entrega commit declarado pelo Git.


def main() -> None:  # Oferece execução explícita sem entrada de arquivos.
    from argparse import ArgumentParser  # Interpreta apenas nome da saída.
    parser = ArgumentParser(description="Piloto artificial A3; nenhuma entrada de dados.")  # Declara escopo.
    parser.add_argument("--run-name", required=True)  # Exige identificador de execução.
    args = parser.parse_args()  # Lê argumentos.
    if not fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.run_name):  # Restringe nome a slug.
        parser.error("run-name inválido")  # Impede caminhos arbitrários.
    root = Path(__file__).resolve().parents[1]  # Ancora saída no checkout.
    parent = root / "outputs" / "f3_artificial"  # Usa pasta excluída do Git.
    if parent.resolve() != parent:  # Rejeita redirecionamento por symlink.
        raise ValueError("F3_SAIDA_REDIRECIONADA")  # Protege destino.
    parent.mkdir(parents=True, exist_ok=True)  # Cria somente diretório de saída.
    destination = parent / args.run_name  # Define saída exclusiva.
    print(strict_json(save_study(destination, current_commit())))  # Executa e informa marcador.
    verify_saved(destination)  # Confere inventário final.


if __name__ == "__main__":  # Restringe execução à invocação explícita.
    main()  # Inicia piloto artificial.
