#Criando funções que retornam métricas

# funçoa que retornam apenas status = concluido
def pedidos_concluidos(df):
    return df[df['status'] == 'concluido']


# funçao que mostra a receita total
def receita_total(df):
    concluidos = pedidos_concluidos(df) # reutilizando outra função dentro de uma funçao
    return concluidos['receita'].sum() # pego a coluna receita e faz a soma apenas dos status = concluido. 

# função que mostra quantidade de pedidos unicos 
def total_pedidos(df):
    concluidos = pedidos_concluidos(df)
    return concluidos['pedido_id'].nunique() # conta por pedido sem repetir o mesmo.


#função para descobrir o ticket médio 
def ticket_medio(df):
    pedidos = total_pedidos(df) # reaproveitando as funções
    if pedidos == 0:
        return 0
    return receita_total(df) / pedidos # receita total dividido pelo numero de pedidos 

# função que soma a quantidade de produtos vendidos apenas aonde teve status = concluido
def produtos_vendidos(df):
    concluidos = pedidos_concluidos(df)
    return concluidos['quantidade'].sum() #sum para a somar

# função para ter a quantidade de cliente unico
def clientes_unicos(df):
    concluidos = pedidos_concluidos(df)
    return concluidos['cliente_id'].nunique() # nunique para obter apenas o mesmo numero de cliente por id no caso .

#função para obter a porcentagem de cancelamento
def taxa_cancelamento(df):
    total = len(df)
    if total == 0:
        return 0
    cancelados = len(df[df['status'] == 'cancelado'])
    return cancelados / total * 100

# função de receita por mês
def receita_por_mes(df):
    concluidos =pedidos_concluidos(df)
    resultado = concluidos.groupby('mes')['receita'].sum() # agrupa a receita por mes.
    return resultado.sort_index() # ordena o por ordem os meses do primeiro ate o ultimo.

# Receita média por cliente: quanto cada cliente rendeu em média
# Conta: receita total dividida pelo número de clientes únicos
def receita_media_por_cliente(df):
    # Chama sua função de clientes únicos
    clientes = clientes_unicos(df)
    # Proteção: sem clientes, devolve zero em vez de dar erro
    if clientes == 0:
        return 0
    # Receita total dividida pelos clientes
    return receita_total(df) / clientes

# # testando funções 

# import pandas as pd

# #carregando tabela csv
# df = pd.read_csv('data_processed/sales_clean.csv', sep=';', decimal=',')
# concluidos = pedidos_concluidos(df)
# print(f' Numero de status concluidos: {len(concluidos)}')

# # receita total dos pedidos de status concluido'
# print(f'\n Receita total: R$ {receita_total(df):,.2f}')

# # checando quantos pedeidos existem sem repetir.
# print(f'\n Total de pedidos: {total_pedidos(df)}')

# #ticket médio 
# print(f'\n Ticket médio: R$ {ticket_medio(df):,.2f}')

# #quantidade de produtos vendidos com status = concluido
# print(f'\nQuantidade de produtos vendidos: {produtos_vendidos(df)} produtos vendidos')

# #cliente unico
# print(f'\nClientes únicos: {clientes_unicos(df)}')

# # taxa de cancelamento
# print(f'\nTaxa de cancelamento: {taxa_cancelamento(df):.2f}%')

# # receita por mês
# print(f'\n receita por {receita_por_mes(df)}')