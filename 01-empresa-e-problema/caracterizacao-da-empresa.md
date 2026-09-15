# Caracterizacao da empresa

## Identificacao

**Nome:** Academia Vertice Fit.

**Natureza:** empresa ficticia, criada para o Projeto em Gestao de Sistemas
Computacionais. Nenhum dado real de pessoa ou de empresa foi usado no estudo.

**Ramo de atuacao:** academia de musculacao e treinamento funcional.

**Unidades:** tres, identificadas no estudo como Zona Leste, Zona Oeste e
Centro.

## Sistema de gestao

O sistema da rede registra e controla:

| Modulo | Funcao |
|--------|--------|
| Aplicativo do aluno | Check-in remoto, consulta de plano e de grade |
| Painel administrativo web | Cadastro, matricula, mensalidade e relatorios |
| Catraca e wearable | Check-in presencial nas unidades |
| Modulo financeiro | Cobranca de mensalidade e pagamentos |
| Modulo de estoque | Suplementos e equipamentos, compra junto a fornecedores |
| Pipeline analitico | Indicadores de negocio a partir dos dados do sistema |

## Dados tratados

O contrato de dados do pipeline analitico, o `SCHEMA_ESPERADO` definido em
[`03-analise-de-dados/src/etl/extract.py`](../03-analise-de-dados/src/etl/extract.py),
formaliza os campos efetivamente tratados:

`id_aluno`, `data_matricula`, `data_cancelamento`, `plano`,
`valor_mensalidade`, `unidade`, `modalidade_principal`, `idade`,
`frequencia_semanal`, `usa_app` e `checkins_app_mes`.

A base publicada no repositorio e sintetica, gerada pelo proprio projeto, e nao
contem dado pessoal de nenhuma pessoa real. O tratamento desses campos, as
bases legais e os direitos do titular estao registrados no RoPA da Disciplina 3,
em [`04-seguranca-da-informacao/`](../04-seguranca-da-informacao).

## Processos operacionais considerados

Cadastro do aluno, pagamento da mensalidade, controle de acesso fisico as
unidades, ficha de saude e anamnese, alocacao de instrutores e horarios, e
reposicao de estoque junto a fornecedores.
