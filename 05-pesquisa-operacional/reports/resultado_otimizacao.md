# Resultado da Otimizacao

**Projeto:** Academia Vertice Fit. Disciplina 4, Pesquisa Operacional
**Cenario:** ver `cenario_economico.md`
**Mes de referencia:** janeiro de 2026
**Ambiente de referencia:** Python 3.12 com SciPy 1.18.1, versoes fixadas em
`requirements.txt`. Todos os numeros deste relatorio sao reproduzidos por
`python main.py` e travados na suite de testes.

## 1. Modelo A: grade de aulas coletivas, cenario base

### 1.1 Solucao otima

Margem de contribuicao semanal: **R$ 3.048,36**
Equivalente mensal: **R$ 13.199,40**
Banco de horas: 44 horas contratadas, **44 utilizadas**, folga zero

| Unidade | B1, manha | B2, intermediario | B3, pico | Total |
|---------|-----------|-------------------|----------|-------|
| Zona Leste | Funcional 4, Spinning 2 | Funcional 1 | Funcional 6, Spinning 3, Yoga 3, Crossfit 1 | 20 |
| Zona Oeste | Funcional 3, Spinning 1 | Funcional 1 | Funcional 4, Spinning 2, Yoga 2, Crossfit 1 | 14 |
| Centro | Funcional 1, Spinning 1, Yoga 1 | Funcional 1 | Funcional 3, Spinning 1, Yoga 1, Crossfit 1 | 10 |
| **Rede** | **13** | **3** | **28** | **44** |

O rateio entre unidades nao e unico. Zona Leste e Centro podem trocar entre si a
turma de Yoga da manha sem alterar a margem otima, porque a celula tem o mesmo
coeficiente nas duas unidades e ambas tem folga de demanda e de sala. O que a
otimalidade determina, e que se mantem em qualquer solucao otima, e o total da
rede, a distribuicao por faixa e a distribuicao por modalidade.

| Modalidade | Turmas alocadas | Teto de instrutores | Folga |
|------------|-----------------|---------------------|-------|
| Funcional | 24 | 26 | 2 |
| Spinning | 10 | 12 | 2 |
| Yoga | 7 | 12 | 5 |
| Crossfit | 3 | 14 | 11 |

### 1.2 Verificacao da solucao

A margem otima pode ser reconstruida pelo lado fisico, o que confirma a
consistencia interna do modelo:

| Faixa | Presencas esperadas por semana | Receita atribuida |
|-------|-------------------------------|-------------------|
| B1, manha | 191,8 | R$ 1.572,76 |
| B2, intermediario | 21,0 | R$ 172,20 |
| B3, pico | 532,0 | R$ 4.362,40 |
| **Total** | **744,8** | **R$ 6.107,36** |

Receita atribuida de R$ 6.107,36 menos custo direto de R$ 3.059,00 resulta em
R$ 3.048,36, identico ao valor da funcao objetivo.

Capacidade ofertada pela grade: 894 vagas por semana, com ocupacao media
esperada de 83,3%.

### 1.3 Restricoes ativas

| Restricao | Situacao | Consequencia |
|-----------|----------|--------------|
| R1, banco de horas | **Ativa**, folga zero | E o unico recurso escasso da rede |
| R2, capacidade de sala | Inativa em todas as celulas, folga superior a 80% | Investir em sala nao produz ganho |
| R3, quadro de instrutores | Inativa em todas as modalidades | O gargalo e o volume de horas, nao a habilitacao |
| R4, demanda por celula | Ativa em 17 das 36 celulas | A grade esgota a demanda das celulas de maior margem |
| R5, minimo por modalidade | Ativa no Crossfit nas tres unidades | Sem ela o Crossfit nao seria ofertado |
| R6, cobertura intermediaria | Ativa nas tres unidades | Custo medido na secao 1.5 |

A leitura conjunta de R1 e R2 e o achado estrutural do modelo. A rede tem
capacidade fisica ociosa em abundancia e nenhuma folga de horas de instrutor.
Qualquer plano de expansao que comece por obra civil ou por sala adicional
aplicaria capital no recurso errado.

### 1.4 Preco de sombra do banco de horas

