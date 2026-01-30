"""
BASE_DADOS
==========
Responsável por: Gerenciamento de conexões e configurações de banco de dados SQLite.
Fornece: Função de conexão centralizada e inicialização das tabelas.

Este módulo abstrai toda a lógica de banco de dados para evitar duplicação de código.
"""

import sqlite3
import os
import time

# Configuração do caminho do banco de dados
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "gestao_obras.db")


def obter_conexao(timeout: float = 30.0, check_same_thread: bool = False):
    """
    Obtém uma conexão com o banco de dados SQLite com timeout e
    opção para permitir acesso de múltiplas threads.

    Args:
        timeout (float): Tempo de espera em segundos para obter lock do DB.
        check_same_thread (bool): Se False permite conexões de threads diferentes.

    Returns:
        sqlite3.Connection: Objeto de conexão com o banco.
    """
    # Garantir diretório do banco exista
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH, timeout=timeout, check_same_thread=check_same_thread)


def inicializar_banco():
    """
    Inicializa o banco de dados criando todas as tabelas necessárias.
    Se as tabelas já existem, não faz nada.
    """
    with obter_conexao() as conn:
        cursor = conn.cursor()
        # Criar tabela de obras
        cursor.execute('''
    CREATE TABLE IF NOT EXISTS obras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT UNIQUE NOT NULL,
        nome TEXT NOT NULL,
        local TEXT NOT NULL
    )
    ''')
        # Criar tabela de produtos
        cursor.execute('''
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo INTEGER UNIQUE NOT NULL,
        nome TEXT NOT NULL,
        familia TEXT NOT NULL
    )
    ''')
        # Criar tabela de lançamentos
        cursor.execute('''
    CREATE TABLE IF NOT EXISTS lancamentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        obra_id INTEGER,
        produto_id INTEGER,
        familia TEXT,
        data TEXT,
        quantidade REAL,
        preco_unitario REAL,
        valor_total REAL,
        FOREIGN KEY (obra_id) REFERENCES obras (id),
        FOREIGN KEY (produto_id) REFERENCES produtos (id)
    )
    ''')
        conn.commit()


# Executar inicialização ao importar o módulo
if not os.path.exists(DB_PATH):
    inicializar_banco()
