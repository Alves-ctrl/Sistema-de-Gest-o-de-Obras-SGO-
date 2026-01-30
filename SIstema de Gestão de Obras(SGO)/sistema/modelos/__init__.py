"""
MODELOS
=======
Responsável por: Definir constantes e estruturas de dados para o sistema.
Fornece: Listas de famílias de produtos, configurações globais.

Este módulo centraliza todas as constantes e definições usadas em todo o sistema.
"""

# Famílias de produtos disponíveis no sistema
FAMILIAS_PRODUTOS = [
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


class Obra:
    """Modelo de dados para uma Obra."""
    def __init__(self, id=None, codigo=None, nome=None, local=None):
        self.id = id
        self.codigo = codigo
        self.nome = nome
        self.local = local
    
    def para_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'local': self.local
        }


class Produto:
    """Modelo de dados para um Produto."""
    def __init__(self, id=None, codigo=None, nome=None, familia=None):
        self.id = id
        self.codigo = codigo
        self.nome = nome
        self.familia = familia
    
    def para_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'familia': self.familia
        }


class Lancamento:
    """Modelo de dados para um Lançamento."""
    def __init__(self, id=None, obra_id=None, produto_id=None, familia=None, 
                 data=None, quantidade=None, preco_unitario=None, valor_total=None):
        self.id = id
        self.obra_id = obra_id
        self.produto_id = produto_id
        self.familia = familia
        self.data = data
        self.quantidade = quantidade
        self.preco_unitario = preco_unitario
        self.valor_total = valor_total
    
    def para_dict(self):
        return {
            'id': self.id,
            'obra_id': self.obra_id,
            'produto_id': self.produto_id,
            'familia': self.familia,
            'data': self.data,
            'quantidade': self.quantidade,
            'preco_unitario': self.preco_unitario,
            'valor_total': self.valor_total
        }
