# Projeto de Gestão — Academia Vértice Fit

[![testes](https://github.com/warlyson30/projeto-gestao-sistemas/actions/workflows/tests.yml/badge.svg)](https://github.com/warlyson30/projeto-gestao-sistemas/actions/workflows/tests.yml)

Repositório oficial do Projeto em Gestão de Sistemas Computacionais, que integra
quatro disciplinas em torno de um mesmo estudo de caso.

## Sobre o projeto

**Empresa:** Academia Vértice Fit, empresa fictícia do ramo de musculação e
treinamento funcional, com três unidades: Zona Leste, Zona Oeste e Centro.

**Sistema de gestão:** registra check-in, frequência e plano dos alunos, e
controla o estoque de suplementos e equipamentos, o módulo financeiro e a
alocação de instrutores e horários.

**O problema:** a academia enfrenta duas dores centrais de negócio.

1. **Alta evasão de alunos (churn).** Não há como prever quais alunos estão
   prestes a cancelar o plano, e a receita recorrente se perde sem tempo de
   agir. A evasão apurada na base analisada é de 27,81%.
2. **Ineficiência operacional.** Má alocação de horários e instrutores nos
   períodos de pico, com 31,30% de subutilização da grade, e custo elevado na
   reposição de estoque junto a fornecedores.

Caracterização completa e diagnóstico em
[`01-empresa-e-problema/`](01-empresa-e-problema).

## Objetivo

Reduzir a evasão de alunos e a ineficiência operacional da Academia Vértice
Fit, sustentando cada decisão em dado apurado, em modelo matemático
reproduzível e em tratamento de dados pessoais conforme a LGPD.

## Disciplinas integradas

| Disciplina | Papel no projeto | Entrega neste repositório |
|------------|------------------|---------------------------|
| Gestão de Projetos | Planejar e documentar formalmente a iniciativa: abertura, EAP, cronograma, RACI, riscos e custos | [`02-gestao-de-projetos/`](02-gestao-de-projetos), a publicar |
| Análise de Dados | Identificar os fatores ligados ao churn a partir da frequência e do uso do aplicativo, com evidência estatística | [`03-analise-de-dados/`](03-analise-de-dados) |
| Segurança da Informação | Mapear ameaças pela Matriz GUT, definir políticas de IAM sob Zero Trust e adequar o tratamento de dados à LGPD | [`04-seguranca-da-informacao/`](04-seguranca-da-informacao) |
| Pesquisa Operacional | Maximizar o lucro na alocação de horários e instrutores e minimizar o custo de reposição de estoque | [`05-pesquisa-operacional/`](05-pesquisa-operacional) |

As entregas se encadeiam sem acoplamento de código: a Pesquisa Operacional
consome os indicadores publicados pela Análise de Dados como parâmetros
declarados em seu próprio arquivo de cenário, e a Segurança da Informação
define as obrigações de acesso e de proteção que os dados usados pelas outras
duas disciplinas carregam.

## Estrutura do repositório

| Pasta | Conteúdo |
|-------|----------|
| [`00-documentacao/`](00-documentacao) | Versão pública e anonimizada do Documento Final, se a equipe optar por mantê-la |
| [`01-empresa-e-problema/`](01-empresa-e-problema) | Caracterização da empresa, requisitos e diagnóstico |
| [`02-gestao-de-projetos/`](02-gestao-de-projetos) | Planejamento e documentos de gestão |
| [`03-analise-de-dados/`](03-analise-de-dados) | Base, pipeline, notebook, gráficos e resultados |
| [`04-seguranca-da-informacao/`](04-seguranca-da-informacao) | Matriz GUT, políticas de IAM, RoPA e análise crítica |
| [`05-pesquisa-operacional/`](05-pesquisa-operacional) | Cenário econômico, modelos, notebook e resultados |
| [`06-evidencias/`](06-evidencias) | Evidências técnicas, sem dados pessoais |
| [`07-video/`](07-video) | Roteiro e link do vídeo não listado |
| [`08-referencias/`](08-referencias) | Fontes consultadas |

Cada diretório de entrega é autocontido em execução: código, dados, relatórios e
instruções próprios.

## Como executar

Requer **Python 3.12**. Cada disciplina de código declara suas próprias
dependências em `requirements.txt` e é executada a partir da própria pasta.

Análise de Dados:

```bash
cd 03-analise-de-dados
pip install -r requirements.txt
python main.py
```

Pesquisa Operacional:

```bash
cd 05-pesquisa-operacional
pip install -r requirements.txt
python main.py
```

Os testes automatizados das duas disciplinas rodam no GitHub Actions a cada
push, e podem ser executados localmente com `pytest` dentro de cada pasta.

## Notebooks e dependências

Os dois notebooks rodam no Google Colab sem instalação local e sem envio manual
de arquivos: a primeira célula clona este repositório e prepara o ambiente,
instalando o que o `requirements.txt` da respectiva pasta declara.

| Notebook | Dependências principais | Abrir |
|----------|------------------------|-------|
| `D2_Analise_Dados.ipynb` | pandas, numpy, scipy, matplotlib, seaborn | [Colab](https://colab.research.google.com/github/warlyson30/projeto-gestao-sistemas/blob/main2/03-analise-de-dados/notebooks/D2_Analise_Dados.ipynb) |
| `D4_Pesquisa_Operacional.ipynb` | pulp, pandas, numpy | [Colab](https://colab.research.google.com/github/warlyson30/projeto-gestao-sistemas/blob/main2/05-pesquisa-operacional/notebooks/D4_Pesquisa_Operacional.ipynb) |

As versões exatas estão em
[`03-analise-de-dados/requirements.txt`](03-analise-de-dados/requirements.txt) e
[`05-pesquisa-operacional/requirements.txt`](05-pesquisa-operacional/requirements.txt).

## Vídeo

A publicar em [`07-video/`](07-video), no YouTube como **não listado**, sem
nomes completos ou RA na apresentação.

## Privacidade

Este repositório é público e não contém nomes completos, RA ou outros dados
pessoais dos integrantes. A identificação acadêmica consta somente no Documento
Final entregue ao professor. O documento da Disciplina de Segurança da
Informação publicado aqui é a versão anonimizada, com a capa sem a identificação
nominal do grupo.

## Licença

Distribuído sob a licença MIT. Ver [LICENSE](LICENSE).
