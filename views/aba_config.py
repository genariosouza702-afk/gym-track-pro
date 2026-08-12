import streamlit as st
import database as db

def render():
    st.subheader("Cadastrar Novo Exercício")
    novo_nome = st.text_input("Nome do Exercício:")
    novo_grupo = st.selectbox("Grupo Muscular:", ["Peito", "Costas", "Pernas", "Ombros", "Bíceps", "Tríceps", "Core", "Cardio"])
    novo_treino = st.selectbox("Vincular à Ficha:", ["Treino A", "Treino B", "Treino C", "Treino Customizado"])
    
    if st.button("➕ Adicionar Exercício", use_container_width=True):
        if novo_nome.strip():
            if db.adicionar_exercicio(novo_nome.strip(), novo_grupo, novo_treino):
                st.success(f"'{novo_nome}' adicionado!")
                st.rerun()
            else:
                st.error("Exercício já cadastrado.")