import streamlit as st
from datetime import datetime
import database as db

def render_header_jornada():
    dias_semana_pt = {
        0: "Segunda-feira",
        1: "Terça-feira",
        2: "Quarta-feira",
        3: "Quinta-feira",
        4: "Sexta-feira",
        5: "Sábado",
        6: "Domingo"
    }

    hoje_num = datetime.now().weekday()
    dia_nome = dias_semana_pt[hoje_num]
    proximo_treino, ultimo_treino = db.obter_proximo_treino_recomendado()

    if hoje_num in [5, 6]:
        st.info(f"📅 **Hoje é {dia_nome}!** Fim de semana sem treino na rotina. Aproveite para descansar! 🧘‍♂️")
    else:
        if ultimo_treino:
            st.success(f"🎯 **Hoje é {dia_nome}!** Seu último treino foi o **{ultimo_treino}**.\n\nNa sequência **A ➔ B ➔ C**, hoje é dia de **{proximo_treino}**! 🔥")
        else:
            st.success(f"🚀 **Hoje é {dia_nome}!** Bora começar o projeto! Treino recomendado de hoje: **{proximo_treino}**.")

    return proximo_treino, ultimo_treino, dia_nome, hoje_num