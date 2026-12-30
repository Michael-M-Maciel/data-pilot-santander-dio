# os: para ler a chave e o modelo do .env
import os

# load_dotenv: carrega as configurações do arquivo .env
from dotenv import load_dotenv

# OpenAI: biblioteca que conversa com o modelo pelo OpenRouter
from openai import OpenAI

# metricas: suas funções que calculam os números reais
import metricas

# Carrega o .env assim que o arquivo é importado
load_dotenv()


# Monta um resumo com os números calculados pelas suas funções
# É esse resumo que a IA recebe, para responder sem inventar
def montar_contexto(df):
    mensal = metricas.receita_por_mes(df)
    linhas_mensais = "\n".join(
        f"{mes}: R$ {valor:,.2f}" for mes, valor in mensal.items()
        
    )
    return (
        f"Receita total: R$ {metricas.receita_total(df):,.2f}\n"
        f"Total de pedidos concluídos: {metricas.total_pedidos(df)}\n"
        f"Ticket médio: R$ {metricas.ticket_medio(df):,.2f}\n"
        f"Produtos vendidos: {metricas.produtos_vendidos(df)}\n"
        f"Clientes únicos: {metricas.clientes_unicos(df)}\n"
        f"Receita média por cliente: R$ {metricas.receita_media_por_cliente(df):,.2f}\n"
        f"Taxa de cancelamento: {metricas.taxa_cancelamento(df):.2f}%\n"
        f"Receita por mês:\n{linhas_mensais}"
    )


# Manda a pergunta para o modelo, junto com os números calculados
# A IA só explica usando esses números, sem inventar nada
def perguntar(df, pergunta):
    # Cria a conexão com o OpenRouter, usando a chave do .env
    cliente = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )

    # Monta o resumo com os números reais, calculados pelas suas funções
    contexto = montar_contexto(df)

    # Instruções fixas para o modelo: quem ele é e as regras da resposta
    instrucoes = (
        "Você é um assistente de análise de vendas. "
        "Responda em português do Brasil, de forma clara e direta. "
        "Use apenas os números do resumo abaixo, sem inventar dados. "
        "Se o resumo não tiver a informação, diga que não sabe."
    )

    # Envia para o modelo: instruções + resumo + pergunta
    resposta = cliente.chat.completions.create(
        model=os.getenv("OPENROUTER_MODEL"),
        messages=[
            {"role": "system", "content": instrucoes},
            {"role": "user", "content": f"Resumo dos dados:\n{contexto}\n\nPergunta: {pergunta}"},
        ],
    )

    # Devolve só o texto da resposta
    return resposta.choices[0].message.content