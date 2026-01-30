import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import os
import datetime
from gestao_obras.cadastros.cadastro_obras import listar_obras_com_indice
from gestao_obras.lancamentos.lancamentos_obras import carregar_lancamentos

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "gestao_obras.db")

def get_connection():
    return sqlite3.connect(DB_PATH)


def carregar_lancamentos_excel(filename):
    try:
        df = pd.read_excel(filename)
        return df.to_dict('records')
    except Exception as e:
        print(f"Erro ao carregar Excel: {e}")
        return []


def relatorio_resumo(input_func=None):
    input_func = input_func or input
    obras = listar_obras_com_indice()
    if not obras:
        print("Nenhuma obra cadastrada.")
        return

    print("\n=== Obras Cadastradas ===")
    for i, obra in enumerate(obras, start=1):
        print(f"{i} - {obra['nome']} | Local: {obra['local']}")

    try:
        indice_str = input_func("\nEscolha a obra (0 para cancelar): ")
        if indice_str is None:
            return
        indice = int(indice_str)
        if indice == 0:
            return
        obra_escolhida = obras[indice - 1]["nome"]
    except:
        print("Opção inválida.")
        return

    import_option_str = input_func("Importar dados de Excel? (s/n): ")
    if import_option_str is None:
        return
    import_option = import_option_str.lower() == 's'
    if import_option:
        filename = input_func("Nome do arquivo Excel: ")
        if filename is None:
            return
        lancamentos = carregar_lancamentos_excel(filename)
    else:
        lancamentos = carregar_lancamentos()

    total_obra = 0
    qtd_lancamentos = 0

    for l in lancamentos:
        if l["obra"] == obra_escolhida:
            total_obra += l["valor_total"]
            qtd_lancamentos += 1

    print("\n=== Relatório da Obra ===")
    print(f"Obra: {obra_escolhida}")
    print(f"Lançamentos registrados: {qtd_lancamentos}")
    print(f"Valor total gasto: R$ {total_obra:.2f}")

    # Exportar para Excel
    export_option_str = input_func("Exportar relatório para Excel? (s/n): ")
    if export_option_str is None:
        return
    export_option = export_option_str.lower() == 's'
    if export_option:
        filename = input_func("Nome do arquivo Excel (ex: relatorio.xlsx): ")
        if filename is None:
            return
        data = [{'Obra': obra_escolhida, 'Lancamentos': qtd_lancamentos, 'Valor Total': total_obra}]
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        print(f"Relatório exportado para {filename}")

def relatorio_produtos_agrupados():
    obras = listar_obras_com_indice()
    if not obras:
        print("Nenhuma obra cadastrada.")
        return

    print("\n=== Obras Cadastradas ===")
    for i, obra in enumerate(obras, start=1):
        print(f"{i} - {obra['nome']} | Local: {obra['local']}")

    try:
        indice = int(input("\nEscolha a obra (0 para cancelar): "))
        if indice == 0:
            return
        nome_obra = obras[indice - 1]["nome"]
    except:
        print("Opção inválida.")
        return

    import_option = input("Importar dados de Excel? (s/n): ").lower() == 's'
    if import_option:
        filename = input("Nome do arquivo Excel: ")
        lancamentos = carregar_lancamentos_excel(filename)
    else:
        lancamentos = carregar_lancamentos()

    # Dicionário para agrupar produtos
    agrupados = {}

    for l in lancamentos:
        if l["obra"] != nome_obra:
            continue

        chave = (l["produto"], l["familia"])

        if chave not in agrupados:
            agrupados[chave] = {
                "produto": l["produto"],
                "familia": l["familia"],
                "quantidade_total": 0,
                "valor_total": 0
            }

        agrupados[chave]["quantidade_total"] += l["quantidade"]
        agrupados[chave]["valor_total"] += l["valor_total"]

    if not agrupados:
        print("\nNenhum lançamento encontrado para esta obra.")
        return

    print("\n=== Relatório de Produtos da Obra ===")
    print(f"Obra: {nome_obra}")
    print("-" * 40)

    total_geral = 0

    for dados in agrupados.values():
        preco_medio = (
            dados["valor_total"] / dados["quantidade_total"]
            if dados["quantidade_total"] > 0 else 0
        )

        print(f"Produto: {dados['produto']}")
        print(f"Família: {dados['familia']}")
        print(f"Quantidade total: {dados['quantidade_total']}")
        print(f"Valor total: R$ {dados['valor_total']:.2f}")
        print(f"Preço médio: R$ {preco_medio:.2f}")
        print("-" * 40)

        total_geral += dados["valor_total"]

    print(f"\nTOTAL GERAL DA OBRA: R$ {total_geral:.2f}")

    # Exportar para Excel
    export_option = input("Exportar relatório para Excel? (s/n): ").lower() == 's'
    if export_option:
        filename = input("Nome do arquivo Excel (ex: relatorio.xlsx): ")
        data = []
        for dados in agrupados.values():
            preco_medio = (
                dados["valor_total"] / dados["quantidade_total"]
                if dados["quantidade_total"] > 0 else 0
            )
            data.append({
                'Produto': dados['produto'],
                'Familia': dados['familia'],
                'Quantidade Total': dados['quantidade_total'],
                'Valor Total': dados['valor_total'],
                'Preco Medio': preco_medio
            })
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        print(f"Relatório exportado para {filename}")

