"""
Testes das solucoes otimas.

Os valores esperados foram obtidos por resolucao independente dos dois modelos,
fora deste codigo, e estao registrados nos relatorios em reports/. Os testes
existem para garantir que a implementacao continue reproduzindo exatamente
aqueles numeros. Se uma alteracao de cenario mudar a solucao, o teste falha e
obriga a atualizar o relatorio junto com o codigo, impedindo que documentacao e
resultado divirjam.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import cenario as cfg
from src.modelos import grade as modelo_grade
from src.modelos import suprimentos as modelo_suprimentos
from src.resultado import consolidar


# ---------------------------------------------------------------------------
# Modelo A
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def solucao_base():
    return modelo_grade.resolver("base")


def test_margem_otima_do_cenario_base(solucao_base):
    assert solucao_base.margem_semanal == pytest.approx(3_048.36, abs=0.01)


def test_banco_de_horas_e_integralmente_consumido(solucao_base):
    assert solucao_base.horas_utilizadas == solucao_base.banco_horas == 44


def test_distribuicao_por_faixa_do_cenario_base(solucao_base):
    assert solucao_base.turmas_por_faixa() == {"B1": 13, "B2": 3, "B3": 28}


def test_distribuicao_por_unidade_do_cenario_base(solucao_base):
    """O rateio entre unidades nao e unico: o problema admite otimos alternativos.

    Zona Leste e Centro trocam entre si uma turma de Yoga da manha sem alterar a
    margem otima, e qual das duas a recebe depende da versao do solver. Fixar um
    dos dois rateios travaria em teste uma escolha arbitraria. O que e proprio da
    solucao otima, e portanto verificavel, e o total da rede, a presenca das tres
    unidades e a ordem ditada pela escala de demanda de cada uma.
    """
    por_unidade = solucao_base.turmas_por_unidade()
    assert sum(por_unidade.values()) == 44
    assert set(por_unidade) == {"Zona Leste", "Zona Oeste", "Centro"}
    assert (
        por_unidade["Zona Leste"]
        >= por_unidade["Zona Oeste"]
        >= por_unidade["Centro"]
        >= 9
    )


def test_distribuicao_por_modalidade_do_cenario_base(solucao_base):
    assert solucao_base.turmas_por_modalidade() == {
        "Funcional": 24,
        "Spinning": 10,
        "Crossfit": 3,
        "Yoga": 7,
    }


def test_margem_reconstruida_pelo_lado_fisico(solucao_base):
    """Receita atribuida menos custo direto deve reproduzir a funcao objetivo."""
    ce = cfg.CENARIOS["base"]
    presencas = sum(
        quantidade * cfg.CAPACIDADE_TURMA[m] * ce.ocupacao[b]
        for (_, m, b), quantidade in solucao_base.turmas.items()
    )
    receita = presencas * ce.receita_por_sessao
    assert receita - solucao_base.custo_direto_semanal == pytest.approx(
        solucao_base.margem_semanal, abs=0.01
    )


def test_nivel_minimo_de_servico_e_respeitado(solucao_base):
    for unidade in cfg.UNIDADES:
        for modalidade in cfg.MODALIDADES:
            total = sum(
                solucao_base.turmas[(unidade, modalidade, b)] for b in cfg.FAIXAS
            )
            assert total >= cfg.GRADE.minimo_por_unidade_modalidade


def test_cobertura_da_faixa_intermediaria_e_respeitada(solucao_base):
    for unidade in cfg.UNIDADES:
        total = sum(
            solucao_base.turmas[(unidade, m, "B2")] for m in cfg.MODALIDADES
        )
        assert total >= cfg.GRADE.minimo_faixa_intermediaria


def test_limites_de_demanda_sao_respeitados(solucao_base):
    for chave, quantidade in solucao_base.turmas.items():
        assert quantidade <= solucao_base.limites[chave]


def test_capacidade_de_sala_permanece_com_folga(solucao_base):
    """Sustenta a recomendacao de nao investir em sala adicional."""
    for unidade in cfg.UNIDADES:
        for faixa in cfg.FAIXAS:
            uso = sum(solucao_base.turmas[(unidade, m, faixa)] for m in cfg.MODALIDADES)
            capacidade = cfg.SALAS_POR_UNIDADE[unidade] * cfg.HORAS_SALA_SEMANA[faixa]
            assert uso < 0.20 * capacidade


def test_teto_de_instrutores_permanece_com_folga(solucao_base):
    for modalidade, total in solucao_base.turmas_por_modalidade().items():
        assert total <= cfg.GRADE.teto_por_modalidade[modalidade]


def test_preco_de_sombra_do_banco_de_horas():
    trilha = modelo_grade.preco_sombra_banco_horas("base", passos=11)
    assert trilha[0]["ganho_marginal"] == pytest.approx(38.32, abs=0.01)
    assert trilha[2]["ganho_marginal"] == pytest.approx(38.32, abs=0.01)
    assert trilha[3]["ganho_marginal"] == pytest.approx(32.64, abs=0.01)
    assert trilha[9]["margem_semanal"] == pytest.approx(3_391.80, abs=0.01)
    # A 55a hora deixa de se pagar: o banco justificado para em 54 horas. A
    # margem estaciona, em vez de cair: no otimo nenhuma turma de margem
    # negativa e aberta so para consumir o recurso.
    assert trilha[10]["ganho_marginal"] == pytest.approx(0.0, abs=0.01)
    assert trilha[10]["margem_semanal"] == pytest.approx(3_391.80, abs=0.01)


def test_custo_da_cobertura_do_horario_intermediario():
    custo = modelo_grade.custo_da_cobertura_intermediaria("base")
    assert custo["margem_sem_restricao"] == pytest.approx(3_184.62, abs=0.01)
    assert custo["custo_semanal"] == pytest.approx(136.26, abs=0.01)


def test_ocupacao_de_equilibrio_do_cenario_base():
    equilibrio = modelo_grade.ocupacao_de_equilibrio("base")
    assert equilibrio["Funcional"] == pytest.approx(0.3933, abs=0.0001)
    assert equilibrio["Spinning"] == pytest.approx(0.3963, abs=0.0001)
    assert equilibrio["Yoga"] == pytest.approx(0.4404, abs=0.0001)
    assert equilibrio["Crossfit"] == pytest.approx(0.7012, abs=0.0001)


def test_estrutura_da_grade_e_estavel_entre_cenarios():
    """A recomendacao de grade nao deve depender de acertar o cenario."""
    for nome in ("pessimista", "base", "otimista"):
        solucao = modelo_grade.resolver(nome)
        assert solucao.horas_utilizadas == 44
        assert solucao.turmas_por_faixa()["B2"] == 3


def test_margens_dos_tres_cenarios():
    assert modelo_grade.resolver("pessimista").margem_semanal == pytest.approx(
        2_446.68, abs=0.01
    )
    assert modelo_grade.resolver("otimista").margem_semanal == pytest.approx(
        3_607.56, abs=0.05
    )


# ---------------------------------------------------------------------------
# Modelo B
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def suprimentos_base():
    return modelo_suprimentos.resolver("base")


def test_custo_minimo_de_reposicao(suprimentos_base):
    assert suprimentos_base.custo_total == pytest.approx(14_473.00, abs=0.01)


def test_plano_de_compra_otimo(suprimentos_base):
    esperado = {
        ("Whey", "F2"): 6,
        ("Whey", "F3"): 90,
        ("Creatina", "F2"): 74,
        ("Barra", "F1"): 52,
        ("PreTreino", "F2"): 18,
    }
    obtido = {k: v for k, v in suprimentos_base.compras.items() if v > 0}
    assert obtido == esperado


def test_demanda_e_integralmente_atendida(suprimentos_base):
    for item in cfg.ITENS:
        total = sum(
            suprimentos_base.compras[(item, f)] for f in cfg.FORNECEDORES
        )
        assert total == cfg.SUPRIMENTOS.demanda[item]


def test_capacidade_do_fabricante_direto_e_a_restricao_ativa(suprimentos_base):
    volume = suprimentos_base.volume_por_fornecedor()
    assert volume["F3"] == cfg.SUPRIMENTOS.capacidade["F3"]
    assert volume["F1"] < cfg.SUPRIMENTOS.capacidade["F1"]
    assert volume["F2"] < cfg.SUPRIMENTOS.capacidade["F2"]


def test_teto_de_concentracao_e_respeitado(suprimentos_base):
    total = cfg.SUPRIMENTOS.demanda_total()
    teto = cfg.SUPRIMENTOS.teto_concentracao * total
    assert all(v <= teto for v in suprimentos_base.volume_por_fornecedor().values())


def test_piso_de_diversificacao_esta_inativo(suprimentos_base):
    """Achado do estudo: a politica de diversificacao nao restringe nada.

    A capacidade limitada do fabricante direto ja obriga a pulverizacao, e o
    fornecedor menos utilizado fica bem acima do piso declarado.
    """
    total = cfg.SUPRIMENTOS.demanda_total()
    piso = cfg.SUPRIMENTOS.piso_diversificacao * total
    menor = min(suprimentos_base.volume_por_fornecedor().values())
    assert menor > piso


def test_economia_e_premio_de_seguranca(suprimentos_base):
    assert suprimentos_base.economia_mensal == pytest.approx(375.20, abs=0.01)
    assert suprimentos_base.premio_seguranca == pytest.approx(83.80, abs=0.01)
    assert suprimentos_base.margem_bruta == pytest.approx(10_863.00, abs=0.01)


def test_preco_de_sombra_da_capacidade_do_f3():
    trilha = modelo_suprimentos.preco_sombra_capacidade("F3", "base", passos=8)
    assert trilha[0]["ganho_marginal"] == pytest.approx(2.70, abs=0.01)
    assert trilha[5]["ganho_marginal"] == pytest.approx(2.70, abs=0.01)
    assert trilha[6]["ganho_marginal"] == pytest.approx(1.30, abs=0.01)


# ---------------------------------------------------------------------------
# Consolidacao
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "nome, resultado_esperado, margem_esperada",
    [
        ("pessimista", -529.73, -0.36),
        ("base", 14_011.88, 8.98),
        ("otimista", 22_170.73, 13.01),
    ],
)
def test_resultado_operacional_por_cenario(nome, resultado_esperado, margem_esperada):
    dre = consolidar(
        nome,
        modelo_grade.resolver(nome),
        modelo_suprimentos.resolver(nome),
    )
    assert dre.resultado_operacional == pytest.approx(resultado_esperado, abs=1.00)
    assert dre.margem_operacional_pct == pytest.approx(margem_esperada, abs=0.02)


def test_cenario_pessimista_zera_o_resultado_da_rede():
    """Conclusao central do estudo, travada em teste."""
    dre = consolidar(
        "pessimista",
        modelo_grade.resolver("pessimista"),
        modelo_suprimentos.resolver("pessimista"),
    )
    assert dre.resultado_operacional < 0


def test_margem_da_grade_nao_entra_como_receita():
    """Guarda contra dupla contagem na demonstracao de resultado."""
    solucao = modelo_grade.resolver("base")
    dre = consolidar("base", solucao, modelo_suprimentos.resolver("base"))
    assert dre.receita_mensalidades == pytest.approx(cfg.BASE.mrr, abs=0.01)
    assert dre.custo_grade == pytest.approx(solucao.custo_direto_mensal, abs=0.01)
