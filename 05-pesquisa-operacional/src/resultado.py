"""
Consolidacao do resultado operacional da rede sob cada cenario economico.

Os dois modelos de programacao linear decidem apenas a parcela do custo que e
decidivel: o uso do banco de horas e a distribuicao das compras. Este modulo
recompoe o resultado da rede inteira, para que o ganho da otimizacao seja lido
em escala e nao como numero solto.

Cuidado deliberado com dupla contagem. A funcao objetivo do Modelo A e margem
de contribuicao atribuida, construida ao imputar a cada presenca a fracao da
mensalidade que ela consome. Essa margem nao entra na demonstracao como
receita: o que entra e a receita de mensalidades, ja registrada na Disciplina 2
como MRR, e o custo direto da grade que o modelo escolheu. Somar as duas
grandezas contaria a mesma receita duas vezes.
"""

from __future__ import annotations

from dataclasses import dataclass

from config import cenario as cfg
from src.modelos import grade as modelo_grade
from src.modelos import suprimentos as modelo_suprimentos


def fator_preco(nome_cenario: str) -> float:
    """Reajuste real de tabela implicito no cenario, relativo ao cenario base."""
    referencia = cfg.CENARIOS[cfg.CENARIO_PADRAO].receita_por_sessao
    return cfg.CENARIOS[nome_cenario].receita_por_sessao / referencia


@dataclass
class DemonstracaoMensal:
    """Demonstracao de resultado mensal da rede sob um cenario."""

    cenario: str
    receita_mensalidades: float
    receita_loja: float
    custo_fixo: float
    custo_reposicao: float
    custo_grade: float
    taxa_meio_pagamento: float
    marketing_retencao: float

    @property
    def receita_total(self) -> float:
        return round(self.receita_mensalidades + self.receita_loja, 2)

    @property
    def custo_total(self) -> float:
        return round(
            self.custo_fixo
            + self.custo_reposicao
            + self.custo_grade
            + self.taxa_meio_pagamento
            + self.marketing_retencao,
            2,
        )

    @property
    def resultado_operacional(self) -> float:
        return round(self.receita_total - self.custo_total, 2)

    @property
    def margem_operacional_pct(self) -> float:
        return round(100.0 * self.resultado_operacional / self.receita_total, 2)

    @property
    def resultado_anual(self) -> float:
        return round(self.resultado_operacional * 12, 2)


def consolidar(
    nome_cenario: str,
    solucao_grade: modelo_grade.SolucaoGrade,
    solucao_suprimentos: modelo_suprimentos.SolucaoSuprimentos,
) -> DemonstracaoMensal:
    """Monta a demonstracao mensal a partir das duas solucoes otimas."""
    ce = cfg.CENARIOS[nome_cenario]
    escala_receita = ce.fator_base_ativa * fator_preco(nome_cenario)

    receita_mensalidades = round(cfg.BASE.mrr * escala_receita, 2)
    receita_loja = round(solucao_suprimentos.receita_loja * escala_receita, 2)

    # O plano de compra e otimizado para o volume do mes de referencia. A
    # variacao da carteira ativa desloca proporcionalmente tanto o volume
    # vendido quanto o custo de aquisicao correspondente.
    custo_reposicao = round(
        solucao_suprimentos.custo_total * ce.fator_base_ativa, 2
    )

    receita_total = receita_mensalidades + receita_loja

    return DemonstracaoMensal(
        cenario=nome_cenario,
        receita_mensalidades=receita_mensalidades,
        receita_loja=receita_loja,
        custo_fixo=round(cfg.CUSTOS.total_fixo() * ce.fator_custo_fixo, 2),
        custo_reposicao=custo_reposicao,
        custo_grade=round(solucao_grade.custo_direto_mensal, 2),
        taxa_meio_pagamento=round(
            receita_total * cfg.CUSTOS.taxa_meio_pagamento, 2
        ),
        marketing_retencao=cfg.CUSTOS.marketing_retencao,
    )
