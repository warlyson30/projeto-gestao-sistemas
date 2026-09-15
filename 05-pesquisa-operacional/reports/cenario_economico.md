# Cenario Economico da Academia Vertice Fit

**Projeto:** Academia Vertice Fit. Disciplina 4, Pesquisa Operacional
**Mes de referencia:** janeiro de 2026
**Linha de base:** carteira de 1.478 alunos apurada na Disciplina 2, periodo de
janeiro de 2024 a dezembro de 2025

## 1. Proposito deste documento

Um modelo de programacao linear e apenas uma estrutura vazia ate que alguem
declare quanto vale cada unidade de decisao e quanto custa cada recurso. Este
documento declara esses valores. Ele define o cenario economico que alimenta os
dois modelos de otimizacao da Disciplina 4:

| Modelo | Sentido | Decisao | Objetivo do TAP |
|--------|---------|---------|-----------------|
| A | Maximizacao | Grade semanal de aulas coletivas e uso do banco de horas de instrutores | OE-04, reduzir a ociosidade da grade |
| B | Minimizacao | Distribuicao das compras mensais de suplementos entre fornecedores | Reducao do custo de reposicao |

O cenario nao foi inventado. Toda grandeza aqui declarada pertence a uma de
tres categorias, sempre identificada:

| Categoria | Significado | Como foi obtida |
|-----------|-------------|-----------------|
| Medida | Grandeza apurada sobre dados reais do sistema de gestao | Relatorios da Disciplina 2 |
| Derivada | Grandeza calculada a partir de uma medida, com formula explicita | Aritmetica declarada neste documento |
| Premissa | Estimativa que a base disponivel nao permite medir | Declarada, com faixa de sensibilidade |

A distincao existe porque a fragilidade de um estudo de Pesquisa Operacional
nunca esta na matematica, e sim nos coeficientes. Separar o que foi medido do
que foi estimado permite que a banca ataque a premissa correta em vez de
duvidar do conjunto.

## 2. Bloco medido: o que a Disciplina 2 entregou

Os valores abaixo sao saida direta do pipeline analitico e nao podem ser
alterados neste modulo sem reexecutar a Disciplina 2.

| Codigo | Indicador | Valor | Uso na Disciplina 4 |
|--------|-----------|-------|---------------------|
| n/a | Base valida apos ETL | 1.478 alunos | Denominador da participacao por modalidade |
| n/a | Carteira ativa em 31/12/2025 | 1.067 alunos | Dimensionamento da demanda por unidade |
| KPI-01 | Taxa de evasao da carteira | 27,81% | Define a queda de base do cenario pessimista |
| KPI-03 | Ticket medio mensal | R$ 122,28 | Insumo da receita por sessao |
| KPI-04 | Receita recorrente mensal | R$ 130.719,97 | Receita de mensalidades da demonstracao |
| KPI-05 | Frequencia media semanal | 3,45 sessoes | Divisor da receita por sessao |
| KPI-08 | Carteira de risco prioritario | 122 alunos | Escala da acao de retencao |
| KPI-09 | Receita mensal em risco | R$ 14.426,65 | Referencia de comparacao do ganho |
| KPI-10 | Subutilizacao da estrutura | 31,30% | Justifica a existencia do Modelo A |

### 2.1 Carteira e receita por unidade

A carteira ativa por unidade e obtida subtraindo as evasoes registradas do
total de alunos de cada unidade, conforme a segmentacao `por_unidade` do
relatorio de indicadores.

| Unidade | Alunos na base | Evasoes | Ativos | Ticket medio | MRR derivado |
|---------|----------------|---------|--------|--------------|--------------|
| Zona Leste | 668 | 181 | 487 | R$ 121,45 | R$ 59.146,15 |
| Zona Oeste | 484 | 131 | 353 | R$ 123,58 | R$ 43.623,74 |
| Centro | 326 | 99 | 227 | R$ 122,06 | R$ 27.707,62 |
| **Rede** | **1.478** | **411** | **1.067** | **R$ 122,51** | **R$ 130.477,51** |

