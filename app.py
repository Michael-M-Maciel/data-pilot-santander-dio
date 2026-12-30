import streamlit as st
import pandas as pd
import metricas
import plotly.express as px
# ia: arquivo que conversa com o modelo usando suas funções
import ia

# para rodar o streamlit: streamlit run app.py
st.title('Data Pilot')  # Desenha um titulo na pagina
st.write('Painel de vendas')  # texto comum

df = pd.read_csv('data_processed/sales_clean.csv', sep=';', decimal=',')

categorias = ['Todas'] + sorted(df['categoria'].unique().tolist())
escolhida = st.sidebar.selectbox('Categoria', categorias)

if escolhida == 'Todas':
    df_filtrado = df
else:
    df_filtrado = df[df['categoria'] == escolhida]

# definindo colunas
col1, col2, col3, col4 = st.columns(4)

col1.metric('Receita total', f'R$ {metricas.receita_total(df_filtrado):,.2f}')
col2.metric('Pedidos', metricas.total_pedidos(df_filtrado))
col3.metric('Ticket médio', f'R$ {metricas.ticket_medio(df_filtrado):,.2f}')
col4.metric('Receita por cliente', f'R$ {metricas.receita_media_por_cliente(df_filtrado):,.2f}')
st.subheader('Receita por mês')  # subtitulo

mensal = metricas.receita_por_mes(df_filtrado).reset_index()
fig = px.line(mensal, x='mes', y='receita', markers=True)
st.plotly_chart(fig)  # desenha o gráfico na pagina


# Título da área de conversa
st.subheader("Converse com os dados")

# Caixa onde a pessoa digita a pergunta
# Quando ela aperta Enter, a pergunta fica guardada em "pergunta"
pergunta = st.chat_input("Pergunte sobre as vendas")

# Só roda se a pessoa realmente digitou algo
if pergunta:
    # Mostra a pergunta na tela, como mensagem do usuário
    with st.chat_message("user"):
        st.write(pergunta)

    # Mostra um aviso enquanto a IA pensa, porque pode demorar
    with st.spinner("Consultando os dados..."):
        # Chama sua função: ela calcula os números e a IA explica
        resposta = ia.perguntar(df_filtrado, pergunta)

    # Mostra a resposta na tela, como mensagem do assistente
    with st.chat_message("assistant"):
        st.write(resposta)