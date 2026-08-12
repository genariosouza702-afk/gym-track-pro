import streamlit as st
import database as db

def render_card_exercicio(index, exercicio_nome, tipo_treino):
    """
    Renderiza um Card interativo para um exercício individual.
    """
    # Consulta o último treino registrado para este exercício
    df_ultimo = db.obter_ultimo_treino_exercicio(exercicio_nome)
    
    if not df_ultimo.empty:
        carga_ant = df_ultimo.iloc[0]['carga_kg']
        reps_ant = df_ultimo.iloc[0]['repeticoes']
        rm_ant = df_ultimo.iloc[0]['rm_1_estimado']
        subtitulo = f"💡 Último: {carga_ant} kg × {reps_ant} reps (1RM: {rm_ant} kg)"
    else:
        subtitulo = "✨ Novo Exercício / Sem histórico"

    # Título do Card
    titulo_card = f"🏋️‍♂️ {exercicio_nome}"

    # Expander interativo para cada exercício
    with st.expander(f"{titulo_card}  \n*{subtitulo}*"):
        st.caption(f"**Treino Vinculado:** {tipo_treino}")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            serie_num = st.number_input(
                "Série Nº", 
                min_value=1, max_value=10, value=1, step=1,
                key=f"serie_{index}_{exercicio_nome}"
            )
        with col2:
            carga_padrao = float(df_ultimo.iloc[0]['carga_kg']) if not df_ultimo.empty else 10.0
            carga = st.number_input(
                "Carga (kg)", 
                min_value=0.0, max_value=500.0, value=carga_padrao, step=2.5,
                key=f"carga_{index}_{exercicio_nome}"
            )
        with col3:
            reps_padrao = int(df_ultimo.iloc[0]['repeticoes']) if not df_ultimo.empty else 12
            reps = st.number_input(
                "Reps", 
                min_value=1, max_value=100, value=reps_padrao, step=1,
                key=f"reps_{index}_{exercicio_nome}"
            )
            
        rpe = st.slider(
            "RPE (Esforço 1-10)", 
            min_value=1.0, max_value=10.0, value=8.0, step=0.5,
            key=f"rpe_{index}_{exercicio_nome}"
        )

        rm_preview = db.calcular_1rm(carga, reps)
        cal_preview = db.calcular_calorias(carga, reps, rpe)
        
        st.caption(f"🔥 **1RM Est:** {rm_preview} kg | 💥 **Gasto:** ~{cal_preview} kcal")

        if st.button(f"✅ Registrar Série {serie_num}", key=f"btn_{index}_{exercicio_nome}", use_container_width=True, type="primary"):
            db.registrar_serie(tipo_treino, exercicio_nome, serie_num, carga, reps, rpe)
            st.toast(f"Série {serie_num} de {exercicio_nome} salva! (+{cal_preview} kcal)", icon="✅")