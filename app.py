import streamlit as st
import pandas as pd
import plotly.express as px
import time
from datetime import datetime
import database as db

st.set_page_config(
    page_title="GymTrack Pro - Lab 🧪",
    page_icon="🏋️‍♂️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Inicializa o banco de dados
db.init_db()

# --- LÓGICA DE DANIEL: SEQUÊNCIA A -> B -> C (EXCETO FIM DE SEMANA) ---
dias_semana_pt = {
    0: "Segunda-feira",
    1: "Terça-feira",
    2: "Quarta-feira",
    3: "Quinta-feira",
    4: "Sexta-feira",
    5: "Sábado",
    6: "Domingo"
}

hoje_num = datetime.now().weekday()  # 0=Segunda, 6=Domingo
dia_nome = dias_semana_pt[hoje_num]

proximo_treino, ultimo_treino = db.obter_proximo_treino_recomendado()

st.title("🏋️‍♂️ GymTrack Pro 🧪")

# Banner Dinâmico Inteligente
if hoje_num in [5, 6]:
    st.info(f"📅 **Hoje é {dia_nome}!** Fim de semana sem treino na rotina. Aproveite para descansar! 🧘‍♂️")
else:
    if ultimo_treino:
        st.success(f"🎯 **Hoje é {dia_nome}!** Seu último treino registrado foi o **{ultimo_treino}**.\n\nNa sequência **A ➔ B ➔ C**, hoje é dia de **{proximo_treino}**! 🔥")
    else:
        st.success(f"🚀 **Hoje é {dia_nome}!** Bora começar o projeto! Treino recomendado de hoje: **{proximo_treino}**.")

aba_treino, aba_graficos, aba_historico, aba_config = st.tabs([
    "⚡ Treinar", 
    "📈 Evolução & 1RM", 
    "📜 Histórico", 
    "⚙️ Exercícios"
])

# ---------------------------------------------------------
# ABA 1: REGISTRO DE TREINO
# ---------------------------------------------------------
with aba_treino:
    st.subheader("Ficha de Treino")
    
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

# ---------------------------------------------------------
# ABA 2: MÉTRICAS E 1RM
# ---------------------------------------------------------
with aba_graficos:
    st.subheader("Análise de Performance e Carga")
    df_hist = db.obter_historico()
    
    if not df_hist.empty:
        total_vol = (df_hist['carga_kg'] * df_hist['repeticoes']).sum()
        total_cals = df_hist['calorias_estimadas'].sum()
        
        col_m1, col_m2 = st.columns(2)
        col_m1.metric("Volume Total Movido", f"{total_vol:,.0f} kg")
        col_m2.metric("Calorias Totais Estimadas", f"{total_cals:,.1f} kcal")
        
        st.divider()
        
        ex_grafico = st.selectbox("Selecione o Exercício para Ver a Progressão de 1RM:", df_hist['exercicio'].unique())
        
        df_ex_filtrado = df_hist[df_hist['exercicio'] == ex_grafico].copy()
        
        fig_1rm = px.line(
            df_ex_filtrado, x='data', y='rm_1_estimado', markers=True,
            title=f"Evolução da Força (1RM Estimado) - {ex_grafico}",
            labels={'data': 'Data', 'rm_1_estimado': '1RM Estimado (kg)'}
        )
        st.plotly_chart(fig_1rm, use_container_width=True)
        
    else:
        st.warning("Nenhum treino registrado ainda.")

# ---------------------------------------------------------
# ABA 3: HISTÓRICO COMPLETO
# ---------------------------------------------------------
with aba_historico:
    st.subheader("Histórico Completo")
    df_hist = db.obter_historico()
    
    if not df_hist.empty:
        st.dataframe(
            df_hist[['data', 'nome_treino', 'exercicio', 'serie', 'carga_kg', 'repeticoes', 'rm_1_estimado', 'calorias_estimadas']],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Nenhum registro encontrado.")

# ---------------------------------------------------------
# ABA 4: GERENCIAR EXERCÍCIOS
# ---------------------------------------------------------
with aba_config:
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