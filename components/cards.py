import streamlit as st
import pandas as pd
from datetime import datetime
import database as db

def render_card_exercicio(index, exercicio_nome, tipo_treino):
    """
    Renderiza um Card interativo para um exercício individual.
    Muda visualmente para 'Concluído ✅' se já foi realizado hoje.
    """
    df_ultimo = db.obter_ultimo_treino_exercicio(exercicio_nome)
    
    hoje_str = datetime.now().strftime("%Y-%m-%d")
    concluido_hoje = False
    subtitulo = "✨ Novo Exercício / Sem histórico"
    
    if not df_ultimo.empty:
        carga_ant = df_ultimo.iloc[0]['carga_kg']
        reps_ant = df_ultimo.iloc[0]['repeticoes']
        rm_ant = df_ultimo.iloc[0]['rm_1_estimado']
        
        # Converte a data do banco para comparar com o dia de hoje
        data_reg = pd.to_datetime(df_ultimo.iloc[0]['data']).strftime("%Y-%m-%d")
        
        if data_reg == hoje_str:
            concluido_hoje = True
            subtitulo = f"✅ FEITO HOJE! Última: {carga_ant} kg × {reps_ant} reps (1RM: {rm_ant} kg)"
        else:
            subtitulo = f"💡 Último registro ({data_reg}): {carga_ant} kg × {reps_ant} reps"

    # Define o título visual do Card
    if concluido_hoje:
        titulo_card = f"✅ {exercicio_nome} (Concluído)"
    else:
        titulo_card = f"🏋️‍♂️ {exercicio_nome}"

    # Expander interativo
    with st.expander(f"{titulo_card}  \n*{subtitulo}*"):
        if concluido_hoje:
            st.success("🎯 **Exercício realizado hoje!** Caso queira registrar mais uma série extra, use os campos abaixo.")
        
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
            st.toast(f"Série {serie_num} de {exercicio_nome} salva!", icon="✅")
            # Força o recarregamento imediato para a tela mudar o estado para 'Concluído' na hora!
            st.rerun()