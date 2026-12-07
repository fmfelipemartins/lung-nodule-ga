"""Baselines estatísticos de F6, exclusivos para fixtures artificiais."""  # Delimita escopo.
from collections import defaultdict  # Agrupa categorias observadas.
from dataclasses import dataclass  # Registra parâmetros ajustados.
from math import exp, log, sqrt, isfinite  # Calcula densidades e fatoração.
from random import Random  # Isola sorteios.
from statistics import mean  # Calcula momentos.
from .evolution import in_domain  # Valida domínio artificial.

RIDGE = .01  # Regulariza covariância em unidades artificiais.


@dataclass(frozen=True)  # Congela parâmetros ajustados.
class Gaussian:  # Representa uma normal trivariada.
    center: tuple  # Armazena média.
    lower: tuple  # Armazena fator triangular de Cholesky.

    def draw(self, rng: Random) -> tuple:  # Gera observação correlacionada.
        z = tuple(rng.gauss(0,1) for _ in range(3))  # Sorteia normais padrão.
        return tuple(self.center[i]+sum(self.lower[i][j]*z[j] for j in range(i+1)) for i in range(3))  # Aplica transformação.


def fit_gaussian(rows: tuple) -> Gaussian:  # Ajusta normal completa por máxima verossimilhança regularizada.
    if not rows or any(len(r)!=3 or not in_domain(r) for r in rows):  # Confere entrada artificial.
        raise ValueError("F6_GAUSS_INPUT")  # Rejeita entrada inválida.
    return _fit_gaussian_numeric(rows)  # Preserva o contrato e o domínio A3.


def _fit_gaussian_numeric(rows: tuple) -> Gaussian:  # Ajuste numérico compartilhado, entrada validada pelo chamador.
    center = tuple(mean(c) for c in zip(*rows))  # Calcula média.
    cov = [[mean((r[i]-center[i])*(r[j]-center[j]) for r in rows)+(RIDGE if i==j else 0) for j in range(3)] for i in range(3)]  # Calcula covariância ML com ridge.
    lower = [[0.]*3 for _ in range(3)]  # Inicializa Cholesky.
    for i in range(3):  # Percorre linhas.
        for j in range(i+1):  # Percorre triângulo.
            value = cov[i][j]-sum(lower[i][k]*lower[j][k] for k in range(j))  # Remove contribuições anteriores.
            lower[i][j] = sqrt(value) if i==j else value/lower[j][j]  # Calcula fator.
    return Gaussian(center,tuple(map(tuple,lower)))  # Retorna modelo.


@dataclass(frozen=True)  # Congela parâmetros EM.
class Mixture:  # Representa mistura diagonal de três normais.
    weights: tuple  # Armazena pesos.
    centers: tuple  # Armazena médias.
    variances: tuple  # Armazena variâncias diagonais.
    log_likelihood: tuple  # Registra trajetória observada.

    def draw(self,rng: Random) -> tuple:  # Sorteia componente e genes.
        i=rng.choices(range(3),weights=self.weights,k=1)[0]  # Seleciona componente.
        return tuple(rng.gauss(m,sqrt(v)) for m,v in zip(self.centers[i],self.variances[i]))  # Gera contínuos.


def fit_mixture(rows: tuple) -> Mixture:  # Ajusta mistura diagonal com EM fixo.
    if len(rows)<6 or any(len(r)!=3 or not in_domain(r) for r in rows):  # Confere referência.
        raise ValueError("F6_GMM_INPUT")  # Recusa referência incompatível.
    return _fit_mixture_numeric(rows)  # Preserva o contrato e o domínio A3.


