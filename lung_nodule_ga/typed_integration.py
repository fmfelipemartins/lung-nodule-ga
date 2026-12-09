"""Integração tipada T3.4, exclusivamente para fixtures artificiais."""  # Não autoriza processamento real.
from collections import defaultdict  # Agrupa somente perfis observados.
from dataclasses import dataclass, fields  # Congela contratos e limites.
from functools import wraps  # Preserva assinaturas.
from math import comb, dist, isclose, isfinite, sqrt  # Calcula geometria e orçamento.
from random import Random  # Mantém RNG privado.
from statistics import mean  # Calcula custos e médias locais.
from time import perf_counter  # Mede operações separadamente.

from . import integration as adapter  # Usa a fronteira de treino existente.
from . import artificial_baselines as numeric  # Reutiliza Gaussiana 3D.
from .evolution import ranking, tournament, survive  # Preserva seleção NSGA-II.
from .split import PartitionView, PartitionReceipt  # Tipos da seleção.

Row = adapter.Row  # Genes brutos ou z com discretos intactos.
Rows = tuple[Row, ...]  # Preserva ordem e multiplicidade.
Embedding = tuple[float, ...]  # Vetor determinístico de distância.


class TypedError(ValueError):  # Erro sem dados de entrada.
    def __init__(self, code: str):  # Recebe código fixo.
        self.code = code  # Permite auditoria.
        super().__init__(code)  # Não divulga valores.


def _require(condition, code):  # Verifica invariante.
    if not condition:  # Interrompe se incompatível.
        raise TypedError(code)  # Sem reparação.


def _guard(code):  # Sanitiza falhas estruturais e numéricas.
    def decorate(function):  # Recebe fronteira.
        @wraps(function)  # Preserva assinatura.
        def call(*args, **kwargs):  # Executa operação integral.
            try:  # Protege dados.
                return function(*args, **kwargs)  # Retorna somente sucesso.
            except TypedError:  # Preserva código interno.
                raise  # Propaga erro sanitizado.
            except (ValueError, TypeError, ArithmeticError, AttributeError, KeyError, IndexError, RecursionError):  # Encapsula falhas previsíveis.
                raise TypedError(code) from None  # Suprime conteúdo externo.
        return call  # Entrega fronteira.
    return decorate  # Entrega decorador.


def _number(x):  # Valida escalar estrito.
    try:  # Protege representabilidade.
        return type(x) in (float,int) and isfinite(x)  # Exclui bool.
    except (OverflowError,TypeError):  # Recusa inteiro excessivo.
        return False  # Não converte entrada.


def _integer(x,lo,hi):  # Valida limite inteiro.
    return type(x) is int and lo<=x<=hi  # Exclui bool.


@_guard("TYP-E001")  # Confere descritor canônico.
def _spec(spec):  # Recusa recortes fora do contrato.
    spec = adapter._canonical_spec(spec)  # Reutiliza validação exata T3.2.
    _require(spec.name in ("R-SEM","R-MIX","R-SEM9"),"TYP-E001")  # Exclui GEO.
    return spec  # Entrega descritor conhecido.


