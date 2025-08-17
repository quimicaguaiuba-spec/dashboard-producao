import pandas as pd
import json
from datetime import datetime

# Ler a planilha
df = pd.read_excel('/home/ubuntu/dashboard-vendas/src/assets/agosto.xlsx')

# Transformar os dados para formato longo
df_melted = df.melt(
    id_vars=['PRODUTO x DATA', 'linha de envase', 'Tipo garrafa'], 
    var_name='Data', 
    value_name='Producao'
)

# Converter data e preencher valores nulos
df_melted["Data"] = pd.to_datetime(df_melted["Data"])
df_melted["Producao"] = df_melted["Producao"].fillna(0)
# Renomear colunas para facilitar o uso
df_melted = df_melted.rename(columns={
    'PRODUTO x DATA': 'produto',
    'linha de envase': 'linha_envase',
    'Tipo garrafa': 'tipo_garrafa'
})

# Converter para formato JSON
data_json = []
for _, row in df_melted.iterrows():
    data_json.append({
        'produto': row['produto'],
        'linha_envase': row['linha_envase'],
        'tipo_garrafa': row['tipo_garrafa'],
        'data': row['Data'].strftime('%Y-%m-%d'),
        'producao': int(row['Producao'])
    })

# Salvar como JSON
with open('/home/ubuntu/dashboard-vendas/src/assets/dados_producao.json', 'w', encoding='utf-8') as f:
    json.dump(data_json, f, ensure_ascii=False, indent=2)

# Criar resumos para o dashboard
produtos_unicos = df_melted['produto'].unique().tolist()
linhas_envase = df_melted['linha_envase'].unique().tolist()
tipos_garrafa = df_melted['tipo_garrafa'].unique().tolist()

# Produção por produto
producao_por_produto = df_melted.groupby('produto')['Producao'].sum().to_dict()

# Produção por data
producao_por_data = df_melted.groupby('Data')['Producao'].sum().reset_index()
producao_por_data['Data'] = producao_por_data['Data'].dt.strftime('%Y-%m-%d')
producao_por_data_dict = producao_por_data.set_index('Data')['Producao'].to_dict()

# Produção por linha de envase
producao_por_linha = df_melted.groupby('linha_envase')['Producao'].sum().to_dict()

# Produção por tipo de garrafa
producao_por_tipo = df_melted.groupby('tipo_garrafa')['Producao'].sum().to_dict()

# Estatísticas adicionais
dias_com_producao = df_melted[df_melted['Producao'] > 0]['Data'].nunique()
produtos_produzidos = df_melted[df_melted['Producao'] > 0]['produto'].nunique()

# Médias por linha de envase
media_por_linha = {}
for linha in linhas_envase:
    dados_linha = df_melted[df_melted['linha_envase'] == linha]
    dias_ativos = dados_linha[dados_linha['Producao'] > 0]['Data'].nunique()
    if dias_ativos > 0:
        media_por_linha[linha] = int(producao_por_linha[linha] / dias_ativos)
    else:
        media_por_linha[linha] = 0

# Médias por data
media_por_data = {}
for data_str, total in producao_por_data_dict.items():
    data_obj = pd.to_datetime(data_str)
    produtos_ativos = df_melted[(df_melted['Data'] == data_obj) & (df_melted['Producao'] > 0)]['produto'].nunique()
    if produtos_ativos > 0:
        media_por_data[data_str] = int(total / produtos_ativos)
    else:
        media_por_data[data_str] = 0

# Estatísticas detalhadas por linha
estatisticas_por_linha = {}
for linha in linhas_envase:
    dados_linha = df_melted[df_melted['linha_envase'] == linha]
    dados_ativos = dados_linha[dados_linha['Producao'] > 0]
    
    estatisticas_por_linha[linha] = {
        'total': int(dados_linha['Producao'].sum()),
        'media_diaria': int(dados_linha['Producao'].sum() / dias_com_producao) if dias_com_producao > 0 else 0,
        'dias_ativos': dados_ativos['Data'].nunique(),
        'produtos_produzidos': dados_ativos['produto'].nunique(),
        'maior_producao_dia': int(dados_ativos.groupby('Data')['Producao'].sum().max()) if len(dados_ativos) > 0 else 0,
        'menor_producao_dia': int(dados_ativos.groupby('Data')['Producao'].sum().min()) if len(dados_ativos) > 0 else 0
    }

# Estatísticas detalhadas por data
estatisticas_por_data = {}
for data_str in producao_por_data_dict.keys():
    data_obj = pd.to_datetime(data_str)
    dados_data = df_melted[df_melted['Data'] == data_obj]
    dados_ativos = dados_data[dados_data['Producao'] > 0]
    
    estatisticas_por_data[data_str] = {
        'total': int(dados_data['Producao'].sum()),
        'produtos_produzidos': dados_ativos['produto'].nunique(),
        'linhas_ativas': dados_ativos['linha_envase'].nunique()
    }

produtos_detalhes = df_melted[['produto', 'linha_envase', 'tipo_garrafa']].drop_duplicates().to_dict(orient='records')

min_date = df_melted['Data'].min().strftime('%Y-%m-%d')
max_date = df_melted['Data'].max().strftime('%Y-%m-%d')

resumo = {
    'produtos': produtos_unicos,
    'linhas_envase': linhas_envase,
    'tipos_garrafa': tipos_garrafa,
    'producao_por_produto': producao_por_produto,
    'producao_por_data': producao_por_data_dict,
    'producao_por_linha': producao_por_linha,
    'producao_por_tipo': producao_por_tipo,
    'media_por_linha': media_por_linha,
    'media_por_data': media_por_data,
    'estatisticas_por_linha': estatisticas_por_linha,
    'estatisticas_por_data': estatisticas_por_data,
    'produtos_detalhes': produtos_detalhes,
    'min_date': min_date,
    'max_date': max_date,
    'total_producao': int(df_melted['Producao'].sum()),
    'dias_com_producao': dias_com_producao,
    'produtos_produzidos': produtos_produzidos
}

with open('/home/ubuntu/dashboard-vendas/src/assets/resumo_producao.json', 'w', encoding='utf-8') as f:
    json.dump(resumo, f, ensure_ascii=False, indent=2)

print("Dados de produção processados com sucesso!")
print(f"Total de registros: {len(data_json)}")
print(f"Total de produção: {resumo['total_producao']} unidades")
print(f"Produtos únicos: {len(produtos_unicos)}")
print(f"Dias com produção: {dias_com_producao}")
print(f"Produtos produzidos: {produtos_produzidos}")
