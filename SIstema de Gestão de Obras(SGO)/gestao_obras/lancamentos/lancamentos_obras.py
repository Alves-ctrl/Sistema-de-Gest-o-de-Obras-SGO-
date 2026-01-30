import sqlite3
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "gestao_obras.db")

def get_connection():
    return sqlite3.connect(DB_PATH)



def inicializar_arquivo_lancamentos():
    conn = get_connection()
    cursor = conn.cursor()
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
    conn.close()

def cadastrar_lancamento(input_func=None):
    input_func = input_func or input
    # Importações locais para evitar dependência circular
    from gestao_obras.cadastros.cadastro_obras import listar_obras_com_indice
    from gestao_obras.cadastros.cadastro_produtos import (
        buscar_produto_por_nome_e_familia,
        escolher_familia,
        buscar_produtos_por_nome
    )

    # ===== Escolha da obra =====
    obras = listar_obras_com_indice()
    if not obras:
        print("Nenhuma obra cadastrada.")
        return

    print("\nObras disponíveis:")
    for i, obra in enumerate(obras, start=1):
        print(f"{i} - Código: {obra['codigo']} | Nome: {obra['nome']} | Local: {obra['local']}")

    try:
        indice_obra_str = input_func("Escolha o número da obra (0 para cancelar): ")
        if indice_obra_str is None:
            return
        indice_obra = int(indice_obra_str)
        if indice_obra == 0:
            return
        obra_escolhida = obras[indice_obra - 1]
    except:
        print("Opção inválida.")
        return

    # ===== Escolha do produto =====
    nome_produto = input_func("Digite o nome do produto (0 para cancelar): ")
    if nome_produto is None:
        return
    nome_produto = nome_produto.strip()
    if nome_produto == "0":
        return

    produtos_com_nome = buscar_produtos_por_nome(nome_produto)
    if not produtos_com_nome:
        print("Produto não encontrado.")
        return

    if len(produtos_com_nome) == 1:
        produto_escolhido = produtos_com_nome[0]
    else:
        familia = escolher_familia()
        if familia is None:
            return
        produto_escolhido = buscar_produto_por_nome_e_familia(nome_produto, familia)
        if not produto_escolhido:
            print("Produto não encontrado com essa família.")
            return

    # ===== Dados do lançamento =====
    data = input_func("Informe a data ou semana: ")
    if data is None:
        return

    quantidade_str = input_func("Informe a quantidade utilizada: ")
    if quantidade_str is None:
        return
    quantidade_str = quantidade_str.replace(",", ".")

    preco_str = input_func("Informe o preço unitário: ")
    if preco_str is None:
        return
    preco_str = preco_str.replace(",", ".")

    try:
        quantidade = float(quantidade_str)
        preco_unitario = float(preco_str)
    except:
        print("Quantidade ou preço inválido.")
        return

    try:
        quantidade = float(quantidade_str)
        preco_unitario = float(preco_str)
    except:
        print("Quantidade ou preço inválido.")
        return

    valor_total = quantidade * preco_unitario

    # ===== Gravação no banco =====
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO lancamentos (obra_id, produto_id, familia, data, quantidade, preco_unitario, valor_total) VALUES (?, ?, ?, ?, ?, ?, ?)",
                   (obra_escolhida["id"], produto_escolhido["id"], produto_escolhido["familia"], data, quantidade, preco_unitario, valor_total))
    conn.commit()
    conn.close()

    print("Lançamento registrado com sucesso!")

