"""
SERVICOS DE LANCAMENTOS
======================
Funções: Registrar, Listar, Editar e Remover Lançamentos de produtos em obras.
"""

import sqlite3
import time
from sistema.base_dados import obter_conexao
from sistema.servicos.cadastros import listar_obras, buscar_produtos_por_nome, obter_produto_por_nome_familia
from sistema.modelos import FAMILIAS_PRODUTOS


def criar_lancamento(obra_id, produto_id, familia, data, quantidade, preco_unitario):
    """
    Registra um novo lançamento no banco de dados.
    
    Args:
        obra_id (int): ID da obra
        produto_id (int): ID do produto
        familia (str): Família do produto
        data (str): Data do lançamento
        quantidade (float): Quantidade utilizada
        preco_unitario (float): Preço unitário do produto
    
    Returns:
        bool: True se sucesso, False caso contrário
    """
    max_retries = 3
    valor_total = quantidade * preco_unitario
    for attempt in range(max_retries):
        try:
            with obter_conexao() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO lancamentos (obra_id, produto_id, familia, data, quantidade, preco_unitario, valor_total) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (obra_id, produto_id, familia, data, quantidade, preco_unitario, valor_total)
                )
                conn.commit()
                return True
        except sqlite3.OperationalError as e:
            if 'locked' in str(e).lower() and attempt < max_retries - 1:
                time.sleep(0.1)
                continue
            print(f"Erro ao criar lançamento: {e}")
            return False
        except Exception as e:
            print(f"Erro ao criar lançamento: {e}")
            return False


def listar_lancamentos():
    """
    Lista todos os lançamentos registrados.
    
    Returns:
        list: Lista de dicionários com dados dos lançamentos
    """
    with obter_conexao() as conn:
        cursor = conn.cursor()
        cursor.execute('''
    SELECT l.id, o.nome as obra, p.nome as produto, l.familia, l.data, 
           l.quantidade, l.preco_unitario, l.valor_total
    FROM lancamentos l
    JOIN obras o ON l.obra_id = o.id
    JOIN produtos p ON l.produto_id = p.id
    ORDER BY l.id
    ''')
        lancamentos = cursor.fetchall()

    return [
        {
            "id": row[0],
            "obra": row[1],
            "produto": row[2],
            "familia": row[3],
            "data": row[4],
            "quantidade": float(row[5]),
            "preco_unitario": float(row[6]),
            "valor_total": float(row[7])
        }
        for row in lancamentos
    ]


def obter_ultimos_lancamentos(quantidade=10):
    """
    Obtém os últimos N lançamentos registrados.
    
    Args:
        quantidade (int): Quantidade de lançamentos a retornar
    
    Returns:
        list: Lista com os últimos lançamentos
    """
    lancamentos = listar_lancamentos()
    return lancamentos[-quantidade:] if len(lancamentos) > quantidade else lancamentos


def atualizar_lancamento(lancamento_id, obra_id=None, produto_id=None, familia=None, data=None, quantidade=None, preco_unitario=None):
    """
    Atualiza dados de um lançamento existente.
    
    Args:
        lancamento_id (int): ID do lançamento
        obra_id (int, optional): Novo ID da obra
        produto_id (int, optional): Novo ID do produto
        familia (str, optional): Nova família
        data (str, optional): Nova data
        quantidade (float, optional): Nova quantidade
        preco_unitario (float, optional): Novo preço unitário
    
    Returns:
        bool: True se sucesso, False caso contrário
    """
    try:
        with obter_conexao() as conn:
            cursor = conn.cursor()

            atualizacoes = []
            valores = []

            if obra_id is not None:
                atualizacoes.append("obra_id = ?")
                valores.append(obra_id)
            if produto_id is not None:
                atualizacoes.append("produto_id = ?")
                valores.append(produto_id)
            if familia is not None:
                atualizacoes.append("familia = ?")
                valores.append(familia)
            if data is not None:
                atualizacoes.append("data = ?")
                valores.append(data)
            if quantidade is not None:
                atualizacoes.append("quantidade = ?")
                valores.append(quantidade)
            if preco_unitario is not None:
                atualizacoes.append("preco_unitario = ?")
                valores.append(preco_unitario)

            # Recalcular valor_total se quantidade ou preço foram alterados
            if quantidade is not None or preco_unitario is not None:
                cursor.execute(
                    "SELECT quantidade, preco_unitario FROM lancamentos WHERE id = ?",
                    (lancamento_id,)
                )
                row = cursor.fetchone()
                qtd = quantidade if quantidade is not None else row[0]
                preco = preco_unitario if preco_unitario is not None else row[1]
                atualizacoes.append("valor_total = ?")
                valores.append(qtd * preco)

            valores.append(lancamento_id)

            if atualizacoes:
                query = f"UPDATE lancamentos SET {', '.join(atualizacoes)} WHERE id = ?"
                cursor.execute(query, valores)
                conn.commit()

        return True
    except Exception as e:
        print(f"Erro ao atualizar lançamento: {e}")
        return False


def remover_lancamento(lancamento_id):
    """
    Remove um lançamento do banco de dados.
    
    Args:
        lancamento_id (int): ID do lançamento a remover
    
    Returns:
        bool: True se sucesso, False caso contrário
    """
    try:
        with obter_conexao() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM lancamentos WHERE id = ?", (lancamento_id,))
            conn.commit()
        return True
    except Exception as e:
        print(f"Erro ao remover lançamento: {e}")
        return False


def obter_lancamentos_por_obra(obra_id):
    """
    Obtém todos os lançamentos de uma obra específica.
    
    Args:
        obra_id (int): ID da obra
    
    Returns:
        list: Lista de lançamentos da obra
    """
    lancamentos = listar_lancamentos()
    return [l for l in lancamentos if l.get('obra_id') == obra_id]


def calcular_total_por_obra(obra_id):
    """
    Calcula o total gasto em uma obra.
    
    Args:
        obra_id (int): ID da obra
    
    Returns:
        float: Total gasto na obra
    """
    lancamentos = listar_lancamentos()
    total = sum(
        l['valor_total'] for l in lancamentos
        if l.get('obra_id') == obra_id
    )
    return total
