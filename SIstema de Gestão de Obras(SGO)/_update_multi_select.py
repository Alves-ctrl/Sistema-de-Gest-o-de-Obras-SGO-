import sys
sys.path.append(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)')

# Ler o arquivo
with open(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)\gui_novo.py', 'r', encoding='utf-8') as f:
    conteudo = f.read()

# Encontrar a função _gerar_relatorio_customizado
inicio = conteudo.find('    def _gerar_relatorio_customizado(self):')
fim = conteudo.find('\n    def _confirmar_saida(self):', inicio)

nova_funcao = '''    def _gerar_relatorio_customizado(self):
        """Abre formulário com filtros: data inicial, data final, família, produtos."""
        lancamentos = relatorios.listar_lancamentos()
        familias_set = set(l['familia'] for l in lancamentos)
        familias_list = sorted(list(familias_set))
        
        produtos_list = cadastros.listar_produtos()
        
        janela_filtros = tk.Toplevel(self.root)
        janela_filtros.title("Gerar Relatório - Selecione Filtros")
        janela_filtros.geometry("650x750")
        janela_filtros.transient(self.root)
        janela_filtros.grab_set()
        
        # Data Inicial
        ttk.Label(janela_filtros, text="Data Inicial (DD/MM/YYYY):", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        data_inicio_entry = ttk.Entry(janela_filtros, width=50)
        data_inicio_entry.insert(0, "01/01/2026")
        data_inicio_entry.pack(fill='x', padx=10, pady=(0,10))
        
        # Data Final
        ttk.Label(janela_filtros, text="Data Final (DD/MM/YYYY):", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        data_fim_entry = ttk.Entry(janela_filtros, width=50)
        data_fim_entry.insert(0, "31/12/2026")
        data_fim_entry.pack(fill='x', padx=10, pady=(0,10))
        
        # Famílias - Listbox para múltipla seleção
        ttk.Label(janela_filtros, text="Família(s) (Ctrl+Click para múltiplos):", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        frame_familias = ttk.Frame(janela_filtros)
        frame_familias.pack(fill='both', expand=False, padx=10, pady=(0,10), height=80)
        
        scrollbar_familias = ttk.Scrollbar(frame_familias)
        scrollbar_familias.pack(side='right', fill='y')
        
        familia_listbox = tk.Listbox(frame_familias, height=4, yscrollcommand=scrollbar_familias.set, selectmode=tk.MULTIPLE)
        familia_listbox.pack(fill='both', expand=True)
        scrollbar_familias.config(command=familia_listbox.yview)
        
        familia_listbox.insert(tk.END, "Todos")
        for fam in familias_list:
            familia_listbox.insert(tk.END, fam)
        familia_listbox.selection_set(0)
        
        # Produtos - Listbox para múltipla seleção (filtrado por família)
        ttk.Label(janela_filtros, text="Produto(s) (Ctrl+Click para múltiplos):", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        frame_produtos = ttk.Frame(janela_filtros)
        frame_produtos.pack(fill='both', expand=True, padx=10, pady=(0,10))
        
        scrollbar_produtos = ttk.Scrollbar(frame_produtos)
        scrollbar_produtos.pack(side='right', fill='y')
        
        produtos_listbox = tk.Listbox(frame_produtos, height=10, yscrollcommand=scrollbar_produtos.set, selectmode=tk.MULTIPLE)
        produtos_listbox.pack(fill='both', expand=True)
        scrollbar_produtos.config(command=produtos_listbox.yview)
        
        def atualizar_produtos(event=None):
            produtos_listbox.delete(0, tk.END)
            familias_sel_indices = familia_listbox.curselection()
            familias_sel = [familia_listbox.get(i) for i in familias_sel_indices]
            
            produtos_listbox.insert(tk.END, "Todos")
            
            if "Todos" in familias_sel:
                for p in produtos_list:
                    produtos_listbox.insert(tk.END, p['nome'])
            else:
                for p in produtos_list:
                    if p['familia'] in familias_sel:
                        produtos_listbox.insert(tk.END, p['nome'])
            
            produtos_listbox.selection_set(0)
        
        familia_listbox.bind('<<ListboxSelect>>', atualizar_produtos)
        atualizar_produtos()
        
        def gerar_relatorio():
            try:
                from datetime import datetime
                data_inicio = data_inicio_entry.get().strip()
                data_fim = data_fim_entry.get().strip()
                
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
                
                # Pegar famílias selecionadas
                fam_sel_indices = familia_listbox.curselection()
                if not fam_sel_indices:
                    messagebox.showwarning("Aviso", "Selecione pelo menos uma familia")
                    return
                
                familias_selecionadas = [familia_listbox.get(i) for i in fam_sel_indices]
                
                # Pegar produtos selecionados
                prod_sel_indices = produtos_listbox.curselection()
                if not prod_sel_indices:
                    messagebox.showwarning("Aviso", "Selecione pelo menos um produto")
                    return
                
                produtos_selecionados = [produtos_listbox.get(i) for i in prod_sel_indices]
                
                # Converter para parâmetros de filtro
                if "Todos" in familias_selecionadas:
                    familia_param = 'todos'
                else:
                    familia_param = familias_selecionadas
                
                if "Todos" in produtos_selecionados or len(produtos_selecionados) == produtos_listbox.size() - 1:
                    produtos_param = 'todos'
                else:
                    produtos_ids = [p['id'] for p in produtos_list if p['nome'] in produtos_selecionados]
                    produtos_param = produtos_ids
                
                # Gerar relatório
                dados, resumo = relatorios.gerar_relatorio_customizado(data_inicio, data_fim, familia_param, produtos_param)
                
                if not dados:
                    messagebox.showinfo("Aviso", "Nenhum lancamento encontrado com esses filtros")
                    self.area_texto.delete(1.0, tk.END)
                    self.area_texto.insert(tk.END, "Nenhum lancamento encontrado com os filtros selecionados.\\n")
                    janela_filtros.destroy()
                    return
                
                # Exibir resumo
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

conteudo_novo = conteudo[:inicio] + nova_funcao + conteudo[fim:]

with open(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)\gui_novo.py', 'w', encoding='utf-8') as f:
    f.write(conteudo_novo)

print("✓ Função atualizada com múltipla seleção de famílias e produtos")
