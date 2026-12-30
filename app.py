# streamlit: biblioteca que transforma o código Python em página web
import streamlit as st

# pandas: biblioteca para ler e trabalhar com a tabela de vendas
import pandas as pd

# metricas: suas funções que calculam os números do painel
import metricas

# plotly.express: biblioteca que desenha o gráfico de receita por mês
import plotly.express as px

# ia: arquivo que conversa com o modelo usando suas funções
import ia

# Configura a página: título na aba do navegador e largura cheia da tela
# A largura cheia evita que os valores dos cartões fiquem cortados
st.set_page_config(page_title="Data Pilot", layout="wide")

# Lê o arquivo limpo, com separador ponto e vírgula e decimal com vírgula
df = pd.read_csv("data_processed/sales_clean.csv", sep=";", decimal=",")

# Menu lateral com as duas áreas do aplicativo, como pede o desafio
menu = st.sidebar.radio("Menu", ["Dashboard", "Converse com os dados"])

# Monta a lista de categorias sem repetir, em ordem alfabética
# A opção Todas entra primeiro para mostrar o total geral
categorias = ["Todas"] + sorted(df["categoria"].unique().tolist())

# Caixa de seleção da categoria na barra lateral
escolhida = st.sidebar.selectbox("Categoria", categorias)

# Se escolheu Todas, usa a tabela inteira
# Se escolheu uma categoria, recorta só as linhas dela
if escolhida == "Todas":
    df_filtrado = df
else:
    df_filtrado = df[df["categoria"] == escolhida]

# Área do Dashboard: cartões e gráfico
if menu == "Dashboard":
    # Título principal da página
    st.title("Data Pilot")

    # Texto curto explicando o que a página mostra
    st.write("Painel de vendas")

    # Divide a tela em quatro colunas para os cartões
    col1, col2, col3, col4 = st.columns(4)

    # Cartão da receita total, calculada pela sua função
    col1.metric("Receita total", f"R$ {metricas.receita_total(df_filtrado):,.2f}")

    # Cartão do total de pedidos concluídos
    col2.metric("Pedidos", metricas.total_pedidos(df_filtrado))

    # Cartão do ticket médio por pedido
    col3.metric("Ticket médio", f"R$ {metricas.ticket_medio(df_filtrado):,.2f}")

    # Cartão da receita média por cliente, a melhoria do projeto
    col4.metric(
        "Receita por cliente",
        f"R$ {metricas.receita_media_por_cliente(df_filtrado):,.2f}",
    )

    # Subtítulo da área do gráfico
    st.subheader("Receita por mês")

    # Calcula a receita de cada mês e transforma em tabela para o gráfico
    mensal = metricas.receita_por_mes(df_filtrado).reset_index()

    # Monta o gráfico de linha: mês no eixo horizontal, receita no vertical
    fig = px.line(mensal, x="mes", y="receita", markers=True)

    # Desenha o gráfico na página
    st.plotly_chart(fig)

# Área do chat: conversa com os dados usando function calling
else:
    # Título da área de conversa
    st.title("Converse com os dados")

    # Texto curto orientando a pessoa
    st.write("Pergunte sobre as vendas e a IA responde usando os números calculados.")

    # Caixa onde a pessoa digita a pergunta
    pergunta = st.chat_input("Pergunte sobre as vendas")

    # Só roda se a pessoa realmente digitou algo
    if pergunta:
        # Mostra a pergunta na tela, como mensagem do usuário
        with st.chat_message("user"):
            st.write(pergunta)

        # Mostra um aviso enquanto a IA pensa, porque pode demorar
        with st.spinner("Consultando os dados..."):
            # A IA escolhe a ferramenta, o Python calcula e a IA explica
            resposta = ia.perguntar(df_filtrado, pergunta)

        # Mostra a resposta na tela, como mensagem do assistente
        with st.chat_message("assistant"):
            st.write(resposta)
