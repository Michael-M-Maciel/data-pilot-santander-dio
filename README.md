# Data Pilot — Análise Inteligente de Vendas com IA

Projeto final do bootcamp Santander – Dados com Python e IA (DIO).

O Data Pilot é um painel de vendas com um assistente de IA. Ele mostra os
principais números de uma loja (receita, pedidos, ticket médio e receita
por mês), permite filtrar por categoria e responder perguntas sobre os
dados em linguagem natural, como "qual foi o melhor mês de vendas?".

A regra central do projeto é: **a IA escolhe a ferramenta, o Python
calcula, a IA explica**. Nenhum número é inventado pelo modelo. Todas as
métricas são calculadas por funções em Python.

## Prints do projeto

### Dashboard

![Dashboard do Data Pilot](imagens/dashboard.png)

### Converse com os dados

![Chat do Data Pilot](imagens/chat.png)

## De onde vêm os dados

O arquivo `data/sales.csv` traz 500 pedidos de vendas de 2025, com
produto, categoria, cliente, cidade, canal, quantidade, preço e status.
O status vem escrito de várias formas (CONCLUIDO, Concluido, concluido...),
de propósito, para a etapa de limpeza fazer sentido.

A preparação dos dados (`preparar_dados.py`) padroniza o status, converte
as datas, cria as colunas `mes` e `receita`, remove duplicados e salva o
resultado em `data_processed/sales_clean.csv`, com separador ponto e
vírgula e decimal com vírgula, no padrão brasileiro.

## O que o painel mostra

O aplicativo tem dois menus na barra lateral:

- **Dashboard:** filtro por categoria, cartões com receita total, pedidos,
  ticket médio e receita por cliente, e gráfico de receita por mês.
- **Converse com os dados:** chat que responde perguntas sobre as vendas
  usando function calling.

Números do conjunto completo: receita total de R$ 653.416,96, 295 pedidos
concluídos, ticket médio de R$ 2.214,97, 890 produtos vendidos,
94 clientes únicos e taxa de cancelamento de 41%.

## Como rodar

1. Clone o repositório e entre na pasta do projeto.

2. Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

3. Instale as bibliotecas:

```powershell
pip install -r requirements.txt
```

4. Copie o arquivo `.env.example` para `.env` e coloque sua chave do
OpenRouter:

```text
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

5. Rode a preparação dos dados, se quiser regenerar o arquivo limpo:

```powershell
python preparar_dados.py
```

6. Suba o painel:

```powershell
streamlit run app.py
```

## Como a IA responde

As métricas ficam em `metricas.py`, em funções separadas: receita total,
total de pedidos, ticket médio, produtos vendidos, clientes únicos,
taxa de cancelamento e receita por mês. Só pedidos concluídos entram
nas contas, exceto na taxa de cancelamento.

O arquivo `ia.py` usa function calling. O modelo recebe a pergunta e a
lista de ferramentas disponíveis, e escolhe qual chamar:

- `resumo_vendas`: receita total, pedidos concluídos, ticket médio,
  produtos vendidos, clientes únicos e receita média por cliente.
- `receita_mensal`: receita dos pedidos concluídos agrupada por mês.
- `taxa_cancelamento`: taxa de cancelamento dos pedidos, em percentual.

Quando o modelo pede uma ferramenta, o Python executa a função
correspondente em `metricas.py`, devolve o resultado calculado e o modelo
explica a resposta em português, sem inventar números. Como o painel e o
chat usam as mesmas funções, os números dos dois sempre batem.

Se o modelo gratuito não aceitar ferramentas, o projeto usa como plano B
um resumo calculado pelas mesmas funções, mantendo as respostas baseadas
nos dados reais.

## Melhoria escolhida

A melhoria do projeto é uma métrica nova: **receita média por cliente**
(receita total dividida pelo número de clientes únicos). Ela aparece
como cartão no painel e também é respondida no chat. No conjunto
completo, cada cliente rendeu em média R$ 6.951,24.

## Estrutura do projeto

```text
data-pilot-santander-dio/
├── data/
│   └── sales.csv              # dados originais
├── data_processed/
│   └── sales_clean.csv        # dados limpos e preparados
├── imagens/
│   ├── dashboard.png          # print do Dashboard
│   └── chat.png               # print do chat
├── preparar_dados.py          # limpeza e preparação dos dados
├── metricas.py                # funções que calculam as métricas
├── ia.py                      # function calling com o modelo de IA
├── app.py                     # Dashboard e chat em Streamlit
├── requirements.txt           # bibliotecas do projeto
├── .env.example               # modelo de configuração, sem a chave
└── README.md
```

## Tecnologias

Python, pandas, Streamlit, Plotly e OpenRouter (modelo gratuito).
