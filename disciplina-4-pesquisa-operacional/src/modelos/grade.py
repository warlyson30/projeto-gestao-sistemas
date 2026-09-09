"""
Modelo A: alocacao da grade de aulas coletivas e do banco de horas de instrutores.

Problema de maximizacao. Decide quantas turmas de cada modalidade abrir em cada
unidade e em cada faixa de horario, de modo a maximizar a margem de
contribuicao semanal da rede, respeitando o banco de horas contratado, a
capacidade de sala, o quadro de instrutores habilitados, a demanda que cada
celula sustenta e os niveis minimos de servico assumidos com a base ativa.

Formulacao

    Indices
        u  unidade, u em U = {Zona Leste, Zona Oeste, Centro}
        m  modalidade, m em M = {Funcional, Spinning, Crossfit, Yoga}
        b  faixa de horario, b em B = {B1, B2, B3}

    Variavel de decisao
        x[u,m,b]  turmas semanais da modalidade m na unidade u na faixa b,
                  inteira e nao negativa

    Funcao objetivo
        max  Z = soma sobre (u,m,b) de c[m,b] * x[u,m,b]

        c[m,b] = p * k[m] * o[b] - (h[m] + s[m])
            p     receita marginal por sessao frequentada
            k[m]  capacidade fisica da turma
            o[b]  taxa de ocupacao esperada na faixa
            h[m]  custo da hora-aula do instrutor, com encargos
            s[m]  custo variavel de sala por turma realizada

    Restricoes
        R1  soma sobre (u,m,b) de x[u,m,b] <= H
            banco de horas semanal de aulas coletivas

        R2  soma sobre m de x[u,m,b] <= salas[u] * horas[b]   para todo (u,b)
            capacidade fisica de sala por unidade e faixa

        R3  soma sobre (u,b) de x[u,m,b] <= T[m]              para todo m
            quadro de instrutores habilitados na modalidade

        R4  x[u,m,b] <= L[u,m,b]                              para todo (u,m,b)
            demanda que a celula sustenta

        R5  soma sobre b de x[u,m,b] >= 1                     para todo (u,m)
            nivel minimo de servico por unidade e modalidade

        R6  soma sobre m de x[u,m,B2] >= 1                    para todo u
            cobertura obrigatoria da faixa intermediaria

        R7  x[u,m,b] inteira, x[u,m,b] >= 0

Nota sobre o significado da funcao objetivo. Em um negocio de assinatura a
turma nao gera receita propria: o aluno ja pagou a mensalidade. O coeficiente
c[m,b] mede margem de contribuicao atribuida, obtida ao imputar a cada presenca
a fracao da mensalidade que ela consome. Z nao e portanto uma receita adicional
a ser somada ao MRR no resultado da rede, e sim o criterio que ordena o uso de
um recurso escasso, o banco de horas. Somar Z ao MRR seria dupla contagem, e o
relatorio de resultado trata as duas grandezas em linhas separadas.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from config import cenario as cfg


@dataclass
class SolucaoGrade:
    """Resultado da otimizacao da grade."""

    cenario: str
    status: str
    margem_semanal: float
    turmas: dict[tuple[str, str, str], int]
    banco_horas: int
    horas_utilizadas: int
    custo_direto_semanal: float
    limites: dict[tuple[str, str, str], int]
    margens: dict[tuple[str, str], float]
    folgas: dict[str, float] = field(default_factory=dict)

    @property
    def margem_mensal(self) -> float:
        return self.margem_semanal * cfg.SEMANAS_POR_MES

    @property
    def custo_direto_mensal(self) -> float:
        return self.custo_direto_semanal * cfg.SEMANAS_POR_MES

    def turmas_por_modalidade(self) -> dict[str, int]:
        total: dict[str, int] = {m: 0 for m in cfg.MODALIDADES}
        for (_, modalidade, _), quantidade in self.turmas.items():
            total[modalidade] += quantidade
        return total

    def turmas_por_unidade(self) -> dict[str, int]:
        total: dict[str, int] = {u: 0 for u in cfg.UNIDADES}
        for (unidade, _, _), quantidade in self.turmas.items():
            total[unidade] += quantidade
        return total

    def turmas_por_faixa(self) -> dict[str, int]:
        total: dict[str, int] = {b: 0 for b in cfg.FAIXAS}
        for (_, _, faixa), quantidade in self.turmas.items():
            total[faixa] += quantidade
        return total


def _indices() -> list[tuple[str, str, str]]:
    return [
        (u, m, b)
        for u in cfg.UNIDADES
        for m in cfg.MODALIDADES
        for b in cfg.FAIXAS
    ]


def resolver(
    nome_cenario: str = cfg.CENARIO_PADRAO,
    banco_horas: int | None = None,
    exigir_faixa_intermediaria: bool = True,
) -> SolucaoGrade:
    """Resolve o Modelo A para o cenario indicado.

    Os dois parametros opcionais existem para a analise de sensibilidade:
    `banco_horas` desloca o recurso escasso e `exigir_faixa_intermediaria`
    desliga a restricao R6, permitindo medir o custo dessa politica pela
    diferenca entre os dois otimos.
    """
    ce = cfg.CENARIOS[nome_cenario]
    H = cfg.GRADE.banco_horas_semanal if banco_horas is None else banco_horas

    idx = _indices()
    pos = {chave: i for i, chave in enumerate(idx)}
    n = len(idx)

    margens = {
        (m, b): ce.margem_turma(m, b)
        for m in cfg.MODALIDADES
        for b in cfg.FAIXAS
    }
    limites = {
        (u, m, b): cfg.limite_turmas(u, m, b, ce) for (u, m, b) in idx
    }

    # A funcao objetivo e de maximizacao e o solver minimiza: o vetor de custos
    # entra com o sinal invertido e o otimo e reconvertido ao final.
    c = np.array([-margens[(m, b)] for (_, m, b) in idx], dtype=float)

    restricoes: list[LinearConstraint] = []

    # R1, banco de horas
    linha = np.ones((1, n))
    restricoes.append(LinearConstraint(linha, -np.inf, H))

    # R2, capacidade de sala por unidade e faixa
    linhas, limites_sup = [], []
    for u in cfg.UNIDADES:
        for b in cfg.FAIXAS:
            vetor = np.zeros(n)
            for m in cfg.MODALIDADES:
                vetor[pos[(u, m, b)]] = 1.0
            linhas.append(vetor)
            limites_sup.append(cfg.SALAS_POR_UNIDADE[u] * cfg.HORAS_SALA_SEMANA[b])
    restricoes.append(LinearConstraint(np.array(linhas), -np.inf, np.array(limites_sup)))

    # R3, quadro de instrutores por modalidade
    linhas, limites_sup = [], []
    for m in cfg.MODALIDADES:
        vetor = np.zeros(n)
        for u in cfg.UNIDADES:
            for b in cfg.FAIXAS:
                vetor[pos[(u, m, b)]] = 1.0
        linhas.append(vetor)
        limites_sup.append(cfg.GRADE.teto_por_modalidade[m])
    restricoes.append(LinearConstraint(np.array(linhas), -np.inf, np.array(limites_sup)))

    # R5, nivel minimo de servico por unidade e modalidade
    linhas, limites_inf = [], []
    for u in cfg.UNIDADES:
        for m in cfg.MODALIDADES:
            vetor = np.zeros(n)
            for b in cfg.FAIXAS:
                vetor[pos[(u, m, b)]] = 1.0
            linhas.append(vetor)
            limites_inf.append(float(cfg.GRADE.minimo_por_unidade_modalidade))
    restricoes.append(LinearConstraint(np.array(linhas), np.array(limites_inf), np.inf))

    # R6, cobertura da faixa intermediaria
    if exigir_faixa_intermediaria:
        linhas, limites_inf = [], []
        for u in cfg.UNIDADES:
            vetor = np.zeros(n)
            for m in cfg.MODALIDADES:
                vetor[pos[(u, m, "B2")]] = 1.0
            linhas.append(vetor)
            limites_inf.append(float(cfg.GRADE.minimo_faixa_intermediaria))
        restricoes.append(
            LinearConstraint(np.array(linhas), np.array(limites_inf), np.inf)
        )

    # R4 e R7, limites de demanda e integralidade
    limite_superior = np.array([float(limites[chave]) for chave in idx])

    resultado = milp(
        c=c,
        constraints=restricoes,
        integrality=np.ones(n),
        bounds=Bounds(lb=np.zeros(n), ub=limite_superior),
    )

    if not resultado.success:
        raise RuntimeError(
            f"Modelo A infactivel ou nao resolvido no cenario {nome_cenario}: "
            f"{resultado.message}"
        )

    solucao = {chave: int(round(resultado.x[pos[chave]])) for chave in idx}
    margem = -resultado.fun
    horas = sum(solucao.values())
    custo_direto = sum(
        quantidade * ce.custo_turma(m)
        for (_, m, _), quantidade in solucao.items()
    )

    return SolucaoGrade(
        cenario=nome_cenario,
        status=str(resultado.message),
        margem_semanal=round(margem, 2),
        turmas=solucao,
        banco_horas=H,
        horas_utilizadas=horas,
        custo_direto_semanal=round(custo_direto, 2),
        limites=limites,
        margens=margens,
        folgas={"banco_horas": float(H - horas)},
    )


def preco_sombra_banco_horas(
    nome_cenario: str = cfg.CENARIO_PADRAO, passos: int = 14
) -> list[dict[str, float]]:
    """Ganho marginal de cada hora adicional do banco de horas.

    Em programacao inteira o multiplicador dual da relaxacao linear nao mede o
    ganho efetivo de relaxar o recurso, porque o otimo inteiro nao acompanha o
    otimo continuo de forma suave. O preco de sombra e portanto obtido por
    reexecucao do modelo com o recurso incrementado, que e a leitura correta e
    a unica que o gestor pode usar para negociar horas com o quadro.
    """
    base = resolver(nome_cenario)
    anterior = base.margem_semanal
    trilha: list[dict[str, float]] = []
    for passo in range(1, passos + 1):
        atual = resolver(nome_cenario, banco_horas=base.banco_horas + passo)
        trilha.append(
            {
                "banco_horas": float(atual.banco_horas),
                "margem_semanal": atual.margem_semanal,
                "ganho_marginal": round(atual.margem_semanal - anterior, 2),
            }
        )
        anterior = atual.margem_semanal
    return trilha


def custo_da_cobertura_intermediaria(
    nome_cenario: str = cfg.CENARIO_PADRAO,
) -> dict[str, float]:
    """Custo de oportunidade da restricao R6.

    A diferenca entre os dois otimos e o preco da politica de manter a academia
    com aula no horario comercial. O numero permite discutir a politica em
    termos economicos em vez de opiniao.
    """
    com = resolver(nome_cenario, exigir_faixa_intermediaria=True)
    sem = resolver(nome_cenario, exigir_faixa_intermediaria=False)
    diferenca = sem.margem_semanal - com.margem_semanal
    return {
        "margem_com_restricao": com.margem_semanal,
        "margem_sem_restricao": sem.margem_semanal,
        "custo_semanal": round(diferenca, 2),
        "custo_mensal": round(diferenca * cfg.SEMANAS_POR_MES, 2),
    }


def ocupacao_de_equilibrio(nome_cenario: str = cfg.CENARIO_PADRAO) -> dict[str, float]:
    """Taxa de ocupacao que zera a margem de cada modalidade."""
    ce = cfg.CENARIOS[nome_cenario]
    return {m: round(ce.ocupacao_equilibrio(m), 4) for m in cfg.MODALIDADES}
