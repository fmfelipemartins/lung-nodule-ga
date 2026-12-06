"""Cobertura de nichos e avaliação discriminativa artificial F2/F4."""  # Delimita o escopo.
from collections import Counter  # Conta ocupações.
from dataclasses import replace  # Isola a ablação de mutação.
from math import dist, exp  # Calcula distâncias e escores.
from statistics import mean, median  # Resume populações completas.
from time import perf_counter  # Mede custo adicional.
from .evolution import Config, Proposal, Scale, evolve, fit_scale, ranking  # Reutiliza o núcleo integrado.
from .artificial import fixture, describe, comparators  # Reutiliza métricas.
from .artificial_fidelity import EnergySwap, sample_reference, evaluate, discrimination_metrics  # Mantém controles anteriores.
from .artificial_study import SEEDS  # Preserva sementes.

PROTOCOL = "A3-NICHE-DISC-v0.1"  # Identifica protocolo.
ARMS = ("empirical", "independent_marginals", "nsga2", "nsga2_no_mutation", "nsga2_energy_swap", "nsga2_niche")  # Mantém braços anteriores.


def nearest(row: tuple, centers: tuple) -> int:  # Atribui célula de Voronoi.
    return min(range(len(centers)), key=lambda i: (dist(row, centers[i]), i))  # Desempata pelo índice.


def fit_niches(reference_z: tuple, k: int = 4) -> tuple:  # Ajusta nichos determinísticos no treino.
    distinct = sorted(set(reference_z))  # Ordena pontos únicos.
    if type(k) is not int or not 1 <= k <= len(distinct):  # Valida quantidade.
        raise ValueError("NICHE_K")  # Recusa nichos impossíveis.
    centers = [distinct[0]]  # Inicializa por ordem lexicográfica.
    while len(centers) < k:  # Seleciona centros afastados.
        centers.append(max((r for r in distinct if r not in centers), key=lambda r: min(dist(r, c) for c in centers)))  # Usa farthest-first.
    for _ in range(50):  # Limita iterações de Lloyd.
        groups = [[] for _ in centers]  # Cria grupos.
        for row in reference_z:  # Mantém multiplicidades originais.
            groups[nearest(row, tuple(centers))].append(row)  # Atribui ponto.
        updated = [tuple(mean(col) for col in zip(*group)) if group else c for group,c in zip(groups,centers)]  # Atualiza médias ou mantém centro vazio.
        if updated == centers:  # Detecta convergência.
            break  # Encerra iteração.
        centers = updated  # Continua ajuste.
    return tuple(centers)  # Entrega centros fixos.