Em programacao inteira o multiplicador dual da relaxacao linear nao mede o ganho
efetivo de relaxar o recurso. O preco de sombra abaixo foi obtido por
reexecucao do modelo com o banco incrementado, que e a leitura que o gestor pode
levar a mesa de negociacao.

| Hora adicional | Turma que entra | Ganho marginal por semana | Margem acumulada |
|----------------|-----------------|---------------------------|------------------|
| 45 | Yoga, manha | R$ 38,32 | R$ 3.086,68 |
| 46 | Yoga, manha | R$ 38,32 | R$ 3.125,00 |
| 47 | Yoga, manha | R$ 38,32 | R$ 3.163,32 |
| 48 a 54 | Crossfit, pico | R$ 32,64 por hora | R$ 3.391,80 |
| 55 em diante | nenhuma turma entra | R$ 0,00 | R$ 3.391,80, estavel |

**Banco de horas economicamente justificado: 54 horas por semana.** Ampliar o
contrato de 44 para 54 horas eleva a margem de contribuicao em R$ 343,44 por
semana, equivalentes a R$ 1.487,09 por mes e R$ 17.845,08 por ano. Da 55a hora
em diante a margem estaciona em R$ 3.391,80: esgotadas as celulas de margem
positiva com demanda disponivel, o otimo deixa a hora adicional ociosa em vez de
abrir turma que destroi valor. A ampliacao alem de 54 horas nao se paga.

Este e o resultado de maior aplicabilidade imediata do estudo, porque a decisao
correspondente esta inteiramente sob controle da empresa e nao depende de
mudanca de comportamento do aluno.

### 1.5 Custo da politica de cobertura do horario intermediario

| Configuracao | Margem semanal |
|--------------|----------------|
| Com a restricao R6, tres turmas obrigatorias no meio do dia | R$ 3.048,36 |
| Sem a restricao R6 | R$ 3.184,62 |
| **Custo da politica** | **R$ 136,26 por semana** |

Equivalente a R$ 590,01 por mes e R$ 7.080,07 por ano. O custo tem duas
componentes: a margem negativa das tres turmas do meio do dia, de R$ 7,10 cada,
e o deslocamento de tres turmas de Yoga da manha que teriam entregue R$ 38,32
cada. A segunda componente e cinco vezes maior que a primeira e nao seria
visivel sem o modelo, porque decorre da escassez do banco de horas e nao da
turma em si.

A decisao permanece com a diretoria. O que o modelo entrega e o preco: manter a
academia com aula no horario comercial custa R$ 7.080,07 por ano, e essa quantia
deve ser comparada ao valor comercial de nao fechar a grade no meio do dia.

### 1.6 Diagnostico da subutilizacao

A Disciplina 2 mediu subutilizacao de 31,30% da estrutura (KPI-10) e o TAP fixou
no objetivo OE-04 a meta de reduzir a ociosidade da grade em 15%. O modelo
mostra que **essa meta nao e alcancavel abrindo turmas no horario ocioso**, e
explica por que.

| Modalidade | Ocupacao de equilibrio | Ocupacao esperada em B2 | Diferenca |
|------------|------------------------|-------------------------|-----------|
| Funcional | 39,33% | 35,00% | 4,33 p.p. |
| Spinning | 39,63% | 35,00% | 4,63 p.p. |
| Yoga | 44,04% | 35,00% | 9,04 p.p. |
| Crossfit | 70,12% | 35,00% | 35,12 p.p. |

A faixa intermediaria esta 4,33 pontos percentuais abaixo do ponto de
equilibrio na modalidade mais eficiente. A conclusao operacional inverte a
formulacao da meta: o caminho para OE-04 nao e alocar mais horas no meio do dia,
e sim elevar a ocupacao do meio do dia acima de 40%, por precificacao
diferenciada ou por campanha dirigida ao publico com disponibilidade diurna.
Alcancada essa ocupacao, o proprio modelo passa a abrir as turmas por decisao
economica, como ocorre no cenario otimista.

Alem disso, a grade otima atende 744,8 das 1.301,9 vagas semanais demandadas
para aulas coletivas, ou seja, **57,2% da demanda**. Coexistem, portanto,
ociosidade de sala e demanda reprimida de aula, e o elo entre as duas e o banco
de horas.

