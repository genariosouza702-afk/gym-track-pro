import streamlit as st
import database as db
from components.styles import aplicar_estilo_abas_pasta
from views import aba_treinar, aba_graficos, aba_historico, aba_config

st.set_page_config(
    page_title="GymTrack Pro - Lab 🧪",
    page_icon="🏋️‍♂️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Inicializa o banco de dados
db.init_db()

# Aplica o visual de Pastas estilo Google nas Abas 🔥
aplicar_estilo_abas_pasta()

st.title("🏋️‍♂️ GymTrack Pro 🧪")

tab1, tab2, tab3, tab4 = st.tabs([
    "⚡ Treinar", 
    "📈 Evolução & 1RM", 
    "📜 Histórico", 
    "⚙️ Exercícios"
])

with tab1:
    aba_treinar.render()

with tab2:
    aba_graficos.render()

with tab3:
    aba_historico.render()

with tab4:
    aba_config.render()