O MRR derivado da soma por unidade fica R$ 242,46 abaixo do KPI-04, divergencia
de 0,19%. A causa e o arredondamento dos tickets medios a duas casas decimais
no relatorio da Disciplina 2. O KPI-04 permanece como total de controle da
demonstracao de resultado, e a decomposicao por unidade e usada apenas para
dimensionar demanda relativa, onde o efeito do arredondamento e irrelevante.

Um achado da Disciplina 2 tem consequencia direta sobre a modelagem: a unidade
de matricula nao apresentou associacao detectavel com a evasao (p = 0,505).
Isso autoriza tratar as tres unidades com a mesma estrutura de receita unitaria
e diferencia-las apenas por escala de demanda e por capacidade instalada, sem
introduzir coeficientes distintos de valor por unidade.

### 2.2 Participacao das modalidades

| Modalidade | Alunos | Participacao | Entra no Modelo A |
|------------|--------|--------------|-------------------|
| Musculacao | 662 | 44,79% | Nao, e piso livre e nao turma |
| Funcional | 289 | 19,55% | Sim |
| Spinning | 206 | 13,94% | Sim |
| Crossfit | 188 | 12,72% | Sim |
| Yoga | 133 | 9,00% | Sim |

A musculacao esta fora do Modelo A por natureza do produto, nao por
simplificacao. Ela nao consome sala de aula coletiva nem hora-aula de turma: a
cobertura de instrutor no piso ja esta descontada do banco de horas antes de o
modelo comecar, e nao e variavel de decisao.

## 3. Bloco derivado: a receita marginal por sessao

Esta e a grandeza central do cenario, e a que exige mais cuidado conceitual.

Em uma academia o aluno nao compra aula, compra assinatura. Nao existe receita
incremental ao abrir uma turma: a mensalidade ja foi paga. Atribuir a uma turma
a mensalidade integral dos alunos presentes contaria a mesma receita tantas
vezes quantas fossem as turmas frequentadas pelo aluno na semana, e produziria
um modelo que recomenda abrir turmas indefinidamente.

O criterio adotado inverte a leitura: cada presenca **consome** uma fracao da
mensalidade que o aluno paga. Essa fracao e a receita marginal atribuida a
sessao, e sua derivacao usa apenas grandezas medidas na Disciplina 2.

```
p = ticket_medio_ativo / semanas_por_mes / frequencia_media_semanal

p = 122,51 / 4,33 / 3,45
p = 28,2937 / 3,45
p = R$ 8,20 por sessao frequentada
```

O valor significa: cada vez que um aluno comparece, a academia entrega R$ 8,20
de servico contratado. Uma turma que reune vinte alunos entrega R$ 164,00 de
servico; se custa mais que isso para ser realizada, ela destroi valor, ainda
que a academia continue faturando a mesma mensalidade. E exatamente essa
comparacao que o Modelo A executa em escala.

A grandeza tambem resolve um problema recorrente em modelos de alocacao de
grade: torna comparaveis turmas de modalidades diferentes sem exigir que se
invente preco por aula.

## 4. Bloco de estrutura: capacidade instalada

| Unidade | Salas de aula coletiva | Horas-sala B1 | Horas-sala B2 | Horas-sala B3 |
|---------|------------------------|---------------|---------------|---------------|
| Zona Leste | 3 | 60 | 105 | 75 |
| Zona Oeste | 2 | 40 | 70 | 50 |
| Centro | 2 | 40 | 70 | 50 |

As faixas de horario dividem a semana util:

| Faixa | Janela | Horas por dia | Horas por semana, por sala |
|-------|--------|---------------|----------------------------|
| B1 | 06h00 as 10h00 | 4 | 20 |
| B2 | 10h00 as 17h00 | 7 | 35 |
| B3 | 17h00 as 22h00 | 5 | 25 |

| Modalidade | Capacidade da turma | Fator limitante |
|------------|---------------------|-----------------|
| Funcional | 20 | Area util da sala |
| Spinning | 24 | Numero de bicicletas instaladas |
| Crossfit | 16 | Area por aluno exigida no metodo |
| Yoga | 18 | Area util da sala |

