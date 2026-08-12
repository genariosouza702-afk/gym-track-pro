import streamlit as st
import pandas as pd
import plotly.express as px
import time
import database as db

# Configuração da página para focar na experiência Mobile
st.set_page_config(
    page_title="GymTrack Pro",
    page_icon="🏋️‍♂️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Inicializa o banco de dados
db.init_db()

st.title("🏋️‍♂️ GymTrack Pro")

# Abas principais da aplicação
aba_treino, aba_graficos, aba_historico, aba_config = st.tabs([
    "⚡ Treinar", 
    "📈 Evolução", 
    "📜 Histórico", 
    "⚙️ Exercícios"
])

# ---------------------------------------------------------
# ABA 1: REGISTRO DE TREINO E CRONÔMETRO
# ---------------------------------------------------------
with aba_treino:
    st.subheader("Registrar Séries do Treino")
    
    # Seleção de Treino (Ex: Treino A, B, C)
    tipo_treino = st.selectbox("Escolha o Treino:", ["Treino A (Peito/Tríceps)", "Treino B (Costas/Bíceps)", "Treino C (Pernas/Ombros)", "Treino Customizado"])
    
    # Carrega exercícios cadastrados
    df_ex = db.carregar_exercicios()
    lista_exercicios = df_ex['nome'].tolist() if not df_ex.empty else []
    
    exercicio_selecionado = st.selectbox("Selecione o Exercício:", lista_exercicios)
    
    if exercicio_selecionado:
        # Mostra o histórico recente do exercício selecionado
        df_ultimo = db.obter_ultimo_treino_exercicio(exercicio_selecionado)
        if not df_ultimo.empty:
            carga_ant = df_ultimo.iloc[0]['carga_kg']
            reps_ant = df_ultimo.iloc[0]['repeticoes']
            st.info(f"💡 **Última carga registrada:** {carga_ant} kg × {reps_ant} reps")
        else:
            st.caption("Primeira vez registrando este exercício!")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            serie_num = st.number_input("Série Nº", min_value=1, max_value=10, value=1, step=1)
        with col2:
            carga = st.number_input("Carga (kg)", min_value=0.0, max_value=500.0, value=20.0, step=2.5)
        with col3:
            reps = st.number_input("Reps", min_value=1, max_value=100, value=10, step=1)
            
        rpe = st.slider("RPE (Percepção de Esforço 1-10)", min_value=1.0, max_value=10.0, value=8.0, step=0.5)

        if st.button("🚀 Salvar Série", use_container_width=True, type="primary"):
            db.registrar_serie(tipo_treino, exercicio_selecionado, serie_num, carga, reps, rpe)
            st.toast(f"Série {serie_num} de {exercicio_selecionado} salva!", icon="✅")
            st.balloons()
            
    st.divider()
    
    # Cronômetro de Descanso
    st.subheader("⏱️ Cronômetro de Descanso")
    col_tempo1, col_tempo2 = st.columns(2)
    with col_tempo1:
        tempo_descanso = st.selectbox("Tempo de descanso (seg):", [30, 45, 60, 90, 120, 180], index=3)
    with col_tempo2:
        if st.button("▶️ Iniciar Descanso", use_container_width=True):
            placeholder = st.empty()
            progress_bar = st.progress(1.0)
            for seg in range(tempo_descanso, 0, -1):
                placeholder.metric("Tempo Restante", f"{seg}s")
                progress_bar.progress(seg / tempo_descanso)
                time.sleep(1)
            placeholder.success("🔥 Hora de ir pra próxima série!")
            st.toast("Descanso finalizado!", icon="⏰")

# ---------------------------------------------------------
# ABA 2: GRÁFICOS DE EVOLUÇÃO (PANDAS + PLOTLY)
# ---------------------------------------------------------
with aba_graficos:
    st.subheader("Análise de Carga e Volume")
    df_hist = db.obter_historico()
    
    if not df_hist.empty:
        ex_grafico = st.selectbox("Filtrar por Exercício:", df_hist['exercicio'].unique())
        
        # Filtragem com Pandas
        df_ex_filtrado = df_hist[df_hist['exercicio'] == ex_grafico].copy()
        df_ex_filtrado['Volume_Total'] = df_ex_filtrado['carga_kg'] * df_ex_filtrado['repeticoes']
        
        # Agrupando por data para ver carga máxima do dia
        df_agrupado = df_ex_filtrado.groupby(df_ex_filtrado['data'].dt.date).agg({
            'carga_kg': 'max',
            'Volume_Total': 'sum'
        }).reset_index()
        
        st.markdown("#### Progressão de Carga Máxima (kg)")
        fig_carga = px.line(df_agrupado, x='data', y='carga_kg', markers=True, 
                            title=f"Evolução de Carga - {ex_grafico}",
                            labels={'data': 'Data', 'carga_kg': 'Carga Máxima (kg)'})
        st.plotly_chart(fig_carga, use_container_width=True)
        
        st.markdown("#### Volume Total de Treino (Carga x Repetições)")
        fig_vol = px.bar(df_agrupado, x='data', y='Volume_Total', 
                         labels={'data': 'Data', 'Volume_Total': 'Volume Total (kg)'},
                         color_discrete_sequence=['#FF4B4B'])
        st.plotly_chart(fig_vol, use_container_width=True)
    else:
        st.warning("Nenhum treino registrado ainda para gerar gráficos.")

# ---------------------------------------------------------
# ABA 3: HISTÓRICO COMPLETO
# ---------------------------------------------------------
with aba_historico:
    st.subheader("Seu Histórico de Treinos")
    df_hist = db.obter_historico()
    
    if not df_hist.empty:
        st.dataframe(
            df_hist[['data', 'nome_treino', 'exercicio', 'serie', 'carga_kg', 'repeticoes', 'rpe']],
            use_container_width=True,
            hide_index=True
        )
        
        # Botão para baixar relatório em CSV via Pandas
        csv = df_hist.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Baixar Histórico em CSV",
            data=csv,
            file_name="historico_treinos.csv",
            mime="text/csv"
        )
    else:
        st.info("Nenhum registro encontrado.")

# ---------------------------------------------------------
# ABA 4: GERENCIAR EXERCÍCIOS
# ---------------------------------------------------------
with aba_config:
    st.subheader("Cadastrar Novo Exercício")
    
    novo_nome = st.text_input("Nome do Exercício:")
    novo_grupo = st.selectbox("Grupo Muscular:", ["Peito", "Costas", "Pernas", "Ombros", "Bíceps", "Tríceps", "Core/Abdômen", "Cardio"])
    
    if st.button("➕ Adicionar Exercício", use_container_width=True):
        if novo_nome.strip():
            sucesso = db.adicionar_exercicio(novo_nome.strip(), novo_grupo)
            if sucesso:
                st.success(f"'{novo_nome}' adicionado com sucesso!")
                st.rerun()
            else:
                st.error("Exercício já cadastrado.")
        else:
            st.warning("Preencha o nome do exercício.")
            
    st.divider()
    st.markdown("#### Exercícios Atuais")
    st.dataframe(db.carregar_exercicios()[['nome', 'grupo_muscular']], use_container_width=True, hide_index=True)