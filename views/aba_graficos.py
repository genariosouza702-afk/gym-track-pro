import streamlit as st
import plotly.express as px
import database as db

def render():
    st.subheader("Análise de Performance e Carga")
    
    try:
        df_hist = db.obter_historico()
        
        if not df_hist.empty:
            total_vol = (df_hist['carga_kg'] * df_hist['repeticoes']).sum()
            total_cals = df_hist['calorias_estimadas'].sum()
            
            col_m1, col_m2 = st.columns(2)
            col_m1.metric("Volume Total Movido", f"{total_vol:,.0f} kg")
            col_m2.metric("Calorias Totais Estimadas", f"{total_cals:,.1f} kcal")
            
            st.divider()
            
            # Adicionada a key="select_ex_grafico" para evitar conflito de IDs
            ex_grafico = st.selectbox(
                "Selecione o Exercício para Ver a Progressão de 1RM:", 
                df_hist['exercicio'].unique(),
                key="select_ex_grafico"
            )
            
            df_ex_filtrado = df_hist[df_hist['exercicio'] == ex_grafico].copy()
            
            fig_1rm = px.line(
                df_ex_filtrado, x='data', y='rm_1_estimado', markers=True,
                title=f"Evolução da Força (1RM Estimado) - {ex_grafico}",
                labels={'data': 'Data', 'rm_1_estimado': '1RM Estimado (kg)'}
            )
            st.plotly_chart(fig_1rm, use_container_width=True)
            
        else:
            st.warning("Nenhum treino registrado ainda.")
    except Exception:
        st.info("Cadastre e registre treinos para visualizar os gráficos de evolução.")