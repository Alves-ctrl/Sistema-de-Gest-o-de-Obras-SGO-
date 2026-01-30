import sys
sys.path.append(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)')

import tkinter as tk
from tkinter import messagebox
from sistema.servicos import relatorios, cadastros

root = tk.Tk()
root.withdraw()

try:
    lancamentos = relatorios.listar_lancamentos()
    print(f"✓ Lançamentos carregados: {len(lancamentos)}")
    
    familias_set = set(l['familia'] for l in lancamentos) if lancamentos else set()
    familias_list = sorted(list(familias_set))
    print(f"✓ Famílias extraídas: {familias_list}")
    
    produtos_list = cadastros.listar_produtos()
    print(f"✓ Produtos carregados: {len(produtos_list)}")
    
except Exception as e:
    print(f"✗ ERRO: {e}")
    import traceback
    traceback.print_exc()

root.destroy()
