"""
Modelo B: reposicao mensal de suplementos junto a fornecedores.

Problema de minimizacao, na forma de um problema de transporte com limites
adicionais de politica de suprimento. Decide quanto comprar de cada item em
cada fornecedor, de modo a atender integralmente a demanda mensal da loja ao
menor custo de aquisicao, respeitando a capacidade contratada de cada
fornecedor, um teto de concentracao e um piso de diversificacao.

Formulacao

    Indices
        i  item, i em I = {Whey, Creatina, Barra, PreTreino}
        f  fornecedor, f em F = {F1, F2, F3}

    Variavel de decisao
        q[i,f]  unidades do item i adquiridas do fornecedor f, inteira e nao
                negativa

    Funcao objetivo
        min  W = soma sobre (i,f) de a[i,f] * q[i,f]

        a[i,f] custo unitario de aquisicao, com frete embutido

    Restricoes
        S1  soma sobre f de q[i,f] = D[i]                  para todo i
            atendimento integral da demanda mensal

        S2  soma sobre i de q[i,f] <= C[f]                 para todo f
            capacidade mensal contratada do fornecedor

        S3  soma sobre i de q[i,f] <= teto * D_total       para todo f
            teto de concentracao, limita a exposicao a um fornecedor unico

        S4  soma sobre i de q[i,f] >= piso * D_total       para todo f
            piso de diversificacao, preserva o relacionamento e a alternativa

        S5  q[i,f] inteira, q[i,f] >= 0

As restricoes S3 e S4 nao sao economicas, sao de gestao de risco. O modelo
existe em parte para precificar essa escolha: a diferenca entre o otimo com e
sem elas e o premio que a rede paga para nao depender de um unico fornecedor.
Sem o modelo, essa politica seria adotada ou rejeitada por opiniao.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from config import cenario as cfg


@dataclass
class SolucaoSuprimentos:
    """Resultado da otimizacao da reposicao."""

    cenario: str
    status: str
    custo_total: float
    compras: dict[tuple[str, str], int]
    receita_loja: float
    custo_referencia_indiferente: float
    custo_irrestrito: float

    @property
    def margem_bruta(self) -> float:
        return round(self.receita_loja - self.custo_total, 2)

    @property
    def margem_bruta_pct(self) -> float:
        return round(100.0 * self.margem_bruta / self.receita_loja, 2)

    @property
    def economia_mensal(self) -> float:
        return round(self.custo_referencia_indiferente - self.custo_total, 2)

    @property
    def economia_anual(self) -> float:
        return round(self.economia_mensal * 12, 2)

    @property
    def premio_seguranca(self) -> float:
        """Custo mensal das restricoes de risco S3 e S4."""
        return round(self.custo_total - self.custo_irrestrito, 2)

    def volume_por_fornecedor(self) -> dict[str, int]:
        total = {f: 0 for f in cfg.FORNECEDORES}
        for (_, fornecedor), quantidade in self.compras.items():
            total[fornecedor] += quantidade
        return total

    def participacao_por_fornecedor(self) -> dict[str, float]:
        volume = self.volume_por_fornecedor()
        total = sum(volume.values())
        return {f: round(100.0 * v / total, 1) for f, v in volume.items()}


def _custo(item: str, fornecedor: str, fator: float) -> float:
    return cfg.SUPRIMENTOS.custo_aquisicao[item][fornecedor] * fator


def _custo_indiferente(fator: float) -> float:
    """Custo de comprar sem criterio, rateando o volume entre os fornecedores.

    E a referencia honesta de comparacao. Comparar o otimo com o custo do
    fornecedor mais caro inflaria o ganho atribuido ao modelo, e comparar com o
    fornecedor mais barato ignoraria que ele nao tem capacidade para atender
    sozinho a demanda.
    """
    total = 0.0
    for item in cfg.ITENS:
        media = sum(
            _custo(item, f, fator) for f in cfg.FORNECEDORES
        ) / len(cfg.FORNECEDORES)
        total += cfg.SUPRIMENTOS.demanda[item] * media
    return round(total, 2)


def resolver(
    nome_cenario: str = cfg.CENARIO_PADRAO,
    aplicar_politica_de_risco: bool = True,
    capacidade_extra: dict[str, int] | None = None,
) -> SolucaoSuprimentos:
    """Resolve o Modelo B para o cenario indicado."""
    ce = cfg.CENARIOS[nome_cenario]
    fator = ce.fator_custo_insumo
    sup = cfg.SUPRIMENTOS

    demanda_total = sup.demanda_total()
    teto = int(sup.teto_concentracao * demanda_total)
    piso = int(sup.piso_diversificacao * demanda_total)

    idx = [(i, f) for i in cfg.ITENS for f in cfg.FORNECEDORES]
    pos = {chave: k for k, chave in enumerate(idx)}
    n = len(idx)

    c = np.array([_custo(i, f, fator) for (i, f) in idx], dtype=float)

    restricoes: list[LinearConstraint] = []

    # S1, atendimento integral da demanda
    linhas, alvos = [], []
    for item in cfg.ITENS:
        vetor = np.zeros(n)
        for fornecedor in cfg.FORNECEDORES:
            vetor[pos[(item, fornecedor)]] = 1.0
        linhas.append(vetor)
        alvos.append(float(sup.demanda[item]))
    restricoes.append(LinearConstraint(np.array(linhas), np.array(alvos), np.array(alvos)))

    # S2 e S3, capacidade contratada e teto de concentracao
    extra = capacidade_extra or {}
    linhas, superiores, inferiores = [], [], []
    for fornecedor in cfg.FORNECEDORES:
        vetor = np.zeros(n)
        for item in cfg.ITENS:
            vetor[pos[(item, fornecedor)]] = 1.0
        capacidade = sup.capacidade[fornecedor] + extra.get(fornecedor, 0)
        limite = min(capacidade, teto) if aplicar_politica_de_risco else capacidade
        linhas.append(vetor)
        superiores.append(float(limite))
        # S4, piso de diversificacao
        inferiores.append(float(piso) if aplicar_politica_de_risco else 0.0)
    restricoes.append(
        LinearConstraint(np.array(linhas), np.array(inferiores), np.array(superiores))
    )

    resultado = milp(
        c=c,
        constraints=restricoes,
        integrality=np.ones(n),
        bounds=Bounds(lb=np.zeros(n), ub=np.full(n, float(demanda_total))),
    )

    if not resultado.success:
        raise RuntimeError(
            f"Modelo B infactivel ou nao resolvido no cenario {nome_cenario}: "
            f"{resultado.message}"
        )

    compras = {chave: int(round(resultado.x[pos[chave]])) for chave in idx}

    irrestrito = sum(
        sup.demanda[i] * min(_custo(i, f, fator) for f in cfg.FORNECEDORES)
        for i in cfg.ITENS
    )

    return SolucaoSuprimentos(
        cenario=nome_cenario,
        status=str(resultado.message),
        custo_total=round(float(resultado.fun), 2),
        compras=compras,
        receita_loja=round(sup.receita_loja(), 2),
        custo_referencia_indiferente=_custo_indiferente(fator),
        custo_irrestrito=round(irrestrito, 2),
    )


def preco_sombra_capacidade(
    fornecedor: str = "F3",
    nome_cenario: str = cfg.CENARIO_PADRAO,
    passos: int = 12,
) -> list[dict[str, float]]:
    """Ganho de cada unidade adicional de capacidade do fornecedor indicado.

    Traduz a restricao em pauta de negociacao: quanto a rede pode oferecer ao
    fornecedor para que ele amplie o lote mensal sem que a operacao perca.
    """
    base = resolver(nome_cenario)
    anterior = base.custo_total
    trilha: list[dict[str, float]] = []
    for passo in range(1, passos + 1):
        atual = resolver(nome_cenario, capacidade_extra={fornecedor: passo})
        trilha.append(
            {
                "capacidade_adicional": float(passo),
                "custo_total": atual.custo_total,
                "ganho_marginal": round(anterior - atual.custo_total, 2),
            }
        )
        anterior = atual.custo_total
    return trilha