@dataclass(frozen=True,repr=False)  # Protege parâmetros.
class TypedDomain:  # Domínio de emissão.
    spec: adapter.RepresentationSpec  # Recorte canônico.
    lower: tuple  # Limites brutos.
    upper: tuple  # Limites brutos.

    @_guard("TYP-E002")  # Sanitiza domínio malformado.
    def __post_init__(self):  # Valida domínio.
        spec = _spec(self.spec)  # Confere recorte.
        n = 3 if spec.name=="R-MIX" else 0  # Deriva contínuos.
        _require(type(self.lower) is tuple and type(self.upper) is tuple and len(self.lower)==len(self.upper)==n,"TYP-E002")  # Exige limites exatos.
        _require(all(_number(a) and _number(b) and a<b and _number(b-a) for a,b in zip(self.lower,self.upper,strict=True)),"TYP-E002")  # Amplitude finita positiva.

    @property  # Deriva dimensão.
    def continuous(self):  # Conta eixos.
        return 3 if self.spec.name=="R-MIX" else 0  # Não estima por dados.

    @property  # Deriva dimensão do embedding.
    def dimension(self):  # Expande nominais completos.
        return sum(len(g.reference_domain) if g.nature=="nominal" else 1 for g in self.spec.genes)  # Deriva os eixos do contrato, incluindo one-hot.

    def contains(self,row: Row) -> bool:  # Valida sem coerção.
        if type(row) is not tuple or len(row)!=len(self.spec.genes):  # Confere forma.
            return False  # Recusa forma.
        for i,(x,g) in enumerate(zip(row,self.spec.genes,strict=True)):  # Percorre genes.
            if g.nature=="continuous":  # Confere medida.
                if not _number(x) or not self.lower[i]<=x<=self.upper[i]:  # Verifica intervalo.
                    return False  # Recusa emissão.
            elif type(x) is not int or x not in g.reference_domain:  # Confere discreto.
                return False  # Não converte.
        return True  # Linha admissível.

    @_guard("TYP-E002")  # Valida entrada.
    def embed(self,row: Row) -> Embedding:  # Constrói distância sem ajuste.
        _require(self.contains(row),"TYP-E002")  # Exige domínio válido.
        p = len(self.spec.genes)  # Peso uniforme por gene.
        values = []  # Acumula coordenadas.
        for i,(x,g) in enumerate(zip(row,self.spec.genes,strict=True)):  # Preserva ordem.
            if g.nature=="continuous":  # Normaliza por amplitude.
                values.append(((x-self.lower[i])/(self.upper[i]-self.lower[i]))/sqrt(p))  # Duas divisões.
            elif g.nature=="ordinal":  # Usa níveis equidistantes artificiais.
                values.append((x-1)/(4*sqrt(p)))  # Normaliza.
            else:  # Codifica sem ordem aritmética.
                values.extend(float(x==v)/sqrt(2*p) for v in g.reference_domain)  # One-hot com peso por gene.
        _require(len(values)==self.dimension and all(_number(x) for x in values),"TYP-E003")  # Confere dimensão e finitude.
        return tuple(values)  # Congela embedding.


_LIMITS = {"reference":(6,8192),"population":(2,256),"generations":(0,1000),"proposals":(1,100000),"fitness_distances":(1,10000000),"dominance_pairs":(0,20000000),"profiles":(1,8192),"mean_terms":(0,49152),"covariance_terms":(0,147456),"factorizations":(0,8193),"sampling_attempts":(1,6400),"quality_distances":(1,10000000),"contingency_terms":(1,1000000),"knn_distances":(1,1000000),"gradient_terms":(1,3000000),"auc_pairs":(1,1000000)}  # Tetos do contrato.


@dataclass(frozen=True)  # Configuração de engenharia.
class TypedBudget:  # Limites efetivos.
    reference: int=8192  # Linhas.
    population: int=256  # Saída.
    generations: int=1000  # Ciclos.
    proposals: int=100000  # Ledger.
    fitness_distances: int=10000000  # Distâncias.
    dominance_pairs: int=20000000  # Pares planejados.
    profiles: int=8192  # Perfis observados.
    mean_terms: int=49152  # Contribuições de médias.
    covariance_terms: int=147456  # Produtos centrados.
    factorizations: int=8193  # Fatores 3D.
    sampling_attempts: int=6400  # Tentativas condicionais.
    quality_distances: int=10000000  # Distâncias de qualidade.
    contingency_terms: int=1000000  # Contingências.
    knn_distances: int=1000000  # Distâncias kNN.
    gradient_terms: int=3000000  # Gradiente.
    auc_pairs: int=1000000  # Pares por avaliador.

    def __post_init__(self):  # Confere limites.
        _require(all(_integer(getattr(self,k),*v) for k,v in _LIMITS.items()),"TYP-E004")  # Não permite ampliar tetos.


@dataclass(frozen=True)  # Configuração explícita.
class TypedConfig:  # Parâmetros por evolução.
    population: int  # N.
    generations: int  # G.
    seed: int  # RNG local.
    k: int  # Vizinhança.
    crossover: float  # Probabilidade.
    mutation: float  # Probabilidade por gene.
    sigma: float  # Desvio robusto.

    def __post_init__(self):  # Valida configuração.
        _require(_integer(self.population,2,256) and _integer(self.generations,0,1000) and _integer(self.seed,0,2**64-1) and _integer(self.k,1,4096),"TYP-E004")  # Inteiros estritos.
        _require(all(_number(x) and 0<=x<=1 for x in (self.crossover,self.mutation)) and _number(self.sigma) and self.sigma>=0,"TYP-E004")  # Operadores.


