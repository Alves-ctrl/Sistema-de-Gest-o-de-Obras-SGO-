"""
INTERFACE GRAFICA (GUI) - TKINTER
==================================
Responsável por: Fornecer interface desktop do sistema com Tkinter.
Fornece: Janelas, formulários e visualização de dados de forma interativa.

Esta é uma versão otimizada que usa a nova estrutura de módulos.
"""

import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import sys
import threading
from io import StringIO

from sistema.base_dados import inicializar_banco
from sistema.servicos import cadastros, lancamentos, relatorios
from sistema.modelos import FAMILIAS_PRODUTOS

# Constantes de fonte
FONTE_TITULO = ('Arial', 22, 'bold')  # Era 17, aumentado mais 5
FONTE_FORMULARIO = ('Arial', 16, 'bold')  # Era 13, aumentado mais 3
FONTE_TEXTO = ('Courier', 15)  # Era 12, aumentado mais 3


class ToolTip:
    """Classe para exibir dicas (tooltips) ao passar o mouse."""
    
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        widget.bind("<Enter>", self.mostrar)
        widget.bind("<Leave>", self.esconder)
    
    def mostrar(self, event):
        if self.tooltip:
            return
        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 25
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        label = tk.Label(
            self.tooltip,
            text=self.text,
            background="yellow",
            relief="solid",
            borderwidth=1
        )
        label.pack()
    
    def esconder(self, event):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None


