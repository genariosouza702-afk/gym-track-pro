import streamlit as st
import database as db

def render():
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