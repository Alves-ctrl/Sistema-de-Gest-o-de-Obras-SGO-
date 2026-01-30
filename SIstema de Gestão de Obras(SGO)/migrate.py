import sqlite3
import csv
import os

# Caminhos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PASTA_DADOS = os.path.join(BASE_DIR, "dados")
DB_PATH = os.path.join(BASE_DIR, "gestao_obras.db")

# Conectar ao banco
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Criar tabelas
cursor.execute('''
CREATE TABLE IF NOT EXISTS obras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT UNIQUE NOT NULL,
    nome TEXT NOT NULL,
    local TEXT NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo INTEGER UNIQUE NOT NULL,
    nome TEXT NOT NULL,
    familia TEXT NOT NULL
)
''')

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

# Migrar obras
obras_csv = os.path.join(PASTA_DADOS, "dados_obras.csv")
if os.path.exists(obras_csv):
    with open(obras_csv, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            cursor.execute("INSERT INTO obras (codigo, nome, local) VALUES (?, ?, ?)", (row[0], row[1], row[2]))

# Migrar produtos
produtos_csv = os.path.join(PASTA_DADOS, "dados_produtos.csv")
if os.path.exists(produtos_csv):
    with open(produtos_csv, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            cursor.execute("INSERT INTO produtos (codigo, nome, familia) VALUES (?, ?, ?)", (int(row[0]), row[1], row[2]))

# Migrar lançamentos
lancamentos_csv = os.path.join(PASTA_DADOS, "dados_lancamentos.csv")
if os.path.exists(lancamentos_csv):
    with open(lancamentos_csv, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            # Encontrar obra_id
            cursor.execute("SELECT id FROM obras WHERE nome = ?", (row[0],))
            obra_id = cursor.fetchone()
            obra_id = obra_id[0] if obra_id else None

            # Encontrar produto_id
            cursor.execute("SELECT id FROM produtos WHERE nome = ?", (row[1],))
            produto_id = cursor.fetchone()
            produto_id = produto_id[0] if produto_id else None

            cursor.execute("INSERT INTO lancamentos (obra_id, produto_id, familia, data, quantidade, preco_unitario, valor_total) VALUES (?, ?, ?, ?, ?, ?, ?)",
                           (obra_id, produto_id, row[2], row[3], float(row[4]), float(row[5]), float(row[6])))

conn.commit()
conn.close()

print("Migração para SQLite concluída!")