import streamlit as st

def aplicar_estilo_abas_pasta():
    """
    Injeta CSS customizado para transformar as abas padrão do Streamlit
    em um visual moderno de 'Pastas do Google' (Material Design Tabs).
    """
    css = """
    <style>
    /* 1. Container que envolve todas as abas (A "Barra de Pastas") */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px !important;
        background-color: #1e1e24 !important;
        padding: 8px !important;
        border-radius: 12px !important;
        border: 1px solid #2d2d38 !important;
        margin-bottom: 25px !important;
    }

    /* 2. Estilo de cada 'Aba/Pasta' inativa */
    .stTabs [data-baseweb="tab"] {
        height: 44px !important;
        background-color: #262630 !important;
        border-radius: 8px !important;
        color: #a0a0b0 !important;
        border: 1px solid #343442 !important;
        padding: 0px 18px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease-in-out !important;
    }

    /* 3. Efeito ao passar o mouse / tocar */
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #323240 !important;
        color: #ffffff !important;
        border-color: #ff4b4b !important;
    }

    /* 4. Estilo da Aba ATIVA (A pasta selecionada) */
    .stTabs [aria-selected="true"] {
        background-color: #ff4b4b !important;
        color: #ffffff !important;
        border-color: #ff4b4b !important;
        box-shadow: 0px 4px 14px rgba(255, 75, 75, 0.4) !important;
    }

    /* 5. Remove a linha vermelha fina padrão do Streamlit */
    .stTabs [data-baseweb="tab-highlight-title"],
    .stTabs [data-baseweb="tab-border"] {
        display: none !important;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)