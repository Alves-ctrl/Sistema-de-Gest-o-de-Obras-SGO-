import re

# Ler o arquivo
with open(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)\gui_novo.py', 'r') as f:
    conteudo = f.read()

# Seção de _criar_aba_relatorios a substituir
old_relatorios_aba = r'''    def _criar_aba_relatorios\(self\):
        """Cria a aba de relatórios\."""
        ttk\.Label\(self\.aba_relatorios, text="Gerar Relatórios", font=\('Arial', 12, 'bold'\)\)\.pack\(pady=10\)
        
        botoes = \[
            \("Relatório Resumo", self\._relatorio_resumo, "Resumo financeiro"\),
            \("Relatório Detalhado", self\._relatorio_detalhado, "Detalhamento completo"\),
            \("Relatório por Família", self\._relatorio_familia, "Agrupado por família"\),
            \("Exportar para Excel", self\._exportar_excel, "Salvar em arquivo"\),
        \]
        
        for texto, comando, dica in botoes:
            btn = ttk\.Button\(self\.aba_relatorios, text=texto, command=comando\)
            btn\.pack\(pady=5\)
            ToolTip\(btn, dica\)'''

new_relatorios_aba = '''    def _criar_aba_relatorios(self):
        """Cria a aba de relatórios."""
        ttk.Label(self.aba_relatorios, text="Gerar Relatórios Customizados", font=('Arial', 12, 'bold')).pack(pady=10)
        ttk.Button(self.aba_relatorios, text="📊 Gerar Relatório com Filtros", command=self._gerar_relatorio_customizado).pack(pady=10)
        ToolTip(ttk.Button(self.aba_relatorios, text="📊 Gerar Relatório com Filtros", command=self._gerar_relatorio_customizado), "Gera relatório com filtros personalizados")'''

# Seções de funções antigas a substituir
old_funcs = r'''    # ===== FUNCOES DE RELATORIOS =====
    
    def _relatorio_resumo\(self\):
        obras = cadastros\.listar_obras\(\)
        if not obras:
            messagebox\.showwarning\("Aviso", "Nenhuma obra cadastrada"\)
            return
        
        nome_obra = self\._entrada_gui\("Nome da obra para relatório:"\)
        if not nome_obra:
            return
        
        dados = relatorios\.relatorio_resumo\(nome_obra\)
        self\.area_texto\.delete\(1\.0, tk\.END\)
        self\.area_texto\.insert\(tk\.END, f"=== Relatório Resumo ===\\nObra: \{dados\['obra'\]\}\\n"
                                      f"Lançamentos: \{dados\['lancamentos'\]\}\\n"
                                      f"Total: R\$ \{dados\['valor_total'\]:.2f\}\\n"\)
    
    def _relatorio_detalhado\(self\):
        self\.area_texto\.insert\(tk\.END, "Funcionalidade em desenvolvimento\.\.\.\\n"\)
    
    def _relatorio_familia\(self\):
        self\.area_texto\.insert\(tk\.END, "Funcionalidade em desenvolvimento\.\.\.\\n"\)
    
    def _exportar_excel\(self\):
        if relatorios\.exportar_para_excel\('relatorio\.xlsx'\):
            messagebox\.showinfo\("Sucesso", "Relatório exportado para relatorio\.xlsx"\)
        else:
            messagebox\.showerror\("Erro", "Erro ao exportar relatório"\)'''

