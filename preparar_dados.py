import pandas as pd

#carregando a tabela de dados.
df = pd.read_csv('data/sales.csv')


print(df.head()) # 5 primeiras linhas da tabela.
print(df.shape) # mostra a quantidade de linhas e colunas da tabela.

# conta cada vez que cada valor aparece na coluna desejada
print(df['status'].value_counts())


print('\n Colunan padronizada: ')
# padronizando a coluna
df['status'] = df['status'].str.strip() .str.lower()
print(df['status'].value_counts())

print('\n colunas data como texto  e mês no formto data ("ano - mes")')
#passar a data de tipo texto para o formato data para o python. 
df['data'] = pd.to_datetime(df['data'], errors='coerce') # errors='coerce', serve para deixar vazio datas quebradas evitando erro.
# criando a coluna ['mes']
df['mes'] = df['data'].dt.to_period('M').astype(str) # .to_periodo('M') pega so ano e mês.
print(df[['data', 'mes']].head())

print('\nColunas quantidade, preco_unitario e receita')
#Criando a coluna ['receita']
df['receita'] = df['quantidade'] * df['preco_unitario'] # receita = quantidade * preço unitario.
print(df[['quantidade', 'preco_unitario', 'receita']].head()) # mostrando as 5 primeiras linhas de cada coluna.

# removendo dados duplicados para que não haja erros futuros dos dados por duplicação.
print(f'\nlinhas antes {len(df)}')
df = df.drop_duplicates() # dropando dados duplicados
print(f'linhas depois {len(df)}')

#salvando toda preparação dos dados
df.to_csv('data_processed/sales_clean.csv', index=False, sep=';', decimal=',') #index = remove o indice de cada linha, sep=; é o sepadaro selecionado para separar as colunas, decimal=','  é o separados por virgula usado no Brasil em numeros decimais.
print('\nDados sendo salvos e limpo pós preparação')