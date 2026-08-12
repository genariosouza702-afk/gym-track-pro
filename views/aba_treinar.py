import streamlit as st
import time
import database as db
from components.header import render_header_jornada
from components.cards import render_card_exercicio

def render():
    # Renderiza o header visual da jornada (Banner do Dia)
    proximo_treino, ultimo_treino, dia_nome, hoje_num = render_header_jornada()
    
    st.divider()
    
    # Seleção da Ficha
    col_sel1, col_sel2 = st.columns([2, 1])
    with col_sel1:
        opcoes_treino = ["Treino A", "Treino B", "Treino C", "Todos os Exercícios"]
        index_padrao = opcoes_treino.index(proximo_treino) if proximo_treino in opcoes_treino else 0
        
        tipo_treino = st.selectbox(
            "📋 Selecione a Ficha:", 
            opcoes_treino,
            index=index_padrao,
            key="select_ficha_treino"
        )
    
    filtro = tipo_treino if tipo_treino != "Todos os Exercícios" else None
    df_ex = db.carregar_exercicios(filtro)
    
    st.subheader(f"💪 Ficha {tipo_treino}")
    
    if not df_ex.empty:
        # Renderiza os Cards de todos os exercícios da ficha em formato Checklist/Cards!
        for idx, row in df_ex.iterrows():
            render_card_exercicio(idx, row['nome'], tipo_treino)
    else:
        st.warning("Nenhum exercício cadastrado nesta ficha ainda.")

    st.divider()
    
    # Cronômetro / Timer no final da tela
    st.subheader("⏱️ Timer de Descanso")
    col_tempo1, col_tempo2 = st.columns([2, 1])
    with col_tempo1:
        tempo_descanso = st.selectbox("Tempo de descanso (segundos):", [30, 45, 60, 90, 120], index=2, key="timer_descanso")
    with col_tempo2:
        st.write("") # Espaçamento
        if st.button("▶️ Iniciar Timer", use_container_width=True):
            placeholder = st.empty()
            progress_bar = st.progress(1.0)
            for seg in range(tempo_descanso, 0, -1):
                placeholder.metric("Tempo Restante", f"{seg}s")
                progress_bar.progress(seg / tempo_descanso)
                time.sleep(1)
            placeholder.success("🔥 Bora pra próxima série!")
            st.toast("Tempo esgotado!", icon="⏰")