Registro relevante para a leitura dos resultados: a capacidade de sala **nao e
o recurso escasso desta rede**. Somadas as tres unidades, ha 175 horas-sala
apenas na faixa de pico, contra uma demanda que sustenta menos de quarenta
turmas. O gargalo real e o banco de horas de instrutores, e o modelo confirma
isso ao deixar a restricao de sala com folga em todas as celulas.

## 5. Bloco de custos

### 5.1 Custo direto por turma realizada

| Modalidade | Hora-aula com encargos | Custo de sala | Custo total por turma |
|------------|------------------------|---------------|-----------------------|
| Funcional | R$ 55,00 | R$ 9,50 | R$ 64,50 |
| Spinning | R$ 62,00 | R$ 16,00 | R$ 78,00 |
| Crossfit | R$ 78,00 | R$ 14,00 | R$ 92,00 |
| Yoga | R$ 58,00 | R$ 7,00 | R$ 65,00 |

A hora-aula do Crossfit e a mais cara porque o metodo exige certificacao
especifica e a oferta de profissionais habilitados e menor. O custo de sala do
Spinning e o mais alto porque a modalidade concentra climatizacao continua e
manutencao mecanica das bicicletas.

### 5.2 Custos fixos mensais da rede

| Rubrica | Valor mensal |
|---------|--------------|
| Aluguel e condominio das tres unidades | R$ 34.500,00 |
| Folha fixa: recepcao, gerencia e limpeza, com encargos | R$ 38.200,00 |
| Energia, agua e conectividade | R$ 12.400,00 |
| Sistema de gestao, aplicativo e meios de pagamento | R$ 4.900,00 |
| Marketing institucional | R$ 6.200,00 |
| Manutencao e depreciacao de equipamentos | R$ 9.800,00 |
| **Total fixo** | **R$ 106.000,00** |

Despesas variaveis que acompanham a receita: taxa de meio de pagamento de 2,9%
sobre o faturamento e investimento mensal de R$ 3.800,00 nas acoes de retencao
propostas na Disciplina 2, dimensionadas para a carteira de risco de 122
alunos.

## 6. Parametros do Modelo A: grade de aulas coletivas

### 6.1 Matriz de margem de contribuicao por turma, cenario base

Cada celula e `p x capacidade x ocupacao - custo da turma`, em reais por turma
realizada por semana.

| Modalidade | Custo da turma | B1, manha | B2, intermediario | B3, pico |
|------------|----------------|-----------|-------------------|----------|
| Funcional | R$ 64,50 | R$ 50,30 | R$ -7,10 | R$ 91,30 |
| Spinning | R$ 78,00 | R$ 59,76 | R$ -9,12 | R$ 108,96 |
| Crossfit | R$ 92,00 | R$ -0,16 | R$ -46,08 | R$ 32,64 |
| Yoga | R$ 65,00 | R$ 38,32 | R$ -13,34 | R$ 75,22 |

Taxas de ocupacao esperada no cenario base: 70% na faixa da manha, 35% na faixa
intermediaria e 95% no pico noturno.

A matriz ja antecipa o resultado do modelo e explica por que a subutilizacao
medida na Disciplina 2 nao se resolve abrindo turmas: **toda a faixa
intermediaria opera com margem negativa**. O Crossfit da manha esta praticamente
no ponto de equilibrio, com margem de R$ -0,16, o que o torna a celula mais
sensivel do cenario inteiro.

### 6.2 Ocupacao de equilibrio

Taxa de comparecimento a partir da qual a turma deixa de destruir valor:

| Modalidade | Ocupacao de equilibrio | Ocupacao da faixa B2 | Distancia |
|------------|------------------------|----------------------|-----------|
| Funcional | 39,33% | 35,00% | 4,33 p.p. |
| Spinning | 39,63% | 35,00% | 4,63 p.p. |
| Yoga | 44,04% | 35,00% | 9,04 p.p. |
| Crossfit | 70,12% | 35,00% | 35,12 p.p. |

Este e o parametro de maior valor gerencial do cenario. Ele converte a discussao
sobre o horario comercial de opiniao em meta: a faixa intermediaria se torna
lucrativa se a ocupacao do Funcional subir 4,33 pontos percentuais, de 35% para
aproximadamente 40%. Abaixo disso, manter aula no meio do dia e decisao de
posicionamento comercial, com custo mensurado, e nao decisao economica.