def _fit_mixture_numeric(rows: tuple, *, check_final: bool = False) -> Mixture:  # Compartilha EM sem mudar o caminho histórico.
    ordered=sorted(rows)  # Ordena por primeiro gene e desempates.
    groups=[ordered[i*len(rows)//3:(i+1)*len(rows)//3] for i in range(3)]  # Inicializa grupos por tercis.
    centers=[tuple(mean(c) for c in zip(*g)) for g in groups]  # Inicializa médias.
    variances=[tuple(max(RIDGE,mean((r[j]-m[j])**2 for r in g)) for j in range(3)) for g,m in zip(groups,centers)]  # Inicializa variâncias.
    weights=[len(g)/len(rows) for g in groups]  # Inicializa pesos.
    history=[]  # Retém verossimilhança sem constante comum.
    for step in range(51):  # Executa 50 atualizações e diagnóstico final.
        resp=[]  # Acumula responsabilidades.
        ll=0.  # Acumula log-verossimilhança.
        for r in rows:  # Percorre referência.
            scores=[log(w)-.5*sum(log(v)+(x-m)**2/v for x,m,v in zip(r,c,var)) for w,c,var in zip(weights,centers,variances)]  # Calcula log densidade sem constante.
            peak=max(scores)  # Estabiliza exponenciais.
            mass=[exp(s-peak) for s in scores]  # Calcula pesos não normalizados.
            total=sum(mass)  # Normaliza.
            resp.append(tuple(x/total for x in mass))  # Registra responsabilidades.
            ll+=peak+log(total)  # Acumula log-verossimilhança.
        history.append(ll)  # Registra etapa.
        if step==50:  # Encerra após diagnóstico final.
            if check_final and min(sum(r[i] for r in resp) for i in range(3)) < 1e-8:  # Confere massa final apenas no novo caminho.
                raise ArithmeticError("F6_GMM_EMPTY")  # Interrompe ajuste colapsado.
            break  # Não atualiza novamente.
        totals=[sum(r[i] for r in resp) for i in range(3)]  # Calcula massas dos componentes.
        if min(totals)<1e-8:  # Detecta colapso.
            raise ArithmeticError("F6_GMM_EMPTY")  # Não substitui componentes retrospectivamente.
        weights=[x/len(rows) for x in totals]  # Atualiza pesos.
        centers=[tuple(sum(q[i]*r[j] for r,q in zip(rows,resp))/totals[i] for j in range(3)) for i in range(3)]  # Atualiza médias.
        variances=[tuple(max(RIDGE,sum(q[i]*(r[j]-centers[i][j])**2 for r,q in zip(rows,resp))/totals[i]) for j in range(3)) for i in range(3)]  # Atualiza variâncias com piso.
    return Mixture(tuple(weights),tuple(centers),tuple(variances),tuple(history))  # Entrega parâmetros.


@dataclass(frozen=True)  # Congela distribuição condicional.
class Conditional:  # Modela P(ordinal,nominal) P(continuos|par).
    pairs: tuple  # Pares discretos observados.
    weights: tuple  # Frequências suavizadas.
    models: tuple  # Gaussianas condicionais.
    rare: tuple  # Pares com covariância agrupada.

    def draw(self,rng: Random) -> tuple:  # Gera genótipo misto.
        i=rng.choices(range(len(self.pairs)),weights=self.weights,k=1)[0]  # Seleciona par observado.
        return self.models[i].draw(rng)+self.pairs[i]  # Preserva tipos discretos.


def fit_conditional(rows: tuple) -> Conditional:  # Ajusta baseline mista.
    from .artificial_mixed import valid  # Reutiliza validação tipada.
    if not rows or not all(valid(r) for r in rows):  # Confere referência.
        raise ValueError("F6_COND_INPUT")  # Rejeita entrada incompatível.
    groups=defaultdict(list)  # Agrupa por par discreto.
    for r in rows:  # Percorre observações.
        groups[r[3:]].append(r[:3])  # Separa contínuos.
    pooled=fit_gaussian(tuple(r[:3] for r in rows))  # Ajusta covariância agrupada.
    pairs=tuple(sorted(groups))  # Fixa ordem.
    models=[]  # Armazena modelos.
    for pair in pairs:  # Percorre pares observados.
        group=tuple(groups[pair])  # Recupera grupo.
        local=fit_gaussian(group)  # Ajusta média e covariância local.
        models.append(local if len(group)>=5 else Gaussian(local.center,pooled.lower))  # Usa covariância agrupada para grupo raro.
    return Conditional(pairs,tuple(len(groups[p])+1 for p in pairs),tuple(models),tuple(p for p in pairs if len(groups[p])<5))  # Suaviza somente suporte observado.


def sample(model,seed: int,validator,size: int=64,limit: int=6400) -> tuple:  # Gera população completa com rejeição explícita.
    if type(size) is not int or type(limit) is not int or not 1<=size<=limit:  # Confere orçamento.
        raise ValueError("F6_SAMPLE_LIMIT")  # Recusa orçamento inválido.
    rng=Random(seed)  # Isola sorteio.
    accepted=[]  # Acumula válidos.
    for attempt in range(1,limit+1):  # Limita propostas.
        row=model.draw(rng)  # Gera candidato.
        if validator(row):  # Confere domínio.
            accepted.append(row)  # Retém candidato.
        if len(accepted)==size:  # Confere completude.
            return tuple(accepted),attempt  # Retorna população e propostas.
    raise ArithmeticError("F6_SAMPLE_EXHAUSTED")  # Não retorna subconjunto favorável.
