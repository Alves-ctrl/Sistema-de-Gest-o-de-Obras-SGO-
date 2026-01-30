"""
SERVICOS DE RELATORIOS
=====================
Funções: Gerar relatórios e análises dos lançamentos.
Tipos: Resumo, Detalhado, Por Família, Por Data, Gráficos e Exportações.
"""

import pandas as pd
import sqlite3
from datetime import datetime
from sistema.base_dados import obter_conexao
from sistema.servicos.cadastros import listar_obras
from sistema.servicos.lancamentos import listar_lancamentos


def _agrupar_lancamentos_por_obra(lancamentos, nome_obra):
    """Filtra lançamentos de uma obra específica."""
    return [l for l in lancamentos if l['obra'] == nome_obra]


def _agrupar_por_produto_familia(lancamentos):
    """Agrupa lançamentos por (produto, família)."""
    agrupados = {}
    
    for l in lancamentos:
        chave = (l['produto'], l['familia'])
        if chave not in agrupados:
            agrupados[chave] = {
                'produto': l['produto'],
                'familia': l['familia'],
                'quantidade_total': 0,
                'valor_total': 0
            }
        agrupados[chave]['quantidade_total'] += l['quantidade']
        agrupados[chave]['valor_total'] += l['valor_total']
    
    return agrupados


def _agrupar_por_familia(lancamentos):
    """Agrupa lançamentos por família."""
    agrupados = {}
    
    for l in lancamentos:
        familia = l['familia']
        if familia not in agrupados:
            agrupados[familia] = {'quantidade': 0, 'valor_total': 0}
        agrupados[familia]['quantidade'] += l['quantidade']
        agrupados[familia]['valor_total'] += l['valor_total']
    
    return agrupados


def relatorio_resumo(nome_obra):
    """
    Gera um relatório resumido de uma obra (total gasto, quantidade de lançamentos).
    
    Args:
        nome_obra (str): Nome da obra
    
    Returns:
        dict: Dados do relatório
    """
    lancamentos = listar_lancamentos()
    lancamentos_obra = _agrupar_lancamentos_por_obra(lancamentos, nome_obra)
    
    if not lancamentos_obra:
        return {'obra': nome_obra, 'lancamentos': 0, 'valor_total': 0}
    
    total = sum(l['valor_total'] for l in lancamentos_obra)
    return {
        'obra': nome_obra,
        'lancamentos': len(lancamentos_obra),
        'valor_total': total
    }


def relatorio_detalhado(nome_obra):
    """
    Gera um relatório detalhado de uma obra (produtos, quantidades, preços).
    
    Args:
        nome_obra (str): Nome da obra
    
    Returns:
        tuple: (lista de detalhes, total geral)
    """
    lancamentos = listar_lancamentos()
    lancamentos_obra = _agrupar_lancamentos_por_obra(lancamentos, nome_obra)
    
    if not lancamentos_obra:
        return [], 0
    
    agrupados = _agrupar_por_produto_familia(lancamentos_obra)
    total_geral = sum(dados['valor_total'] for dados in agrupados.values())
    
    detalhes = []
    for (produto, familia), dados in agrupados.items():
        qtd = dados['quantidade_total']
        total = dados['valor_total']
        preco_medio = total / qtd if qtd > 0 else 0
        
        detalhes.append({
            'produto': produto,
            'familia': familia,
            'quantidade': qtd,
            'preco_medio': preco_medio,
            'total': total
        })
    
    return detalhes, total_geral


def relatorio_por_familia(nome_obra):
    """
    Gera um relatório agrupado por família de produtos.
    
    Args:
        nome_obra (str): Nome da obra
    
    Returns:
        tuple: (dict com dados por família, total geral)
    """
    lancamentos = listar_lancamentos()
    lancamentos_obra = _agrupar_lancamentos_por_obra(lancamentos, nome_obra)
    
    if not lancamentos_obra:
        return {}, 0
    
    agrupados = _agrupar_por_familia(lancamentos_obra)
    total_obra = sum(dados['valor_total'] for dados in agrupados.values())
    
    resultado = {}
    for familia, dados in agrupados.items():
        qtd = dados['quantidade']
        total = dados['valor_total']
        percentual = (total / total_obra * 100) if total_obra > 0 else 0
        
        resultado[familia] = {
            'quantidade': qtd,
            'total': total,
            'percentual': percentual
        }
    
    return resultado, total_obra


def relatorio_por_periodo(nome_obra, mes, ano):
    """
    Gera um relatório de um período específico (mês/ano).
    
    Args:
        nome_obra (str): Nome da obra
        mes (str): Mês (formato MM)
        ano (str): Ano (formato YYYY)
    
    Returns:
        tuple: (dict com dados, total do período)
    """
    lancamentos = listar_lancamentos()
    lancamentos_obra = _agrupar_lancamentos_por_obra(lancamentos, nome_obra)
    
    mes = mes.zfill(2)
    lancamentos_periodo = []
    
    for l in lancamentos_obra:
        try:
            partes = l['data'].split('/')
            mes_lanc, ano_lanc = partes[0].zfill(2), partes[2]
            if mes_lanc == mes and ano_lanc == ano:
                lancamentos_periodo.append(l)
        except:
            pass
    
    if not lancamentos_periodo:
        return {}, 0
    
    agrupados = _agrupar_por_produto_familia(lancamentos_periodo)
    total_mes = sum(dados['valor_total'] for dados in agrupados.values())
    
    return agrupados, total_mes


