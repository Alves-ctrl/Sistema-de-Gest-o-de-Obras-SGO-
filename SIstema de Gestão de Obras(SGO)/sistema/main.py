"""
MAIN.PY - PONTO DE ENTRADA SIMPLIFICADO
========================================

Este arquivo inicializa e demonstra o uso do sistema com a nova estrutura.
"""

import os
import sys

# When executed as a script (python sistema/main.py) the package
# `sistema` may not be importable because Python's import path
# is set to the package folder. Ensure the project root is on
# sys.path so absolute imports like `sistema.xxx` work both when
# running as a module and when running this file directly.
ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from sistema.base_dados import inicializar_banco
from sistema.servicos import cadastros, lancamentos, relatorios
from sistema.modelos import FAMILIAS_PRODUTOS

def main():
    """Função principal."""
    # Inicializar banco de dados
    inicializar_banco()
    
    print("✓ Sistema de Gestão de Obras inicializado com sucesso!")
    print("✓ Use a GUI (gui.py) ou Web (app_web.py) para acessar o sistema.")
    
    # Exemplo de uso programático
    print("\n--- Exemplos de uso da API ---\n")
    
    # Criar uma obra
    print("1. Criando uma obra de exemplo...")
    cadastros.criar_obra("001", "Reforma Casa", "Rua A, 123")
    print("   ✓ Obra criada!")
    
    # Listar obras
    print("\n2. Listando obras...")
    obras = cadastros.listar_obras()
    for obra in obras:
        print(f"   - {obra['nome']} ({obra['local']})")
    
    # Criar um produto
    print("\n3. Criando um produto de exemplo...")
    codigo_prod = cadastros.criar_produto("Cimento Portland", "Infra+Supra")
    if codigo_prod > 0:
        print(f"   ✓ Produto criado com código {codigo_prod}!")
    
    # Listar produtos
    print("\n4. Listando produtos...")
    produtos = cadastros.listar_produtos()
    for produto in produtos[:5]:  # Mostrar apenas os primeiros 5
        print(f"   - {produto['nome']} ({produto['familia']})")
    
    print("\n" + "="*50)
    print("Sistema pronto para uso!")
    print("="*50)

if __name__ == "__main__":
    main()
