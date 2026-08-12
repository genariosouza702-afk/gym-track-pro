import streamlit as st
import time
import database as db
from components.header import render_header_jornada

def render():
    st.subheader("Ficha de Treino")
    
    # Renderiza o header visual da jornada
    proximo_treino, ultimo_treino, dia_nome, hoje_num = render_header_jornada()
    
    opcoes_treino = ["Treino A", "Treino B", "Treino C", "Todos os Exercícios"]
    index_padrao = opcoes_treino.index(proximo_treino) if proximo_treino in opcoes_treino else 0
    
    tipo_treino = st.selectbox(
        "Ficha Selecionada:", 
        opcoes_treino,
        index=index_padrao
    )
    
    filtro = tipo_treino if tipo_treino != "Todos os Exercícios" else None
    df_ex = db.carregar_exercicios(filtro)
    lista_exercicios = df_ex['nome'].tolist() if not df_ex.empty else []
    
    exercicio_selecionado = st.selectbox("Selecione o Exercício:", lista_exercicios)
    
    if exercicio_selecionado:
        df_ultimo = db.obter_ultimo_treino_exercicio(exercicio_selecionado)
        if not df_ultimo.empty:
            carga_ant = df_ultimo.iloc[0]['carga_kg']
            reps_ant = df_ultimo.iloc[0]['repeticoes']
            rm_ant = df_ultimo.iloc[0]['rm_1_estimado']
            st.info(f"💡 **Último registro:** {carga_ant} kg × {reps_ant} reps (1RM est: **{rm_ant} kg**)")
        else:
            st.caption("Primeira vez executando este exercício!")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            serie_num = st.number_input("Série Nº", min_value=1, max_value=10, value=1, step=1)
        with col2:
            carga = st.number_input("Carga (kg)", min_value=0.0, max_value=500.0, value=10.0, step=2.5)
        with col3:
            reps = st.number_input("Reps Target (3x15)", min_value=1, max_value=100, value=15, step=1)
            
        rpe = st.slider("Percepção de Esforço (RPE 1-10)", min_value=1.0, max_value=10.0, value=8.0, step=0.5)

        rm_preview = db.calcular_1rm(carga, reps)
        cal_preview = db.calcular_calorias(carga, reps, rpe)
        
        st.caption(f"🔥 **1RM Estimado:** {rm_preview} kg | 💥 **Gasto da Série:** ~{cal_preview} kcal")

        if st.button("🚀 Registrar Série", use_container_width=True, type="primary"):
            db.registrar_serie(tipo_treino, exercicio_selecionado, serie_num, carga, reps, rpe)
            st.toast(f"Série {serie_num} salva! (+{cal_preview} kcal)", icon="✅")

    st.divider()
    
    st.subheader("⏱️ Descanso Entre Séries")
    col_tempo1, col_tempo2 = st.columns(2)
    with col_tempo1:
        tempo_descanso = st.selectbox("Tempo (segundos):", [30, 45, 60, 90, 120], index=2)
    with col_tempo2:
        if st.button("▶️ Iniciar Timer", use_container_width=True):
            placeholder = st.empty()
            progress_bar = st.progress(1.0)
            for seg in range(tempo_descanso, 0, -1):
                placeholder.metric("Tempo Restante", f"{seg}s")
                progress_bar.progress(seg / tempo_descanso)
                time.sleep(1)
            placeholder.success("🔥 Bora pra próxima série!")
            st.toast("Tempo esgotado!", icon="⏰")