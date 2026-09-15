"""
Ponto de entrada do estudo de Pesquisa Operacional da Academia Vertice Fit.

Resolve os dois modelos de programacao linear sob os tres cenarios economicos,
executa as analises de sensibilidade e grava os resultados em reports/.

    python main.py                       execucao completa
    python main.py --cenario base        resolve apenas um cenario
    python main.py --sem-sensibilidade   suprime a analise de sensibilidade
    python main.py --sem-persistencia    executa em memoria, sem gravar

O codigo de saida e zero em caso de sucesso e um em caso de falha estrutural,
permitindo encadeamento em agendadores sem inspecao do texto de log.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import cenario as cfg
from src.modelos import grade as modelo_grade
from src.modelos import suprimentos as modelo_suprimentos
from src.resultado import consolidar

SEPARADOR = "=" * 72


def _formatar_reais(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def executar(
    cenarios: list[str], com_sensibilidade: bool, persistir: bool
) -> dict:
    saida: dict = {
        "executado_em": datetime.now().isoformat(timespec="seconds"),
        "mes_referencia": cfg.MES_REFERENCIA,
        "linha_de_base_d2": {
            "alunos_ativos": cfg.BASE.alunos_ativos,
            "mrr": cfg.BASE.mrr,
            "churn_carteira_pct": cfg.BASE.churn_carteira_pct,
            "frequencia_media_semanal": cfg.BASE.frequencia_media_semanal,
            "subutilizacao_pct": cfg.BASE.subutilizacao_pct,
        },
        "cenarios": {},
    }

    for nome in cenarios:
        ce = cfg.CENARIOS[nome]
        print(SEPARADOR)
        print(f"CENARIO {ce.nome.upper()}: {ce.descricao}")
        print(SEPARADOR)

        sol_grade = modelo_grade.resolver(nome)
        sol_sup = modelo_suprimentos.resolver(nome)
        dre = consolidar(nome, sol_grade, sol_sup)

        print("\nModelo A, grade de aulas coletivas")
        print(f"  turmas alocadas .......... {sol_grade.horas_utilizadas}"
              f" de {sol_grade.banco_horas} horas do banco")
        print(f"  margem de contribuicao ... {_formatar_reais(sol_grade.margem_semanal)}/semana")
        print(f"  custo direto da grade .... {_formatar_reais(sol_grade.custo_direto_mensal)}/mes")
        for unidade in cfg.UNIDADES:
            for faixa in cfg.FAIXAS:
                itens = [
                    f"{m} x{sol_grade.turmas[(unidade, m, faixa)]}"
                    for m in cfg.MODALIDADES
                    if sol_grade.turmas[(unidade, m, faixa)] > 0
                ]
                if itens:
                    print(f"    {unidade:<11} {faixa}: {', '.join(itens)}")

        print("\nModelo B, reposicao de suprimentos")
        print(f"  custo minimo ............. {_formatar_reais(sol_sup.custo_total)}/mes")
        print(f"  economia sobre referencia  {_formatar_reais(sol_sup.economia_mensal)}/mes")
        print(f"  premio de seguranca ...... {_formatar_reais(sol_sup.premio_seguranca)}/mes")
        print(f"  participacao ............. {sol_sup.participacao_por_fornecedor()}")

        print("\nResultado operacional da rede")
        print(f"  receita total ............ {_formatar_reais(dre.receita_total)}/mes")
        print(f"  custo total .............. {_formatar_reais(dre.custo_total)}/mes")
        print(f"  resultado operacional .... {_formatar_reais(dre.resultado_operacional)}/mes"
              f"  ({dre.margem_operacional_pct}%)")
        print(f"  projecao anual ........... {_formatar_reais(dre.resultado_anual)}\n")

        bloco = {
            "descricao": ce.descricao,
            "grade": {
                "margem_semanal": sol_grade.margem_semanal,
                "margem_mensal": round(sol_grade.margem_mensal, 2),
                "custo_direto_mensal": round(sol_grade.custo_direto_mensal, 2),
                "horas_utilizadas": sol_grade.horas_utilizadas,
                "banco_horas": sol_grade.banco_horas,
                "turmas_por_unidade": sol_grade.turmas_por_unidade(),
                "turmas_por_modalidade": sol_grade.turmas_por_modalidade(),
                "turmas_por_faixa": sol_grade.turmas_por_faixa(),
                "grade": {
                    f"{u}|{m}|{b}": q
                    for (u, m, b), q in sol_grade.turmas.items()
                    if q > 0
                },
                "margens_unitarias": {
                    f"{m}|{b}": round(v, 2) for (m, b), v in sol_grade.margens.items()
                },
                "ocupacao_de_equilibrio": modelo_grade.ocupacao_de_equilibrio(nome),
            },
            "suprimentos": {
                "custo_total": sol_sup.custo_total,
                "receita_loja": sol_sup.receita_loja,
                "margem_bruta": sol_sup.margem_bruta,
                "margem_bruta_pct": sol_sup.margem_bruta_pct,
                "economia_mensal": sol_sup.economia_mensal,
                "economia_anual": sol_sup.economia_anual,
                "premio_seguranca": sol_sup.premio_seguranca,
                "compras": {
                    f"{i}|{f}": q for (i, f), q in sol_sup.compras.items() if q > 0
                },
                "participacao_por_fornecedor": sol_sup.participacao_por_fornecedor(),
            },
            "resultado_operacional": {
                "receita_mensalidades": dre.receita_mensalidades,
                "receita_loja": dre.receita_loja,
                "receita_total": dre.receita_total,
                "custo_fixo": dre.custo_fixo,
                "custo_reposicao": dre.custo_reposicao,
                "custo_grade": dre.custo_grade,
                "taxa_meio_pagamento": dre.taxa_meio_pagamento,
                "marketing_retencao": dre.marketing_retencao,
                "custo_total": dre.custo_total,
                "resultado_mensal": dre.resultado_operacional,
                "margem_operacional_pct": dre.margem_operacional_pct,
                "resultado_anual": dre.resultado_anual,
            },
        }

        if com_sensibilidade and nome == cfg.CENARIO_PADRAO:
            print("Analise de sensibilidade do cenario base")
            trilha_horas = modelo_grade.preco_sombra_banco_horas(nome)
            custo_r6 = modelo_grade.custo_da_cobertura_intermediaria(nome)
            trilha_f3 = modelo_suprimentos.preco_sombra_capacidade("F3", nome)
            for passo in trilha_horas[:10]:
                print(f"  banco de horas {int(passo['banco_horas']):>3}: "
                      f"ganho marginal {_formatar_reais(passo['ganho_marginal'])}")
            print(f"  custo da cobertura obrigatoria do horario intermediario: "
                  f"{_formatar_reais(custo_r6['custo_semanal'])}/semana\n")
            bloco["sensibilidade"] = {
                "banco_horas": trilha_horas,
                "cobertura_intermediaria": custo_r6,
                "capacidade_fornecedor_f3": trilha_f3,
            }

        saida["cenarios"][nome] = bloco

    if persistir:
        cfg.ensure_directories()
        destino = cfg.REPORTS_DIR / "resultado_otimizacao.json"
        destino.write_text(
            json.dumps(saida, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"Resultados gravados em {destino}")

    return saida


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Estudo de Pesquisa Operacional da Academia Vertice Fit"
    )
    parser.add_argument(
        "--cenario",
        choices=sorted(cfg.CENARIOS),
        help="resolve apenas o cenario indicado",
    )
    parser.add_argument(
        "--sem-sensibilidade",
        action="store_true",
        help="suprime a analise de sensibilidade",
    )
    parser.add_argument(
        "--sem-persistencia",
        action="store_true",
        help="executa em memoria, sem gravar artefatos",
    )
    args = parser.parse_args()

    cenarios = [args.cenario] if args.cenario else ["pessimista", "base", "otimista"]

    try:
        executar(
            cenarios=cenarios,
            com_sensibilidade=not args.sem_sensibilidade,
            persistir=not args.sem_persistencia,
        )
    except Exception as erro:  # falha estrutural, nao de dominio
        print(f"Falha na execucao: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
