"""
INTERFACE WEB - STREAMLIT
=========================
Responsável por: Fornecer interface web do sistema com Streamlit.
Fornece: Páginas interativas, formulários e visualização de dados em navegador.

Esta é uma versão otimizada que usa a nova estrutura de módulos.

Para executar: streamlit run app_web_novo.py
"""

import streamlit as st
import pandas as pd

from sistema.base_dados import inicializar_banco
from sistema.servicos import cadastros, lancamentos, relatorios
from sistema.modelos import FAMILIAS_PRODUTOS


# Configuração da página
st.set_page_config(
    page_title="Sistema de Gestão de Obras",
    page_icon="🏗️",
    layout="wide"
)

# Inicializar banco
inicializar_banco()

# Título
st.title("🏗️ Sistema de Gestão de Obras - Web")

# Menu lateral
menu = st.sidebar.radio(
    "Navegação",
    ["🏠 Início", "📝 Cadastros", "📊 Lançamentos", "📈 Relatórios"]
)

# ===== PÁGINA INICIAL =====
if menu == "🏠 Início":
    st.header("Bem-vindo ao Sistema de Gestão de Obras")
    st.write("""
    Este é um sistema completo para gerenciar obras, produtos e lançamentos.
    
    **Funcionalidades:**
    - 📝 **Cadastros**: Gerencie obras e produtos
    - 📊 **Lançamentos**: Registre utilizações de produtos
    - 📈 **Relatórios**: Gere análises e exportações
    """)
    
    # Estatísticas gerais
    col1, col2, col3 = st.columns(3)
    
    obras = cadastros.listar_obras()
    produtos = cadastros.listar_produtos()
    lances = lancamentos.listar_lancamentos()
    
    with col1:
        st.metric("Total de Obras", len(obras))
    with col2:
        st.metric("Total de Produtos", len(produtos))
    with col3:
        st.metric("Total de Lançamentos", len(lances))

# ===== PÁGINA CADASTROS =====
elif menu == "📝 Cadastros":
    st.header("Gerenciar Cadastros")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Cadastrar Obra", "Listar Obras", "Cadastrar Produto", "Listar Produtos"])
    
    # --- TAB 1: CADASTRAR OBRA ---
    with tab1:
        st.subheader("Cadastrar Nova Obra")
        with st.form("form_obra"):
            codigo = st.text_input("Código da Obra")
            nome = st.text_input("Nome da Obra")
            local = st.text_input("Local da Obra")
            submitted = st.form_submit_button("Cadastrar")
            
            if submitted:
                if codigo and nome and local:
                    if cadastros.criar_obra(codigo, nome, local):
                        st.success("✓ Obra cadastrada com sucesso!")
                    else:
                        st.error("✗ Erro: Código pode estar duplicado")
                else:
                    st.error("✗ Preencha todos os campos")
    
    # --- TAB 2: LISTAR OBRAS ---
    with tab2:
        st.subheader("Lista de Obras Cadastradas")
        obras = cadastros.listar_obras()
        if obras:
            df_obras = pd.DataFrame(obras)
            st.dataframe(df_obras, use_container_width=True, hide_index=True)
        else:
            st.info("Nenhuma obra cadastrada")
    
    # --- TAB 3: CADASTRAR PRODUTO ---
    with tab3:
        st.subheader("Cadastrar Novo Produto")
        with st.form("form_produto"):
            nome = st.text_input("Nome do Produto")
            familia = st.selectbox("Família do Produto", FAMILIAS_PRODUTOS)
            submitted = st.form_submit_button("Cadastrar")
            
            if submitted:
                if nome:
                    codigo = cadastros.criar_produto(nome, familia)
                    if codigo > 0:
                        st.success(f"✓ Produto cadastrado! Código: {codigo}")
                    else:
                        st.error("✗ Erro: Produto pode estar duplicado")
                else:
                    st.error("✗ Preencha o nome do produto")
    
    # --- TAB 4: LISTAR PRODUTOS ---
    with tab4:
        st.subheader("Lista de Produtos Cadastrados")
        produtos = cadastros.listar_produtos()
        if produtos:
            df_produtos = pd.DataFrame(produtos)
            st.dataframe(df_produtos, use_container_width=True, hide_index=True)
        else:
            st.info("Nenhum produto cadastrado")

