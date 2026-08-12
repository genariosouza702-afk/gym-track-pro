import streamlit as st
import time
from datetime import datetime
import database as db
from components.header import render_header_jornada
from components.cards import render_card_exercicio

def render():
    # Renderiza o header visual da jornada (Banner do Dia)
    proximo_treino, ultimo_treino, dia_nome, hoje_num = render_header_jornada()
    
    st.divider()
    
    # Seleção da Ficha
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
    
    # --- CÁLCULO DE PROGRESSO DO DIA ---
    df_hist = db.obter_historico()
    hoje_str = datetime.now().strftime("%Y-%m-%d")
    
    ex_concluidos_hoje = 0
    total_exercicios = len(df_ex) if not df_ex.empty else 0
    
    if not df_hist.empty and total_exercicios > 0:
        # Filtra apenas os treinos registrados hoje no banco
        df_hoje = df_hist[df_hist['data'].dt.strftime("%Y-%m-%d") == hoje_str]
        exercicios_feitos_hoje = df_hoje['exercicio'].unique()
        
        # Conta quantos exercícios da ficha atual já foram feitos hoje
        ex_concluidos_hoje = len(df_ex[df_ex['nome'].isin(exercicios_feitos_hoje)])

    st.subheader(f"💪 Exercícios do {tipo_treino}")
    
    # Barra de Progresso Visual
    if total_exercicios > 0:
        porcentagem = ex_concluidos_hoje / total_exercicios
        st.progress(porcentagem)
        st.caption(f"📊 Progresso de hoje: **{ex_concluidos_hoje} de {total_exercicios}** exercícios concluídos ({int(porcentagem * 100)}%)")
        st.write("")

    # Renderiza os Cards dos Exercícios
    if not df_ex.empty:
        for idx, row in df_ex.iterrows():
            render_card_exercicio(idx, row['nome'], tipo_treino)
            
        st.write("")
        # Botão de Finalizar Treino com Balões 🎈
        if st.button("🏁 Finalizar Treino do Dia", use_container_width=True, type="primary"):
            st.balloons()
            st.toast("Treino concluído com sucesso! Excelente trabalho! 💪🔥", icon="🏆")
    else:
        st.warning("Nenhum exercício cadastrado nesta ficha ainda.")

    st.divider()
    
    # Timer no final da tela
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