import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import database as db
from components.header import render_header_jornada

def render():
    st.subheader("👋 Bem-vindo ao GymTrack Pro!")
    
    # Renderiza o cabeçalho de sugestão de treino do dia
    proximo_treino, ultimo_treino, dia_nome, hoje_num = render_header_jornada()
    
    st.write("")
    
    # --- CÁLCULO DE MÉTRICAS / KPIs ---
    df_hist = db.obter_historico()
    
    dias_treinados_semana = 0
    volume_total_kg = 0.0
    calorias_totais = 0.0
    ultimo_pr_txt = "Nenhum recorde ainda"
    
    if not df_hist.empty:
        # Converter coluna de data
        df_hist['data_dt'] = pd.to_datetime(df_hist['data'])
        
        # Filtra dados dos últimos 7 dias
        hoje = datetime.now()
        inicio_semana = hoje - timedelta(days=7)
        df_semana = df_hist[df_hist['data_dt'] >= inicio_semana]
        
        # 1. Dias treinados nos últimos 7 dias
        dias_treinados_semana = df_semana['data_dt'].dt.date.nunique()
        
        # 2. Volume Total (Soma de Carga x Repetições)
        volume_total_kg = (df_hist['carga_kg'] * df_hist['repeticoes']).sum()
        
        # 3. Calorias totais estimadas
        if 'calorias' in df_hist.columns:
            calorias_totais = df_hist['calorias'].sum()
            
        # 4. Maior 1RM (Recorde Pessoal)
        if 'rm_1_estimado' in df_hist.columns and not df_hist.empty:
            pr_row = df_hist.loc[df_hist['rm_1_estimado'].idxmax()]
            ultimo_pr_txt = f"{pr_row['exercicio']}: **{pr_row['rm_1_estimado']} kg** (1RM)"

    # --- EXIBIÇÃO DAS MÉTRICAS (KPIs) ---
    st.markdown("### 📊 Seu Resumo Geral")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🔥 Frequência (7d)", f"{dias_treinados_semana} dias")
    with col2:
        st.metric("🏋️‍♂️ Volume Total", f"{volume_total_kg:,.0f} kg".replace(",", "."))
    with col3:
        st.metric("💥 Gasto Estimado", f"{calorias_totais:,.0f} kcal".replace(",", "."))
        
    st.info(f"🏆 **Recorde Pessoal Atual:** {ultimo_pr_txt}")
    
    st.divider()
    
    # --- DICAS E ATALHOS RÁPIDOS ---
    st.markdown("### 🚀 Ações Rápidas")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"**Treino de Hoje Sugerido:** `{proximo_treino}`")
        st.caption("Acesse a aba **⚡ Treinar** para registrar suas séries do dia.")
    with col_b:
        st.markdown("**Acompanhe sua Evolução:**")
        st.caption("Acesse a aba **📈 Evolução & 1RM** para visualizar seus gráficos de progresso.")