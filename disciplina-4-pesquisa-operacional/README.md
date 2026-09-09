# Vertice Fit Operations Research

Estudo de Pesquisa Operacional da Academia Vertice Fit. Constroi o cenario
economico da rede a partir dos indicadores apurados na Disciplina 2 e resolve
dois modelos de programacao linear inteira sobre ele: um de maximizacao, que
aloca a grade de aulas coletivas e o banco de horas de instrutores, e um de
minimizacao, que distribui a compra mensal de suplementos entre fornecedores.

Disciplina 4 do Projeto em Gestao de Sistemas Computacionais.

## O que este modulo entrega

| Entrega | Arquivo | Conteudo |
|---------|---------|----------|
| Cenario economico | `reports/cenario_economico.md` | Parametros, derivacoes, tres estados e registro de premissas |
| Resultado da otimizacao | `reports/resultado_otimizacao.md` | Solucao otima, restricoes ativas, precos de sombra e recomendacoes |
| Cenario como codigo | `config/cenario.py` | Os mesmos parametros, em forma executavel e versionada |
| Modelos | `src/modelos/` | Formulacao e resolucao dos dois problemas |

## Continuidade com a Disciplina 2

O cenario economico nao foi arbitrado. Nove grandezas do estudo sao saida
direta do pipeline analitico da entrega anterior:

| Origem na D2 | Uso na D4 |
|--------------|-----------|
| KPI-03, ticket medio de R$ 122,28 | Numerador da receita marginal por sessao |
| KPI-04, MRR de R$ 130.719,97 | Receita de mensalidades da demonstracao de resultado |
| KPI-05, frequencia de 3,45 sessoes por semana | Divisor da receita marginal por sessao |
| KPI-01, churn de 27,81% | Calibra a queda de carteira do cenario pessimista |
| KPI-10, subutilizacao de 31,30% | Motiva o Modelo A e o objetivo OE-04 |
| Segmentacao por unidade | Carteira ativa e demanda por unidade |
| Segmentacao por modalidade | Participacao de cada modalidade na demanda |
| Teste de associacao unidade x evasao, p = 0,505 | Autoriza receita unitaria identica nas tres unidades |
| Base valida de 1.478 alunos | Denominador das participacoes |

O objetivo OE-04 do Termo de Abertura ja previa esta ligacao ao declarar a
ocupacao da grade como "insumo direto do modelo de programacao linear da
Disciplina 4". Este modulo cumpre essa previsao.

## Os dois modelos

### Modelo A, maximizacao da margem da grade

Decide quantas turmas de cada modalidade abrir em cada unidade e faixa de
horario. Trinta e seis variaveis inteiras, seis familias de restricoes.

```
max  Z = soma de c[m,b] * x[u,m,b]

c[m,b] = p * k[m] * o[b] - (h[m] + s[m])
```

O coeficiente da funcao objetivo e margem de contribuicao **atribuida**. Em um
negocio de assinatura a turma nao gera receita propria, porque a mensalidade ja
foi paga. O modelo inverte a leitura: cada presenca consome R$ 8,20 da
mensalidade contratada, valor derivado do ticket medio e da frequencia media
medidos na D2. Uma turma que entrega menos servico do que custa destroi valor
ainda que o faturamento nao mude.

### Modelo B, minimizacao do custo de reposicao

Problema de transporte com limites de politica de suprimento. Doze variaveis
inteiras, quatro familias de restricoes.

```
min  W = soma de a[i,f] * q[i,f]
```

A formulacao completa de cada modelo, com todos os indices e restricoes, esta
no cabecalho do respectivo modulo em `src/modelos/`.

## Arquitetura

```
disciplina-4-pesquisa-operacional/
├── config/
│   └── cenario.py               Cenario economico: unica fonte dos coeficientes
├── src/
│   ├── modelos/
│   │   ├── grade.py             Modelo A e suas analises de sensibilidade
│   │   └── suprimentos.py       Modelo B e suas analises de sensibilidade
│   └── resultado.py             Consolidacao do resultado operacional da rede
├── reports/
│   ├── cenario_economico.md     O cenario, com derivacoes e premissas
│   ├── resultado_otimizacao.md  A solucao, com precos de sombra e recomendacoes
│   └── resultado_otimizacao.json Saida estruturada da execucao
├── tests/                       Coerencia do cenario e das solucoes
├── notebooks/                   Versao executavel no Google Colab
├── main.py                      Ponto de entrada de linha de comando
└── requirements.txt
```

O acoplamento e unidirecional. Os modulos de modelagem importam o cenario e
nunca o contrario, e os dois modelos nao se conhecem: a coordenacao ocorre em
`main.py` e a consolidacao financeira em `src/resultado.py`. Trocar o cenario,
acrescentar uma modalidade ou substituir o solver nao exige alteracao nas
demais camadas.

## Execucao

