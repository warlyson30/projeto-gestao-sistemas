# Vertice Fit Information Security

Estudo de Seguranca da Informacao da Academia Vertice Fit, na perspectiva da
equipe de Blue Team / SecOps do projeto. Mapeia as ameacas reais da arquitetura
descrita neste repositorio, define as politicas de Identidade e Acesso que as
tratam e adequa o tratamento de dados pessoais da academia a LGPD.

Disciplina 3 do Projeto em Gestao de Sistemas Computacionais.

## O que este modulo entrega

| Entrega | Onde | Conteudo |
|---------|------|----------|
| Documento completo | `seguranca-da-informacao-versao-publica.pdf` | Metodologia, os tres quadros, analise critica e referencias |
| Matriz GUT | Secao 3.1 do documento | 20 ameacas classificadas por Gravidade, Urgencia e Tendencia |
| Politicas de IAM | Secao 3.2 do documento | 20 politicas de autenticacao e autorizacao sob Zero Trust |
| RoPA | Secao 3.3 do documento | 21 atividades de tratamento com base legal e direitos do titular |
| Analise critica | Secao 3.4 do documento | Vulnerabilidade de maior nota GUT e o controle adotado |

## Metodo

O levantamento partiu da documentacao tecnica publica do proprio projeto, o
README e o codigo-fonte da Disciplina 2, para identificar os componentes reais
do sistema: aplicativo do aluno, painel administrativo web, integracao de
catraca e wearable para check-in, modulo financeiro, modulo de estoque e o
pipeline analitico em Python. Cada componente foi confrontado com o catalogo
OWASP Top 10:2021 e com a base publica CVE/NVD, mantida pela MITRE Corporation.

A Matriz GUT classifica cada ameaca em tres fatores de 1 a 5, Gravidade,
Urgencia e Tendencia, e as ordena pelo produto GUT, de no maximo 125. As
politicas de IAM seguem o NIST Cybersecurity Framework e a ISO/IEC 27001, sob o
principio de Confianca Zero. O RoPA foi construido sobre os campos de dado
efetivamente citados no codigo do sistema, com cada item associado a um artigo
da Lei 13.709/2018 e as orientacoes da ANPD.

## Continuidade com as outras disciplinas

As ameacas nao sao genericas: cada uma aponta para uma funcionalidade real do
sistema. O contrato de dados do pipeline da Disciplina 2, o `SCHEMA_ESPERADO`
definido em
[`03-analise-de-dados/src/etl/extract.py`](../03-analise-de-dados/src/etl/extract.py),
e a fonte dos campos pessoais registrados no RoPA, entre eles
`data_cancelamento`, `valor_mensalidade`, `frequencia_semanal` e
`checkins_app_mes`.

| Item deste modulo | Origem ou destino |
|-------------------|-------------------|
| Ameaca 1, Controle de Acesso Quebrado | Painel administrativo do sistema de gestao |
| Politica 9, Least Privilege no banco | Camada de extracao do pipeline da Disciplina 2 |
| Politica 17, homologacao com dados sinteticos | Gerador de base sintetica da Disciplina 2 |
| Politica 19, cofre de segredos | Este repositorio, que e publico |
| RoPA, itens 11 e 21 | Indicadores de evasao que alimentam a Disciplina 4 |

As 20 politicas de IAM e os 21 itens do RoPA formam a base que a Disciplina 4
respeita ao otimizar a alocacao de horarios, instrutores e reposicao de estoque:
qualquer modelo que consuma os dados aqui mapeados herda as obrigacoes de acesso
e de protecao documentadas neste modulo.

## Resultado principal

A maior nota da Matriz GUT, 125, ficou com o Controle de Acesso Quebrado
(A01:2021), pela ausencia de RBAC efetivo no painel administrativo. Sem
segregacao tecnica entre os perfis Recepcao, Instrutor e Gerencia, uma
credencial de recepcao alcanca funcionalidades de gerencia, como alterar
mensalidade, excluir matricula ou exportar a base das tres unidades. O controle
adotado e RBAC com autorizacao verificada no servidor a cada requisicao, nunca
apenas na interface, combinado a Least Privilege no banco e a tokens JWT de
curta duracao com claim de papel assinada.

A conclusao do estudo e que a lacuna mais critica esta na camada de autorizacao
do sistema, e nao em um ataque externo sofisticado.

## Privacidade deste diretorio

O PDF publicado aqui e a versao publica do documento. A capa nao traz a
identificacao nominal dos integrantes, conforme a norma de privacidade da
disciplina: os nomes constam apenas no documento final entregue ao professor.
O arquivo tambem nao contem RA, e-mail, senha, token ou dado pessoal de
terceiros.

## Referencias

- ANPD. Guia orientativo para definicoes dos agentes de tratamento de dados pessoais e do encarregado. Brasilia, 2021.
- BRASIL. Lei 13.709/2018, Lei Geral de Protecao de Dados Pessoais.
- ISO/IEC 27001:2022. Information security management systems, requirements.
- MITRE CORPORATION. CVE, Common Vulnerabilities and Exposures.
- NIST. Cybersecurity Framework (CSF) 2.0. Gaithersburg, 2024.
- OWASP FOUNDATION. OWASP Top 10:2021.

## Correspondencia com os artefatos previstos

A orientacao de organizacao do repositorio nomeia quatro artefatos para esta
pasta. Tres deles estao contemplados dentro do documento publicado, e um ainda
nao foi produzido:

| Artefato previsto | Onde esta nesta entrega |
|-------------------|-------------------------|
| `inventario-de-ativos` | Componentes do sistema mapeados na Secao 2 e na coluna "Componente afetado" do Quadro 1 |
| `matriz-de-riscos` | Quadro 1, Matriz GUT com 20 ameacas ordenadas por Gravidade, Urgencia e Tendencia |
| `controles-e-politicas` | Quadro 2, 20 politicas de IAM, e Quadro 3, o RoPA com 21 atividades de tratamento |
| `plano-de-resposta` | Nao produzido. O documento trata prevencao e conformidade; o plano de resposta a incidentes continua pendente |

Os tres primeiros estao em formato de documento, e nao em planilha. Se a
disciplina exigir os modelos editaveis em planilha, eles devem ser extraidos
dos quadros do documento e publicados nesta mesma pasta.
