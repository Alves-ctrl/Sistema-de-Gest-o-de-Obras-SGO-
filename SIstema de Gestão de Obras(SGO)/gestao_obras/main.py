
from gestao_obras.cadastros.cadastro_obras import (
    inicializar_arquivo,
    cadastrar_obra,
    listar_obras,
    editar_obra,
    apagar_obra,
    listar_obras_com_indice
)

from gestao_obras.cadastros.cadastro_produtos import (
    inicializar_arquivo_produtos,
    cadastrar_produto,
    listar_produtos_com_indice,
    editar_produto,
    excluir_produto
)

from gestao_obras.lancamentos.lancamentos_obras import (
    inicializar_arquivo_lancamentos,
    editar_lancamento,
    cadastrar_lancamento,
    listar_lancamentos,
    excluir_lancamento
)

from gestao_obras.relatorios.relatorios_obras import (
    relatorio_por_familia,
    relatorio_resumo,
    relatorio_produtos_agrupados,
    relatorio_detalhado,
    relatorio_mensal_por,
    relatorio_por_intervalo_datas,
    grafico_consumo_por_familia,
    exportar_para_excel
)

# Inicializar banco
inicializar_arquivo()
inicializar_arquivo_produtos()
inicializar_arquivo_lancamentos()

def main():
    from gui import GestaoObrasApp
    import tkinter as tk
    root = tk.Tk()
    app = GestaoObrasApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()