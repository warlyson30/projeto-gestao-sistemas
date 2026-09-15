# Requisitos e diagnostico

## As duas dores de negocio

1. **Alta evasao de alunos (churn).** A academia nao consegue prever quais
   alunos estao prestes a cancelar o plano, e perde receita recorrente sem
   tempo de agir.
2. **Ineficiencia operacional.** Ma alocacao de horarios e instrutores nos
   periodos de pico, e custo elevado na reposicao de suplementos e
   equipamentos junto a fornecedores.

## Diagnostico quantitativo

Os numeros abaixo sao saida do pipeline analitico da Disciplina 3 deste
repositorio, em [`03-analise-de-dados/`](../03-analise-de-dados), e nao
estimativas: cada um deles esta reproduzido pelo codigo e pelos relatorios
publicados naquela pasta.

| Indicador | Valor apurado | Consequencia |
|-----------|---------------|--------------|
| Churn | 27,81% | Dimensiona a perda de carteira a ser reduzida |
| Ticket medio | R$ 122,28 | Converte cada cancelamento em receita perdida |
| Receita recorrente mensal | R$ 130.719,97 | Base da demonstracao de resultado |
| Frequencia media | 3,45 sessoes por semana | Divisor da receita marginal por sessao |
| Subutilizacao da grade | 31,30% | Evidencia a ineficiencia de alocacao |
| Base valida analisada | 1.478 alunos | Denominador das segmentacoes |

O teste de associacao entre unidade e evasao resultou em p = 0,505, ou seja,
nao ha diferenca estatistica de evasao entre as tres unidades, o que autoriza
tratar a receita unitaria como identica nos modelos de otimizacao.

## Diagnostico de seguranca

O estudo da Disciplina 3, em
[`04-seguranca-da-informacao/`](../04-seguranca-da-informacao), mapeou 20
ameacas pela Matriz GUT. A de maior nota, 125, foi o Controle de Acesso
Quebrado (OWASP A01:2021) no painel administrativo: sem segregacao tecnica
entre os perfis Recepcao, Instrutor e Gerencia, uma credencial de recepcao
alcanca funcionalidades gerenciais. O diagnostico e que a lacuna mais critica
esta na camada de autorizacao do sistema, e nao em um ataque externo
sofisticado.

## Requisitos que decorrem do diagnostico

| Requisito | Onde e atendido |
|-----------|-----------------|
| Identificar os fatores associados a evasao a partir de dados reais do sistema | [`03-analise-de-dados/`](../03-analise-de-dados) |
| Tratar dados pessoais e de saude em conformidade com a LGPD | [`04-seguranca-da-informacao/`](../04-seguranca-da-informacao) |
| Impedir acesso indevido entre perfis do painel administrativo | [`04-seguranca-da-informacao/`](../04-seguranca-da-informacao) |
| Reduzir a subutilizacao da grade de aulas e do banco de horas | [`05-pesquisa-operacional/`](../05-pesquisa-operacional) |
| Reduzir o custo de reposicao de estoque junto a fornecedores | [`05-pesquisa-operacional/`](../05-pesquisa-operacional) |
| Formalizar prazo, custo, escopo e riscos da iniciativa | [`02-gestao-de-projetos/`](../02-gestao-de-projetos) |

Os objetivos especificos OE-01 a OE-04 citados nas entregas foram declarados no
Termo de Abertura do Projeto, artefato da Disciplina 1, que consta do Documento
Final entregue ao professor.