def relatorio_detalhado(input_func=None):
    input_func = input_func or input
    obras = listar_obras_com_indice()
    if not obras:
        print("Nenhuma obra cadastrada.")
        return

    print("\n=== Obras Cadastradas ===")
    for i, obra in enumerate(obras, start=1):
        print(f"{i} - {obra['nome']} | Local: {obra['local']}")

    try:
        indice_str = input_func("\nEscolha a obra (0 para cancelar): ")
        if indice_str is None:
            return
        indice = int(indice_str)
        if indice == 0:
            return
        obra_escolhida = obras[indice - 1]["nome"]
    except:
        print("Opção inválida.")
        return

    import_option_str = input_func("Importar dados de Excel? (s/n): ")
    if import_option_str is None:
        return
    import_option = import_option_str.lower() == 's'
    if import_option:
        filename = input_func("Nome do arquivo Excel: ")
        if filename is None:
            return
        lancamentos = carregar_lancamentos_excel(filename)
    else:
        lancamentos = carregar_lancamentos()

    produtos = {}

    for l in lancamentos:
        if l["obra"] != obra_escolhida:
            continue

        chave = (l["produto"], l["familia"])

        if chave not in produtos:
            produtos[chave] = {
                "quantidade": 0,
                "valor_total": 0
            }

        produtos[chave]["quantidade"] += l["quantidade"]
        produtos[chave]["valor_total"] += l["valor_total"]

    if not produtos:
        print("Nenhum lançamento para esta obra.")
        return

    print(f"\n=== Relatório Detalhado da Obra: {obra_escolhida} ===")
    print("-" * 70)

    total_geral = 0

    for (produto, familia), dados in produtos.items():
        qtd = dados["quantidade"]
        total = dados["valor_total"]
        preco_medio = total / qtd if qtd > 0 else 0

        total_geral += total

        print(
            f"Produto: {produto} | Família: {familia} | "
            f"Qtd: {qtd:.2f} | Preço médio: R$ {preco_medio:.2f} | "
            f"Total: R$ {total:.2f}"
        )

    print("-" * 70)
    print(f"TOTAL GERAL DA OBRA: R$ {total_geral:.2f}")

    # Exportar para Excel
    export_option_str = input_func("Exportar relatório para Excel? (s/n): ")
    if export_option_str is None:
        return
    export_option = export_option_str.lower() == 's'
    if export_option:
        filename = input_func("Nome do arquivo Excel (ex: relatorio.xlsx): ")
        if filename is None:
            return
        data = []
        for (produto, familia), dados in produtos.items():
            qtd = dados["quantidade"]
            total = dados["valor_total"]
            preco_medio = total / qtd if qtd > 0 else 0
            data.append({
                'Produto': produto,
                'Familia': familia,
                'Quantidade': qtd,
                'Preco Medio': preco_medio,
                'Total': total
            })
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        print(f"Relatório exportado para {filename}")