def relatorio_intervalo_datas(nome_obra, data_inicio, data_fim):
    """
    Gera um relatório para um intervalo de datas.
    
    Args:
        nome_obra (str): Nome da obra
        data_inicio (str): Data inicial (DD/MM/YYYY)
        data_fim (str): Data final (DD/MM/YYYY)
    
    Returns:
        tuple: (dict com dados, total do período)
    """
    def converter_para_datetime(data_str):
        try:
            return datetime.strptime(data_str, '%d/%m/%Y')
        except:
            return None
    
    lancamentos = listar_lancamentos()
    lancamentos_obra = _agrupar_lancamentos_por_obra(lancamentos, nome_obra)
    
    inicio = converter_para_datetime(data_inicio)
    fim = converter_para_datetime(data_fim)
    
    if not inicio or not fim:
        return {}, 0
    
    lancamentos_periodo = []
    for l in lancamentos_obra:
        try:
            data = converter_para_datetime(l['data'])
            if data and inicio <= data <= fim:
                lancamentos_periodo.append(l)
        except:
            pass
    
    if not lancamentos_periodo:
        return {}, 0
    
    agrupados = _agrupar_por_produto_familia(lancamentos_periodo)
    total = sum(dados['valor_total'] for dados in agrupados.values())
    
    return agrupados, total


def exportar_para_excel(nome_arquivo='relatorio.xlsx', dados_lancamentos=None):
    """
    Exporta lançamentos para arquivo Excel.
    
    Args:
        nome_arquivo (str): Nome do arquivo a criar
        dados_lancamentos (list, optional): Lançamentos a exportar. Se None, exporta todos.
    
    Returns:
        bool: True se sucesso, False caso contrário
    """
    try:
        if dados_lancamentos is None:
            dados_lancamentos = listar_lancamentos()
        
        df = pd.DataFrame(dados_lancamentos)
        df.to_excel(nome_arquivo, index=False, sheet_name='Lançamentos')
        return True
    except Exception as e:
        print(f"Erro ao exportar para Excel: {e}")
        return False


def gerar_relatorio_customizado(obra, data_inicio, data_fim, familias='todos', produtos='todos'):
    """Gera relatorio com filtros (obra, data, familia, produtos) agrupado por produto."""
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
    
    # Filtrar por obra
    filtrados_obra = [l for l in lancamentos if l['obra'] == obra]
    
    # Filtrar por data
    filtrados_data = []
    for l in filtrados_obra:
        try:
            data = converter_para_datetime(l['data'])
            if data and inicio <= data <= fim:
                filtrados_data.append(l)
        except:
            pass
    
    # Filtrar por família
    if familias != 'todos':
        filtrados_data = [l for l in filtrados_data if l['familia'] in familias]
    
    # Filtrar por produtos
    if produtos != 'todos':
        filtrados_data = [l for l in filtrados_data if l['id'] in produtos]
    
    # Agrupar por produto
    agrupados = {}
    for l in filtrados_data:
        chave = l['produto']
        if chave not in agrupados:
            agrupados[chave] = {
                'produto': l['produto'],
                'familia': l['familia'],
                'quantidade_total': 0,
                'valor_total': 0
            }
        agrupados[chave]['quantidade_total'] += l['quantidade']
        agrupados[chave]['valor_total'] += l['valor_total']
    
    # Converter para lista
    dados_agrupados = list(agrupados.values())
    
    resumo = {
        'obra': obra,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'total_lancamentos': len(filtrados_data),
        'valor_total': sum(l['valor_total'] for l in filtrados_data) if filtrados_data else 0,
        'quantidade_total': sum(l['quantidade'] for l in filtrados_data) if filtrados_data else 0,
        'familias_filtradas': familias if familias != 'todos' else 'Todas',
        'produtos_filtrados': f"{len(produtos)} produtos" if produtos != 'todos' else 'Todos'
    }
    
    return dados_agrupados, resumo


