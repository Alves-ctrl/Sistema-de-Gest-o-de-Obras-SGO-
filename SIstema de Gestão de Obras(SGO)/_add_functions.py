import os
os.chdir(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)')

code = '''

def gerar_relatorio_customizado(data_inicio, data_fim, familias='todos', produtos='todos'):
    """Gera relatorio com filtros (data, familia, produtos)."""
    def converter_para_datetime(data_str):
        try:
            return datetime.strptime(data_str, '%d/%m/%Y')
        except:
            return None
    
    lancamentos = listar_lancamentos()
    inicio = converter_para_datetime(data_inicio)
    fim = converter_para_datetime(data_fim)
    
    if not inicio or not fim:
        return [], {}
    
    filtrados_data = []
    for l in lancamentos:
        try:
            data = converter_para_datetime(l['data'])
            if data and inicio <= data <= fim:
                filtrados_data.append(l)
        except:
            pass
    
    if familias != 'todos':
        filtrados_data = [l for l in filtrados_data if l['familia'] in familias]
    
    if produtos != 'todos':
        filtrados_data = [l for l in filtrados_data if l['id'] in produtos]
    
    resumo = {
        'total_lancamentos': len(filtrados_data),
        'valor_total': sum(l['valor_total'] for l in filtrados_data) if filtrados_data else 0,
        'quantidade_total': sum(l['quantidade'] for l in filtrados_data) if filtrados_data else 0,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'familias_filtradas': familias if familias != 'todos' else 'Todas',
        'produtos_filtrados': f"{len(produtos)} produtos" if produtos != 'todos' else 'Todos'
    }
    
    return filtrados_data, resumo


def exportar_relatorio_excel(nome_arquivo, dados_lancamentos, resumo):
    """Exporta relatorio para Excel com duas abas: Resumo e Lancamentos."""
    try:
        if not nome_arquivo.endswith('.xlsx'):
            nome_arquivo = nome_arquivo + '.xlsx'
        
        with pd.ExcelWriter(nome_arquivo, engine='openpyxl') as writer:
            df_resumo = pd.DataFrame([resumo])
            df_resumo.to_excel(writer, sheet_name='Resumo', index=False)
            
            df_lancamentos = pd.DataFrame(dados_lancamentos)
            df_lancamentos.to_excel(writer, sheet_name='Lancamentos', index=False)
        
        return True
    except Exception as e:
        print(f"Erro ao exportar: {e}")
        return False
'''

with open(r'sistema\servicos\relatorios.py', 'a') as f:
    f.write(code)
print('OK')
