import streamlit as st
import pandas as pd
import sys
import os

# Adicionar o diretório atual ao path para importar módulos
sys.path.append(os.path.dirname(__file__))

from gestao_obras.cadastros.cadastro_obras import (
    inicializar_arquivo, listar_obras_com_indice, cadastrar_obra
)
from gestao_obras.cadastros.cadastro_produtos import (
    inicializar_arquivo_produtos, listar_produtos_com_indice, cadastrar_produto
)
from gestao_obras.lancamentos.lancamentos_obras import (
    inicializar_arquivo_lancamentos, listar_lancamentos, cadastrar_lancamento
)
from gestao_obras.relatorios.relatorios_obras import (
    relatorio_resumo, relatorio_detalhado, relatorio_por_familia
)

# Inicializar bancos
inicializar_arquivo()
inicializar_arquivo_produtos()
inicializar_arquivo_lancamentos()

# Configuração da página
st.set_page_config(page_title="Sistema de Gestão de Obras", page_icon="🏗️", layout="wide")

# Título
st.title("🏗️ Sistema de Gestão de Obras - Web")

# Menu lateral
menu = st.sidebar.selectbox("Navegar", ["🏠 Início", "📝 Cadastros", "📊 Lançamentos", "📈 Relatórios"])

if menu == "🏠 Início":
    st.header("Bem-vindo ao Sistema de Gestão de Obras")
    st.write("Use o menu lateral para navegar pelas funcionalidades.")
    st.write("Este é um sistema para gerenciar obras, produtos e lançamentos.")

elif menu == "📝 Cadastros":
    st.header("Gerenciar Cadastros")
    sub_menu = st.selectbox("Selecione uma opção", ["Cadastrar Obra", "Listar Obras", "Cadastrar Produto", "Listar Produtos"])

    if sub_menu == "Cadastrar Obra":
        st.subheader("Cadastrar Nova Obra")
        with st.form("obra_form"):
            codigo = st.text_input("Código da Obra")
            nome = st.text_input("Nome da Obra")
            local = st.text_input("Local da Obra")
            submitted = st.form_submit_button("Cadastrar")
            if submitted:
                if codigo and nome and local:
                    # Simular input_func para cadastrar_obra
                    inputs = [codigo, nome, local]
                    index = 0
                    def mock_input(prompt):
                        result = inputs[index]
                        index += 1
                        return result
                    cadastrar_obra(mock_input)
                    st.success("Obra cadastrada com sucesso!")
                else:
                    st.error("Preencha todos os campos.")

    elif sub_menu == "Listar Obras":
        st.subheader("Lista de Obras Cadastradas")
        obras = listar_obras_com_indice()
        if obras:
            df = pd.DataFrame(obras)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("Nenhuma obra cadastrada.")

    elif sub_menu == "Cadastrar Produto":
        st.subheader("Cadastrar Novo Produto")
        with st.form("produto_form"):
            codigo = st.text_input("Código do Produto")
            nome = st.text_input("Nome do Produto")
            familia = st.text_input("Família do Produto")
            submitted = st.form_submit_button("Cadastrar")
            if submitted:
                if codigo and nome and familia:
                    inputs = [codigo, nome, familia]
                    index = 0
                    def mock_input(prompt):
                        result = inputs[index]
                        index += 1
                        return result
                    cadastrar_produto(mock_input)
                    st.success("Produto cadastrado com sucesso!")
                else:
                    st.error("Preencha todos os campos.")

    elif sub_menu == "Listar Produtos":
        st.subheader("Lista de Produtos Cadastrados")
        produtos = listar_produtos_com_indice()
        if produtos:
            df = pd.DataFrame(produtos)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("Nenhum produto cadastrado.")

elif menu == "📊 Lançamentos":
    st.header("Gerenciar Lançamentos")
    sub_menu = st.selectbox("Selecione uma opção", ["Cadastrar Lançamento", "Listar Lançamentos"])

    if sub_menu == "Cadastrar Lançamento":
        st.subheader("Cadastrar Novo Lançamento")
        with st.form("lancamento_form"):
            obra = st.text_input("Obra")
            produto = st.text_input("Produto")
            quantidade = st.number_input("Quantidade", min_value=0.0)
            valor_unitario = st.number_input("Valor Unitário", min_value=0.0)
            submitted = st.form_submit_button("Cadastrar")
            if submitted:
                if obra and produto and quantidade > 0 and valor_unitario > 0:
                    # Adaptar para cadastrar_lancamento
                    st.info("Funcionalidade em desenvolvimento.")
                else:
                    st.error("Preencha todos os campos corretamente.")

    elif sub_menu == "Listar Lançamentos":
        st.subheader("Lista de Lançamentos")
        # Adaptar listar_lancamentos
        st.info("Funcionalidade em desenvolvimento.")

elif menu == "📈 Relatórios":
    st.header("Gerar Relatórios")
    sub_menu = st.selectbox("Selecione um relatório", ["Relatório Resumo", "Relatório Detalhado", "Relatório por Família"])

    if sub_menu == "Relatório Resumo":
        st.subheader("Relatório Resumo Financeiro")
        obras = listar_obras_com_indice()
        if obras:
            obra_selecionada = st.selectbox("Selecione uma obra", [o['nome'] for o in obras])
            if st.button("Gerar Relatório"):
                # Adaptar relatorio_resumo
                st.info("Relatório gerado (simulado).")
        else:
            st.warning("Nenhuma obra cadastrada.")

    # Adicionar outros relatórios similarmente

# Rodapé
st.write("---")
st.write("Sistema desenvolvido com Streamlit | Versão 1.0")