### 6.3 Limites de demanda por celula

O numero maximo de turmas que cada celula sustenta e:

```
L[u,m,b] = demanda_de_vagas[u,m,b] / (capacidade[m] x ocupacao[b])

demanda_de_vagas[u,m,b] = ativos[u] x participacao[m] x sessoes_na_modalidade
                          x distribuicao_da_faixa[b]
```

O divisor e a lotacao **esperada** da turma, e nao a capacidade fisica. A
escolha e deliberada e mantem o modelo internamente coerente: abrir turmas ate o
limite produz exatamente a taxa de ocupacao usada no coeficiente da funcao
objetivo. Se o divisor fosse a capacidade fisica, o modelo prometeria uma margem
que a ocupacao real nao entregaria.

Limites resultantes no cenario base, em turmas por semana:

| Unidade | Modalidade | B1 | B2 | B3 |
|---------|------------|----|----|-----|
| Zona Leste | Funcional | 4 | 3 | 6 |
| Zona Leste | Spinning | 2 | 2 | 3 |
| Zona Leste | Crossfit | 3 | 2 | 5 |
| Zona Leste | Yoga | 2 | 1 | 3 |
| Zona Oeste | Funcional | 3 | 2 | 4 |
| Zona Oeste | Spinning | 1 | 1 | 2 |
| Zona Oeste | Crossfit | 2 | 2 | 3 |
| Zona Oeste | Yoga | 1 | 1 | 2 |
| Centro | Funcional | 1 | 1 | 3 |
| Centro | Spinning | 1 | 0 | 1 |
| Centro | Crossfit | 1 | 1 | 2 |
| Centro | Yoga | 1 | 0 | 1 |

### 6.4 Recursos e politicas

| Parametro | Valor | Natureza |
|-----------|-------|----------|
| Banco de horas semanal de aulas coletivas | 44 horas | Contrato vigente com o quadro |
| Teto de horas, Funcional | 26 | Instrutores habilitados |
| Teto de horas, Spinning | 12 | Instrutores habilitados |
| Teto de horas, Crossfit | 14 | Instrutores habilitados |
| Teto de horas, Yoga | 12 | Instrutores habilitados |
| Minimo por unidade e modalidade | 1 turma | Compromisso comercial |
| Minimo na faixa intermediaria, por unidade | 1 turma | Politica de atendimento |

As duas ultimas linhas nao sao restricoes economicas, sao restricoes de
politica. O modelo as respeita e, na analise de sensibilidade, informa quanto
elas custam por semana. Essa e a contribuicao especifica da Pesquisa Operacional
a discussao: nao dizer se a politica esta certa, e sim colocar preco nela.

## 7. Parametros do Modelo B: reposicao junto a fornecedores

### 7.1 Demanda e preco de venda

| Item | Descricao | Demanda mensal | Preco de venda | Receita |
|------|-----------|----------------|----------------|---------|
| Whey | Whey protein, pote de 900 g | 96 un | R$ 149,90 | R$ 14.390,40 |
| Creatina | Creatina monoidratada, 300 g | 74 un | R$ 89,90 | R$ 6.652,60 |
| Barra | Barra proteica, caixa com 12 | 52 cx | R$ 54,90 | R$ 2.854,80 |
| PreTreino | Pre-treino, pote de 300 g | 18 un | R$ 79,90 | R$ 1.438,20 |
| **Total** | | **240 unidades** | | **R$ 25.336,00** |

### 7.2 Custo de aquisicao por fornecedor

Precos unitarios com frete embutido, em reais.

| Item | F1, distribuidor nacional | F2, atacado regional | F3, fabricante direto |
|------|---------------------------|----------------------|-----------------------|
| Whey | 92,40 | 89,90 | **87,20** |
| Creatina | 52,10 | **49,80** | 51,40 |
| Barra | 31,90 | 33,50 | **30,60** |
| PreTreino | 44,70 | **41,20** | 43,90 |
| Capacidade mensal | 150 un | 120 un | 90 un |