@dataclass(frozen=True,repr=False)  # Protege referência.
class TypedTrainingContext:  # Contexto somente de treino.
    reference: adapter.TrainingReference  # Genes brutos.
    domain: TypedDomain  # Domínio e spec.
    transform: adapter.ContinuousTransform  # Ajuste T3.2.
    reference_z: Rows  # Escala robusta.
    embeddings: tuple[Embedding,...]  # Geometria determinística.
    budget: TypedBudget  # Tetos congelados.
    fit_seconds: float  # Tempo de preparo.


def _budget(context,budget=None):  # Confere orçamento de consumo.
    _require(type(context) is TypedTrainingContext and type(context.budget) is TypedBudget,"TYP-E001")  # Recusa contexto alheio.
    context.budget.__post_init__()  # Revalida teto.
    chosen = context.budget if budget is None else budget  # Escolhe limite efetivo.
    _require(type(chosen) is TypedBudget,"TYP-E004")  # Confere tipo.
    chosen.__post_init__()  # Revalida.
    _require(all(getattr(chosen,f.name)<=getattr(context.budget,f.name) for f in fields(TypedBudget)),"TYP-E004")  # Não amplia.
    return chosen  # Retorna limites.


@_guard("TYP-E001")  # Protege fronteira.
def _raw(context,budget=None):  # Revalida relação sem novo ajuste.
    limits = _budget(context,budget)  # Confere contexto e orçamento efetivo.
    _require(type(context.reference) is adapter.TrainingReference and type(context.domain) is TypedDomain,"TYP-E001")  # Tipos.
    spec = _spec(context.reference.spec)  # Recorte.
    context.domain.__post_init__()  # Revalida domínio.
    _require(context.domain.spec==spec and type(context.reference.inspection_rows) is tuple,"TYP-E001")  # Compatibilidade.
    _require(6<=len(context.reference.inspection_rows)<=limits.reference,"TYP-E004")  # Limita antes de percorrer.
    try:  # Protege inspeção.
        rows = context.reference.generator_rows()  # Bloqueia exceções.
    except adapter.IntegrationError:  # Não divulga linhas.
        raise TypedError("TYP-E002") from None  # Rejeita referência integral.
    _require(all(context.domain.contains(r) for r in rows),"TYP-E002")  # Domínio bruto.
    _require(type(context.transform) is adapter.ContinuousTransform and context.transform.spec==spec and type(context.reference_z) is tuple and type(context.embeddings) is tuple and len(rows)==len(context.reference_z)==len(context.embeddings),"TYP-E003")  # Estrutura congelada.
    _require(_number(context.fit_seconds) and context.fit_seconds>=0,"TYP-E008")  # Tempo.
    for r,z,e in zip(rows,context.reference_z,context.embeddings,strict=True):  # Confere relação.
        try:  # Valida escala.
            expected = context.transform.transform(r)  # Não refaz fit.
            restored = context.transform.inverse(z)  # Confere round-trip.
        except adapter.IntegrationError:  # Encapsula.
            raise TypedError("TYP-E003") from None  # Falha de escala.
        n = context.domain.continuous  # Eixos contínuos.
        _require(type(z) is tuple and expected==z and all(isclose(a,b,rel_tol=1e-12,abs_tol=1e-12) for a,b in zip(r[:n],restored[:n],strict=True)) and r[n:]==restored[n:] and type(e) is tuple and all(_number(v) for v in e) and e==context.domain.embed(r),"TYP-E003")  # Rejeita adulteração.
    return rows  # Referência completa.