def listar_lancamentos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT o.nome, p.nome, l.familia, l.data, l.quantidade, l.preco_unitario, l.valor_total
    FROM lancamentos l
    JOIN obras o ON l.obra_id = o.id
    JOIN produtos p ON l.produto_id = p.id
    ORDER BY l.id
    ''')
    lancamentos = cursor.fetchall()
    conn.close()

    if not lancamentos:
        print("Nenhum lançamento registrado.")
        return

    print("\n=== Lançamentos Registrados ===")
    for i, lanc in enumerate(lancamentos, start=1):
        print(f"{i} - Obra: {lanc[0]} | Produto: {lanc[1]} | Família: {lanc[2]} | "
              f"Data: {lanc[3]} | Qtd: {lanc[4]} | Preço: {lanc[5]} | Total: {lanc[6]}")

def excluir_lancamento(input_func=None):
    input_func = input_func or input
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT l.id, o.nome, p.nome, l.data, l.valor_total
    FROM lancamentos l
    JOIN obras o ON l.obra_id = o.id
    JOIN produtos p ON l.produto_id = p.id
    ORDER BY l.id DESC
    LIMIT 10
    ''')
    ultimos_lancamentos = cursor.fetchall()
    conn.close()

    if not ultimos_lancamentos:
        print("Nenhum lançamento para excluir.")
        return

    print("\n=== Últimos lançamentos registrados ===")
    for i, lanc in enumerate(ultimos_lancamentos, start=1):
        print(f"{i} - Obra: {lanc[1]} | Produto: {lanc[2]} | Data: {lanc[3]} | Total: {lanc[4]}")

    try:
        indice_str = input_func("\nEscolha o número do lançamento para excluir (0 para cancelar): ")
        if indice_str is None:
            return
        indice = int(indice_str)
        if indice == 0:
            return

        lanc_id = ultimos_lancamentos[indice - 1][0]

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM lancamentos WHERE id = ?", (lanc_id,))
        conn.commit()
        conn.close()

        print("Lançamento excluído com sucesso!")

    except (ValueError, IndexError):
        print("Opção inválida.")
        print("Opção inválida.")

def carregar_lancamentos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT l.id, o.nome as obra, p.nome as produto, l.familia, l.data, l.quantidade, l.preco_unitario, l.valor_total
    FROM lancamentos l
    JOIN obras o ON l.obra_id = o.id
    JOIN produtos p ON l.produto_id = p.id
    ORDER BY l.id
    ''')
    lancamentos = cursor.fetchall()
    conn.close()

    return [{"id": row[0], "obra": row[1], "produto": row[2], "familia": row[3], "data": row[4],
             "quantidade": float(row[5]), "preco_unitario": float(row[6]), "valor_total": float(row[7])} for row in lancamentos]

def editar_lancamento(input_func=None):
    input_func = input_func or input
    lancamentos = carregar_lancamentos()

    if not lancamentos:
        print("Nenhum lançamento registrado.")
        return

    # ====== AQUI COMEÇA A LÓGICA DOS ÚLTIMOS 10 ======
    ultimos_lancamentos = lancamentos[-10:]
    inicio_indice_real = len(lancamentos) - len(ultimos_lancamentos)
    # ====== AQUI TERMINA ======

    print("\n=== Últimos lançamentos registrados ===")
    for i, l in enumerate(ultimos_lancamentos, start=1):
        print(
            f"{i} - Obra: {l['obra']} | Produto: {l['produto']} | "
            f"Família: {l['familia']} | Data: {l['data']} | "
            f"Qtd: {l['quantidade']} | Preço: {l['preco_unitario']} | "
            f"Total: {l['valor_total']}"
        )

    try:
        indice_str = input_func("\nEscolha o número do lançamento (0 para cancelar): ")
        if indice_str is None:
            return
        indice = int(indice_str)
        if indice == 0:
            return

        # ====== CONVERSÃO DO ÍNDICE VISUAL PARA O ÍNDICE REAL ======
        indice_real = inicio_indice_real + (indice - 1)
        lancamento = lancamentos[indice_real]
        # ====== AQUI TERMINA ======

    except:
        print("Opção inválida.")
        return

    print("\nPressione ENTER (sem digitar nada) para manter o valor atual, ou digite o novo valor.")

    nova_data = input_func(f"Data [{lancamento['data']}]: ")
    if nova_data is None:
        return
    if nova_data.strip():
        lancamento["data"] = nova_data

    qtd_str = input_func(f"Quantidade [{lancamento['quantidade']}]: ").replace(",", ".")
    if qtd_str is None:
        return
    if qtd_str.strip():
        try:
            lancamento["quantidade"] = float(qtd_str)
        except:
            print("Quantidade inválida.")
            return

    preco_str = input_func(f"Preço unitário [{lancamento['preco_unitario']}]: ").replace(",", ".")
    if preco_str is None:
        return
    if preco_str.strip():
        try:
            lancamento["preco_unitario"] = float(preco_str)
        except:
            print("Preço inválido.")
            return

    lancamento["valor_total"] = (
        lancamento["quantidade"] * lancamento["preco_unitario"]
    )

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE lancamentos SET data = ?, quantidade = ?, preco_unitario = ?, valor_total = ? WHERE id = ?",
                   (lancamento["data"], lancamento["quantidade"], lancamento["preco_unitario"], lancamento["valor_total"], lancamento["id"]))
    conn.commit()
    conn.close()

    print("Lançamento editado com sucesso!")