def relatorio_por_familia(input_func=None):
    input_func = input_func or input
    obras = listar_obras_com_indice()
    if not obras:
        print("Nenhuma obra cadastrada.")
        return

    print("\n=== Obras Cadastradas ===")
    for i, obra in enumerate(obras, start=1):
        print(f"{i} - {obra['nome']} | Local: {obra['local']}")

    try:
        indice_str = input_func("\nEscolha a obra (0 para cancelar): ")
        if indice_str is None:
            return
        indice = int(indice_str)
        if indice == 0:
            return
        obra_escolhida = obras[indice - 1]["nome"]
    except:
        print("Opção inválida.")
        return

    import_option_str = input_func("Importar dados de Excel? (s/n): ")
    if import_option_str is None:
        return
    import_option = import_option_str.lower() == 's'
    if import_option:
        filename = input_func("Nome do arquivo Excel: ")
        if filename is None:
            return
        lancamentos = carregar_lancamentos_excel(filename)
    else:
        lancamentos = carregar_lancamentos()

    familias = {}

    for l in lancamentos:
        if l["obra"] != obra_escolhida:
            continue

        familia = l["familia"]

        if familia not in familias:
            familias[familia] = {
                "quantidade": 0,
                "valor_total": 0
            }

        familias[familia]["quantidade"] += l["quantidade"]
        familias[familia]["valor_total"] += l["valor_total"]

    if not familias:
        print("Nenhum lançamento encontrado para esta obra.")
        return

    total_obra = sum(dados["valor_total"] for dados in familias.values())

    print(f"\n=== Resumo por Família da Obra: {obra_escolhida} ===")
    print("-" * 70)

    for familia, dados in familias.items():
        qtd = dados["quantidade"]
        total = dados["valor_total"]
        percentual = (total / total_obra) * 100 if total_obra > 0 else 0

        print(
            f"Família: {familia:<20} | "
            f"Qtd Total: {qtd:>8.2f} | "
            f"Total: R$ {total:>10.2f} | "
            f"{percentual:>6.2f}%"
        )

    print("-" * 70)
    print(f"TOTAL DA OBRA: R$ {total_obra:.2f}")

    # Exportar para Excel
    export_option_str = input_func("Exportar relatório para Excel? (s/n): ")
    if export_option_str is None:
        return
    export_option = export_option_str.lower() == 's'
    if export_option:
        filename = input_func("Nome do arquivo Excel (ex: relatorio.xlsx): ")
        if filename is None:
            return
        data = []
        for familia, dados in familias.items():
            qtd = dados["quantidade"]
            total = dados["valor_total"]
            percentual = (total / total_obra) * 100 if total_obra > 0 else 0
            data.append({
                'Familia': familia,
                'Qtd Total': qtd,
                'Total': total,
                'Percentual': percentual
            })
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        print(f"Relatório exportado para {filename}")

def relatorio_mensal_por():
    obras = listar_obras_com_indice()
    if not obras:
        print("Nenhuma obra cadastrada.")
        print()
        return

    print("\n=== Obras Cadastradas ===")
    for i, obra in enumerate(obras, start=1):
        print(f"{i} - {obra['nome']} | Local: {obra['local']}")

    try:
        indice = int(input("\nEscolha a obra (0 para cancelar): "))
        if indice == 0:
            print()
            return
        obra_escolhida = obras[indice - 1]["nome"]
    except:
        print("Opção inválida.")
        print()
        return

    # ✅ ENTRADA ÚNICA DO PERÍODO
    periodo = input("Informe o período (MM/AAAA): ").strip()

    try:
        mes, ano = periodo.split("/")
        mes = mes.zfill(2)

        if len(mes) != 2 or len(ano) != 4:
            raise ValueError
    except:
        print("Período inválido. Use o formato MM/AAAA.")
        print()
        return

    import_option = input("Importar dados de Excel? (s/n): ").lower() == 's'
    if import_option:
        filename = input("Nome do arquivo Excel: ")
        lancamentos = carregar_lancamentos_excel(filename)
    else:
        lancamentos = carregar_lancamentos()

    resumo = {}
    total_mes = 0

    for l in lancamentos:
        if l["obra"] != obra_escolhida:
            continue

        try:
            _, mes_lanc, ano_lanc = l["data"].split("/")
        except:
            continue

        if mes_lanc != mes or ano_lanc != ano:
            continue

        chave = (l["produto"], l["familia"])

        if chave not in resumo:
            resumo[chave] = {
                "quantidade": 0,
                "total": 0
            }

        resumo[chave]["quantidade"] += l["quantidade"]
        resumo[chave]["total"] += l["valor_total"]
        total_mes += l["valor_total"]

    if not resumo:
        print("\nNenhum lançamento encontrado para este período.")
        print()
        return

    print(f"\n=== Relatório Mensal — Obra: {obra_escolhida} ===")
    print(f"Período: {mes}/{ano}")
    print("-" * 60)

    for (produto, familia), dados in resumo.items():
        print(f"Produto: {produto} | Família: {familia}")
        print(f"Qtd total: {dados['quantidade']:.2f}")
        print(f"Total gasto: R$ {dados['total']:.2f}\n")

    print("-" * 60)
    print(f"TOTAL DO MÊS: R$ {total_mes:.2f}")
    print()

    # Exportar para Excel
    export_option = input("Exportar relatório para Excel? (s/n): ").lower() == 's'
    if export_option:
        filename = input("Nome do arquivo Excel (ex: relatorio.xlsx): ")
        data = []
        for (produto, familia), dados in resumo.items():
            data.append({
                'Produto': produto,
                'Familia': familia,
                'Qtd Total': dados['quantidade'],
                'Total Gasto': dados['total']
            })
        # Add total
        data.append({'Produto': 'TOTAL', 'Familia': '', 'Qtd Total': '', 'Total Gasto': total_mes})
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        print(f"Relatório exportado para {filename}")