@_guard("TYP-E001")  # Sanitiza preparo.
def prepare_typed(view: PartitionView,receipt: PartitionReceipt,schema: dict,representation: dict,*,recorte: str,domain: TypedDomain,budget: TypedBudget):  # Projeta somente treino.
    _require(type(recorte) is str and recorte in ("R-SEM","R-MIX","R-SEM9") and type(domain) is TypedDomain and type(budget) is TypedBudget,"TYP-E001")  # Recorte explícito.
    domain.__post_init__()  # Confere domínio.
    budget.__post_init__()  # Confere teto.
    _require(domain.spec.name==recorte,"TYP-E001")  # Não combina recortes.
    reference,evidence = adapter.prepare_reference(view,receipt,schema,representation,recorte)  # Valida recibo.
    _require(type(reference) is adapter.TrainingReference and type(reference.inspection_rows) is tuple,"TYP-E001")  # Confere referência projetada.
    _require(6<=len(reference.inspection_rows)<=budget.reference,"TYP-E004")  # Recusa excesso antes da inspeção/fit.
    try:  # Protege exceção documental.
        rows = reference.generator_rows()  # Não descarta código 5.
    except adapter.IntegrationError:  # Sanitiza.
        raise TypedError("TYP-E002") from None  # Bloqueia integral.
    _require(6<=len(rows)<=budget.reference,"TYP-E004")  # Cardinalidade.
    _require(all(domain.contains(r) for r in rows),"TYP-E002")  # Antes do ajuste.
    start = perf_counter()  # Mede preparo.
    try:  # Ajuste único.
        transform = adapter.fit_transform(reference)  # Identidade SEM.
        z = tuple(transform.transform(r) for r in rows)  # Escala congelada.
        embedding = tuple(domain.embed(r) for r in rows)  # Distância independente.
    except adapter.IntegrationError:  # Encapsula overflow.
        raise TypedError("TYP-E003") from None  # Não corrige.
    ctx = TypedTrainingContext(reference,domain,transform,z,embedding,budget,perf_counter()-start)  # Congela.
    _raw(ctx)  # Audita consistência.
    return ctx,evidence  # Separa custódia.


def _preflight(config,m,budget,continuous):  # Valida custo.
    _require(type(config) is TypedConfig and type(budget) is TypedBudget,"TYP-E004")  # Contratos.
    config.__post_init__()  # Revalida parâmetros.
    budget.__post_init__()  # Revalida teto.
    n,g = config.population,config.generations  # Dimensões.
    p = n*(g+1)  # Propostas.
    pairs = g*(comb(n,2)+comb(2*n,2))  # Limite Pareto.
    _require(_integer(m,6,budget.reference) and config.k<=m and n<=budget.population and g<=budget.generations and p<=budget.proposals and p*m<=budget.fitness_distances and pairs<=budget.dominance_pairs and (continuous==3 or config.sigma==0),"TYP-E004")  # Antes de evoluir.
    return p,p*m,pairs  # Contabilidade.


@_guard("TYP-E003")  # Protege custo.
def _objective(row,reference,k):  # Suporte e novidade no embedding.
    _require(_integer(k,1,len(reference)),"TYP-E004")  # Vizinhança.
    ds = sorted(dist(row,r) for r in reference)  # Mantém duplicatas.
    _require(all(_number(d) for d in ds),"TYP-E003")  # Finitude.
    return mean(ds[:k]),-ds[0]  # Minimiza dois custos.


