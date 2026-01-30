"""
UTILITARIOS
===========
Responsável por: Fornecer funções auxiliares compartilhadas pelo sistema.
Fornece: Validações, conversões, formatações e helpers gerais.

Organização: funções úteis que não se encaixam em nenhuma categoria específica
"""


def validar_numero(valor_str):
    """
    Valida e converte uma string para número float.
    
    Args:
        valor_str (str): String a validar
    
    Returns:
        float: Número convertido, ou None se inválido
    """
    try:
        return float(valor_str.replace(",", "."))
    except:
        return None


def validar_data(data_str):
    """
    Valida formato de data (DD/MM/YYYY).
    
    Args:
        data_str (str): String da data
    
    Returns:
        bool: True se válida, False caso contrário
    """
    try:
        parts = data_str.split('/')
        if len(parts) != 3:
            return False
        dia, mes, ano = int(parts[0]), int(parts[1]), int(parts[2])
        return 1 <= dia <= 31 and 1 <= mes <= 12 and ano >= 2000
    except:
        return False


def formatar_moeda(valor):
    """
    Formata um valor numérico como moeda.
    
    Args:
        valor (float): Valor a formatar
    
    Returns:
        str: Valor formatado (ex: R$ 1.234,56)
    """
    return f"R$ {valor:,.2f}".replace(",", "|").replace(".", ",").replace("|", ".")


def formatar_tabela(dados, colunas, largura_max=80):
    """
    Formata uma lista de dados em formato de tabela legível.
    
    Args:
        dados (list): Lista de dicionários
        colunas (list): Lista de nomes de colunas
        largura_max (int): Largura máxima da linha
    
    Returns:
        str: Tabela formatada
    """
    if not dados:
        return "Nenhum dado para exibir"
    
    # Calcular largura de cada coluna
    larguras = {}
    for col in colunas:
        larguras[col] = len(col)
        for linha in dados:
            larguras[col] = max(larguras[col], len(str(linha.get(col, ''))))
    
    # Montar cabeçalho
    separador = " | "
    cabecalho = separador.join(col.ljust(larguras[col]) for col in colunas)
    linha_separadora = "-" * len(cabecalho)
    
    # Montar linhas
    linhas = [cabecalho, linha_separadora]
    for linha in dados:
        linhas.append(
            separador.join(str(linha.get(col, '')).ljust(larguras[col]) for col in colunas)
        )
    
    return "\n".join(linhas)


def limpar_espacos(texto):
    """Remove espaços em branco desnecessários."""
    return texto.strip() if texto else None