## 2. Modelo B: reposicao junto a fornecedores, cenario base

### 2.1 Solucao otima

Custo minimo de reposicao: **R$ 14.473,00 por mes**

| Item | F1 | F2 | F3 | Demanda |
|------|----|----|----|---------|
| Whey | 0 | 6 | 90 | 96 |
| Creatina | 0 | 74 | 0 | 74 |
| Barra | 52 | 0 | 0 | 52 |
| PreTreino | 0 | 18 | 0 | 18 |
| **Total** | **52** | **98** | **90** | **240** |
| Participacao | 21,7% | 40,8% | 37,5% | 100% |

| Indicador | Valor |
|-----------|-------|
| Receita mensal da loja | R$ 25.336,00 |
| Custo otimizado | R$ 14.473,00 |
| Margem bruta | R$ 10.863,00, 42,88% |
| Custo com compra sem criterio | R$ 14.848,20 |
| **Economia mensal da otimizacao** | **R$ 375,20, 2,53%** |
| Economia anual | R$ 4.502,40 |

A referencia de comparacao e o custo de comprar sem criterio, rateando o volume
igualmente entre os tres fornecedores. A escolha e conservadora e deliberada:
comparar com o fornecedor mais caro inflaria o ganho atribuido ao modelo, e
comparar com o mais barato ignoraria que ele nao tem capacidade para atender
sozinho a demanda.

### 2.2 Restricoes ativas

| Restricao | Situacao |
|-----------|----------|
| S1, atendimento da demanda | Ativa por construcao, igualdade |
| S2, capacidade do F3 | **Ativa**, 90 de 90 unidades |
| S2, capacidade do F1 e F2 | Inativa |
| S3, teto de concentracao de 45% | Inativa, maior participacao e 40,8% |
| S4, piso de diversificacao de 15% | **Inativa**, e o achado da secao 2.4 |

### 2.3 Preco de sombra da capacidade do F3

| Unidade adicional de capacidade | Ganho marginal |
|---------------------------------|----------------|
| 1a a 6a | R$ 2,70 por unidade |
| 7a em diante | R$ 1,30 por unidade |

O degrau tem explicacao economica direta. As seis primeiras unidades adicionais
trazem de volta ao F3 as seis unidades de Whey que hoje sao compradas do F2, com
economia de R$ 2,70 cada, diferenca entre R$ 89,90 e R$ 87,20. Esgotado esse
volume, as unidades seguintes deslocam Barra do F1 para o F3, com economia menor
de R$ 1,30.

Traduzido em pauta de negociacao: ampliar o lote mensal do fabricante direto em
seis unidades vale ate R$ 16,20 por mes para a rede, e a partir dai o ganho cai
pela metade. E um numero pequeno, e essa e a informacao util: **nao ha ganho
relevante em negociar capacidade adicional com o F3**, e o esforco comercial
rende mais em outra frente.

### 2.4 O premio de seguranca de suprimento e o piso inativo

| Configuracao | Custo mensal |
|--------------|--------------|
| Otimo irrestrito, ignorando capacidade e politica de risco | R$ 14.389,20 |
| Otimo com todas as restricoes | R$ 14.473,00 |
| **Premio de seguranca de suprimento** | **R$ 83,80 por mes** |

A politica de nao depender de um fornecedor unico custa R$ 83,80 por mes, ou
R$ 1.005,60 por ano, equivalentes a 0,58% do custo de reposicao. E um premio
baixo para o risco que evita, e a decisao de mante-la fica sustentada por numero
e nao por preferencia.

Achado que so o modelo revela: **o piso de diversificacao de 15% nao esta
restringindo nada**. A capacidade limitada do fabricante direto, de 90 unidades
contra uma demanda de 240, ja obriga a rede a distribuir as compras, e o
fornecedor menos utilizado recebe 52 unidades, muito acima do piso de 36. A
politica de diversificacao, tal como escrita hoje, e redundante: o custo de
R$ 83,80 vem inteiramente da capacidade do F3, e nao dela. Reescrever a politica
com piso de 15% e inofensivo, porem tambem inutil, e da a falsa impressao de que
o risco esta sendo gerenciado por decisao ativa quando esta sendo gerenciado por
acidente de capacidade.

