import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "gestao_obras.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def inicializar_arquivo():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS obras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT UNIQUE NOT NULL,
        nome TEXT NOT NULL,
        local TEXT NOT NULL
    )
    ''')
    conn.commit()
    conn.close()

def cadastrar_obra(input_func=None):
    input_func = input_func or input
    codigo = input_func("Digite o código da obra: ")
    if codigo is None:
        return
    codigo = codigo.strip()
    if not codigo:
        print("Código é obrigatório.")
        return

    nome = input_func("Digite o nome da obra: ")
    if nome is None:
        return
    nome = nome.strip()
    if not nome:
        print("Nome é obrigatório.")
        return

    local = input_func("Digite o local da obra: ")
    if local is None:
        return
    local = local.strip()
    if not local:
        print("Local é obrigatório.")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO obras (codigo, nome, local) VALUES (?, ?, ?)", (codigo, nome, local))
        conn.commit()
        conn.close()
        print("Obra cadastrada com sucesso!")
    except sqlite3.IntegrityError:
        print("Erro: Código da obra já existe.")
    except Exception as e:
        print(f"Erro ao cadastrar obra: {e}")

def listar_obras():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT codigo, nome, local FROM obras")
    obras = cursor.fetchall()
    conn.close()

    if not obras:
        print("Nenhuma obra cadastrada.")
        return

    print("\n=== Obras Cadastradas ===")
    for obra in obras:
        print(f"Código: {obra[0]} | Nome: {obra[1]} | Local: {obra[2]}")

def ler_todas_as_obras():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, codigo, nome, local FROM obras")
    obras = cursor.fetchall()
    conn.close()

    return [{"id": row[0], "codigo": row[1], "nome": row[2], "local": row[3]} for row in obras]

def editar_obra():
    obras = ler_todas_as_obras()

    if not obras:
        print("Nenhuma obra cadastrada.")
        return

    codigo_busca = input("Digite o código da obra que deseja editar: ")

    obra_encontrada = None
    for obra in obras:
        if obra["codigo"] == codigo_busca:
            obra_encontrada = obra
            break

    if not obra_encontrada:
        print("Obra não encontrada.")
        return

    print(f"Editando obra: {obra_encontrada['nome']} ({obra_encontrada['local']})")

    novo_nome = input("Novo nome (pressione Enter para manter): ").strip()
    novo_local = input("Novo local (pressione Enter para manter): ").strip()

    conn = get_connection()
    cursor = conn.cursor()
    if novo_nome:
        cursor.execute("UPDATE obras SET nome = ? WHERE id = ?", (novo_nome, obra_encontrada["id"]))
    if novo_local:
        cursor.execute("UPDATE obras SET local = ? WHERE id = ?", (novo_local, obra_encontrada["id"]))
    conn.commit()
    conn.close()

    print("Obra editada com sucesso!")

def apagar_obra():
    obras = ler_todas_as_obras()

    if not obras:
        print("Nenhuma obra cadastrada.")
        return

    codigo_busca = input("Digite o código da obra que deseja apagar: ")

    obra_encontrada = None
    for obra in obras:
        if obra["codigo"] == codigo_busca:
            obra_encontrada = obra
            break

    if not obra_encontrada:
        print("Obra não encontrada.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM obras WHERE id = ?", (obra_encontrada["id"],))
    conn.commit()
    conn.close()

    print("Obra apagada com sucesso!")

def listar_obras_com_indice():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, codigo, nome, local FROM obras")
    obras = cursor.fetchall()
    conn.close()

    return [{"id": row[0], "codigo": row[1], "nome": row[2], "local": row[3]} for row in obras]



