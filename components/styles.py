import streamlit as st

def aplicar_estilo_abas_pasta():
    """
    Injeta CSS customizado para transformar as abas padrão do Streamlit
    em um visual de 'Pastas do Google' (Material Design Tabs).
    """
    css = """
    <style>
    /* Estilização do Container das Abas */
    div[data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #1e1e24;
        padding: 8px 12px;
        border-radius: 12px;
        border: 1px solid #2d2d38;
        margin-bottom: 20px;
    }

    /* Estilo de cada Aba (Estado Normal) */
    button[data-baseweb="tab"] {
        height: 42px;
        border-radius: 8px !important;
        background-color: transparent;
        color: #a0a0b0 !important;
        border: none !important;
        font-weight: 600;
        transition: all 0.2s ease-in-out;
        padding: 0px 16px !important;
    }

    /* Efeito Hover (ao passar o mouse / tocar no celular) */
    button[data-baseweb="tab"]:hover {
        background-color: #2b2b36 !important;
        color: #ffffff !important;
    }

    /* Estilo da Aba ATIVA (A 'pasta' selecionada) */
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #ff4b4b !important; /* Cor de destaque (Primary) */
        color: #ffffff !important;
        box-shadow: 0px 4px 12px rgba(255, 75, 75, 0.3);
    }

    /* Oculta a linha vermelha padrão do Streamlit embaixo das abas */
    div[data-baseweb="tab-border"] {
        display: none;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)