def relatorio_por_intervalo_datas():
    obras = listar_obras_com_indice()
    if not obras:
        print("Nenhuma obra cadastrada.")
        print()
        return

    print("\n=== Obras Cadastradas ===")
    for i, obra in enumerate(obras, start=1):
        print(f"{i} - {obra['nome']} | Local: {obra['local']}")

    try:
        indice = int(input("\nEscolha a obra (0 para cancelar): "))
        if indice == 0:
            print()
            return
        obra_escolhida = obras[indice - 1]["nome"]
    except:
        print("Opção inválida.")
        print()
        return

    # 🔹 NOVA ENTRADA DE DATAS (SEPARADAS)
    data_inicio_str = input("Digite a data inicial (DD/MM/AAAA): ").strip()
    data_fim_str = input("Digite a data final (DD/MM/AAAA): ").strip()

    try:
        data_inicio = datetime.strptime(data_inicio_str, "%d/%m/%Y")
        data_fim = datetime.strptime(data_fim_str, "%d/%m/%Y")
    except:
        print("Data inválida. Use o formato DD/MM/AAAA.")
        print()
        return

    if data_inicio > data_fim:
        print("A data inicial não pode ser maior que a data final.")
        print()
        return

    import_option = input("Importar dados de Excel? (s/n): ").lower() == 's'
    if import_option:
        filename = input("Nome do arquivo Excel: ")
        lancamentos = carregar_lancamentos_excel(filename)
    else:
        lancamentos = carregar_lancamentos()

    resumo = {}
    total_periodo = 0

    for l in lancamentos:
        if l["obra"] != obra_escolhida:
            continue

        try:
            data_lanc = datetime.strptime(l["data"], "%d/%m/%Y")
        except:
            continue

        if not (data_inicio <= data_lanc <= data_fim):
            continue

        chave = (l["produto"], l["familia"])

        if chave not in resumo:
            resumo[chave] = {
                "quantidade": 0,
                "total": 0
            }

        resumo[chave]["quantidade"] += l["quantidade"]
        resumo[chave]["total"] += l["valor_total"]
        total_periodo += l["valor_total"]

    if not resumo:
        print("\nNenhum lançamento encontrado para este período.")
        print()
        return

    print(f"\n=== Relatório por Intervalo de Datas — Obra: {obra_escolhida} ===")
    print(f"Período: {data_inicio.strftime('%d/%m/%Y')} a {data_fim.strftime('%d/%m/%Y')}")
    print("-" * 70)

    for (produto, familia), dados in resumo.items():
        print(f"Produto: {produto} | Família: {familia}")
        print(f"Qtd total: {dados['quantidade']:.2f}")
        print(f"Total gasto: R$ {dados['total']:.2f}\n")

    print("-" * 70)
    print(f"TOTAL DO PERÍODO: R$ {total_periodo:.2f}")
    print()

    # Exportar para Excel
    export_option = input("Exportar relatório para Excel? (s/n): ").lower() == 's'
    if export_option:
        filename = input("Nome do arquivo Excel (ex: relatorio.xlsx): ")
        data = []
        for (produto, familia), dados in resumo.items():
            data.append({
                'Produto': produto,
                'Familia': familia,
                'Qtd Total': dados['quantidade'],
                'Total Gasto': dados['total']
            })
        # Add total
        data.append({'Produto': 'TOTAL', 'Familia': '', 'Qtd Total': '', 'Total Gasto': total_periodo})
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        print(f"Relatório exportado para {filename}")

def grafico_consumo_por_familia():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT p.familia, SUM(l.quantidade) as total_qtd
    FROM lancamentos l
    JOIN produtos p ON l.produto_id = p.id
    GROUP BY p.familia
    ''')
    dados = cursor.fetchall()
    conn.close()

    if not dados:
        print("Nenhum dado para gráfico.")
        return

    familias = [row[0] for row in dados]
    quantidades = [row[1] for row in dados]

    plt.figure(figsize=(10, 6))
    plt.bar(familias, quantidades)
    plt.title("Consumo por Família de Produto")
    plt.xlabel("Família")
    plt.ylabel("Quantidade Total")
    plt.xticks(rotation=45)
    plt.show()

def exportar_para_excel():
    lancamentos = carregar_lancamentos()
    if not lancamentos:
        print("Nenhum lançamento para exportar.")
        return

    df = pd.DataFrame(lancamentos)
    filename = input("Nome do arquivo Excel (ex: lancamentos.xlsx): ")
    df.to_excel(filename, index=False)
    print(f"Lançamentos exportados para {filename}")