@_guard("TYP-E003")  # Protege aritmética.
def _vary(first,second,context,config,rng):  # Varia por tipo na ordem do contrato.
    n = context.domain.continuous  # Eixos contínuos.
    active = rng.random()<config.crossover  # Bernoulli único.
    alpha = rng.random() if active and n else None  # SEM não consome alfa.
    donors = tuple(rng.randrange(2) if active else 0 for _ in range(len(context.domain.spec.genes)-n))  # Um doador por gene discreto.
    mask = tuple(rng.random()<config.mutation for _ in first)  # Sorteia máscaras antes das mutações.
    a,b = (context.transform.transform(first),context.transform.transform(second)) if n else (first,second)  # Escala sem fit; SEM identidade.
    z = list(a)  # Começa no primeiro pai.
    for i in range(n):  # Contínuos.
        if alpha is not None:  # Combinação convexa.
            z[i] = (1-alpha)*a[i]+alpha*b[i]  # Mantém alfa único.
    for i,donor in enumerate(donors,n):  # Discretos.
        z[i] = (first,second)[donor][i]  # Herança sem interpolação.
    for i,gene in enumerate(context.domain.spec.genes):  # Muta em ordem canônica.
        if not mask[i]:  # Gene não selecionado.
            continue  # Preserva.
        if gene.nature=="continuous":  # Perturba em z.
            z[i] += rng.gauss(0,config.sigma)  # Mesmo sigma explícito.
        else:  # Escolhe vizinho ou outra categoria.
            choices = tuple(x for x in gene.reference_domain if x!=z[i] and (gene.nature=="nominal" or abs(x-z[i])==1))  # Somente valores válidos.
            z[i] = rng.choice(choices)  # Escolha uniforme.
    _require(all(_number(x) for x in z),"TYP-E003")  # Overflow não é rejeição ordinária.
    if n and any(z[i]!=a[i] for i in range(n)):  # Inverte somente se mudou.
        raw = list(context.transform.inverse(tuple(z)))  # Recupera escala bruta.
        for i in range(n):  # Restaura cópias.
            if z[i]==a[i]:  # Igualdade exata em z.
                raw[i] = first[i]  # Evita round-trip da cópia.
    else:  # Nenhum contínuo alterado.
        raw = list(first[:n])+z[n:]  # SEM não faz inversa.
    _require(all(_number(x) for x in raw),"TYP-E003")  # Confere finitude.
    row = tuple(raw)  # Congela.
    return row,alpha,donors,mask,row==first  # Retém genealogia.


@dataclass(frozen=True,repr=False)  # Protege genes.
class TypedProposal:  # Evento evolutivo.
    id: int  # Identidade.
    generation: int  # Nascimento.
    genes: Row  # Genes brutos.
    costs: tuple | None  # Dois objetivos ou ausência.
    parents: tuple | None=None  # Pais.
    source: int | None=None  # Índice G0.
    alpha: float | None=None  # Coeficiente contínuo.
    donors: tuple=()  # Doadores discretos.
    mask: tuple=()  # Máscara.
    unchanged: bool=False  # Igualdade com pai.
    rejection: str | None=None  # Rejeição finita.


@dataclass(frozen=True,repr=False)  # Protege ledger.
class TypedEvolutionResult:  # Resultado integral.
    config: TypedConfig  # Parâmetros.
    transform: adapter.ContinuousTransform  # Escala.
    proposals: tuple[TypedProposal,...]  # Ledger.
    generations: tuple[tuple[int,...],...]  # Sobreviventes.
    final: tuple[TypedProposal,...]  # População.
    fitness_distances: int  # Custo observado.
    dominance_pairs_bound: int  # Teto planejado.
    evolution_seconds: float  # Tempo.

    @property  # Deriva contagem.
    def evaluated(self):  # Propostas válidas.
        return sum(q.costs is not None for q in self.proposals)  # Inclui G0.

    @property  # Deriva contagem.
    def rejected(self):  # Propostas rejeitadas.
        return sum(q.rejection is not None for q in self.proposals)  # Sem retry.