Nenhum fornecedor e o mais barato em todos os itens, e o mais barato no item de
maior valor tem a menor capacidade. E essa combinacao que impede a solucao
trivial de comprar tudo do fornecedor mais barato e que da sentido ao modelo.

### 7.3 Politica de suprimento

| Parametro | Valor | Finalidade |
|-----------|-------|-----------|
| Teto de concentracao | 45% do volume, 108 unidades | Limitar a exposicao a interrupcao de fornecedor unico |
| Piso de diversificacao | 15% do volume, 36 unidades | Preservar o relacionamento e o poder de barganha |

As duas restricoes sao de gestao de risco, nao de custo. O modelo mede o premio
que a rede paga por elas.

## 8. Os tres estados do cenario

Programacao linear e deterministica: resolve o problema para um vetor de
coeficientes, nao para uma distribuicao. A forma correta de tratar incerteza
neste contexto e resolver o mesmo modelo sob estados distintos e comparar as
solucoes, e nao embutir uma media que nao corresponde a nenhum futuro possivel.

| Driver | Pessimista | Base | Otimista |
|--------|-----------|------|----------|
| Receita por sessao | R$ 8,20 | R$ 8,20 | R$ 8,61 |
| Reajuste real de tabela | 0% | 0% | +5% |
| Carteira ativa | -6% | estavel | +4% |
| Ocupacao B1, B2, B3 | 65%, 30%, 90% | 70%, 35%, 95% | 75%, 40%, 100% |
| Hora-aula do instrutor | +8% | referencia | +4% |
| Custo de sala | +6% | referencia | +3% |
| Custos fixos | +5% | referencia | +4% |
| Custo de insumo da loja | estavel | referencia | +3% |

**Pessimista.** A evasao medida na Disciplina 2 segue sem tratamento e corroi
6% da carteira ativa no horizonte de um ano. A ausencia de reajuste real, somada
a um dissidio da categoria acima da inflacao, comprime a margem por dois lados
ao mesmo tempo.

**Base.** Continuidade das condicoes observadas. Precos e custos evoluem juntos,
a carteira se mantem e o comportamento de frequencia nao muda. Serve como
referencia de comparacao, nao como projecao mais provavel.

**Otimista.** As acoes de retencao propostas na Disciplina 2 sao entregues e
recuperam parte da carteira, o que sustenta recomposicao real de tabela de 5% e
eleva o comparecimento em cinco pontos percentuais em cada faixa. Neste estado a
faixa intermediaria cruza o ponto de equilibrio no Funcional e no Spinning, e o
modelo passa a abrir turmas no meio do dia por decisao economica, e nao por
imposicao de politica.

## 9. Demonstracao de resultado sob cada estado

Valores mensais, ja incorporando a solucao otima dos dois modelos.

| Linha | Pessimista | Base | Otimista |
|-------|-----------|------|----------|
| Receita de mensalidades | R$ 122.876,77 | R$ 130.719,97 | R$ 142.746,21 |
| Receita da loja | R$ 23.815,84 | R$ 25.336,00 | R$ 27.666,91 |
| **Receita total** | **R$ 146.692,61** | **R$ 156.055,97** | **R$ 170.413,12** |
| Custos fixos de estrutura | R$ 111.300,00 | R$ 106.000,00 | R$ 110.240,00 |
| Custo de reposicao da loja | R$ 13.604,62 | R$ 14.473,00 | R$ 15.503,48 |
| Custo direto da grade | R$ 14.263,63 | R$ 13.245,47 | R$ 13.756,93 |
| Taxa de meio de pagamento | R$ 4.254,09 | R$ 4.525,62 | R$ 4.941,98 |
| Marketing de retencao | R$ 3.800,00 | R$ 3.800,00 | R$ 3.800,00 |
| **Custo total** | **R$ 147.222,34** | **R$ 142.044,09** | **R$ 148.242,39** |
| **Resultado operacional** | **R$ -529,73** | **R$ 14.011,88** | **R$ 22.170,73** |
| Margem operacional | -0,36% | 8,98% | 13,01% |
| Projecao anual | R$ -6.356,76 | R$ 168.142,56 | R$ 266.048,76 |

