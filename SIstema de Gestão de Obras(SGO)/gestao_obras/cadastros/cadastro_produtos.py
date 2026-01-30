import sqlite3
# escrever no arquivo CSV
import os
#verificar se o arquivo existe
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "gestao_obras.db")

def get_connection():
    return sqlite3.connect(DB_PATH)


FAMILIAS = [
    "Infra+Supra",
    "Hidraulica",
    "Telhado",
    "Elétrica",
    "Piso",
    "Pintura",
    "Portas+Vidros",
    "Marmoraria",
    "Ferramentas",
    "Impermeabilização",
    "Gesso",
    "Mão de Obra",
    "Locação",
    "Outros"
]

def gerar_codigo_produto():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(codigo) FROM produtos")
    max_codigo = cursor.fetchone()[0]
    conn.close()
    return (max_codigo or 0) + 1

def inicializar_arquivo_produtos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo INTEGER UNIQUE NOT NULL,
        nome TEXT NOT NULL,
        familia TEXT NOT NULL
    )
    ''')
    conn.commit()
    conn.close()

def cadastrar_produto(input_func=None, print_func=None):
    input_func = input_func or input
    print_func = print_func or print
    codigo = gerar_codigo_produto()

    nome = input_func("Digite o nome do produto: ")
    if nome is None:
        return
    nome = nome.strip()
    if not nome:
        print_func("Nome é obrigatório.")
        return

    # Verificar se o produto já existe
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM produtos WHERE nome = ?", (nome,))
    if cursor.fetchone():
        conn.close()
        print_func(f"Erro: Produto '{nome}' já cadastrado. Cadastro cancelado.")
        return

    print_func("\nSelecione a família do produto:")
    for i, familia in enumerate(FAMILIAS, start=1):
        print_func(f"{i} - {familia}")

    escolha = input_func("Digite o número da família: ")
    if escolha is None:
        return

    try:
        familia = FAMILIAS[int(escolha) - 1]
    except (ValueError, IndexError):
        print_func("Família inválida.")
        return

    cursor.execute("INSERT INTO produtos (codigo, nome, familia) VALUES (?, ?, ?)", (codigo, nome, familia))
    conn.commit()
    conn.close()

    print_func(f"Produto cadastrado com sucesso! Código gerado: {codigo}")

def listar_produtos_com_indice():
    produtos = ler_todos_os_produtos()
    if not produtos:
        print("Nenhum produto cadastrado.")
        return []

    print("\nProdutos cadastrados:")
    for i, produto in enumerate(produtos, start=1):
        print(f"{i} - Nome: {produto['nome']} | Família: {produto['familia']}")

    return produtos

def editar_produto():
    produtos = listar_produtos_com_indice()
    if not produtos:
        return

    opcao = input("\nDigite o número do produto para editar (ou 0 para cancelar): ")

    if opcao == "0":
        print("Operação cancelada.")
        return

    indice = int(opcao) - 1

    if indice < 0 or indice >= len(produtos):
        print("Opção inválida.")
        return

    produto = produtos[indice]

    novo_nome = input(f"Novo nome ({produto['nome']}): ").strip()
    nova_familia = input(f"Nova família ({produto['familia']}): ").strip()

    conn = get_connection()
    cursor = conn.cursor()
    if novo_nome:
        cursor.execute("UPDATE produtos SET nome = ? WHERE id = ?", (novo_nome, produto['id']))
    if nova_familia:
        cursor.execute("UPDATE produtos SET familia = ? WHERE id = ?", (nova_familia, produto['id']))
    conn.commit()
    conn.close()

    print("Produto editado com sucesso!")

def excluir_produto():
    produtos = listar_produtos_com_indice()
    if not produtos:
        return

    opcao = input("\nDigite o número do produto para excluir (ou 0 para cancelar): ")

    if opcao == "0":
        print("Operação cancelada.")
        return

    indice = int(opcao) - 1

    if indice < 0 or indice >= len(produtos):
        print("Opção inválida.")
        return

    produto = produtos[indice]
    confirmacao = input(f"Tem certeza que deseja excluir '{produto['nome']}'? (s/n): ")

    if confirmacao.lower() != "s":
        print("Exclusão cancelada.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM produtos WHERE id = ?", (produto['id'],))
    conn.commit()
    conn.close()

    print("Produto excluído com sucesso!")

def ler_todos_os_produtos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, codigo, nome, familia FROM produtos")
    produtos = cursor.fetchall()
    conn.close()

    return [{"id": row[0], "codigo": row[1], "nome": row[2], "familia": row[3]} for row in produtos]

def buscar_produto_por_nome_e_familia(nome_produto, familia):
    produtos = ler_todos_os_produtos()

    nome_produto = nome_produto.lower().strip()
    familia = familia.lower().strip()

    for produto in produtos:
        if (
            produto["nome"].lower() == nome_produto and
            produto["familia"].lower() == familia
        ):
            return produto

    return None

def buscar_produtos_por_nome(nome_produto):
    produtos = ler_todos_os_produtos()
    nome_produto = nome_produto.lower().strip()
    return [p for p in produtos if p["nome"].lower() == nome_produto]

def escolher_familia():
    print("\nFamílias disponíveis:")
    for i, familia in enumerate(FAMILIAS, start=1):
        print(f"{i} - {familia}")

    try:
        opcao = int(input("Escolha o número da família (0 para cancelar): "))
        if opcao == 0:
            return None
        return FAMILIAS[opcao - 1]
    except:
        print("Família inválida.")
        return None