# ===== PÁGINA LANÇAMENTOS =====
elif menu == "📊 Lançamentos":
    st.header("Gerenciar Lançamentos")
    
    tab1, tab2 = st.tabs(["Listar Lançamentos", "Estatísticas"])
    
    with tab1:
        st.subheader("Lista de Lançamentos")
        lances = lancamentos.listar_lancamentos()
        if lances:
            df_lances = pd.DataFrame(lances)
            st.dataframe(df_lances, use_container_width=True, hide_index=True)
        else:
            st.info("Nenhum lançamento registrado")
    
    with tab2:
        st.subheader("Estatísticas de Lançamentos")
        lances = lancamentos.listar_lancamentos()
        if lances:
            # Agrupar por obra
            por_obra = {}
            for lance in lances:
                obra = lance['obra']
                if obra not in por_obra:
                    por_obra[obra] = {'quantidade': 0, 'total': 0}
                por_obra[obra]['quantidade'] += 1
                por_obra[obra]['total'] += lance['valor_total']
            
            df_stats = pd.DataFrame([
                {'Obra': obra, 'Lançamentos': dados['quantidade'], 'Total Gasto': f"R$ {dados['total']:.2f}"}
                for obra, dados in por_obra.items()
            ])
            st.dataframe(df_stats, use_container_width=True, hide_index=True)
        else:
            st.info("Nenhum lançamento registrado")

# ===== PÁGINA RELATÓRIOS =====
elif menu == "📈 Relatórios":
    st.header("Gerar Relatórios")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Resumo", "Detalhado", "Por Família", "Exportar"])
    
    obras = cadastros.listar_obras()
    lista_obras = [obra['nome'] for obra in obras]
    
    # --- TAB 1: RELATÓRIO RESUMO ---
    with tab1:
        st.subheader("Relatório Resumo Financeiro")
        if lista_obras:
            obra_selecionada = st.selectbox("Selecione uma obra", lista_obras, key="resumo")
            if st.button("Gerar Relatório Resumo"):
                dados = relatorios.relatorio_resumo(obra_selecionada)
                st.metric("Obra", dados['obra'])
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Lançamentos", dados['lancamentos'])
                with col2:
                    st.metric("Total Gasto", f"R$ {dados['valor_total']:.2f}")
        else:
            st.warning("Nenhuma obra cadastrada")
    
    # --- TAB 2: RELATÓRIO DETALHADO ---
    with tab2:
        st.subheader("Relatório Detalhado por Produto")
        if lista_obras:
            obra_selecionada = st.selectbox("Selecione uma obra", lista_obras, key="detalhado")
            if st.button("Gerar Relatório Detalhado"):
                detalhes, total = relatorios.relatorio_detalhado(obra_selecionada)
                if detalhes:
                    df_detalhes = pd.DataFrame(detalhes)
                    st.dataframe(df_detalhes, use_container_width=True, hide_index=True)
                    st.metric("Total Geral", f"R$ {total:.2f}")
                else:
                    st.info("Nenhum lançamento para esta obra")
        else:
            st.warning("Nenhuma obra cadastrada")
    
    # --- TAB 3: RELATÓRIO POR FAMÍLIA ---
    with tab3:
        st.subheader("Relatório Agrupado por Família")
        if lista_obras:
            obra_selecionada = st.selectbox("Selecione uma obra", lista_obras, key="familia")
            if st.button("Gerar Relatório por Família"):
                por_familia, total = relatorios.relatorio_por_familia(obra_selecionada)
                if por_familia:
                    df_familia = pd.DataFrame([
                        {
                            'Família': familia,
                            'Quantidade': dados['quantidade'],
                            'Total': f"R$ {dados['total']:.2f}",
                            'Percentual': f"{dados['percentual']:.1f}%"
                        }
                        for familia, dados in por_familia.items()
                    ])
                    st.dataframe(df_familia, use_container_width=True, hide_index=True)
                    st.metric("Total da Obra", f"R$ {total:.2f}")
                else:
                    st.info("Nenhum lançamento para esta obra")
        else:
            st.warning("Nenhuma obra cadastrada")
    
    # --- TAB 4: EXPORTAR ---
    with tab4:
        st.subheader("Exportar Dados")
        
        lances = lancamentos.listar_lancamentos()
        if lances:
            if st.button("Exportar para Excel"):
                if relatorios.exportar_para_excel('relatorio_lançamentos.xlsx', lances):
                    st.success("✓ Relatório exportado com sucesso!")
                else:
                    st.error("✗ Erro ao exportar relatório")
        else:
            st.info("Nenhum lançamento para exportar")

# Rodapé
st.write("---")
st.write("Sistema de Gestão de Obras v1.0 | Desenvolvido com Streamlit e Python")