A leitura mais importante da tabela nao esta no cenario otimista, esta no
pessimista. Uma perda de 6% da carteira, plenamente compativel com o churn de
27,81% medido na Disciplina 2 caso nada seja feito, e suficiente para levar o
resultado operacional da rede a zero. A evasao deixa de ser um problema de
marketing e passa a ser a variavel que define a solvencia operacional da
empresa.

Registro metodologico obrigatorio: a margem de contribuicao produzida pela
funcao objetivo do Modelo A **nao aparece nesta demonstracao como receita**. Ela
e receita atribuida, construida ao imputar a cada presenca a fracao da
mensalidade que ela consome, e a mensalidade ja esta contabilizada na primeira
linha. O que o Modelo A entrega a demonstracao e o custo direto da grade que ele
escolheu. Somar as duas grandezas contaria a mesma receita duas vezes.

## 10. Registro de premissas

Toda grandeza que a base da Disciplina 2 nao permite medir esta declarada
abaixo, com a faixa em que foi testada.

| Codigo | Premissa | Valor adotado | Origem | Sensibilidade |
|--------|----------|---------------|--------|---------------|
| P-01 | Distribuicao da demanda entre faixas de horario | 28% / 12% / 60% | Premissa. A base registra frequencia agregada, nao horario de check-in | Parametro de maior incerteza do modelo |
| P-02 | Sessoes semanais na modalidade principal | 2,21 | Derivada: 3,45 x 0,64, com 64% das sessoes na modalidade de matricula | Desloca proporcionalmente os limites de demanda |
| P-03 | Taxa de ocupacao esperada por faixa | 70% / 35% / 95% | Premissa operacional | Testada nos tres estados |
| P-04 | Custo da hora-aula por modalidade | R$ 55,00 a R$ 78,00 | Premissa, praticado no mercado de Sao Paulo | Testada em +4% e +8% |
| P-05 | Banco de horas semanal de aulas coletivas | 44 horas | Contrato vigente | Testado de 44 a 58 horas |
| P-06 | Estrutura de custos fixos | R$ 106.000,00 | Premissa gerencial | Testada em +4% e +5% |
| P-07 | Demanda e precos da loja de suplementos | 240 unidades, R$ 25.336,00 | Premissa comercial | Escala com a carteira ativa |
| P-08 | Tabela de precos dos fornecedores | Ver secao 7.2 | Premissa comercial, janeiro de 2026 | Testada em +3% |
| P-09 | Teto de concentracao e piso de diversificacao | 45% e 15% | Politica de risco declarada | Custo medido no resultado |

O parametro P-01 merece destaque. E a unica premissa cuja alteracao pode mudar
a estrutura da solucao, e nao apenas sua magnitude, porque ele redistribui
demanda entre faixas com margens de sinal oposto. A recomendacao tecnica
decorrente e concreta: instrumentar o registro de horario de check-in no sistema
de gestao, o que converteria P-01 de premissa em grandeza medida e eliminaria a
maior fragilidade do estudo.

## 11. Limitacoes declaradas

O cenario e mensal e estatico. Nao trata sazonalidade, embora o setor apresente
concentracao de matriculas no primeiro trimestre e queda no periodo de festas.
Incorporar sazonalidade exigiria um modelo multiperiodo, com estoque de horas e
de suplementos ligando os meses, o que esta fora do escopo desta disciplina.

Os coeficientes sao deterministicos. A ocupacao de uma turma e uma variavel
aleatoria, e o modelo trabalha com sua esperanca. A consequencia pratica e que
celulas proximas do ponto de equilibrio, como o Crossfit da manha com margem de
R$ -0,16, nao devem ser decididas apenas pelo sinal da margem: a incerteza do
coeficiente e maior que o proprio coeficiente.

A base de dados da Disciplina 2 e sintetica, gerada com defeitos injetados de
forma controlada para exercitar o pipeline de tratamento. Os indicadores dela
derivados sao internamente consistentes e reproduziveis, porem descrevem uma
empresa ficticia. O cenario economico construido sobre eles preserva essa
natureza: e coerente e auditavel, e nao e a realidade de uma academia especifica.