@_guard("TYP-E008")  # Protege integridade do motor.
def evolve_typed(context: TypedTrainingContext,config: TypedConfig) -> TypedEvolutionResult:  # Integra NSGA-II puro.
    rows = _raw(context)  # Revalida referência.
    p,bound,pairs = _preflight(config,len(rows),context.budget,context.domain.continuous)  # Preflight.
    rng = Random(config.seed)  # RNG privado.
    start = perf_counter()  # Mede.
    ledger = []  # Todos os eventos.
    for i in range(config.population):  # G0.
        source = rng.randrange(len(rows))  # Reamostra linha.
        ledger.append(TypedProposal(i,0,rows[source],_objective(context.embeddings[source],context.embeddings,config.k),source=source,mask=(False,)*len(rows[source]),unchanged=True))  # Preserva bruto.
    population = ledger.copy()  # G0.
    history = [tuple(q.id for q in population)]  # Estado inicial.
    for g in range(1,config.generations+1):  # Gerações.
        keys = ranking(population)  # Núcleo histórico.
        children = []  # Filhos válidos.
        for _ in range(config.population):  # Uma proposta por vaga.
            a = tournament(population,keys,rng)  # Primeiro pai.
            b = tournament(population,keys,rng)  # Segundo pai.
            row,alpha,donors,mask,unchanged = _vary(a.genes,b.genes,context,config,rng)  # Variação.
            _require(type(row) is tuple and len(row)==len(a.genes) and all(_number(x) for x in row),"TYP-E003")  # Erro numérico aborta.
            valid = context.domain.contains(row)  # Domínio bruto.
            cost = _objective(context.domain.embed(row),context.embeddings,config.k) if valid else None  # Só válidos.
            item = TypedProposal(len(ledger),g,row,cost,(a.id,b.id),alpha=alpha,donors=donors,mask=mask,unchanged=unchanged,rejection=None if valid else "TYP-DOMAIN")  # Registra evento.
            ledger.append(item)  # Inclui rejeitados.
            if valid:  # Seleciona apenas válidos.
                children.append(item)  # Candidato.
        if children:  # Preserva pais se todos rejeitados.
            population = survive(population+children,config.population)  # Elitismo histórico.
        history.append(tuple(q.id for q in population))  # Registra sobreviventes.
    evaluated = sum(q.costs is not None for q in ledger)  # Contador efetivo.
    result = TypedEvolutionResult(config,context.transform,tuple(ledger),tuple(history),tuple(population),evaluated*len(rows),pairs,perf_counter()-start)  # Congela.
    _require(len(ledger)==p and result.evaluated+result.rejected==p and result.fitness_distances<=bound and len(history)==config.generations+1,"TYP-E008")  # Confere contagem.
    for g,ids in enumerate(history):  # Valida estados.
        _require(len(ids)==len(set(ids))==config.population and all(ledger[i].generation<=g and ledger[i].costs is not None and context.domain.contains(ledger[i].genes) for i in ids),"TYP-E008")  # N válidos.
    for i,q in enumerate(ledger):  # Valida eventos.
        _require(q.id==i and (q.costs is None)==(q.rejection is not None) and len(q.mask)==len(q.genes) and all(type(v) is bool for v in q.mask),"TYP-E008")  # Identidade.
        if q.generation==0:  # G0.
            _require(q.parents is None and q.donors==() and q.alpha is None and _integer(q.source,0,len(rows)-1) and q.genes==rows[q.source],"TYP-E008")  # Fonte exata.
        else:  # Descendente.
            _require(q.source is None and q.parents is not None and all(v in history[q.generation-1] for v in q.parents) and len(q.donors)==len(context.domain.spec.genes)-context.domain.continuous and all(_integer(v,0,1) for v in q.donors) and q.unchanged==(q.genes==ledger[q.parents[0]].genes),"TYP-E008")  # Pais e doadores.
    _require(tuple(q.id for q in result.final)==history[-1],"TYP-E008")  # Final.
    return result  # Sucesso integral.


@dataclass(frozen=True,repr=False)  # Protege parâmetros.
class TypedBaseline:  # Modelo vinculado.
    context: TypedTrainingContext  # Identidade de ajuste.
    method: str  # Método.
    profiles: tuple=()  # Suporte observado.
    weights: tuple=()  # Frequências +1.
    models: tuple=()  # Gaussianas condicionais.
    rare: tuple=()  # Flags por perfil.
    mean_terms: int=0  # Contador.
    covariance_terms: int=0  # Contador.
    factorizations: int=0  # Contador.
    fit_seconds: float=0.  # Tempo.


@dataclass(frozen=True,repr=False)  # Protege população.
class TypedSample:  # Emissão completa.
    method: str  # Rótulo.
    population: Rows  # Saída.
    attempts: int  # Tentativas.
    accepted: int  # Aceitas.
    rejected: int  # Rejeitadas.
    fallback_attempted: int  # Grupos raros sorteados.
    fallback_accepted: int  # Raros aceitos.
    sampling_seconds: float  # Tempo.


def _groups(context,rows):  # Agrupa por perfil observado.
    n = context.domain.continuous  # Offset.
    groups = defaultdict(list)  # Não enumera produto.
    for raw,z in zip(rows,context.reference_z,strict=True):  # Preserva multiplicidade.
        groups[raw[n:]].append(z[:n])  # Agrupa contínuos.
    return groups  # Grupos observados.


