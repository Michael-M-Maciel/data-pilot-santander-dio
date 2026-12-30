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

# Lista de ferramentas que a IA pode escolher chamar
# A IA lê o nome e a descrição de cada uma para decidir qual usar
FERRAMENTAS = [
    {
        # Tipo da ferramenta: uma função do nosso Python
        "type": "function",
        "function": {
            # Nome interno da ferramenta, sem espaço e sem acento
            "name": "resumo_vendas",
            # Descrição que a IA lê para saber quando chamar esta ferramenta
            "description": (
                "Retorna receita total, pedidos concluídos, ticket médio, "
                "produtos vendidos, clientes únicos e receita média por cliente."
            ),
            # Sem parâmetros: a tabela já está no Python, a IA não envia dados
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_mensal",
            "description": "Retorna a receita dos pedidos concluídos agrupada por mês.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "taxa_cancelamento",
            "description": "Retorna a taxa de cancelamento dos pedidos, em percentual.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]


# Monta um resumo com os números calculados pelas suas funções
# Este resumo é o plano B, caso o modelo gratuito não aceite ferramentas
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


# Executa a ferramenta que a IA escolheu pelo nome
# A IA só pede; quem calcula de verdade é o Python, usando suas funções
def executar_ferramenta(nome, df):
    # Se a IA pediu o resumo, calculamos os principais números
    if nome == "resumo_vendas":
        return (
            f"Receita total: R$ {metricas.receita_total(df):,.2f}\n"
            f"Total de pedidos concluídos: {metricas.total_pedidos(df)}\n"
            f"Ticket médio: R$ {metricas.ticket_medio(df):,.2f}\n"
            f"Produtos vendidos: {metricas.produtos_vendidos(df)}\n"
            f"Clientes únicos: {metricas.clientes_unicos(df)}\n"
            f"Receita média por cliente: "
            f"R$ {metricas.receita_media_por_cliente(df):,.2f}"
        )

    # Se a IA pediu a receita mensal, agrupamos a receita por mês
    if nome == "receita_mensal":
        mensal = metricas.receita_por_mes(df)
        return "\n".join(
            f"{mes}: R$ {valor:,.2f}" for mes, valor in mensal.items()
        )

    # Se a IA pediu o cancelamento, calculamos a taxa em percentual
    if nome == "taxa_cancelamento":
        return f"Taxa de cancelamento: {metricas.taxa_cancelamento(df):.2f}%"

    # Se vier um nome desconhecido, avisamos em vez de quebrar o programa
    return "Ferramenta não encontrada."


# Plano B: manda o resumo calculado junto com a pergunta
# Só é usado se o modelo gratuito recusar o uso de ferramentas
def perguntar_com_contexto(df, pergunta):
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
            {
                "role": "user",
                "content": f"Resumo dos dados:\n{contexto}\n\nPergunta: {pergunta}",
            },
        ],
    )

    # Devolve só o texto da resposta
    return resposta.choices[0].message.content


# Function calling: a IA escolhe a ferramenta, o Python calcula, a IA explica
def perguntar(df, pergunta):
    # Cria a conexão com o OpenRouter, usando a chave do .env
    cliente = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )

    # Instruções fixas: a IA deve usar as ferramentas para obter números
    instrucoes = (
        "Você é um assistente de análise de vendas. "
        "Responda em português do Brasil, de forma clara e direta. "
        "Sempre que a pergunta envolver números das vendas, use as "
        "ferramentas disponíveis para obter os dados. "
        "Não invente números. Se as ferramentas não tiverem a "
        "informação, diga que não sabe."
    )

    # A conversa começa com as instruções e a pergunta da pessoa
    mensagens = [
        {"role": "system", "content": instrucoes},
        {"role": "user", "content": pergunta},
    ]

    try:
        # No máximo 3 rodadas, para a conversa não entrar em loop infinito
        for rodada in range(3):
            # Envia a conversa e a lista de ferramentas para o modelo
            # tool_choice="auto" quer dizer: a IA decide se chama ferramenta
            resposta = cliente.chat.completions.create(
                model=os.getenv("OPENROUTER_MODEL"),
                messages=mensagens,
                tools=FERRAMENTAS,
                tool_choice="auto",
            )

            # Pega a mensagem que o modelo devolveu
            mensagem = resposta.choices[0].message

            # Se a IA não pediu ferramenta, ela já respondeu em texto
            if not mensagem.tool_calls:
                return mensagem.content or "Não consegui gerar uma resposta agora."

            # Guarda na conversa o pedido de ferramenta que a IA fez
            mensagens.append(
                {
                    "role": "assistant",
                    "content": mensagem.content,
                    "tool_calls": [
                        {
                            "id": chamada.id,
                            "type": "function",
                            "function": {
                                "name": chamada.function.name,
                                "arguments": chamada.function.arguments or "{}",
                            },
                        }
                        for chamada in mensagem.tool_calls
                    ],
                }
            )

            # Executa cada ferramenta pedida, usando suas funções
            for chamada in mensagem.tool_calls:
                nome = chamada.function.name
                resultado = executar_ferramenta(nome, df)

                # Devolve o resultado calculado para a IA explicar
                mensagens.append(
                    {
                        "role": "tool",
                        "tool_call_id": chamada.id,
                        "name": nome,
                        "content": resultado,
                    }
                )

    except Exception:
        # Se o modelo gratuito recusar ferramentas, usa o resumo calculado
        return perguntar_com_contexto(df, pergunta)

    # Se passar das 3 rodadas sem resposta final, avisa sem quebrar a tela
    return "Não consegui concluir a consulta agora. Tente perguntar de outro jeito."
