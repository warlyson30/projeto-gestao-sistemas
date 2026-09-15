"""
Testes de coerencia do cenario economico.

Estes testes nao verificam o solver, verificam o cenario. Um coeficiente
digitado com uma casa decimal errada nao produz erro de execucao: produz um
resultado plausivel e falso, que e o modo de falha mais perigoso de um estudo de
Pesquisa Operacional. As assercoes abaixo travam as relacoes que precisam valer
por construcao.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import cenario as cfg


def test_receita_por_sessao_deriva_dos_kpis_da_d2():
    """A receita por sessao deve reproduzir o quociente declarado no relatorio."""
    ticket_ativo = cfg.BASE.mrr / cfg.BASE.alunos_ativos
    esperado = ticket_ativo / cfg.SEMANAS_POR_MES / cfg.BASE.frequencia_media_semanal
    adotado = cfg.CENARIOS["base"].receita_por_sessao
    assert adotado == pytest.approx(esperado, abs=0.01)


def test_carteira_ativa_por_unidade_fecha_com_o_total():
    assert sum(cfg.BASE.ativos_por_unidade.values()) == cfg.BASE.alunos_ativos


def test_participacoes_das_modalidades_somam_um():
    total = sum(
        cfg.participacao_modalidade(m) for m in cfg.BASE.alunos_por_modalidade
    )
    assert total == pytest.approx(1.0, abs=1e-9)


def test_musculacao_esta_fora_do_modelo_de_grade():
    """A musculacao e piso livre, nao turma, e nao pode virar variavel."""
    assert "Musculacao" not in cfg.MODALIDADES
    assert "Musculacao" in cfg.BASE.alunos_por_modalidade


def test_ocupacao_cresce_da_faixa_intermediaria_para_o_pico():
    for nome, ce in cfg.CENARIOS.items():
        assert ce.ocupacao["B2"] < ce.ocupacao["B1"] < ce.ocupacao["B3"], nome
        assert 0.0 < ce.ocupacao["B2"] and ce.ocupacao["B3"] <= 1.0, nome


def test_faixa_intermediaria_opera_abaixo_do_equilibrio_no_cenario_base():
    """Achado estrutural do estudo: nenhum item cobre custo no meio do dia."""
    ce = cfg.CENARIOS["base"]
    for modalidade in cfg.MODALIDADES:
        assert ce.margem_turma(modalidade, "B2") < 0
        assert ce.ocupacao_equilibrio(modalidade) > ce.ocupacao["B2"]


def test_pico_cobre_custo_em_todas_as_modalidades():
    for nome, ce in cfg.CENARIOS.items():
        for modalidade in cfg.MODALIDADES:
            assert ce.margem_turma(modalidade, "B3") > 0, f"{nome}/{modalidade}"


def test_cenarios_estao_ordenados_pela_margem_do_pico():
    pico = {
        nome: ce.margem_turma("Funcional", "B3") for nome, ce in cfg.CENARIOS.items()
    }
    assert pico["pessimista"] < pico["base"] < pico["otimista"]


def test_capacidade_de_sala_excede_a_demanda_em_todas_as_celulas():
    """Justifica a afirmacao de que sala nao e o recurso escasso da rede."""
    ce = cfg.CENARIOS["base"]
    for unidade in cfg.UNIDADES:
        for faixa in cfg.FAIXAS:
            demanda = sum(
                cfg.limite_turmas(unidade, m, faixa, ce) for m in cfg.MODALIDADES
            )
            capacidade = (
                cfg.SALAS_POR_UNIDADE[unidade] * cfg.HORAS_SALA_SEMANA[faixa]
            )
            assert demanda < capacidade


def test_banco_de_horas_e_menor_que_a_demanda_total():
    """Se nao fosse, o Modelo A seria trivial e a restricao R1 decorativa."""
    ce = cfg.CENARIOS["base"]
    demanda = sum(
        cfg.limite_turmas(u, m, b, ce)
        for u in cfg.UNIDADES
        for m in cfg.MODALIDADES
        for b in cfg.FAIXAS
    )
    assert cfg.GRADE.banco_horas_semanal < demanda


def test_nenhum_fornecedor_atende_sozinho_a_demanda():
    """Se um atendesse, o Modelo B teria solucao trivial."""
    sup = cfg.SUPRIMENTOS
    for fornecedor in cfg.FORNECEDORES:
        assert sup.capacidade[fornecedor] < sup.demanda_total()


def test_capacidade_conjunta_dos_fornecedores_atende_a_demanda():
    sup = cfg.SUPRIMENTOS
    assert sum(sup.capacidade.values()) >= sup.demanda_total()


def test_politica_de_risco_e_factivel():
    """Piso e teto precisam admitir ao menos uma solucao viavel."""
    sup = cfg.SUPRIMENTOS
    total = sup.demanda_total()
    teto = sup.teto_concentracao * total
    piso = sup.piso_diversificacao * total
    limites = [min(sup.capacidade[f], teto) for f in cfg.FORNECEDORES]
    assert sum(limites) >= total
    assert piso * len(cfg.FORNECEDORES) <= total
    assert all(piso <= limite for limite in limites)


def test_nenhum_fornecedor_domina_todos_os_itens():
    """Se dominasse, nao haveria decisao a tomar."""
    sup = cfg.SUPRIMENTOS
    vencedores = {
        min(cfg.FORNECEDORES, key=lambda f: sup.custo_aquisicao[i][f])
        for i in cfg.ITENS
    }
    assert len(vencedores) > 1


def test_preco_de_venda_supera_o_maior_custo_de_aquisicao():
    sup = cfg.SUPRIMENTOS
    for item in cfg.ITENS:
        assert sup.preco_venda[item] > max(sup.custo_aquisicao[item].values())


def test_receita_da_loja_confere_com_a_tabela_do_relatorio():
    assert cfg.SUPRIMENTOS.receita_loja() == pytest.approx(25_336.00, abs=0.01)


def test_custos_fixos_conferem_com_a_tabela_do_relatorio():
    assert cfg.CUSTOS.total_fixo() == pytest.approx(106_000.00, abs=0.01)