def _fit_counts(context,groups,limits):  # Preflight antes de ajuste numérico.
    m = sum(map(len,groups.values()))  # Cardinalidade.
    q = len(groups)  # Perfis.
    frequent = [len(v) for v in groups.values() if len(v)>=5]  # Grupos locais.
    means,cov,factors = (6*m,9*(m+sum(frequent)),1+len(frequent)) if context.domain.continuous else (0,0,0)  # Contabilidade aprovada.
    _require(1<=q<=min(m,limits.profiles) and m<=limits.reference and means<=limits.mean_terms and cov<=limits.covariance_terms and factors<=limits.factorizations,"TYP-E004")  # Recusa excesso.
    return means,cov,factors  # Contadores.


def _validate_model(context,model,rows):  # Revalida vínculo e parâmetros.
    _require(type(model) is TypedBaseline and model.context is context,"TYP-E001")  # Identidade.
    _require(type(model.method) is str,"TYP-E005")  # Rótulo estrito.
    _require(all(type(v) is int and v>=0 for v in (model.mean_terms,model.covariance_terms,model.factorizations)),"TYP-E005")  # Contadores estritos.
    _require(_number(model.fit_seconds) and model.fit_seconds>=0,"TYP-E005")  # Tempo.
    if model.method in ("empirical","independent_marginals"):  # Sem ajuste.
        _require((model.profiles,model.weights,model.models,model.rare)==((),(),(),()) and (model.mean_terms,model.covariance_terms,model.factorizations)==(0,0,0),"TYP-E005")  # Recusa objeto forjado.
        return  # Método sem parâmetros.
    groups = _groups(context,rows)  # Reconta suporte.
    profiles = tuple(sorted(groups))  # Ordem fixa.
    counts = _fit_counts(context,groups,context.budget)  # Confere contabilidade.
    _require(type(model.profiles) is tuple and all(type(p) is tuple and all(type(v) is int for v in p) for p in model.profiles) and type(model.weights) is tuple and model.profiles==profiles and model.weights==tuple(len(groups[p])+1 for p in profiles) and all(type(w) is int and w>0 for w in model.weights) and (model.mean_terms,model.covariance_terms,model.factorizations)==counts,"TYP-E005")  # Pesos e suporte.
    if not context.domain.continuous:  # SEM.
        _require(model.method=="joint_discrete" and model.models==model.rare==(),"TYP-E005")  # Sem Gaussiana.
        return  # Final.
    _require(model.method=="conditional_gaussian" and type(model.models) is tuple and len(model.models)==len(profiles) and model.rare==tuple(len(groups[p])<5 for p in profiles) and all(type(v) is bool for v in model.rare),"TYP-E005")  # Tipos.
    pooled = None  # Confere fator compartilhado.
    for p,obj,rare in zip(profiles,model.models,model.rare,strict=True):  # Modelos.
        _require(type(obj) is numeric.Gaussian and type(obj.center) is tuple and len(obj.center)==3 and all(_number(v) for v in obj.center) and type(obj.lower) is tuple and len(obj.lower)==3 and all(type(r) is tuple and len(r)==3 and all(_number(v) for v in r) for r in obj.lower),"TYP-E005")  # Finitude.
        _require(all(obj.lower[i][i]>0 and all(obj.lower[i][j]==0 for j in range(i+1,3)) for i in range(3)),"TYP-E005")  # Cholesky.
        if rare:  # Fator raro compartilhado.
            _require(pooled is None or pooled==obj.lower,"TYP-E005")  # Consistência de fallback.
            pooled = obj.lower  # Guarda fator.