new_funcs = '''    # ===== FUNCOES DE RELATORIOS =====
    
    def _gerar_relatorio_customizado(self):
        """Abre formulário com filtros: data inicial, data final, família, produtos."""
        # Buscar todas as famílias cadastradas
        lancamentos = relatorios.listar_lancamentos()
        familias_set = set(l['familia'] for l in lancamentos)
        familias_list = sorted(list(familias_set))
        
        # Buscar todos os produtos
        produtos_list = cadastros.listar_produtos()
        
        # JANELA 1: Seleção de Filtros
        janela_filtros = tk.Toplevel(self.root)
        janela_filtros.title("Gerar Relatório - Selecione Filtros")
        janela_filtros.geometry("600x650")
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
        
        # Famílias
        ttk.Label(janela_filtros, text="Família:", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        familia_cb = ttk.Combobox(janela_filtros, values=["Todos"] + familias_list, state='readonly', width=47)
        familia_cb.current(0)
        familia_cb.pack(fill='x', padx=10, pady=(0,10))
        
        # Produtos (filtro dinâmico por família)
        ttk.Label(janela_filtros, text="Produtos:", font=('Arial', 10, 'bold')).pack(anchor='w', padx=10, pady=(10,0))
        frame_produtos = ttk.Frame(janela_filtros)
        frame_produtos.pack(fill='both', expand=True, padx=10, pady=(0,10))
        
        scrollbar_produtos = ttk.Scrollbar(frame_produtos)
        scrollbar_produtos.pack(side='right', fill='y')
        
        produtos_listbox = tk.Listbox(frame_produtos, height=10, yscrollcommand=scrollbar_produtos.set)
        produtos_listbox.pack(fill='both', expand=True)
        scrollbar_produtos.config(command=produtos_listbox.yview)
        
        # Função para atualizar lista de produtos baseada na família selecionada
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
        atualizar_produtos()  # Carrega inicial
        
        produtos_selecionados = [None]
        
        def gerar_relatorio():
            try:
                data_inicio = data_inicio_entry.get().strip()
                data_fim = data_fim_entry.get().strip()
                familia_sel = familia_cb.get()
                
                # Validar datas
                from datetime import datetime
                try:
                    di = datetime.strptime(data_inicio, '%d/%m/%Y')
                    df = datetime.strptime(data_fim, '%d/%m/%Y')
                    if df < di:
                        messagebox.showerror("Erro", "Data final não pode ser menor que data inicial")
                        return
                except:
                    messagebox.showerror("Erro", "Formato de data inválido (use DD/MM/YYYY)")
                    return
                
                # Pegar produtos selecionados
                sel_prod = produtos_listbox.curselection()
                if not sel_prod:
                    messagebox.showwarning("Aviso", "Selecione pelo menos um produto")
                    return
                
                produtos_nomes = [produtos_listbox.get(i) for i in sel_prod]
                
                # Converter para lista de IDs ou 'todos'
                if "Todos" in produtos_nomes or len(produtos_nomes) == produtos_listbox.size() - 1:
                    produtos_param = 'todos'
                else:
                    produtos_ids = [p['id'] for p in produtos_list if p['nome'] in produtos_nomes]
                    produtos_param = produtos_ids
                
                # Parametro de família
                familia_param = 'todos' if familia_sel == 'Todos' else [familia_sel]
                
                # Gerar relatório
                dados, resumo = relatorios.gerar_relatorio_customizado(data_inicio, data_fim, familia_param, produtos_param)
                
                if not dados:
                    messagebox.showinfo("Aviso", "Nenhum lançamento encontrado com esses filtros")
                    self.area_texto.delete(1.0, tk.END)
                    self.area_texto.insert(tk.END, "Nenhum lançamento encontrado com os filtros selecionados.\n")
                    janela_filtros.destroy()
                    return
                
                # Exibir resumo
                self.area_texto.delete(1.0, tk.END)
                self.area_texto.insert(tk.END, f"=== RESUMO DO RELATÓRIO ===\n")
                self.area_texto.insert(tk.END, f"Período: {resumo['data_inicio']} a {resumo['data_fim']}\n")
                self.area_texto.insert(tk.END, f"Famílias: {resumo['familias_filtradas']}\n")
                self.area_texto.insert(tk.END, f"Lançamentos encontrados: {resumo['total_lancamentos']}\n")
                self.area_texto.insert(tk.END, f"Quantidade total: {resumo['quantidade_total']:.2f}\n")
                self.area_texto.insert(tk.END, f"Valor total: R$ {resumo['valor_total']:.2f}\n\n")
                
                self.area_texto.insert(tk.END, "=== DETALHES DOS LANÇAMENTOS ===\n")
                for d in dados:
                    self.area_texto.insert(tk.END, f"{d['obra']} | {d['produto']} ({d['familia']}) | {d['data']} | Qtd: {d['quantidade']} | R$ {d['valor_total']:.2f}\n")
                
                janela_filtros.destroy()
                
                # Oferecer exportação
                if messagebox.askyesno("Exportar", "Deseja exportar este relatório para Excel?"):
                    nome_arq = tk.simpledialog.askstring("Exportar para Excel", "Digite o nome do arquivo (sem .xlsx):")
                    if nome_arq:
                        if relatorios.exportar_relatorio_excel(nome_arq, dados, resumo):
                            messagebox.showinfo("Sucesso", f"Relatório exportado para {nome_arq}.xlsx")
                        else:
                            messagebox.showerror("Erro", "Erro ao exportar relatório")
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao gerar relatório: {e}")
        
        frame_btn = ttk.Frame(janela_filtros)
        frame_btn.pack(pady=10)
        ttk.Button(frame_btn, text="📊 Gerar Relatório", command=gerar_relatorio, width=20).grid(row=0, column=0, padx=5)
        ttk.Button(frame_btn, text="Cancelar", command=janela_filtros.destroy, width=20).grid(row=0, column=1, padx=5)
        
        self.root.wait_window(janela_filtros)'''

# Fazer substituição
conteudo = re.sub(old_relatorios_aba, new_relatorios_aba, conteudo, flags=re.DOTALL)
conteudo = re.sub(old_funcs, new_funcs, conteudo, flags=re.DOTALL)

# Escrever de volta
with open(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)\gui_novo.py', 'w') as f:
    f.write(conteudo)

print("✓ gui_novo.py atualizado")
