"""
Cenario economico da Academia Vertice Fit.

Este modulo e a unica fonte de verdade dos parametros economicos usados pelos
dois modelos de programacao linear da Disciplina 4. Nenhum coeficiente de
funcao objetivo e nenhum termo independente de restricao e escrito diretamente
nos modulos de modelagem: todos sao declarados aqui, com a origem registrada.

A separacao existe por uma razao operacional, nao estetica. O cenario economico
muda com frequencia muito maior que a formulacao matematica: um dissidio da
categoria, um reajuste de tabela ou uma renegociacao com fornecedor alteram
dezenas de coeficientes sem alterar uma linha das restricoes. Manter os dois
separados permite reexecutar o estudo com o cenario novo sem tocar no modelo, e
permite auditar de onde veio cada numero sem ler o codigo de modelagem.

Toda grandeza cuja origem e "D2" foi extraida dos relatorios da Disciplina 2,
em disciplina-2-analise-de-dados/reports/. Toda grandeza cuja origem e
"premissa" e estimativa declarada, sujeita a analise de sensibilidade.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[1]
REPORTS_DIR: Final[Path] = PROJECT_ROOT / "reports"
LOGS_DIR: Final[Path] = PROJECT_ROOT / "logs"

MES_REFERENCIA: Final[str] = "2026-01"
SEMANAS_POR_MES: Final[float] = 4.33


def ensure_directories() -> None:
    """Cria a arvore de diretorios necessaria a execucao."""
    for directory in (REPORTS_DIR, LOGS_DIR):
        directory.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Bloco 1: linha de base herdada da Disciplina 2
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LinhaDeBase:
    """Grandezas medidas na Disciplina 2, nao estimadas aqui.

    Nenhum valor deste bloco pode ser alterado sem reexecutar o pipeline da
    Disciplina 2. Sao o ponto de contato entre as duas entregas e a razao pela
    qual o cenario economico nao e arbitrario.
    """

    base_valida: int = 1478                   # registros validos apos o ETL
    alunos_ativos: int = 1067                 # carteira ativa em 31/12/2025
    mrr: float = 130_719.97                   # KPI-04
    ticket_medio: float = 122.28              # KPI-03
    churn_carteira_pct: float = 27.81         # KPI-01
    frequencia_media_semanal: float = 3.45    # KPI-05
    subutilizacao_pct: float = 31.30          # KPI-10
    carteira_risco_alunos: int = 122          # KPI-08
    mrr_em_risco: float = 14_426.65           # KPI-09

    # Carteira ativa por unidade: alunos da base menos evasoes registradas
    ativos_por_unidade: dict[str, int] = field(
        default_factory=lambda: {"Zona Leste": 487, "Zona Oeste": 353, "Centro": 227}
    )

    # Ticket medio por unidade, segmentacao por_unidade do relatorio de KPIs
    ticket_por_unidade: dict[str, float] = field(
        default_factory=lambda: {
            "Zona Leste": 121.45,
            "Zona Oeste": 123.58,
            "Centro": 122.06,
        }
    )

    # Alunos por modalidade principal na base valida
    alunos_por_modalidade: dict[str, int] = field(
        default_factory=lambda: {
            "Musculacao": 662,
            "Funcional": 289,
            "Spinning": 206,
            "Crossfit": 188,
            "Yoga": 133,
        }
    )

    origem: str = "D2, reports/kpi_report.json"


BASE: Final[LinhaDeBase] = LinhaDeBase()


def participacao_modalidade(modalidade: str) -> float:
    """Participacao da modalidade na base valida da Disciplina 2."""
    return BASE.alunos_por_modalidade[modalidade] / BASE.base_valida


# ---------------------------------------------------------------------------
# Bloco 2: estrutura fisica e comercial da rede
# ---------------------------------------------------------------------------

UNIDADES: Final[tuple[str, ...]] = ("Zona Leste", "Zona Oeste", "Centro")

# Modalidades que ocupam sala e instrutor dedicado. A musculacao esta fora do
# modelo de grade por natureza: e piso livre, nao turma. Sua cobertura de
# instrutor entra como reserva ja descontada do banco de horas, e nao como
# variavel de decisao.
MODALIDADES: Final[tuple[str, ...]] = ("Funcional", "Spinning", "Crossfit", "Yoga")

FAIXAS: Final[tuple[str, ...]] = ("B1", "B2", "B3")

FAIXAS_DESCRICAO: Final[dict[str, str]] = {
    "B1": "Manha, 06h00 as 10h00, de segunda a sexta",
    "B2": "Intermediario, 10h00 as 17h00, de segunda a sexta",
    "B3": "Pico noturno, 17h00 as 22h00, de segunda a sexta",
}

# Horas de sala disponiveis por semana, por sala, em cada faixa
HORAS_SALA_SEMANA: Final[dict[str, int]] = {"B1": 20, "B2": 35, "B3": 25}

# Salas de aula coletiva por unidade
SALAS_POR_UNIDADE: Final[dict[str, int]] = {
    "Zona Leste": 3,
    "Zona Oeste": 2,
    "Centro": 2,
}

# Capacidade fisica da turma, por modalidade
CAPACIDADE_TURMA: Final[dict[str, int]] = {
    "Funcional": 20,
    "Spinning": 24,   # limitada pelo numero de bicicletas instaladas
    "Crossfit": 16,   # limitada pela area por aluno exigida no metodo
    "Yoga": 18,
}


# ---------------------------------------------------------------------------
# Bloco 3: cenario economico
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CenarioEconomico:
    """Estado economico sob o qual os modelos sao resolvidos.

    Tres estados sao instanciados: pessimista, base e otimista. O modelo e o
    mesmo nos tres, muda apenas o vetor de receita unitaria e de custos. Essa e
    a forma correta de tratar incerteza em programacao linear deterministica:
    resolver o mesmo problema sob estados distintos e comparar as solucoes, em
    vez de embutir uma media que nao corresponde a nenhum futuro possivel.
    """

    nome: str
    descricao: str

    # Receita marginal atribuida a uma sessao frequentada, em reais.
    #
    # Derivacao: o aluno nao paga por aula, paga assinatura. A receita por
    # sessao e obtida dividindo o ticket medio mensal pelo numero medio de
    # sessoes que o aluno consome no mes:
    #     ticket_medio_ativo / SEMANAS_POR_MES / frequencia_media_semanal
    #     122,51 / 4,33 / 3,45 = 8,20
    # O valor mede quanto de assinatura cada presenca consome. Em um negocio de
    # assinatura nao existe receita incremental por turma, e este e o unico
    # criterio de comparacao economica entre turmas que nao inventa receita.
    receita_por_sessao: float

    # Taxa de ocupacao esperada da turma, por faixa de horario
    ocupacao: dict[str, float]

    # Custo da hora-aula do instrutor, com encargos, por modalidade
    custo_hora_aula: dict[str, float]

    # Custo variavel de operacao da sala por turma realizada: energia,
    # climatizacao, som, limpeza e desgaste de equipamento
    custo_sala: dict[str, float]

    # Variacao da carteira ativa em relacao a linha de base da D2
    fator_base_ativa: float

    # Variacao dos custos fixos de estrutura em relacao a linha de base
    fator_custo_fixo: float

    # Variacao do preco de aquisicao junto a fornecedores
    fator_custo_insumo: float

    def custo_turma(self, modalidade: str) -> float:
        """Custo direto total de uma turma realizada."""
        return self.custo_hora_aula[modalidade] + self.custo_sala[modalidade]

    def receita_turma(self, modalidade: str, faixa: str) -> float:
        """Receita marginal atribuida a uma turma na faixa indicada."""
        return (
            self.receita_por_sessao
            * CAPACIDADE_TURMA[modalidade]
            * self.ocupacao[faixa]
        )

    def margem_turma(self, modalidade: str, faixa: str) -> float:
        """Coeficiente da funcao objetivo do Modelo A."""
        return self.receita_turma(modalidade, faixa) - self.custo_turma(modalidade)

    def ocupacao_equilibrio(self, modalidade: str) -> float:
        """Taxa de ocupacao que zera a margem da turma.

        Responde a pergunta que o gestor faz de fato: a partir de que taxa de
        comparecimento vale a pena manter esta turma aberta.
        """
        return self.custo_turma(modalidade) / (
            self.receita_por_sessao * CAPACIDADE_TURMA[modalidade]
        )


_HORA_AULA_BASE: Final[dict[str, float]] = {
    "Funcional": 55.00,
    "Spinning": 62.00,
    "Crossfit": 78.00,   # exige certificacao especifica, oferta mais restrita
    "Yoga": 58.00,
}

_CUSTO_SALA_BASE: Final[dict[str, float]] = {
    "Funcional": 9.50,
    "Spinning": 16.00,   # climatizacao e manutencao das bicicletas
    "Crossfit": 14.00,   # desgaste de barra, anilha e piso
    "Yoga": 7.00,
}


def _escala(valores: dict[str, float], fator: float) -> dict[str, float]:
    return {chave: round(valor * fator, 4) for chave, valor in valores.items()}


CENARIOS: Final[dict[str, CenarioEconomico]] = {
    "pessimista": CenarioEconomico(
        nome="Pessimista",
        descricao=(
            "Evasao nao tratada, sem reajuste real de tabela, dissidio da "
            "categoria acima da inflacao e queda do comparecimento."
        ),
        receita_por_sessao=8.20,
        ocupacao={"B1": 0.65, "B2": 0.30, "B3": 0.90},
        custo_hora_aula=_escala(_HORA_AULA_BASE, 1.08),
        custo_sala=_escala(_CUSTO_SALA_BASE, 1.06),
        fator_base_ativa=0.94,
        fator_custo_fixo=1.05,
        fator_custo_insumo=1.00,
    ),
    "base": CenarioEconomico(
        nome="Base",
        descricao=(
            "Continuidade das condicoes observadas na Disciplina 2, com "
            "reajuste de custos igual ao de precos."
        ),
        receita_por_sessao=8.20,
        ocupacao={"B1": 0.70, "B2": 0.35, "B3": 0.95},
        custo_hora_aula=dict(_HORA_AULA_BASE),
        custo_sala=dict(_CUSTO_SALA_BASE),
        fator_base_ativa=1.00,
        fator_custo_fixo=1.00,
        fator_custo_insumo=1.00,
    ),
    "otimista": CenarioEconomico(
        nome="Otimista",
        descricao=(
            "Acoes de retencao da Disciplina 2 entregues, recomposicao real de "
            "tabela e elevacao do comparecimento."
        ),
        receita_por_sessao=8.61,
        ocupacao={"B1": 0.75, "B2": 0.40, "B3": 1.00},
        custo_hora_aula=_escala(_HORA_AULA_BASE, 1.04),
        custo_sala=_escala(_CUSTO_SALA_BASE, 1.03),
        fator_base_ativa=1.04,
        fator_custo_fixo=1.04,
        fator_custo_insumo=1.03,
    ),
}

CENARIO_PADRAO: Final[str] = "base"


# ---------------------------------------------------------------------------
# Bloco 4: parametros do Modelo A, grade de aulas coletivas
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ParametrosGrade:
    """Parametros estruturais do modelo de alocacao da grade."""

    # Sessoes semanais que o aluno consome na propria modalidade principal.
    # Derivado da frequencia media de 3,45 sessoes por semana medida na D2,
    # das quais 64% ocorrem na modalidade de matricula e o restante no piso de
    # musculacao: 3,45 x 0,64 = 2,21.
    sessoes_na_modalidade: float = 2.21

    # Distribuicao da demanda semanal entre as faixas de horario. A base da D2
    # registra frequencia agregada, nao horario de check-in, de modo que este
    # vetor e premissa declarada e nao medicao. E o parametro de maior
    # incerteza do modelo e por isso recebe analise de sensibilidade propria.
    distribuicao_faixa: dict[str, float] = field(
        default_factory=lambda: {"B1": 0.28, "B2": 0.12, "B3": 0.60}
    )

    # Banco de horas semanal contratado para aulas coletivas, ja descontada a
    # reserva de cobertura do piso de musculacao.
    banco_horas_semanal: int = 44

    # Teto de horas por modalidade, imposto pelo quadro de instrutores
    # habilitados em cada metodo.
    teto_por_modalidade: dict[str, int] = field(
        default_factory=lambda: {
            "Funcional": 26,
            "Spinning": 12,
            "Crossfit": 14,
            "Yoga": 12,
        }
    )

    # Nivel minimo de servico: cada unidade oferta ao menos uma turma de cada
    # modalidade por semana. Compromisso comercial com a base ja matriculada.
    minimo_por_unidade_modalidade: int = 1

    # Cobertura obrigatoria da faixa intermediaria: cada unidade mantem ao
    # menos uma turma entre 10h e 17h. E restricao de politica, nao economica,
    # e o modelo mede quanto ela custa.
    minimo_faixa_intermediaria: int = 1

    origem: str = "premissa operacional, calibrada com a D2"


GRADE: Final[ParametrosGrade] = ParametrosGrade()


def demanda_vagas_semana(unidade: str, modalidade: str, cenario: CenarioEconomico) -> float:
    """Vagas semanais demandadas em uma unidade para uma modalidade."""
    return (
        BASE.ativos_por_unidade[unidade]
        * cenario.fator_base_ativa
        * participacao_modalidade(modalidade)
        * GRADE.sessoes_na_modalidade
    )


def limite_turmas(
    unidade: str, modalidade: str, faixa: str, cenario: CenarioEconomico
) -> int:
    """Numero maximo de turmas que a demanda sustenta na celula.

    O limite e a demanda de vagas da faixa dividida pela lotacao esperada da
    turma, e nao pela capacidade fisica. A escolha e deliberada e mantem o
    modelo internamente coerente: abrir turmas ate este limite produz
    exatamente a taxa de ocupacao usada no coeficiente da funcao objetivo. Se o
    limite fosse a capacidade fisica, o modelo prometeria uma margem que a
    ocupacao real nao entregaria.
    """
    vagas = demanda_vagas_semana(unidade, modalidade, cenario)
    lotacao = CAPACIDADE_TURMA[modalidade] * cenario.ocupacao[faixa]
    return int(vagas * GRADE.distribuicao_faixa[faixa] / lotacao)


# ---------------------------------------------------------------------------
# Bloco 5: parametros do Modelo B, reposicao junto a fornecedores
# ---------------------------------------------------------------------------

ITENS: Final[tuple[str, ...]] = ("Whey", "Creatina", "Barra", "PreTreino")

ITENS_DESCRICAO: Final[dict[str, str]] = {
    "Whey": "Whey protein, pote de 900 g",
    "Creatina": "Creatina monoidratada, pote de 300 g",
    "Barra": "Barra proteica, caixa com 12 unidades",
    "PreTreino": "Pre-treino, pote de 300 g",
}

FORNECEDORES: Final[tuple[str, ...]] = ("F1", "F2", "F3")

FORNECEDORES_DESCRICAO: Final[dict[str, str]] = {
    "F1": "Distribuidor nacional, fornecedor historico da rede",
    "F2": "Atacado regional, prazo de entrega mais curto",
    "F3": "Fabricante direto, menor preco e menor capacidade",
}


@dataclass(frozen=True)
class ParametrosSuprimentos:
    """Parametros do modelo de reposicao de suplementos e acessorios."""

    # Demanda mensal da rede, em unidades de venda
    demanda: dict[str, int] = field(
        default_factory=lambda: {
            "Whey": 96,
            "Creatina": 74,
            "Barra": 52,
            "PreTreino": 18,
        }
    )

    # Preco de venda ao aluno
    preco_venda: dict[str, float] = field(
        default_factory=lambda: {
            "Whey": 149.90,
            "Creatina": 89.90,
            "Barra": 54.90,
            "PreTreino": 79.90,
        }
    )

    # Custo de aquisicao por item e fornecedor, com frete embutido
    custo_aquisicao: dict[str, dict[str, float]] = field(
        default_factory=lambda: {
            "Whey": {"F1": 92.40, "F2": 89.90, "F3": 87.20},
            "Creatina": {"F1": 52.10, "F2": 49.80, "F3": 51.40},
            "Barra": {"F1": 31.90, "F2": 33.50, "F3": 30.60},
            "PreTreino": {"F1": 44.70, "F2": 41.20, "F3": 43.90},
        }
    )

    # Capacidade mensal de fornecimento contratada, em unidades
    capacidade: dict[str, int] = field(
        default_factory=lambda: {"F1": 150, "F2": 120, "F3": 90}
    )

    # Teto de concentracao: nenhum fornecedor responde por mais que esta fracao
    # do volume comprado. Limita a exposicao a interrupcao de fornecedor unico.
    teto_concentracao: float = 0.45

    # Piso de diversificacao: cada fornecedor mantem ao menos esta fracao do
    # volume, para preservar o relacionamento e o poder de barganha.
    piso_diversificacao: float = 0.15

    origem: str = "premissa comercial, tabela de precos de janeiro de 2026"

    def demanda_total(self) -> int:
        return sum(self.demanda.values())

    def receita_loja(self) -> float:
        return sum(self.demanda[i] * self.preco_venda[i] for i in ITENS)


SUPRIMENTOS: Final[ParametrosSuprimentos] = ParametrosSuprimentos()


# ---------------------------------------------------------------------------
# Bloco 6: estrutura de resultado da rede
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EstruturaDeCustos:
    """Custos que nao sao decididos pelos modelos, mas dao escala ao ganho.

    Sem este bloco a otimizacao produz um numero sem referencia: nao se sabe se
    economizar mil reais por mes e muito ou pouco. Com ele, cada resultado dos
    modelos e lido como fracao do resultado operacional da rede.
    """

    aluguel_condominio: float = 34_500.00
    folha_fixa: float = 38_200.00
    utilidades: float = 12_400.00
    sistemas: float = 4_900.00
    marketing_institucional: float = 6_200.00
    manutencao_depreciacao: float = 9_800.00

    # Despesa variavel que acompanha a receita
    taxa_meio_pagamento: float = 0.029

    # Investimento mensal nas acoes de retencao propostas na Disciplina 2
    marketing_retencao: float = 3_800.00

    def total_fixo(self) -> float:
        return (
            self.aluguel_condominio
            + self.folha_fixa
            + self.utilidades
            + self.sistemas
            + self.marketing_institucional
            + self.manutencao_depreciacao
        )


CUSTOS: Final[EstruturaDeCustos] = EstruturaDeCustos()
