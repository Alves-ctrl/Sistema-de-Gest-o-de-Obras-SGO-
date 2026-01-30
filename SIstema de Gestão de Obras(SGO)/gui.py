import tkinter as tk
from tkinter import messagebox, ttk
import sys
from io import StringIO
import threading

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        widget.bind("<Enter>", self.show_tooltip)
        widget.bind("<Leave>", self.hide_tooltip)

    def show_tooltip(self, event):
        if self.tooltip:
            return
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        label = tk.Label(self.tooltip, text=self.text, background="yellow", relief="solid", borderwidth=1)
        label.pack()

    def hide_tooltip(self, event):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

class GestaoObrasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestão de Obras")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        self.root.configure(bg='#f0f0f0')

        # Menu superior
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)

        file_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Arquivo", menu=file_menu)
        file_menu.add_command(label="Sair", command=self.confirmar_saida, accelerator="Ctrl+Q")

        help_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Ajuda", menu=help_menu)
        help_menu.add_command(label="Sobre", command=self.show_about)

        # Atalhos de teclado
        self.root.bind('<Control-q>', lambda e: self.confirmar_saida())

        # Aplicar tema ttk
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TButton', font=('Arial', 10), padding=5)
        style.configure('TLabel', font=('Arial', 10), background='#f0f0f0')
        style.configure('TFrame', background='#f0f0f0')

        # Notebook para abas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Aba Cadastros
        self.tab_cadastros = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_cadastros, text='Cadastros')
        self.create_cadastros_tab()

        # Aba Lançamentos
        self.tab_lancamentos = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_lancamentos, text='Lançamentos')
        self.create_lancamentos_tab()

        # Aba Relatórios
        self.tab_relatorios = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_relatorios, text='Relatórios')
        self.create_relatorios_tab()

        # Área de texto para resultados (comum a todas as abas)
        self.text_frame = ttk.Frame(self.root)
        self.text_frame.pack(fill='both', expand=True, padx=10, pady=(0,10))

        ttk.Label(self.text_frame, text="Resultados:", font=('Arial', 12, 'bold')).pack(anchor='w')
        self.text_area = tk.Text(self.text_frame, height=15, wrap='word', bg='white', fg='black', font=('Courier', 10))
        self.text_area.pack(fill='both', expand=True)

        # Scrollbar para text_area
        scrollbar = ttk.Scrollbar(self.text_area, command=self.text_area.yview)
        self.text_area.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')

        # Botão Sair
        self.btn_sair = ttk.Button(self.root, text="Sair", command=self.confirmar_saida)
        self.btn_sair.pack(pady=5)

    def confirmar_saida(self):
        if messagebox.askyesno("Confirmação", "Tem certeza que deseja sair?"):
            self.root.quit()

    def show_about(self):
        messagebox.showinfo("Sobre", "Sistema de Gestão de Obras\nVersão 1.0\nDesenvolvido com Tkinter e SQLite")

    def add_hover_effect(self, button):
        def on_enter(e):
            button.config(style='Hover.TButton')
        def on_leave(e):
            button.config(style='TButton')
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

        # Configurar estilo hover
        style = ttk.Style()
        style.configure('Hover.TButton', background='#cce7ff', foreground='black')

    def listar_itens(self, tipo):
        # Limpar Treeview
        for item in self.tree_itens.get_children():
            self.tree_itens.delete(item)

        if tipo == 'obras':
            from gestao_obras.cadastros.cadastro_obras import listar_obras_com_indice
            itens = listar_obras_com_indice()
            self.tree_itens.heading('Família/Local', text='Local')
            for item in itens:
                self.tree_itens.insert('', 'end', values=(item['id'], item['codigo'], item['nome'], item['local']))
        elif tipo == 'produtos':
            from gestao_obras.cadastros.cadastro_produtos import listar_produtos_com_indice
            itens = listar_produtos_com_indice()
            self.tree_itens.heading('Família/Local', text='Família')
            for item in itens:
                self.tree_itens.insert('', 'end', values=(item['id'], item['codigo'], item['nome'], item['familia']))

    def create_cadastros_tab(self):
        ttk.Label(self.tab_cadastros, text="Gerenciar Cadastros", font=('Arial', 14, 'bold')).pack(pady=10)

        # Frame para botões
        btn_frame = ttk.Frame(self.tab_cadastros)
        btn_frame.pack(side='top', fill='x', pady=5)

        btn1 = ttk.Button(btn_frame, text="Cadastrar Obra", command=self.cadastrar_obra)
        btn1.grid(row=0, column=0, padx=5, pady=5)
        self.add_hover_effect(btn1)
        ToolTip(btn1, "Adicionar uma nova obra ao sistema")

        btn2 = ttk.Button(btn_frame, text="Listar Obras", command=lambda: self.listar_itens('obras'))
        btn2.grid(row=0, column=1, padx=5, pady=5)
        self.add_hover_effect(btn2)
        ToolTip(btn2, "Exibir lista de todas as obras cadastradas")

        btn3 = ttk.Button(btn_frame, text="Cadastrar Produto", command=self.cadastrar_produto)
        btn3.grid(row=1, column=0, padx=5, pady=5)
        self.add_hover_effect(btn3)
        ToolTip(btn3, "Adicionar um novo produto ao sistema")

        btn4 = ttk.Button(btn_frame, text="Listar Produtos", command=lambda: self.listar_itens('produtos'))
        btn4.grid(row=1, column=1, padx=5, pady=5)
        self.add_hover_effect(btn4)
        ToolTip(btn4, "Exibir lista de todos os produtos cadastrados")

        # Treeview para listar itens (obras ou produtos)
        self.tree_itens = ttk.Treeview(self.tab_cadastros, columns=('ID', 'Código', 'Nome', 'Família/Local'), show='headings')
        self.tree_itens.heading('ID', text='ID')
        self.tree_itens.heading('Código', text='Código')
        self.tree_itens.heading('Nome', text='Nome')
        self.tree_itens.heading('Família/Local', text='Família/Local')
        self.tree_itens.pack(fill='both', expand=True, pady=10)

        # Scrollbar para Treeview
        scrollbar = ttk.Scrollbar(self.tree_itens, orient='vertical', command=self.tree_itens.yview)
        self.tree_itens.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')

    def create_lancamentos_tab(self):
        ttk.Label(self.tab_lancamentos, text="Gerenciar Lançamentos", font=('Arial', 14, 'bold')).pack(pady=10)
        btn1 = ttk.Button(self.tab_lancamentos, text="Cadastrar Lançamento", command=self.cadastrar_lancamento)
        btn1.pack(pady=5)
        self.add_hover_effect(btn1)
        ToolTip(btn1, "Registrar um novo lançamento para uma obra")
        btn2 = ttk.Button(self.tab_lancamentos, text="Listar Lançamentos", command=self.listar_lancamentos)
        btn2.pack(pady=5)
        self.add_hover_effect(btn2)
        ToolTip(btn2, "Exibir lista de lançamentos registrados")
        btn3 = ttk.Button(self.tab_lancamentos, text="Editar Lançamento", command=self.editar_lancamento)
        btn3.pack(pady=5)
        self.add_hover_effect(btn3)
        ToolTip(btn3, "Modificar um lançamento existente")
        btn4 = ttk.Button(self.tab_lancamentos, text="Excluir Lançamento", command=self.excluir_lancamento)
        btn4.pack(pady=5)
        self.add_hover_effect(btn4)
        ToolTip(btn4, "Remover um lançamento do sistema")

    def create_relatorios_tab(self):
        ttk.Label(self.tab_relatorios, text="Gerar Relatórios", font=('Arial', 14, 'bold')).pack(pady=10)
        btn1 = ttk.Button(self.tab_relatorios, text="Relatório Resumo", command=self.relatorio_resumo)
        btn1.pack(pady=5)
        self.add_hover_effect(btn1)
        ToolTip(btn1, "Gerar relatório financeiro resumido de uma obra")
        btn2 = ttk.Button(self.tab_relatorios, text="Relatório Detalhado", command=self.relatorio_detalhado)
        btn2.pack(pady=5)
        self.add_hover_effect(btn2)
        ToolTip(btn2, "Gerar relatório detalhado de produtos por obra")
        btn3 = ttk.Button(self.tab_relatorios, text="Relatório por Família", command=self.relatorio_familia)
        btn3.pack(pady=5)
        self.add_hover_effect(btn3)
        ToolTip(btn3, "Gerar relatório agrupado por família de produtos")
        btn4 = ttk.Button(self.tab_relatorios, text="Gráfico Consumo por Família", command=self.grafico_familia)
        btn4.pack(pady=5)
        self.add_hover_effect(btn4)
        ToolTip(btn4, "Exibir gráfico de consumo por família")
        btn5 = ttk.Button(self.tab_relatorios, text="Exportar para Excel", command=self.exportar_excel)
        btn5.pack(pady=5)
        self.add_hover_effect(btn5)
        ToolTip(btn5, "Exportar lançamentos para arquivo Excel")

    def run_function(self, func, *args, **kwargs):
        # Usar thread para não travar a GUI
        def task():
            old_stdout = sys.stdout
            sys.stdout = captured_output = StringIO()
            try:
                result = func(*args, **kwargs)
                output = captured_output.getvalue()
                if output:
                    self.text_area.insert(tk.END, output + "\n")
                    self.text_area.see(tk.END)
                return result
            finally:
                sys.stdout = old_stdout

        thread = threading.Thread(target=task)
        thread.start()

    def get_input_gui(self, prompt):
        # Janela simples para input usando ttk
        input_window = tk.Toplevel(self.root)
        input_window.title("Entrada")
        input_window.geometry("350x120")
        input_window.transient(self.root)
        input_window.grab_set()

        ttk.Label(input_window, text=prompt).pack(pady=5)
        entry = ttk.Entry(input_window, width=40)
        entry.pack(pady=5)
        entry.focus()
        entry.bind('<Return>', lambda e: submit())

        result = [None]

        def submit():
            value = entry.get().strip()
            result[0] = value
            input_window.destroy()

        def cancel():
            result[0] = None
            input_window.destroy()

        frame_btn = ttk.Frame(input_window)
        frame_btn.pack(pady=5)
        ttk.Button(frame_btn, text="OK", command=submit).grid(row=0, column=0, padx=5)
        ttk.Button(frame_btn, text="Cancelar", command=cancel).grid(row=0, column=1, padx=5)

        self.root.wait_window(input_window)
        return result[0]


    # ... existing code ...

    def grafico_familia(self):
        from gestao_obras.relatorios.relatorios_obras import grafico_consumo_por_familia
        grafico_consumo_por_familia()

    # Funções de cadastros
    def cadastrar_obra(self):
        from gestao_obras.cadastros.cadastro_obras import cadastrar_obra
        self.run_function(cadastrar_obra, input_func=self.get_input_gui)

    def cadastrar_produto(self):
        from gestao_obras.cadastros.cadastro_produtos import cadastrar_produto
        self.run_function(cadastrar_produto, input_func=self.get_input_gui)

    def listar_produtos(self):
        # Agora usa listar_itens
        pass

    # Funções de lançamentos
    def cadastrar_lancamento(self):
        from gestao_obras.lancamentos.lancamentos_obras import cadastrar_lancamento
        self.run_function(cadastrar_lancamento, input_func=self.get_input_gui)
        messagebox.showinfo("Sucesso", "Verifique a área de texto.")

    def listar_lancamentos(self):
        from gestao_obras.lancamentos.lancamentos_obras import listar_lancamentos
        self.run_function(listar_lancamentos)

    def editar_lancamento(self):
        from gestao_obras.lancamentos.lancamentos_obras import editar_lancamento
        self.run_function(editar_lancamento, input_func=self.get_input_gui)
        messagebox.showinfo("Sucesso", "Verifique a área de texto.")

    def excluir_lancamento(self):
        from gestao_obras.lancamentos.lancamentos_obras import excluir_lancamento
        self.run_function(excluir_lancamento, input_func=self.get_input_gui)
        messagebox.showinfo("Sucesso", "Verifique a área de texto.")

    # Funções de relatórios
    def relatorio_resumo(self):
        from gestao_obras.relatorios.relatorios_obras import relatorio_resumo
        self.run_function(relatorio_resumo, input_func=self.get_input_gui)

    def relatorio_detalhado(self):
        from gestao_obras.relatorios.relatorios_obras import relatorio_detalhado
        self.run_function(relatorio_detalhado, input_func=self.get_input_gui)

    def relatorio_familia(self):
        from gestao_obras.relatorios.relatorios_obras import relatorio_por_familia
        self.run_function(relatorio_por_familia, input_func=self.get_input_gui)

    def grafico_familia(self):
        from gestao_obras.relatorios.relatorios_obras import grafico_consumo_por_familia
        grafico_consumo_por_familia()

    def exportar_excel(self):
        from gestao_obras.relatorios.relatorios_obras import exportar_para_excel
        exportar_para_excel()
        messagebox.showinfo("Sucesso", "Exportado!")

if __name__ == "__main__":
    root = tk.Tk()
    app = GestaoObrasApp(root)
    root.mainloop()