def quotas(counts: tuple[int, ...], size: int) -> tuple[int, ...]:  # Aloca população por maiores restos.
    total = sum(counts)  # Conta referência.
    if total <= 0 or size < 1 or any(c < 0 for c in counts):  # Valida entradas.
        raise ValueError("NICHE_QUOTA")  # Rejeita alocação indefinida.
    base = [size*c//total for c in counts]  # Calcula partes inteiras.
    order = sorted(range(len(counts)), key=lambda i: (-(size*counts[i]%total), i))  # Ordena restos sem erro de ponto flutuante.
    for i in order[:size-sum(base)]:  # Distribui unidades restantes.
        base[i] += 1  # Completa tamanho.
    return tuple(base)  # Retorna quotas inteiras.


class NicheSurvival:  # Intervenção exclusivamente na sobrevivência.
    def __init__(self, reference_z: tuple, size: int):  # Ajusta estado antes da evolução.
        self.centers = fit_niches(reference_z)  # Fixa quatro centros.
        self.counts = tuple(Counter(nearest(r,self.centers) for r in reference_z)[i] for i in range(len(self.centers)))  # Conta referência.
        self.target = quotas(self.counts,size)  # Define proporções-alvo.
        self.shortfall = []  # Registra insuficiência antes do preenchimento.
        self.seconds = 0.0  # Registra custo de seleção.

    def __call__(self, pool: list[Proposal], size: int, scale: Scale, reference_z: tuple) -> list[Proposal]:  # Aplica seleção estratificada.
        start = perf_counter()  # Inicia medição.
        keys = ranking(pool)  # Preserva ranking global NSGA-II.
        ordered = sorted(keys,key=keys.__getitem__)  # Ordena candidatos.
        groups = [[] for _ in self.centers]  # Cria nichos.
        for i in ordered:  # Percorre candidatos em ordem.
            groups[nearest(scale.transform(pool[i].genes),self.centers)].append(i)  # Atribui nicho fixo.
        chosen = {i for g,q in zip(groups,self.target) for i in g[:q]}  # Preenche quotas possíveis.
        missing = size-len(chosen)  # Conta insuficiência.
        self.shortfall.append(missing)  # Retém diagnóstico.
        chosen.update([i for i in ordered if i not in chosen][:missing])  # Completa por ranking global.
        self.seconds += perf_counter()-start  # Acumula tempo.
        return [pool[i] for i in ordered if i in chosen]  # Retorna sobreviventes em ordem estável.


def coverage(reference_z: tuple, population_z: tuple, centers: tuple) -> dict:  # Mede cobertura por população completa.
    rc = Counter(nearest(r,centers) for r in reference_z)  # Conta referência.
    pc = Counter(nearest(p,centers) for p in population_z)  # Conta população.
    occupied = [i for i in range(len(centers)) if rc[i]>0]  # Identifica nichos de referência.
    tv = .5*sum(abs(rc[i]/len(reference_z)-pc[i]/len(population_z)) for i in range(len(centers)))  # Calcula distância TV.
    return {"niche_tv":tv,"occupied_fraction":sum(pc[i]>0 for i in occupied)/len(occupied),"reverse_nearest_mean":mean(min(dist(r,p) for p in population_z) for r in reference_z),"unique_fraction":len(set(population_z))/len(population_z),"reference_counts":[rc[i] for i in range(len(centers))],"population_counts":[pc[i] for i in range(len(centers))]}  # Separa ocupação de proximidade.


def _sigmoid(x: float) -> float:  # Evita overflow da exponencial.
    return 1/(1+exp(-x)) if x>=0 else exp(x)/(1+exp(x))  # Usa forma numericamente estável.


def features(row: tuple, scale: Scale) -> tuple:  # Constrói atributos fixos do discriminador.
    x,y,z = scale.transform(row)  # Escalona com fixture.
    return (1.,x,y,z,x*x,y*y,z*z,x*y,x*z,y*z)  # Inclui termos quadráticos e interações.


def logistic_scores(reference_train: tuple, generated_train: tuple, test: tuple, scale: Scale) -> list[float]:  # Ajusta logística quadrática fixa.
    rows = [(features(row,scale),label) for label,points in enumerate((reference_train,generated_train)) for row in points]  # Cria treino balanceado.
    w = [0.0]*10  # Inicializa coeficientes.
    for _ in range(400):  # Executa orçamento fixo sem olhar teste.
        grad = [0.0]*10  # Inicializa gradiente.
        for x,label in rows:  # Percorre treino.
            error = _sigmoid(sum(a*b for a,b in zip(w,x)))-label  # Calcula resíduo.
            for j in range(10):  # Acumula derivadas.
                grad[j] += error*x[j]  # Soma contribuição.
        w = [v-.03*(g/len(rows)+(.01*v if j else 0)) for j,(v,g) in enumerate(zip(w,grad))]  # Aplica L2 sem penalizar intercepto.
    return [_sigmoid(sum(a*b for a,b in zip(w,features(row,scale)))) for row in test]  # Prediz sem reajuste.


def evaluate_logistic(rtrain: tuple, gtrain: tuple, rtest: tuple, gtest: tuple, scale: Scale) -> dict:  # Avalia em conjunto separado.
    scores = logistic_scores(rtrain,gtrain,rtest+gtest,scale)  # Ajusta uma vez.
    return discrimination_metrics(scores[:len(rtest)],scores[len(rtest):])  # Calcula BA e AUC.


def populations(seed: int, reference: tuple, scale: Scale) -> tuple:  # Executa quatro braços evolutivos.
    config = Config(seed=seed)  # Mantém configuração anterior.
    niche = NicheSurvival(tuple(scale.transform(r) for r in reference),config.population)  # Ajusta nichos de referência.
    energy = EnergySwap()  # Preserva variante anterior.
    arms = {"nsga2":evolve(reference,config),"nsga2_no_mutation":evolve(reference,replace(config,mutation=0.0)),"nsga2_energy_swap":evolve(reference,config,survivor=energy),"nsga2_niche":evolve(reference,config,survivor=niche)}  # Gera braços independentes.
    if any(result.proposals[:64]!=arms["nsga2"].proposals[:64] for result in arms.values()):  # Confere pareamento inicial.
        raise ArithmeticError("NICHE_G0")  # Recusa comparação incoerente.
    points = {**comparators(reference,64,seed),**{name:tuple(p.genes for p in r.final) for name,r in arms.items()}}  # Retém populações.
    diagnostics = {name:{"proposals":len(r.proposals),"evaluated":r.evaluated,"rejected":r.rejected,"seconds":r.evolution_seconds} for name,r in arms.items()}  # Registra custo.
    diagnostics["nsga2_niche"].update(target=niche.target,shortfall=niche.shortfall,selection_seconds=niche.seconds)  # Registra intervenção.
    return points,diagnostics  # Entrega dados artificiais e diagnóstico.


def study() -> dict:  # Executa piloto fixo.
    reference = fixture()  # Gera fixture integrada.
    scale = fit_scale(reference)  # Ajusta escala.
    rz = tuple(scale.transform(r) for r in reference)  # Transforma referência.
    centers = fit_niches(rz)  # Fixa mesma partição para todos os braços.
    rows, diagnostics = [], []  # Acumula resultados.
    for seed in SEEDS:  # Percorre blocos.
        test,dt = populations(seed,reference,scale)  # Gera teste.
        train,dr = populations(seed+1000,reference,scale)  # Gera treino separado.
        rtrain,rtest = sample_reference(seed+2000),sample_reference(seed+3000)  # Gera referências aleatórias.
        nt,ne = sample_reference(seed+4000),sample_reference(seed+5000)  # Gera controle negativo.
        pt,pe = tuple((x+4,y,z) for x,y,z in nt),tuple((x+4,y,z) for x,y,z in ne)  # Gera controle positivo deslocado.
        for arm in ARMS+("negative_control","positive_control"):  # Avalia todos os braços.
            tr,te = (train[arm],test[arm]) if arm in ARMS else (nt,ne) if arm=="negative_control" else (pt,pe)  # Seleciona conjuntos.
            row = {"seed":seed,"arm":arm,"knn":evaluate(rtrain,tr,rtest,te,scale),"logistic":evaluate_logistic(rtrain,tr,rtest,te,scale)}  # Avalia ambos sem realimentação.
            if arm in ARMS:  # Calcula métricas gerativas somente para geradores.
                metric = describe(reference,te,scale)  # Avalia referência de ajuste.
                row.update(energy_v=metric["energy_v"],energy_independent=describe(rtest,te,scale)["energy_v"],wasserstein_mean=mean(metric["wasserstein"]),novelty_median=median(metric["nearest"]),exact_match_rate=metric["exact_match_rate"],domain_violations=metric["domain_violations"],**coverage(rz,tuple(scale.transform(p) for p in te),centers))  # Avalia cobertura e qualidade.
            rows.append(row)  # Retém todas as condições.
        diagnostics.append({"seed":seed,"test":dt,"train":dr})  # Registra custos separados.
    return {"protocol":PROTOCOL,"rows":rows,"diagnostics":diagnostics,"centers":centers}  # Retorna relatório.