class AplicacaoGestaoObras:
    """Classe principal da aplicação Tkinter."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestão de Obras - Desktop")
        self.root.geometry("1000x750")
        self.root.resizable(True, True)
        self.root.configure(bg='#f0f0f0')
        
        # Inicializar banco de dados
        inicializar_banco()
        
        self._criar_menu()
        self._criar_interface()
    
    def _criar_menu(self):
        """Cria o menu superior."""
        menu_bar = tk.Menu(self.root)
        self.root.config(menu=menu_bar)
        
        # Menu Arquivo
        menu_arquivo = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="Arquivo", menu=menu_arquivo)
        menu_arquivo.add_command(label="Sair", command=self._confirmar_saida)
        
        # Menu Ajuda
        menu_ajuda = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="Ajuda", menu=menu_ajuda)
        menu_ajuda.add_command(label="Sobre", command=self._mostrar_sobre)
    
    def _criar_interface(self):
        """Cria a interface principal com abas."""
        # Notebook (abas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba Cadastros
        self.aba_cadastros = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_cadastros, text='📝 Cadastros')
        self._criar_aba_cadastros()
        
        # Aba Lançamentos
        self.aba_lancamentos = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_lancamentos, text='📊 Lançamentos')
        self._criar_aba_lancamentos()
        
        # Aba Relatórios
        self.aba_relatorios = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_relatorios, text='📈 Relatórios')
        self._criar_aba_relatorios()
        
        # Área de texto para resultados
        frame_texto = ttk.Frame(self.root)
        frame_texto.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        ttk.Label(frame_texto, text="Resultados:", font=FONTE_FORMULARIO).pack(anchor='w')
        self.area_texto = tk.Text(frame_texto, height=12, wrap='word', bg='white', font=FONTE_TEXTO)
        self.area_texto.pack(fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(self.area_texto, command=self.area_texto.yview)
        self.area_texto.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        # Botão Sair
        ttk.Button(self.root, text="Sair", command=self._confirmar_saida).pack(pady=5)
    
    def _criar_aba_cadastros(self):
        """Cria a aba de cadastros."""
        ttk.Label(self.aba_cadastros, text="Gerenciar Cadastros", font=FONTE_TITULO).pack(pady=10)
        
        frame_botoes = ttk.Frame(self.aba_cadastros)
        frame_botoes.pack(side='top', fill='x', pady=5)
        
        botoes = [
            ("Cadastrar Obra", self._cadastrar_obra, "Adicionar nova obra"),
            ("Listar Obras", self._listar_obras, "Ver todas as obras"),
            ("Cadastrar Produto", self._cadastrar_produto, "Adicionar novo produto"),
            ("Listar Produtos", self._listar_produtos, "Ver todos os produtos"),
            ("Excluir Obra Selecionada", self._excluir_obra_selecionada, "Excluir obra selecionada na lista"),
            ("Excluir Produto Selecionado", self._excluir_produto_selecionado, "Excluir produto selecionado na lista"),
        ]
        
        for i, (texto, comando, dica) in enumerate(botoes):
            btn = ttk.Button(frame_botoes, text=texto, command=comando)
            btn.grid(row=i//2, column=i%2, padx=5, pady=5)
            ToolTip(btn, dica)
        
        # Treeview para listar itens
        self.tree_itens = ttk.Treeview(
            self.aba_cadastros,
            columns=('ID', 'Código', 'Nome', 'Local/Família'),
            show='headings',
            height=15
        )
        self.tree_itens.heading('ID', text='ID')
        self.tree_itens.heading('Código', text='Código')
        self.tree_itens.heading('Nome', text='Nome')
        self.tree_itens.heading('Local/Família', text='Local/Família')
        self.tree_itens.pack(fill='both', expand=True, pady=10, padx=5)
    
    def _criar_aba_lancamentos(self):
        """Cria a aba de lançamentos."""
        ttk.Label(self.aba_lancamentos, text="Gerenciar Lançamentos", font=FONTE_TITULO).pack(pady=10)
        
        botoes = [
            ("Cadastrar Lançamento", self._cadastrar_lancamento, "Registrar novo lançamento"),
            ("Listar Lançamentos", self._listar_lancamentos, "Ver lançamentos"),
            ("Editar Lançamento", self._editar_lancamento, "Modificar lançamento"),
            ("Excluir Lançamento", self._excluir_lancamento, "Remover lançamento"),
        ]
        
        for texto, comando, dica in botoes:
            btn = ttk.Button(self.aba_lancamentos, text=texto, command=comando)
            btn.pack(pady=5)
            ToolTip(btn, dica)
    
    def _criar_aba_relatorios(self):
        """Cria a aba de relatórios."""
        ttk.Label(self.aba_relatorios, text="Gerar Relatórios Customizados", font=FONTE_TITULO).pack(pady=10)
        ttk.Button(self.aba_relatorios, text="📊 Gerar Relatório com Filtros", command=self._gerar_relatorio_customizado).pack(pady=10)
        ttk.Button(self.aba_relatorios, text="🏗️ Relatório Geral de Obra", command=self._gerar_relatorio_obra).pack(pady=10)
    def _executar_em_thread(self, funcao, *args):
        """Executa função em thread para não travar a GUI."""
        def tarefa():
            stdout_antigo = sys.stdout
            sys.stdout = StringIO()
            try:
                resultado = funcao(*args)
                output = sys.stdout.getvalue()
                if output:
                    self.area_texto.insert(tk.END, output + "\n")
                    self.area_texto.see(tk.END)
                return resultado
            finally:
                sys.stdout = stdout_antigo
        
        thread = threading.Thread(target=tarefa, daemon=True)
        thread.start()
    
    def _entrada_gui(self, prompt):
        """Cria diálogo para entrada de dados."""
        janela = tk.Toplevel(self.root)
        janela.title("Entrada")
        janela.geometry("350x120")
        janela.transient(self.root)
        janela.grab_set()
        
        ttk.Label(janela, text=prompt).pack(pady=5)
        entrada = ttk.Entry(janela, width=40)
        entrada.pack(pady=5)
        entrada.focus()
        
        resultado = [None]
        
        def enviar():
            resultado[0] = entrada.get().strip()
            janela.destroy()
        
        entrada.bind('<Return>', lambda e: enviar())
        
        frame_btn = ttk.Frame(janela)
        frame_btn.pack(pady=5)
        ttk.Button(frame_btn, text="OK", command=enviar).grid(row=0, column=0, padx=5)
        ttk.Button(frame_btn, text="Cancelar", command=janela.destroy).grid(row=0, column=1, padx=5)
        
        self.root.wait_window(janela)
        return resultado[0]
    
    # ===== FUNCOES DE CADASTROS =====
    
    def _cadastrar_obra(self):
        codigo = self._entrada_gui("Código da obra:")
        if not codigo:
            return
        nome = self._entrada_gui("Nome da obra:")
        if not nome:
            return
        local = self._entrada_gui("Local da obra:")
        if not local:
            return
        
        if cadastros.criar_obra(codigo, nome, local):
            messagebox.showinfo("Sucesso", "Obra cadastrada com sucesso!")
            self._listar_obras()
        else:
            messagebox.showerror("Erro", "Erro ao cadastrar obra (código pode estar duplicado)")
    
    def _listar_obras(self):
        for item in self.tree_itens.get_children():
            self.tree_itens.delete(item)
        
        obras = cadastros.listar_obras()
        for obra in obras:
            self.tree_itens.insert('', 'end', values=(
                obra['id'], obra['codigo'], obra['nome'], obra['local']
            ))
    
    def _cadastrar_produto(self):
        nome = self._entrada_gui("Nome do produto:")
        if not nome:
            return
        
        familia = self._entrada_gui("Família do produto:")
        if not familia or familia not in FAMILIAS_PRODUTOS:
            messagebox.showerror("Erro", "Família inválida")
            return
        
        codigo = cadastros.criar_produto(nome, familia)
        if codigo > 0:
            messagebox.showinfo("Sucesso", f"Produto cadastrado! Código: {codigo}")
            self._listar_produtos()
        else:
            messagebox.showerror("Erro", "Erro ao cadastrar produto")
    
    def _listar_produtos(self):
        for item in self.tree_itens.get_children():
            self.tree_itens.delete(item)
        
        produtos = cadastros.listar_produtos()
        for produto in produtos:
            self.tree_itens.insert('', 'end', values=(
                produto['id'], produto['codigo'], produto['nome'], produto['familia']
            ))

    def _excluir_obra_selecionada(self):
        sel = self.tree_itens.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione a obra na lista antes de excluir")
            return
        item = self.tree_itens.item(sel[0])
        obra_id = item['values'][0]
        obra_nome = item['values'][2]
        if messagebox.askyesno("Confirmação", f"Excluir obra '{obra_nome}' (ID {obra_id})?"):
            ok = cadastros.remover_obra(obra_id)
            if ok:
                messagebox.showinfo("Sucesso", "Obra excluída")
                self._listar_obras()
            else:
                messagebox.showerror("Erro", "Erro ao excluir obra")

    def _excluir_produto_selecionado(self):
        sel = self.tree_itens.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione o produto na lista antes de excluir")
            return
        item = self.tree_itens.item(sel[0])
        produto_id = item['values'][0]
        produto_nome = item['values'][2]
        if messagebox.askyesno("Confirmação", f"Excluir produto '{produto_nome}' (ID {produto_id})?"):
            ok = cadastros.remover_produto(produto_id)
            if ok:
                messagebox.showinfo("Sucesso", "Produto excluído")
                self._listar_produtos()
            else:
                messagebox.showerror("Erro", "Erro ao excluir produto")
    
    # ===== FUNCOES DE LANCAMENTOS =====
    
    def _cadastrar_lancamento(self):
        # Formulário modal para cadastro de lançamento com busca de produtos
        obras = cadastros.listar_obras()
        produtos = cadastros.listar_produtos()

        if not obras or not produtos:
            messagebox.showwarning("Aviso", "É necessário ter obras e produtos cadastrados")
            return

        janela = tk.Toplevel(self.root)
        janela.title("Cadastrar Lançamento")
        janela.geometry("500x550")
        janela.transient(self.root)
        janela.grab_set()

        ttk.Label(janela, text="Obra:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
        obra_names = [o['nome'] for o in obras]
        obra_cb = ttk.Combobox(janela, values=obra_names, state='readonly', width=45)
        obra_cb.current(0)
        obra_cb.pack(fill='x', padx=10, pady=(0,10))

        # Busca de Produtos com filtro em tempo real
        ttk.Label(janela, text="Produto (Digite para buscar):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
        produto_search = ttk.Entry(janela, width=45)
        produto_search.pack(fill='x', padx=10, pady=(0,5))

        # Listbox com scroll para produtos filtrados
        frame_lista = ttk.Frame(janela)
        frame_lista.pack(fill='both', expand=True, padx=10, pady=(0,10))

        scrollbar_lista = ttk.Scrollbar(frame_lista)
        scrollbar_lista.pack(side='right', fill='y')

        produto_listbox = tk.Listbox(frame_lista, height=8, yscrollcommand=scrollbar_lista.set)
        produto_listbox.pack(fill='both', expand=True, side='left')
        scrollbar_lista.config(command=produto_listbox.yview)

        # Preencher listbox inicial com todos os produtos
        def atualizar_lista(busca=''):
            produto_listbox.delete(0, tk.END)
            termo = busca.lower()
            for p in produtos:
                if termo == '' or p['nome'].lower().startswith(termo):
                    produto_listbox.insert(tk.END, p['nome'])

        atualizar_lista()

        # Evento de digitação na busca
        def on_busca_change(event=None):
            atualizar_lista(produto_search.get())

        produto_search.bind('<KeyRelease>', on_busca_change)

        # Variáveis para armazenar produto selecionado
        produto_selecionado = [None]

        def on_produto_select(event=None):
            sel = produto_listbox.curselection()
            if sel:
                nome_sel = produto_listbox.get(sel[0])
                for p in produtos:
                    if p['nome'] == nome_sel:
                        produto_selecionado[0] = p
                        familia_var.set(p['familia'])
                        break

        produto_listbox.bind('<<ListboxSelect>>', on_produto_select)

        ttk.Label(janela, text="Família:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
        familia_var = tk.StringVar(value='')
        familia_entry = ttk.Entry(janela, textvariable=familia_var, state='readonly', width=45)
        familia_entry.pack(fill='x', padx=10, pady=(0,10))

        ttk.Label(janela, text="Data (DD/MM/YYYY):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
        data_entry = ttk.Entry(janela, width=45)
        data_entry.insert(0, "29/01/2026")
        data_entry.pack(fill='x', padx=10, pady=(0,10))

        ttk.Label(janela, text="Quantidade:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
        qtd_entry = ttk.Entry(janela, width=45)
        qtd_entry.pack(fill='x', padx=10, pady=(0,10))

        ttk.Label(janela, text="Preço unitário (R$):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
        preco_entry = ttk.Entry(janela, width=45)
        preco_entry.pack(fill='x', padx=10, pady=(0,20))

        def submit():
            try:
                if not produto_selecionado[0]:
                    messagebox.showwarning("Aviso", "Selecione um produto na lista")
                    return

                obra_nome = obra_cb.get()
                produto = produto_selecionado[0]
                familia = familia_var.get()
                data = data_entry.get().strip()
                quantidade = float(qtd_entry.get().replace(',','.'))
                preco = float(preco_entry.get().replace(',','.'))

                obra_id = next(o['id'] for o in obras if o['nome'] == obra_nome)
                produto_id = produto['id']

                ok = lancamentos.criar_lancamento(obra_id, produto_id, familia, data, quantidade, preco)
                if ok:
                    messagebox.showinfo("Sucesso", "Lançamento cadastrado com sucesso!")
                    janela.destroy()
                    self._listar_lancamentos()
                else:
                    messagebox.showerror("Erro", "Erro ao cadastrar lançamento")
            except ValueError:
                messagebox.showerror("Erro", "Quantidade e preço devem ser números válidos")
            except Exception as e:
                messagebox.showerror("Erro", f"Entrada inválida: {e}")

        btn_frame = ttk.Frame(janela)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="🚀 LANÇAR", command=submit, width=15).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=janela.destroy, width=15).grid(row=0, column=1, padx=5)

        self.root.wait_window(janela)
    
    def _listar_lancamentos(self):
        lances = lancamentos.listar_lancamentos()
        self.area_texto.delete(1.0, tk.END)
        self.area_texto.insert(tk.END, "=== Lançamentos ===\n")
        for l in lances:
            self.area_texto.insert(tk.END, f"{l['obra']} - {l['produto']}: R$ {l['valor_total']:.2f}\n")
    
    def _editar_lancamento(self):
        ultimos = lancamentos.obter_ultimos_lancamentos(10)
        if not ultimos:
            messagebox.showinfo("Info", "Nenhum lançamento para editar")
            return

        # ===== PRIMEIRA ABA: Seleção do Lançamento =====
        janela_selecao = tk.Toplevel(self.root)
        janela_selecao.title("Editar Lançamento - Passo 1: Selecione")
        janela_selecao.geometry("580x380")
        janela_selecao.transient(self.root)
        janela_selecao.grab_set()

        ttk.Label(janela_selecao, text="Últimos 10 Lançamentos", font=FONTE_TITULO).pack(pady=10)

        # Treeview para listar lançamentos
        frame_tree = ttk.Frame(janela_selecao)
        frame_tree.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        scrollbar = ttk.Scrollbar(frame_tree)
        scrollbar.pack(side='right', fill='y')

        tree = ttk.Treeview(
            frame_tree,
            columns=('ID', 'Obra', 'Produto', 'Data', 'Qtd', 'Valor'),
            show='headings',
            height=12,
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=tree.yview)

        tree.heading('ID', text='ID')
        tree.heading('Obra', text='Obra')
        tree.heading('Produto', text='Produto')
        tree.heading('Data', text='Data')
        tree.heading('Qtd', text='Qtd')
        tree.heading('Valor', text='Valor Total')

        tree.column('ID', width=30)
        tree.column('Obra', width=120)
        tree.column('Produto', width=150)
        tree.column('Data', width=80)
        tree.column('Qtd', width=60)
        tree.column('Valor', width=90)

        for i, l in enumerate(ultimos):
            tree.insert('', 'end', values=(
                l['id'],
                l['obra'],
                l['produto'],
                l['data'],
                f"{l['quantidade']:.2f}",
                f"R$ {l['valor_total']:.2f}"
            ))

        tree.pack(fill='both', expand=True)

        lancamento_selecionado = [None]

        def selecionar_lancamento():
            selecionado = tree.selection()
            if not selecionado:
                messagebox.showwarning("Aviso", "Selecione um lançamento")
                return
            
            idx = list(tree.get_children()).index(selecionado[0])
            lancamento_selecionado[0] = ultimos[idx]
            janela_selecao.destroy()
            abrir_edicao(lancamento_selecionado[0])

        frame_btn = ttk.Frame(janela_selecao)
        frame_btn.pack(pady=10)
        ttk.Button(frame_btn, text="▶ Próximo", command=selecionar_lancamento, width=15).grid(row=0, column=0, padx=5)
        ttk.Button(frame_btn, text="Cancelar", command=janela_selecao.destroy, width=15).grid(row=0, column=1, padx=5)

        # ===== SEGUNDA ABA: Edição Completa =====
        def abrir_edicao(lanc):
            obras = cadastros.listar_obras()
            produtos = cadastros.listar_produtos()

            janela_edicao = tk.Toplevel(self.root)
            janela_edicao.title("Editar Lançamento - Passo 2: Editar Informações")
            janela_edicao.geometry("520x600")
            janela_edicao.transient(self.root)
            janela_edicao.grab_set()

            # ID do lançamento (somente leitura)
            ttk.Label(janela_edicao, text=f"ID do Lançamento: {lanc['id']}", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))

            # Obra
            ttk.Label(janela_edicao, text="Obra:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            obra_names = [o['nome'] for o in obras]
            obra_cb = ttk.Combobox(janela_edicao, values=obra_names, state='readonly', width=45)
            obra_idx = next((i for i, o in enumerate(obras) if o['nome'] == lanc['obra']), 0)
            obra_cb.current(obra_idx)
            obra_cb.pack(fill='x', padx=10, pady=(0, 10))

            # Produto (Busca com filtro)
            ttk.Label(janela_edicao, text="Produto (Digite para buscar):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            produto_search = ttk.Entry(janela_edicao, width=45)
            produto_search.insert(0, lanc['produto'])
            produto_search.pack(fill='x', padx=10, pady=(0, 5))

            frame_lista = ttk.Frame(janela_edicao)
            frame_lista.pack(fill='both', expand=True, padx=10, pady=(0, 10))

            scrollbar_lista = ttk.Scrollbar(frame_lista)
            scrollbar_lista.pack(side='right', fill='y')

            produto_listbox = tk.Listbox(frame_lista, height=6, yscrollcommand=scrollbar_lista.set)
            produto_listbox.pack(fill='both', expand=True, side='left')
            scrollbar_lista.config(command=produto_listbox.yview)

            def atualizar_lista(busca=''):
                produto_listbox.delete(0, tk.END)
                termo = busca.lower()
                for p in produtos:
                    if termo == '' or p['nome'].lower().startswith(termo):
                        produto_listbox.insert(tk.END, p['nome'])

            atualizar_lista(lanc['produto'])

            def on_busca_change(event=None):
                atualizar_lista(produto_search.get())

            produto_search.bind('<KeyRelease>', on_busca_change)

            produto_selecionado = [next((p for p in produtos if p['nome'] == lanc['produto']), None)]

            def on_produto_select(event=None):
                sel = produto_listbox.curselection()
                if sel:
                    nome_sel = produto_listbox.get(sel[0])
                    for p in produtos:
                        if p['nome'] == nome_sel:
                            produto_selecionado[0] = p
                            familia_var.set(p['familia'])
                            break

            produto_listbox.bind('<<ListboxSelect>>', on_produto_select)

            # Família
            ttk.Label(janela_edicao, text="Família:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            familia_var = tk.StringVar(value=lanc['familia'])
            familia_entry = ttk.Entry(janela_edicao, textvariable=familia_var, state='readonly', width=45)
            familia_entry.pack(fill='x', padx=10, pady=(0, 10))

            # Data
            ttk.Label(janela_edicao, text="Data (DD/MM/YYYY):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            data_entry = ttk.Entry(janela_edicao, width=45)
            data_entry.insert(0, lanc['data'])
            data_entry.pack(fill='x', padx=10, pady=(0, 10))

            # Quantidade
            ttk.Label(janela_edicao, text="Quantidade:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            qtd_entry = ttk.Entry(janela_edicao, width=45)
            qtd_entry.insert(0, str(lanc['quantidade']))
            qtd_entry.pack(fill='x', padx=10, pady=(0, 10))

            # Preço unitário
            ttk.Label(janela_edicao, text="Preço unitário (R$):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            preco_entry = ttk.Entry(janela_edicao, width=45)
            preco_entry.insert(0, str(lanc['preco_unitario']))
            preco_entry.pack(fill='x', padx=10, pady=(0, 20))

            def submit():
                try:
                    if not produto_selecionado[0]:
                        messagebox.showwarning("Aviso", "Selecione um produto")
                        return

                    obra_nome = obra_cb.get()
                    produto = produto_selecionado[0]
                    data = data_entry.get().strip()
                    quantidade = float(qtd_entry.get().replace(',', '.'))
                    preco = float(preco_entry.get().replace(',', '.'))

                    obra_id = next(o['id'] for o in obras if o['nome'] == obra_nome)
                    produto_id = produto['id']

                    ok = lancamentos.atualizar_lancamento(
                        lanc['id'],
                        obra_id=obra_id,
                        produto_id=produto_id,
                        familia=produto['familia'],
                        data=data,
                        quantidade=quantidade,
                        preco_unitario=preco
                    )
                    if ok:
                        messagebox.showinfo("Sucesso", "Lançamento atualizado com sucesso!")
                        janela_edicao.destroy()
                        self._listar_lancamentos()
                    else:
                        messagebox.showerror("Erro", "Erro ao atualizar lançamento")
                except ValueError:
                    messagebox.showerror("Erro", "Quantidade e preço devem ser números válidos")
                except Exception as e:
                    messagebox.showerror("Erro", f"Entrada inválida: {e}")

            btn_frame = ttk.Frame(janela_edicao)
            btn_frame.pack(pady=10)
            ttk.Button(btn_frame, text="💾 SALVAR", command=submit, width=15).grid(row=0, column=0, padx=5)
            ttk.Button(btn_frame, text="Cancelar", command=janela_edicao.destroy, width=15).grid(row=0, column=1, padx=5)

            self.root.wait_window(janela_edicao)

        self.root.wait_window(janela_selecao)

    
    def _excluir_lancamento(self):
        ultimos = lancamentos.obter_ultimos_lancamentos(20)
        if not ultimos:
            messagebox.showinfo("Info", "Nenhum lançamento para excluir")
            return

        janela = tk.Toplevel(self.root)
        janela.title("Excluir Lançamento")
        janela.geometry("480x200")
        janela.transient(self.root)
        janela.grab_set()

        labels = [f"{i+1} - {l['obra']} / {l['produto']} — R$ {l['valor_total']:.2f}" for i,l in enumerate(ultimos)]
        ttk.Label(janela, text="Escolha lançamento para excluir:").pack(anchor='w', padx=10, pady=(10,0))
        cb = ttk.Combobox(janela, values=labels, state='readonly')
        cb.current(0)
        cb.pack(fill='x', padx=10)

        def submit():
            idx = cb.current()
            lanc = ultimos[idx]
            if messagebox.askyesno("Confirmação", f"Excluir lançamento {lanc['obra']} / {lanc['produto']} ?"):
                ok = lancamentos.remover_lancamento(lanc['id'])
                if ok:
                    messagebox.showinfo("Sucesso", "Lançamento excluído")
                    janela.destroy()
                    self._listar_lancamentos()
                else:
                    messagebox.showerror("Erro", "Erro ao excluir")

        btn_frame = ttk.Frame(janela)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Excluir", command=submit).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=janela.destroy).grid(row=0, column=1, padx=5)

        self.root.wait_window(janela)
    
    # ===== FUNCOES DE RELATORIOS =====
    
    def _gerar_relatorio_customizado(self):
        """Abre formulário com filtros: obra, data inicial, data final, família, produtos."""
        try:
            # Carregar dados do banco
            lancamentos = relatorios.listar_lancamentos()
            familias_set = set(l['familia'] for l in lancamentos) if lancamentos else set()
            familias_list = sorted(list(familias_set))
            
            produtos_list = cadastros.listar_produtos()
            obras_list = cadastros.listar_obras()
            
            if not familias_list:
                messagebox.showwarning("Aviso", "Nenhuma família encontrada. Registre alguns lançamentos primeiro.")
                return
            
            if not produtos_list:
                messagebox.showwarning("Aviso", "Nenhum produto encontrado. Cadastre produtos primeiro.")
                return
            
            if not obras_list:
                messagebox.showwarning("Aviso", "Nenhuma obra encontrada. Cadastre uma obra primeiro.")
                return
            
            janela_filtros = tk.Toplevel(self.root)
            janela_filtros.title("Gerar Relatório - Selecione Filtros")
            janela_filtros.geometry("650x550")
            janela_filtros.transient(self.root)
            janela_filtros.grab_set()
            
            # Obra - Combobox
            ttk.Label(janela_filtros, text="Obra:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            obras_nomes = [o['nome'] for o in obras_list]
            obra_cb = ttk.Combobox(janela_filtros, values=obras_nomes, state='readonly', width=47)
            if obras_nomes:
                obra_cb.current(0)
            obra_cb.pack(fill='x', padx=10, pady=(0,10))
            
            # Data Inicial
            ttk.Label(janela_filtros, text="Data Inicial (DD/MM/YYYY):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            data_inicio_entry = ttk.Entry(janela_filtros, width=50)
            data_inicio_entry.insert(0, "01/01/2026")
            data_inicio_entry.pack(fill='x', padx=10, pady=(0,10))
            
            # Data Final
            ttk.Label(janela_filtros, text="Data Final (DD/MM/YYYY):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            data_fim_entry = ttk.Entry(janela_filtros, width=50)
            data_fim_entry.insert(0, "31/12/2026")
            data_fim_entry.pack(fill='x', padx=10, pady=(0,10))
            
            # Família - Combobox (seleção única)
            ttk.Label(janela_filtros, text="Família:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            familia_cb = ttk.Combobox(janela_filtros, values=familias_list, state='readonly', width=47)
            if familias_list:
                familia_cb.current(0)
            familia_cb.pack(fill='x', padx=10, pady=(0,10))
            
            # Produtos - Listbox para múltipla seleção
            ttk.Label(janela_filtros, text="Produto(s) (Ctrl+Click para múltiplos):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            frame_produtos = ttk.Frame(janela_filtros)
            frame_produtos.pack(fill='both', expand=True, padx=10, pady=(0,10))
            
            scrollbar_produtos = ttk.Scrollbar(frame_produtos)
            scrollbar_produtos.pack(side='right', fill='y')
            
            produtos_listbox = tk.Listbox(frame_produtos, height=10, yscrollcommand=scrollbar_produtos.set, selectmode=tk.MULTIPLE)
            produtos_listbox.pack(fill='both', expand=True)
            scrollbar_produtos.config(command=produtos_listbox.yview)
            
            # Carregar produtos da família selecionada
            def atualizar_produtos():
                produtos_listbox.delete(0, tk.END)
                familia_selecionada = familia_cb.get()
                
                produtos_listbox.insert(tk.END, "Todos")
                
                for p in produtos_list:
                    if p['familia'] == familia_selecionada:
                        produtos_listbox.insert(tk.END, p['nome'])
                
                if produtos_listbox.size() > 0:
                    produtos_listbox.selection_set(0)
            
            familia_cb.bind('<<ComboboxSelected>>', lambda e: atualizar_produtos())
            atualizar_produtos()
            
            def gerar_relatorio():
                try:
                    from datetime import datetime
                    obra_selecionada = obra_cb.get()
                    data_inicio = data_inicio_entry.get().strip()
                    data_fim = data_fim_entry.get().strip()
                    
                    if not obra_selecionada:
                        messagebox.showwarning("Aviso", "Selecione uma obra")
                        return
                    
                    # Validar datas
                    try:
                        di = datetime.strptime(data_inicio, '%d/%m/%Y')
                        df = datetime.strptime(data_fim, '%d/%m/%Y')
                        if df < di:
                            messagebox.showerror("Erro", "Data final nao pode ser menor que data inicial")
                            return
                    except:
                        messagebox.showerror("Erro", "Formato de data invalido (use DD/MM/YYYY)")
                        return
                    
                    # Pegar família selecionada
                    familia_selecionada = familia_cb.get()
                    if not familia_selecionada:
                        messagebox.showwarning("Aviso", "Selecione uma familia")
                        return
                    
                    # Pegar produtos selecionados
                    prod_sel_indices = produtos_listbox.curselection()
                    if not prod_sel_indices:
                        messagebox.showwarning("Aviso", "Selecione pelo menos um produto")
                        return
                    
                    produtos_selecionados = [produtos_listbox.get(i) for i in prod_sel_indices]
                    
                    # Converter para parâmetros de filtro
                    if "Todos" in produtos_selecionados or len(produtos_selecionados) == produtos_listbox.size() - 1:
                        produtos_param = 'todos'
                    else:
                        produtos_ids = [p['id'] for p in produtos_list if p['nome'] in produtos_selecionados]
                        produtos_param = produtos_ids
                    
                    # Gerar relatório
                    dados, resumo = relatorios.gerar_relatorio_customizado(obra_selecionada, data_inicio, data_fim, familia_selecionada, produtos_param)
                    
                    if not dados:
                        messagebox.showinfo("Aviso", "Nenhum lancamento encontrado com esses filtros")
                        self.area_texto.delete(1.0, tk.END)
                        self.area_texto.insert(tk.END, "Nenhum lancamento encontrado com os filtros selecionados.\n")
                        janela_filtros.destroy()
                        return
                    
                    # Exibir resumo
                    self.area_texto.delete(1.0, tk.END)
                    self.area_texto.insert(tk.END, f"=== RELATORIO DA OBRA {resumo['obra'].upper()} ===\n")
                    self.area_texto.insert(tk.END, f"Período: {resumo['data_inicio']} a {resumo['data_fim']}\n")
                    self.area_texto.insert(tk.END, f"Quantidade total: {resumo['quantidade_total']:.2f}\n")
                    self.area_texto.insert(tk.END, f"Valor total: R$ {resumo['valor_total']:.2f}\n")
                    self.area_texto.insert(tk.END, f"\n=== PRODUTOS UTILIZADOS ===\n")
                    self.area_texto.insert(tk.END, f"{'Produto':<30} {'Família':<20} {'Quantidade':<15} {'Valor':<15}\n")
                    self.area_texto.insert(tk.END, "-" * 80 + "\n")
                    
                    for d in dados:
                        self.area_texto.insert(tk.END, f"{d['produto']:<30} {d['familia']:<20} {d['quantidade_total']:<15.2f} R$ {d['valor_total']:<15.2f}\n")
                    
                    # Adicionar linha de total
                    self.area_texto.insert(tk.END, "-" * 80 + "\n")
                    self.area_texto.insert(tk.END, f"{'TOTAL GERAL':<30} {'':<20} {resumo['quantidade_total']:<15.2f} R$ {resumo['valor_total']:<15.2f}\n")
                    
                    janela_filtros.destroy()
                    
                    if messagebox.askyesno("Exportar", "Deseja exportar este relatorio para Excel?"):
                        nome_arq = simpledialog.askstring("Exportar para Excel", "Digite o nome do arquivo (sem .xlsx):")
                        if nome_arq:
                            if relatorios.exportar_relatorio_excel(nome_arq, dados, resumo):
                                messagebox.showinfo("Sucesso", f"Relatorio exportado para {nome_arq}.xlsx")
                            else:
                                messagebox.showerror("Erro", "Erro ao exportar relatorio")
                    
                except Exception as e:
                    messagebox.showerror("Erro", f"Erro ao gerar relatorio: {e}")
            
            frame_btn = ttk.Frame(janela_filtros)
            frame_btn.pack(pady=10)
            ttk.Button(frame_btn, text="Gerar Relatorio", command=gerar_relatorio, width=20).grid(row=0, column=0, padx=5)
            ttk.Button(frame_btn, text="Cancelar", command=janela_filtros.destroy, width=20).grid(row=0, column=1, padx=5)
            
            self.root.wait_window(janela_filtros)
            
        except Exception as e:
            messagebox.showerror("Erro ao carregar dados", f"Erro: {e}")
            import traceback
            traceback.print_exc()

    def _gerar_relatorio_obra(self):
        """Abre formulário para relatório geral de obra: data inicial, data final, obra."""
        try:
            obras_list = cadastros.listar_obras()
            
            if not obras_list:
                messagebox.showwarning("Aviso", "Nenhuma obra encontrada. Cadastre uma obra primeiro.")
                return
            
            janela_relatorio = tk.Toplevel(self.root)
            janela_relatorio.title("Relatório Geral de Obra")
            janela_relatorio.geometry("450x300")
            janela_relatorio.transient(self.root)
            janela_relatorio.grab_set()
            
            # Data Inicial
            ttk.Label(janela_relatorio, text="Data Inicial (DD/MM/YYYY):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(20,0))
            data_inicio_entry = ttk.Entry(janela_relatorio, width=50)
            data_inicio_entry.insert(0, "01/01/2026")
            data_inicio_entry.pack(fill='x', padx=10, pady=(0,10))
            
            # Data Final
            ttk.Label(janela_relatorio, text="Data Final (DD/MM/YYYY):", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            data_fim_entry = ttk.Entry(janela_relatorio, width=50)
            data_fim_entry.insert(0, "31/12/2026")
            data_fim_entry.pack(fill='x', padx=10, pady=(0,10))
            
            # Obra - Combobox
            ttk.Label(janela_relatorio, text="Obra:", font=FONTE_FORMULARIO).pack(anchor='w', padx=10, pady=(10,0))
            obras_nomes = [o['nome'] for o in obras_list]
            obra_cb = ttk.Combobox(janela_relatorio, values=obras_nomes, state='readonly', width=47)
            if obras_nomes:
                obra_cb.current(0)
            obra_cb.pack(fill='x', padx=10, pady=(0,20))
            
            def gerar_relatorio():
                try:
                    from datetime import datetime
                    obra_selecionada = obra_cb.get()
                    data_inicio = data_inicio_entry.get().strip()
                    data_fim = data_fim_entry.get().strip()
                    
                    if not obra_selecionada:
                        messagebox.showwarning("Aviso", "Selecione uma obra")
                        return
                    
                    # Validar datas
                    try:
                        di = datetime.strptime(data_inicio, '%d/%m/%Y')
                        df = datetime.strptime(data_fim, '%d/%m/%Y')
                        if df < di:
                            messagebox.showerror("Erro", "Data final não pode ser menor que data inicial")
                            return
                    except:
                        messagebox.showerror("Erro", "Formato de data inválido (use DD/MM/YYYY)")
                        return
                    
                    # Gerar relatório
                    dados, resumo = relatorios.gerar_relatorio_obra(obra_selecionada, data_inicio, data_fim)
                    
                    if not dados:
                        messagebox.showinfo("Aviso", "Nenhum lançamento encontrado para esta obra no período selecionado")
                        self.area_texto.delete(1.0, tk.END)
                        self.area_texto.insert(tk.END, "Nenhum lançamento encontrado para esta obra no período selecionado.\n")
                        janela_relatorio.destroy()
                        return
                    
                    # Exibir resumo
                    self.area_texto.delete(1.0, tk.END)
                    self.area_texto.insert(tk.END, f"=== RELATÓRIO GERAL DA OBRA {resumo['obra'].upper()} ===\n")
                    self.area_texto.insert(tk.END, f"Período: {resumo['data_inicio']} a {resumo['data_fim']}\n")
                    self.area_texto.insert(tk.END, f"\n=== PRODUTOS UTILIZADOS ===\n")
                    self.area_texto.insert(tk.END, f"{'Produto':<30} {'Família':<20} {'Quantidade':<15} {'Valor':<15}\n")
                    self.area_texto.insert(tk.END, "-" * 80 + "\n")
                    
                    for d in dados:
                        self.area_texto.insert(tk.END, f"{d['produto']:<30} {d['familia']:<20} {d['quantidade_total']:<15.2f} R$ {d['valor_total']:<15.2f}\n")
                    
                    # Adicionar linha de total
                    self.area_texto.insert(tk.END, "-" * 80 + "\n")
                    self.area_texto.insert(tk.END, f"{'TOTAL GERAL':<30} {'':<20} {resumo['quantidade_total']:<15.2f} R$ {resumo['valor_total']:<15.2f}\n")
                    
                    janela_relatorio.destroy()
                    
                    if messagebox.askyesno("Exportar", "Deseja exportar este relatório para Excel?"):
                        nome_arq = simpledialog.askstring("Exportar para Excel", "Digite o nome do arquivo (sem .xlsx):")
                        if nome_arq:
                            if relatorios.exportar_relatorio_obra_excel(nome_arq, dados, resumo):
                                messagebox.showinfo("Sucesso", f"Relatório exportado para {nome_arq}.xlsx")
                            else:
                                messagebox.showerror("Erro", "Erro ao exportar relatório")
                    
                except Exception as e:
                    messagebox.showerror("Erro", f"Erro ao gerar relatório: {str(e)}")
            
            frame_btn = ttk.Frame(janela_relatorio)
            frame_btn.pack(pady=10)
            ttk.Button(frame_btn, text="Gerar Relatório", command=gerar_relatorio, width=20).grid(row=0, column=0, padx=5)
            ttk.Button(frame_btn, text="Cancelar", command=janela_relatorio.destroy, width=20).grid(row=0, column=1, padx=5)
            
            self.root.wait_window(janela_relatorio)
            
        except Exception as e:
            messagebox.showerror("Erro ao carregar dados", f"Erro: {e}")
            import traceback
            traceback.print_exc()

    def _confirmar_saida(self):
        if messagebox.askyesno("Confirmação", "Deseja sair?"):
            self.root.quit()
    
    def _mostrar_sobre(self):
        messagebox.showinfo("Sobre", "Sistema de Gestão de Obras v1.0\nDesenvolvido com Python e Tkinter")


def main():
    root = tk.Tk()
    app = AplicacaoGestaoObras(root)
    root.mainloop()


if __name__ == "__main__":
    main()
