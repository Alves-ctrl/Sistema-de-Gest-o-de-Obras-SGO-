"""
SERVICOS DE CADASTROS
=====================
Funções: Criar, Listar, Editar e Remover Obras e Produtos.
"""

import sqlite3
import time
from sistema.base_dados import obter_conexao


# ===== OPERAÇÕES COM OBRAS =====

def obter_proximo_codigo_obra():
    """Gera o próximo código sequencial para uma obra."""
    with obter_conexao() as conn:
        cursor = conn.cursor()
        # SQLite does not support REGEXP by default; fallback to numeric cast
        cursor.execute("SELECT MAX(CAST(codigo AS INTEGER)) FROM obras")
        max_codigo = cursor.fetchone()[0]
    return str((max_codigo or 0) + 1)


def criar_obra(codigo, nome, local):
    """
    Cria uma nova obra no banco de dados.

    Args:
        codigo (str): Código único da obra
        nome (str): Nome da obra
        local (str): Local/endereço da obra

    Returns:
        bool: True se sucesso, False se houver erro (como código duplicado)
    """
    max_retries = 3
    for attempt in range(max_retries):
        try:
            with obter_conexao() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO obras (codigo, nome, local) VALUES (?, ?, ?)",
                    (codigo, nome, local)
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False
        except sqlite3.OperationalError as e:
            if 'locked' in str(e).lower() and attempt < max_retries - 1:
                time.sleep(0.1)
                continue
            print(f"Erro ao criar obra: {e}")
            return False
        except Exception as e:
            print(f"Erro ao criar obra: {e}")
            return False


def listar_obras():
    """
    Lista todas as obras cadastradas.
    
    Returns:
        list: Lista de dicionários com dados das obras
    """
    with obter_conexao() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, codigo, nome, local FROM obras")
        obras = cursor.fetchall()

    return [
        {"id": row[0], "codigo": row[1], "nome": row[2], "local": row[3]}
        for row in obras
    ]


def obter_obra_por_codigo(codigo):
    """
    Busca uma obra específica pelo código.
    
    Args:
        codigo (str): Código da obra
    
    Returns:
        dict: Dados da obra ou None se não encontrado
    """
    with obter_conexao() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, codigo, nome, local FROM obras WHERE codigo = ?", (codigo,))
        obra = cursor.fetchone()
    
    if obra:
        return {"id": obra[0], "codigo": obra[1], "nome": obra[2], "local": obra[3]}
    return None


def atualizar_obra(obra_id, nome=None, local=None):
    try:
        with obter_conexao() as conn:
            cursor = conn.cursor()
            if nome:
                cursor.execute("UPDATE obras SET nome = ? WHERE id = ?", (nome, obra_id))
            if local:
                cursor.execute("UPDATE obras SET local = ? WHERE id = ?", (local, obra_id))
            conn.commit()
        return True
    except Exception as e:
        print(f"Erro ao atualizar obra: {e}")
        return False
        
        if nome:
            cursor.execute("UPDATE obras SET nome = ? WHERE id = ?", (nome, obra_id))
        if local:
            cursor.execute("UPDATE obras SET local = ? WHERE id = ?", (local, obra_id))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Erro ao atualizar obra: {e}")
        return False


def remover_obra(obra_id):
    """
    Remove uma obra do banco de dados.
    
    Args:
        obra_id (int): ID da obra a remover
    
    Returns:
        bool: True se sucesso, False caso contrário
    """
    try:
        with obter_conexao() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM obras WHERE id = ?", (obra_id,))
            conn.commit()
        return True
    except Exception as e:
        print(f"Erro ao remover obra: {e}")
        return False


# ===== OPERAÇÕES COM PRODUTOS =====

def obter_proximo_codigo_produto():
    """Gera o próximo código sequencial para um produto."""
    with obter_conexao() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT MAX(codigo) FROM produtos")
        max_codigo = cursor.fetchone()[0]
    return (max_codigo or 0) + 1


def criar_produto(nome, familia):
    """
    Cria um novo produto no banco de dados.
    
    Args:
        nome (str): Nome do produto
        familia (str): Família do produto
    
    Returns:
        int: Código do produto criado, ou -1 se houver erro
    """
    max_retries = 3
    for attempt in range(max_retries):
        try:
            with obter_conexao() as conn:
                cursor = conn.cursor()
                # Verificar duplicata
                cursor.execute("SELECT id FROM produtos WHERE nome = ?", (nome,))
                if cursor.fetchone():
                    return -1

                codigo = obter_proximo_codigo_produto()
                cursor.execute(
                    "INSERT INTO produtos (codigo, nome, familia) VALUES (?, ?, ?)",
                    (codigo, nome, familia)
                )
                conn.commit()
                return codigo
        except sqlite3.OperationalError as e:
            if 'locked' in str(e).lower() and attempt < max_retries - 1:
                time.sleep(0.1)
                continue
            print(f"Erro ao criar produto: {e}")
            return -1
        except Exception as e:
            print(f"Erro ao criar produto: {e}")
            return -1


def listar_produtos():
    """
    Lista todos os produtos cadastrados.
    
    Returns:
        list: Lista de dicionários com dados dos produtos
    """
    with obter_conexao() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, codigo, nome, familia FROM produtos")
        produtos = cursor.fetchall()

    return [
        {"id": row[0], "codigo": row[1], "nome": row[2], "familia": row[3]}
        for row in produtos
    ]


def buscar_produtos_por_nome(nome):
    """
    Busca produtos pelo nome (busca parcial).
    
    Args:
        nome (str): Parte ou total do nome do produto
    
    Returns:
        list: Lista de produtos encontrados
    """
    with obter_conexao() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, codigo, nome, familia FROM produtos WHERE nome LIKE ?",
            (f"%{nome}%",)
        )
        produtos = cursor.fetchall()

    return [
        {"id": row[0], "codigo": row[1], "nome": row[2], "familia": row[3]}
        for row in produtos
    ]


def obter_produto_por_nome_familia(nome, familia):
    """
    Busca um produto específico pelo nome e família.
    
    Args:
        nome (str): Nome do produto
        familia (str): Família do produto
    
    Returns:
        dict: Dados do produto ou None se não encontrado
    """
    with obter_conexao() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, codigo, nome, familia FROM produtos WHERE nome = ? AND familia = ?",
            (nome, familia)
        )
        produto = cursor.fetchone()

    if produto:
        return {"id": produto[0], "codigo": produto[1], "nome": produto[2], "familia": produto[3]}
    return None


def atualizar_produto(produto_id, nome=None, familia=None):
    """
    Atualiza dados de um produto existente.
    
    Args:
        produto_id (int): ID do produto a atualizar
        nome (str, optional): Novo nome
        familia (str, optional): Nova família
    
    Returns:
        bool: True se sucesso, False caso contrário
    """
    try:
        with obter_conexao() as conn:
            cursor = conn.cursor()
            if nome:
                cursor.execute("UPDATE produtos SET nome = ? WHERE id = ?", (nome, produto_id))
            if familia:
                cursor.execute("UPDATE produtos SET familia = ? WHERE id = ?", (familia, produto_id))
            conn.commit()
        return True
    except Exception as e:
        print(f"Erro ao atualizar produto: {e}")
        return False


def remover_produto(produto_id):
    """
    Remove um produto do banco de dados.
    
    Args:
        produto_id (int): ID do produto a remover
    
    Returns:
        bool: True se sucesso, False caso contrário
    """
    try:
        with obter_conexao() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
            conn.commit()
        return True
    except Exception as e:
        print(f"Erro ao remover produto: {e}")
        return False
