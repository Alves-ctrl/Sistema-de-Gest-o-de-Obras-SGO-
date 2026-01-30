import re

# Ler o arquivo com encoding UTF-8
with open(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)\gui_novo.py', 'r', encoding='utf-8') as f:
    conteudo = f.read()

# Encontrar e substituir apenas a aba de relatórios e suas funções
# Procura pela função _criar_aba_relatorios
inicio_aba = conteudo.find('    def _criar_aba_relatorios(self):')
if inicio_aba == -1:
    print("ERRO: _criar_aba_relatorios não encontrada")
else:
    # Encontra o fim da função (próxima função def)
    fim_aba = conteudo.find('\n    def _', inicio_aba + 10)
    
    # Substitui a aba de relatórios
    nova_aba = '''    def _criar_aba_relatorios(self):
        """Cria a aba de relatórios."""
        ttk.Label(self.aba_relatorios, text="Gerar Relatórios Customizados", font=('Arial', 12, 'bold')).pack(pady=10)
        ttk.Button(self.aba_relatorios, text="📊 Gerar Relatório com Filtros", command=self._gerar_relatorio_customizado).pack(pady=10)'''
    
    conteudo_novo = conteudo[:inicio_aba] + nova_aba + conteudo[fim_aba:]
    
    # Agora encontra as funções antigas de relatórios
    inicio_funcs = conteudo_novo.find('    # ===== FUNCOES DE RELATORIOS =====')
    if inicio_funcs == -1:
        print("ERRO: Seção FUNCOES DE RELATORIOS não encontrada")
    else:
        # Encontra a próxima função def fora dessa seção
        fim_funcs = conteudo_novo.find('\n    def _confirmar_saida(self):', inicio_funcs)
        
        if fim_funcs == -1:
            print("ERRO: _confirmar_saida não encontrada")
        else:
            # Substitui todas as funções de relatório pela nova
            nova_func_relatorio = '''    # ===== FUNCOES DE RELATORIOS =====
    
    def _gerar_relatorio_customizado(self):
        """Abre formulário com filtros: data inicial, data final, família, produtos."""
        lancamentos = relatorios.listar_lancamentos()
        familias_set = set(l['familia'] for l in lancamentos)
        familias_list = sorted(list(familias_set))
        
        produtos_list = cadastros.listar_produtos()
        
        janela_filtros = tk.Toplevel(self.root)
        janela_filtros.title("Gerar Relatório - Selecione Filtros")
        janela_filtros.geometry("600x650")
        janela_filtros.transient(self.root)
        janela_filtros.grab_set()
        
        ttk.Label(janela_filtros, text="Data Inicial (DD/MM/YYYY):", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        data_inicio_entry = ttk.Entry(janela_filtros, width=50)
        data_inicio_entry.insert(0, "01/01/2026")
        data_inicio_entry.pack(fill='x', padx=10, pady=(0,10))
        
        ttk.Label(janela_filtros, text="Data Final (DD/MM/YYYY):", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        data_fim_entry = ttk.Entry(janela_filtros, width=50)
        data_fim_entry.insert(0, "31/12/2026")
        data_fim_entry.pack(fill='x', padx=10, pady=(0,10))
        
        ttk.Label(janela_filtros, text="Família:", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        familia_cb = ttk.Combobox(janela_filtros, values=["Todos"] + familias_list, state='readonly', width=47)
        familia_cb.current(0)
        familia_cb.pack(fill='x', padx=10, pady=(0,10))
        
        ttk.Label(janela_filtros, text="Produtos:", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        frame_produtos = ttk.Frame(janela_filtros)
        frame_produtos.pack(fill='both', expand=True, padx=10, pady=(0,10))
        
        scrollbar_produtos = ttk.Scrollbar(frame_produtos)
        scrollbar_produtos.pack(side='right', fill='y')
        
        produtos_listbox = tk.Listbox(frame_produtos, height=10, yscrollcommand=scrollbar_produtos.set)
        produtos_listbox.pack(fill='both', expand=True)
        scrollbar_produtos.config(command=produtos_listbox.yview)
        
        def atualizar_produtos(event=None):
            produtos_listbox.delete(0, tk.END)
            familia_sel = familia_cb.get()
            produtos_listbox.insert(tk.END, "Todos")
            
            if familia_sel == "Todos":
                for p in produtos_list:
                    produtos_listbox.insert(tk.END, p['nome'])
            else:
                for p in produtos_list:
                    if p['familia'] == familia_sel:
                        produtos_listbox.insert(tk.END, p['nome'])
        
        familia_cb.bind('<<ComboboxSelected>>', atualizar_produtos)
        atualizar_produtos()
        
        def gerar_relatorio():
            try:
                from datetime import datetime
                data_inicio = data_inicio_entry.get().strip()
                data_fim = data_fim_entry.get().strip()
                familia_sel = familia_cb.get()
                
                try:
                    di = datetime.strptime(data_inicio, '%d/%m/%Y')
                    df = datetime.strptime(data_fim, '%d/%m/%Y')
                    if df < di:
                        messagebox.showerror("Erro", "Data final nao pode ser menor que data inicial")
                        return
                except:
                    messagebox.showerror("Erro", "Formato de data invalido (use DD/MM/YYYY)")
                    return
                
                sel_prod = produtos_listbox.curselection()
                if not sel_prod:
                    messagebox.showwarning("Aviso", "Selecione pelo menos um produto")
                    return
                
                produtos_nomes = [produtos_listbox.get(i) for i in sel_prod]
                
                if "Todos" in produtos_nomes or len(produtos_nomes) == produtos_listbox.size() - 1:
                    produtos_param = 'todos'
                else:
                    produtos_ids = [p['id'] for p in produtos_list if p['nome'] in produtos_nomes]
                    produtos_param = produtos_ids
                
                familia_param = 'todos' if familia_sel == 'Todos' else [familia_sel]
                
                dados, resumo = relatorios.gerar_relatorio_customizado(data_inicio, data_fim, familia_param, produtos_param)
                
                if not dados:
                    messagebox.showinfo("Aviso", "Nenhum lancamento encontrado com esses filtros")
                    self.area_texto.delete(1.0, tk.END)
                    self.area_texto.insert(tk.END, "Nenhum lancamento encontrado com os filtros selecionados.\\n")
                    janela_filtros.destroy()
                    return
                
                self.area_texto.delete(1.0, tk.END)
                self.area_texto.insert(tk.END, f"=== RESUMO DO RELATORIO ===\\n")
                self.area_texto.insert(tk.END, f"Periodo: {resumo['data_inicio']} a {resumo['data_fim']}\\n")
                self.area_texto.insert(tk.END, f"Familias: {resumo['familias_filtradas']}\\n")
                self.area_texto.insert(tk.END, f"Lancamentos encontrados: {resumo['total_lancamentos']}\\n")
                self.area_texto.insert(tk.END, f"Quantidade total: {resumo['quantidade_total']:.2f}\\n")
                self.area_texto.insert(tk.END, f"Valor total: R$ {resumo['valor_total']:.2f}\\n\\n")
                
                self.area_texto.insert(tk.END, "=== DETALHES DOS LANCAMENTOS ===\\n")
                for d in dados:
                    self.area_texto.insert(tk.END, f"{d['obra']} | {d['produto']} ({d['familia']}) | {d['data']} | Qtd: {d['quantidade']} | R$ {d['valor_total']:.2f}\\n")
                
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

'''
            
            conteudo_novo = conteudo_novo[:inicio_funcs] + nova_func_relatorio + conteudo_novo[fim_funcs:]
            
            # Escrever de volta
            with open(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)\gui_novo.py', 'w', encoding='utf-8') as f:
                f.write(conteudo_novo)
            
            print("OK")