## 3. Comparacao entre os tres cenarios

| Grandeza | Pessimista | Base | Otimista |
|----------|-----------|------|----------|
| Turmas alocadas | 44 | 44 | 44 |
| Margem de contribuicao semanal | R$ 2.446,68 | R$ 3.048,36 | R$ 3.607,56 |
| Margem de contribuicao mensal | R$ 10.594,12 | R$ 13.199,40 | R$ 15.620,73 |
| Custo direto mensal da grade | R$ 14.263,63 | R$ 13.245,47 | R$ 13.756,93 |
| Turmas no horario intermediario | 3, margem de R$ -20,27 cada | 3, margem de R$ -7,10 cada | 3, margem de R$ 1,89 cada |
| Custo minimo de reposicao | R$ 14.473,00 | R$ 14.473,00 | R$ 14.907,19 |
| Resultado operacional mensal | R$ -529,73 | R$ 14.011,88 | R$ 22.170,73 |
| Margem operacional | -0,36% | 8,98% | 13,01% |
| Resultado anual projetado | R$ -6.356,76 | R$ 168.142,56 | R$ 266.048,76 |

Tres observacoes sobre a comparacao.

A primeira e que a estrutura da solucao do Modelo A e estavel entre os cenarios.
As 44 horas sao sempre integralmente consumidas, a faixa de pico e sempre
saturada primeiro e a faixa intermediaria so recebe as turmas que a politica
impoe. A robustez e util: significa que a recomendacao de grade nao depende de
acertar o cenario, apenas sua magnitude financeira depende.

A segunda e que no cenario otimista as margens do Funcional e do Spinning no
horario intermediario tornam-se positivas, R$ 1,89 e R$ 1,70 por turma. As tres
turmas obrigatorias deixam de ser um custo e passam a ser marginalmente
lucrativas. A restricao R6 deixaria de ter preco, o que confirma pelo lado do
modelo o diagnostico da secao 1.6.

A terceira e a mais relevante para a diretoria. O cenario pessimista nao supoe
crise setorial nem choque externo: supoe apenas que a evasao de 27,81% medida na
Disciplina 2 permaneca sem tratamento e reduza a carteira ativa em 6%. Essa
hipotese, isolada, zera o resultado operacional da rede. **A retencao nao e uma
iniciativa de marketing com retorno desejavel, e a variavel que separa a
operacao lucrativa da operacao deficitaria.**

## 4. Sintese das recomendacoes

| Prioridade | Recomendacao | Ganho estimado | Base no modelo |
|------------|--------------|----------------|----------------|
| 1 | Ampliar o banco de horas de aulas coletivas de 44 para 54 horas semanais | R$ 17.845,08 por ano | Preco de sombra de R1, secao 1.4 |
| 2 | Elevar a ocupacao do horario intermediario de 35% para 40% por precificacao diferenciada | Elimina custo de R$ 7.080,07 por ano e viabiliza expansao da grade diurna | Ocupacao de equilibrio, secao 1.6 |
| 3 | Sustentar as acoes de retencao propostas na Disciplina 2 | Diferenca de R$ 174.499,32 por ano entre o cenario base e o pessimista | Comparacao de cenarios, secao 3 |
| 4 | Manter o plano de compra otimizado e revisa-lo mensalmente | R$ 4.502,40 por ano | Modelo B, secao 2.1 |
| 5 | Reescrever a politica de diversificacao de fornecedores, hoje inativa | Sem ganho financeiro, corrige governanca de risco | Restricao S4 inativa, secao 2.4 |
| 6 | Nao investir em sala adicional no horizonte deste estudo | Evita capital aplicado em recurso ocioso | Restricao R2 inativa, secao 1.3 |
| 7 | Instrumentar o horario de check-in no sistema de gestao | Converte a premissa P-01 em grandeza medida | Registro de premissas, secao 10 do cenario |

A recomendacao 3 domina todas as demais em magnitude. As decisoes de
programacao linear deste estudo movimentam entre quatro e dezoito mil reais por
ano; a diferenca entre tratar e nao tratar a evasao movimenta cento e setenta e
quatro mil. A Pesquisa Operacional otimiza o uso dos recursos dentro de uma
carteira dada, e nao substitui a decisao de preservar a carteira.
