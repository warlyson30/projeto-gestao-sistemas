# projeto-gestao-sistemas

[![testes](https://github.com/warlyson30/projeto-gestao-sistemas/actions/workflows/tests.yml/badge.svg)](https://github.com/warlyson30/projeto-gestao-sistemas/actions/workflows/tests.yml)

Repositório oficial do projeto de Análise e Gestão de Sistemas para otimização
de processos operacionais.

Projeto em Gestão de Sistemas Computacionais.

## Equipe

Projeto desenvolvido por um grupo de 6 integrantes. Conforme a norma de
privacidade da disciplina, a identificação nominal do grupo consta apenas no
Documento Final entregue ao professor, e não neste repositório.

## Empresa

**Nome:** Academia Vértice Fit (empresa fictícia).

**Ramo de atuação:** academia de musculação e funcional, com sistema de gestão
que registra check-in, frequência e plano dos alunos, além de controle de
estoque de suplementos e equipamentos.

## O problema

A Academia Vértice Fit enfrenta duas dores centrais de negócio que o projeto
pretende resolver ao longo das quatro disciplinas:

1. **Alta evasão de alunos (churn).** A academia não consegue prever quais
   alunos estão prestes a cancelar o plano, perdendo receita recorrente sem
   tempo de agir.
2. **Ineficiência operacional.** Má alocação de horários e instrutores nos
   períodos de pico, e custos elevados na reposição de suplementos e
   equipamentos junto a fornecedores.

## Abordagem por disciplina

O grupo utilizará:

| Disciplina | Papel no projeto | Entrega neste repositório |
|------------|------------------|---------------------------|
| Gestão de Projetos | Planejar e documentar formalmente a iniciativa | Não publicada |
| Análise de Dados (Python) | Identificar os fatores ligados ao churn a partir de dados de frequência e uso dos alunos | [`disciplina-2-analise-de-dados/`](disciplina-2-analise-de-dados) |
| Segurança da Informação | Mapear riscos e adequar o tratamento de dados pessoais e de saúde à LGPD | [`disciplina-3-seguranca-da-informacao/`](disciplina-3-seguranca-da-informacao) |
| Pesquisa Operacional | Maximizar o lucro na alocação de horários e instrutores e minimizar o custo de reposição junto aos fornecedores | [`disciplina-4-pesquisa-operacional/`](disciplina-4-pesquisa-operacional) |

Cada diretório de entrega é autocontido em execução: código, dados, relatórios e
instruções próprios, sem importação de código entre disciplinas. A Disciplina 4
consome os indicadores publicados pela Disciplina 2 como parâmetros declarados
em seu próprio arquivo de cenário, e não por acoplamento de módulos.

## Disciplina 2: Análise de Dados

Pipeline analítico em Python que transforma a extração bruta do sistema de
gestão em indicadores de negócio, evidência estatística e artefatos visuais,
com trilha de auditoria de cada tratamento aplicado aos dados. Documentação
completa em
[`disciplina-2-analise-de-dados/README.md`](disciplina-2-analise-de-dados/README.md).

Execução local:

```bash
cd disciplina-2-analise-de-dados
pip install -r requirements.txt
python main.py
```

Execução no Google Colab, sem instalação local e sem envio manual de arquivos.
A primeira célula do notebook obtém o repositório e prepara o ambiente:

[Abrir `D2_Analise_Dados.ipynb` no Colab](https://colab.research.google.com/github/warlyson30/projeto-gestao-sistemas/blob/main/disciplina-2-analise-de-dados/notebooks/D2_Analise_Dados.ipynb)

## Disciplina 3: Segurança da Informação

Estudo de Segurança da Informação sobre a arquitetura descrita neste
repositório, na perspectiva da equipe de Blue Team e SecOps do projeto: 20
ameaças classificadas pela Matriz GUT a partir do OWASP Top 10:2021 e do
catálogo CVE/NVD, 20 políticas de Identidade e Acesso sob o princípio de
Confiança Zero, e um Registro das Atividades de Tratamento com 21 itens
associados à LGPD. Documentação completa em
[`disciplina-3-seguranca-da-informacao/README.md`](disciplina-3-seguranca-da-informacao/README.md).

A maior nota da Matriz GUT, 125, ficou com o Controle de Acesso Quebrado
(A01:2021) no painel administrativo, tratado com RBAC verificado no servidor a
cada requisição. As políticas e o RoPA deste módulo são a base de proteção de
dados que a Disciplina 4 respeita ao otimizar horários, instrutores e estoque.

Entrega principal:

- [Documento da Disciplina 3, versão pública](disciplina-3-seguranca-da-informacao/disciplina-3-seguranca-da-informacao-versao-publica.pdf)

## Disciplina 4: Pesquisa Operacional

Cenário econômico da rede construído sobre os indicadores apurados na
Disciplina 2, e dois modelos de programação linear inteira resolvidos sobre
ele: um de maximização, que aloca a grade de aulas coletivas e o banco de horas
de instrutores, e um de minimização, que distribui a compra mensal de
suplementos entre fornecedores. Inclui análise de sensibilidade, preços de
sombra e comparação entre três estados econômicos. Documentação completa em
[`disciplina-4-pesquisa-operacional/README.md`](disciplina-4-pesquisa-operacional/README.md).

Entregas principais:

- [Cenário econômico](disciplina-4-pesquisa-operacional/reports/cenario_economico.md)
- [Resultado da otimização](disciplina-4-pesquisa-operacional/reports/resultado_otimizacao.md)

Execução local:

```bash
cd disciplina-4-pesquisa-operacional
pip install -r requirements.txt
python main.py
```

[Abrir `D4_Pesquisa_Operacional.ipynb` no Colab](https://colab.research.google.com/github/warlyson30/projeto-gestao-sistemas/blob/main/disciplina-4-pesquisa-operacional/notebooks/D4_Pesquisa_Operacional.ipynb)

## Licença

Distribuído sob a licença MIT. Ver [LICENSE](LICENSE).