def exportar_relatorio_excel(nome_arquivo, dados_lancamentos, resumo):
    """
    Exporta relatorio para Excel agrupado por produto.
    Formato: Cabeçalho com obra e datas, depois tabela com Nome, Família, Quantidade, Valor.
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        
        if not nome_arquivo.endswith('.xlsx'):
            nome_arquivo = nome_arquivo + '.xlsx'
        
        # Criar workbook
        wb = Workbook()
        ws = wb.active
        ws.title = 'Relatório'
        
        # Cabeçalho
        titulo = f"Relatório da obra {resumo['obra']} do dia {resumo['data_inicio']} até {resumo['data_fim']}"
        ws['A1'] = titulo
        ws['A1'].font = Font(bold=True, size=12)
        ws.merge_cells('A1:D1')
        
        # Linha em branco
        ws.append([])
        
        # Cabeçalhos das colunas
        ws.append(['Nome do Produto', 'Família', 'Quantidade Total', 'Valor Total'])
        
        # Estilo do cabeçalho
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for cell in ws[3]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Dados
        for item in dados_lancamentos:
            ws.append([
                item['produto'],
                item['familia'],
                item['quantidade_total'],
                item['valor_total']
            ])
        
        # Linha de total
        ws.append(['TOTAL GERAL', '', resumo['quantidade_total'], resumo['valor_total']])
        
        # Estilo da linha de total
        total_row = ws[ws.max_row]
        total_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
        total_font = Font(bold=True)
        for cell in total_row:
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Formatar colunas
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 15
        
        # Formatar números
        for row in ws.iter_rows(min_row=4, max_row=ws.max_row, min_col=3, max_col=4):
            for cell in row:
                if cell.column == 3:  # Quantidade
                    cell.number_format = '0.00'
                else:  # Valor
                    cell.number_format = 'R$ #,##0.00'
                cell.alignment = Alignment(horizontal='right')
        
        # Salvar
        wb.save(nome_arquivo)
        return True
    except Exception as e:
        print(f"Erro ao exportar: {e}")
        import traceback
        traceback.print_exc()
        return False


def gerar_relatorio_obra(obra, data_inicio, data_fim):
    """Gera relatório geral de uma obra específica no período, agrupado por produto."""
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
    
    # Filtrar por obra
    filtrados_obra = [l for l in lancamentos if l['obra'] == obra]
    
    # Filtrar por data
    filtrados_data = []
    for l in filtrados_obra:
        try:
            data = converter_para_datetime(l['data'])
            if data and inicio <= data <= fim:
                filtrados_data.append(l)
        except:
            pass
    
    # Agrupar por produto
    agrupados = {}
    for l in filtrados_data:
        chave = l['produto']
        if chave not in agrupados:
            agrupados[chave] = {
                'produto': l['produto'],
                'familia': l['familia'],
                'quantidade_total': 0,
                'valor_total': 0
            }
        agrupados[chave]['quantidade_total'] += l['quantidade']
        agrupados[chave]['valor_total'] += l['valor_total']
    
    # Converter para lista
    dados_agrupados = list(agrupados.values())
    
    resumo = {
        'obra': obra,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'total_lancamentos': len(filtrados_data),
        'valor_total': sum(l['valor_total'] for l in filtrados_data) if filtrados_data else 0,
        'quantidade_total': sum(l['quantidade'] for l in filtrados_data) if filtrados_data else 0
    }
    
    return dados_agrupados, resumo


def exportar_relatorio_obra_excel(nome_arquivo, dados_lancamentos, resumo):
    """
    Exporta relatório geral de obra para Excel agrupado por produto.
    Formato: Cabeçalho com obra e datas, depois tabela com Nome, Família, Quantidade, Valor, e linha de total.
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        
        if not nome_arquivo.endswith('.xlsx'):
            nome_arquivo = nome_arquivo + '.xlsx'
        
        # Criar workbook
        wb = Workbook()
        ws = wb.active
        ws.title = 'Relatório Geral'
        
        # Cabeçalho
        titulo = f"Relatório Geral da obra {resumo['obra']} do dia {resumo['data_inicio']} até {resumo['data_fim']}"
        ws['A1'] = titulo
        ws['A1'].font = Font(bold=True, size=12)
        ws.merge_cells('A1:D1')
        
        # Linha em branco
        ws.append([])
        
        # Cabeçalhos das colunas
        ws.append(['Nome do Produto', 'Família', 'Quantidade Total', 'Valor Total'])
        
        # Estilo do cabeçalho
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        for cell in ws[3]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Dados
        for item in dados_lancamentos:
            ws.append([
                item['produto'],
                item['familia'],
                item['quantidade_total'],
                item['valor_total']
            ])
        
        # Linha de total
        ws.append(['TOTAL GERAL', '', resumo['quantidade_total'], resumo['valor_total']])
        
        # Estilo da linha de total
        total_row = ws[ws.max_row]
        total_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
        total_font = Font(bold=True)
        for cell in total_row:
            cell.fill = total_fill
            cell.font = total_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Formatar colunas
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 15
        
        # Formatar números
        for row in ws.iter_rows(min_row=4, max_row=ws.max_row, min_col=3, max_col=4):
            for cell in row:
                if cell.column == 3:  # Quantidade
                    cell.number_format = '0.00'
                else:  # Valor
                    cell.number_format = 'R$ #,##0.00'
                cell.alignment = Alignment(horizontal='right')
        
        # Salvar
        wb.save(nome_arquivo)
        return True
    except Exception as e:
        print(f"Erro ao exportar: {e}")
        import traceback
        traceback.print_exc()
        return False