@_guard("TYP-E005")  # Protege ajuste.
def fit_typed_baselines(context: TypedTrainingContext) -> tuple[TypedBaseline,...]:  # Ajusta três baselines.
    rows = _raw(context)  # Revalida contexto.
    start = perf_counter()  # Mede ajuste.
    groups = _groups(context,rows)  # Agrupa.
    counts = _fit_counts(context,groups,context.budget)  # Preflight.
    profiles = tuple(sorted(groups))  # Ordem fixa.
    weights = tuple(len(groups[p])+1 for p in profiles)  # Suavização no suporte observado.
    models,rare = (),()  # SEM não ajusta Gaussiana.
    method = "joint_discrete"  # Terceiro método SEM.
    if context.domain.continuous:  # MIX.
        pooled = numeric._fit_gaussian_numeric(tuple(r[:3] for r in context.reference_z))  # Ajusta fator global uma vez.
        rare = tuple(len(groups[p])<5 for p in profiles)  # Flag por perfil.
        models = tuple(numeric.Gaussian(tuple(mean(c) for c in zip(*groups[p])),pooled.lower) if is_rare else numeric._fit_gaussian_numeric(tuple(groups[p])) for p,is_rare in zip(profiles,rare,strict=True))  # Média local e fallback.
        method = "conditional_gaussian"  # Terceiro método MIX.
    model = TypedBaseline(context,method,profiles,weights,models,rare,*counts,perf_counter()-start)  # Congela.
    _validate_model(context,model,rows)  # Confere invariantes.
    return TypedBaseline(context,"empirical"),TypedBaseline(context,"independent_marginals"),model  # Sem ajuste parcial.


@_guard("TYP-E006")  # Protege amostragem.
def sample_typed(context: TypedTrainingContext,model: TypedBaseline,*,size: int,seed: int,budget: TypedBudget) -> TypedSample:  # Emite população integral.
    _require(type(budget) is TypedBudget,"TYP-E004")  # Orçamento público explícito, sem None implícito.
    limits = _budget(context,budget)  # Teto efetivo.
    rows = _raw(context,limits)  # Recusa referência excessiva antes da revalidação.
    _require(len(rows)<=limits.reference and _integer(size,2,limits.population) and _integer(seed,0,2**64-1),"TYP-E004")  # Preflight.
    _validate_model(context,model,rows)  # Vínculo.
    _require(len(model.profiles)<=limits.profiles,"TYP-E004")  # Suporte.
    if model.method=="conditional_gaussian":  # Exige tentativas suficientes.
        _require(size<=limits.sampling_attempts,"TYP-E004")  # Preflight.
    rng = Random(seed)  # RNG privado.
    start = perf_counter()  # Mede.
    tried=accepted_rare=0  # Contadores.
    if model.method=="empirical":  # Reamostra linhas.
        population = tuple(rng.choice(rows) for _ in range(size))  # Cópias brutas.
        attempts = size  # Contador.
    elif model.method=="independent_marginals":  # Colunas independentes.
        columns = tuple(zip(*rows))  # Preserva tipos.
        population = tuple(tuple(rng.choice(c) for c in columns) for _ in range(size))  # Cópias por eixo.
        attempts = size  # Contador.
    elif model.method=="joint_discrete":  # Perfis observados.
        population = tuple(rng.choices(model.profiles,weights=model.weights,k=1)[0] for _ in range(size))  # Um sorteio por linha.
        attempts = size  # Contador.
    else:  # Condicional.
        accepted = []  # Retém válidos.
        for attempts in range(1,limits.sampling_attempts+1):  # Teto.
            i = rng.choices(range(len(model.profiles)),weights=model.weights,k=1)[0]  # Sorteia perfil.
            tried += model.rare[i]  # Fallback tentado.
            z = model.models[i].draw(rng)+model.profiles[i]  # Sorteia três contínuos.
            try:  # Recupera bruto.
                row = context.transform.inverse(z)  # Preserva perfil.
            except adapter.IntegrationError:  # Falha numérica.
                raise TypedError("TYP-E003") from None  # Aborta.
            if context.domain.contains(row):  # Valida bruto.
                accepted.append(row)  # Retém.
                accepted_rare += model.rare[i]  # Contabiliza.
            if len(accepted)==size:  # Completo.
                break  # Não excede.
        _require(len(accepted)==size,"TYP-E006")  # Sem saída parcial.
        population = tuple(accepted)  # Congela.
    _require(len(population)==size and all(context.domain.contains(r) for r in population) and 0<=accepted_rare<=tried<=attempts,"TYP-E008")  # Integridade.
    return TypedSample(model.method,population,attempts,size,attempts-size,tried,accepted_rare,perf_counter()-start)  # Contadores.
