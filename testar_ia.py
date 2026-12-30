# os: biblioteca para ler configurações do ambiente, como a chave do .env
import os

# load_dotenv: lê o arquivo .env e carrega as configurações dele
from dotenv import load_dotenv

# OpenAI: biblioteca que conversa com o modelo de IA
# Apesar do nome, funciona com o OpenRouter, porque ele fala a mesma língua
from openai import OpenAI

# Carrega as configurações do arquivo .env
load_dotenv()

# Cria a conexão com o OpenRouter
# base_url: endereço do OpenRouter
# api_key: a chave, pega do .env sem estar escrita no código
cliente = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Manda uma mensagem de teste para o modelo
# model: qual modelo usar, pego do .env (openrouter/free)
# messages: a conversa, aqui só uma pergunta do usuário
resposta = cliente.chat.completions.create(
    model=os.getenv("OPENROUTER_MODEL"),
    messages=[{"role": "user", "content": "Responda apenas: funcionou"}],
)

# Imprime o texto que o modelo respondeu
print(resposta.choices[0].message.content)

# Teste do chat: pergunta real sobre os dados
import pandas as pd
import ia

# Lê o arquivo limpo, do mesmo jeito de sempre
df = pd.read_csv("data_processed/sales_clean.csv", sep=";", decimal=",")

# Faz uma pergunta e imprime a resposta da IA
print(ia.perguntar(df, "Qual foi a receita total e quantos pedidos foram concluídos?"))