```bash
pip install -r requirements.txt

python main.py                     # tres cenarios, com sensibilidade
python main.py --cenario base      # apenas o cenario base
python main.py --sem-sensibilidade # suprime a analise de sensibilidade
python main.py --sem-persistencia  # executa em memoria, sem gravar artefatos

pytest                             # suite de testes
```

O codigo de saida e zero em caso de sucesso e um em caso de falha estrutural,
permitindo encadeamento em agendadores sem inspecao do texto de log.

Para execucao no Google Colab, sem instalacao local, utilize
`notebooks/D4_Pesquisa_Operacional.ipynb`.

## Decisoes tecnicas

### O cenario economico e dado, nao codigo

Nenhum coeficiente de funcao objetivo e nenhum termo independente de restricao
aparece nos modulos de modelagem. Todos residem em `config/cenario.py`, com a
origem registrada. A separacao nao e estetica: o cenario muda muito mais rapido
que a formulacao. Um dissidio da categoria altera dezenas de coeficientes sem
alterar uma linha das restricoes, e reexecutar o estudo com o cenario novo nao
deve exigir tocar no modelo.

### Toda grandeza declara se foi medida, derivada ou estimada

A fragilidade de um estudo de Pesquisa Operacional nunca esta na matematica,
esta nos coeficientes. O documento do cenario classifica cada grandeza em uma
de tres categorias e mantem um registro de premissas com nove entradas, cada
uma com a faixa em que foi testada. Isso permite que a critica ao trabalho
enderece a premissa correta em vez de duvidar do conjunto.

### O limite de demanda usa lotacao esperada, nao capacidade fisica

O numero maximo de turmas por celula e a demanda de vagas dividida pela lotacao
esperada, e nao pela capacidade fisica da sala. A escolha mantem o modelo
internamente coerente: abrir turmas ate o limite produz exatamente a taxa de
ocupacao usada no coeficiente da funcao objetivo. Com o divisor pela capacidade
fisica, o modelo prometeria uma margem que a ocupacao real nao entregaria.

### As variaveis sao inteiras e o preco de sombra e obtido por reexecucao

Turma e unidade indivisivel: meia turma de Spinning nao existe. Como
consequencia, o multiplicador dual da relaxacao linear deixa de medir o ganho
efetivo de relaxar um recurso, porque o otimo inteiro nao acompanha o otimo
continuo de forma suave. O preco de sombra reportado e obtido reexecutando o
modelo com o recurso incrementado, hora a hora e unidade a unidade. E mais caro
computacionalmente e e a unica leitura que o gestor pode levar a uma negociacao.

### Restricoes de politica sao mantidas e precificadas

Duas restricoes do Modelo A e duas do Modelo B nao sao economicas: exigem
cobertura minima de horario, presenca minima de cada modalidade, teto de
concentracao e piso de diversificacao de fornecedores. O modelo as respeita e
informa o custo de cada uma. A contribuicao da Pesquisa Operacional a essas
decisoes nao e dizer se a politica esta certa, e sim colocar preco nela. Uma
delas, o piso de diversificacao, revelou-se inativa no otimo, o que significa
que hoje ela nao gerencia risco nenhum.

### A margem da funcao objetivo nao entra na demonstracao como receita

A margem de contribuicao produzida pelo Modelo A e receita atribuida, imputada
a partir da mensalidade que ja consta como MRR. O consolidador em
`src/resultado.py` leva a demonstracao apenas o custo direto da grade escolhida.
Somar as duas grandezas contaria a mesma receita duas vezes, erro comum em
estudos que acoplam otimizacao a analise financeira.

### Tres estados em vez de uma media

Programacao linear e deterministica. Tratar incerteza embutindo valores medios
nos coeficientes produz uma solucao otima para um futuro que nao ocorrera. O
estudo resolve o mesmo modelo sob tres estados economicos e compara as
solucoes, o que revelou o achado central: a estrutura da grade otima e estavel
entre os cenarios, e o que varia e a magnitude financeira.

## Cobertura dos requisitos da disciplina

| Requisito | Implementacao |
|-----------|---------------|
| Construcao do cenario economico | `reports/cenario_economico.md` e `config/cenario.py` |
| Modelagem matematica do problema | Cabecalho de `src/modelos/grade.py` e `src/modelos/suprimentos.py` |
| Funcao objetivo de maximizacao | Modelo A, margem de contribuicao da grade |
| Funcao objetivo de minimizacao | Modelo B, custo de reposicao |
| Restricoes de recurso, demanda e politica | Seis familias no Modelo A, quatro no Modelo B |
| Resolucao e solucao otima | `main.py`, resultados em `reports/resultado_otimizacao.md` |
| Analise de sensibilidade e precos de sombra | Secoes 1.4, 1.5 e 2.3 do relatorio de resultado |
| Analise de cenarios | Secao 3 do relatorio de resultado |
| Interpretacao gerencial e recomendacoes | Secao 4 do relatorio de resultado |
