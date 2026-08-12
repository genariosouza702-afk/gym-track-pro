import os
import sqlite3
import pandas as pd
from datetime import datetime

# Garante o caminho absoluto correto dentro do servidor Linux do Streamlit Cloud
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "gym.db")

def get_connection():
    # check_same_thread=False evita travamentos de concorrência por causa das threads do Streamlit
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def init_db():
    """Inicializa as tabelas no SQLite se não existirem."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabela de Exercícios Cadastrados
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exercicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT UNIQUE NOT NULL,
            grupo_muscular TEXT NOT NULL
        )
    """)
    
    # Tabela de Registros de Treino (Logs de Séries)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS treinos_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            nome_treino TEXT NOT NULL,
            exercicio TEXT NOT NULL,
            serie INTEGER NOT NULL,
            carga_kg REAL NOT NULL,
            repeticoes INTEGER NOT NULL,
            rpe REAL
        )
    """)
    
    # Insere alguns exercícios padrão se a tabela estiver vazia
    cursor.execute("SELECT COUNT(*) FROM exercicios")
    if cursor.fetchone()[0] == 0:
        exercicios_padrao = [
            ("Supino Reto com Barra", "Peito"),
            ("Supino Inclinado com Halteres", "Peito"),
            ("Crossover", "Peito"),
            ("Tríceps Corda", "Tríceps"),
            ("Tríceps Testa", "Tríceps"),
            ("Puxada Alta", "Costas"),
            ("Remada Curvada", "Costas"),
            ("Rosca Direta", "Bíceps"),
            ("Rosca Martelo", "Bíceps"),
            ("Agachamento Livre", "Pernas"),
            ("Leg Press 45°", "Pernas"),
            ("Desenvolvimento com Halteres", "Ombros")
        ]
        cursor.executemany("INSERT INTO exercicios (nome, grupo_muscular) VALUES (?, ?)", exercicios_padrao)
    
    conn.commit()
    conn.close()

# --- Funções com Pandas ---

def carregar_exercicios():
    """Retorna o cadastro de exercícios como um DataFrame do Pandas."""
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM exercicios ORDER BY grupo_muscular, nome", conn)
    conn.close()
    return df

def adicionar_exercicio(nome, grupo_muscular):
    """Adiciona um novo exercício ao banco."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO exercicios (nome, grupo_muscular) VALUES (?, ?)", (nome, grupo_muscular))
        conn.commit()
        res = True
    except sqlite3.IntegrityError:
        res = False
    conn.close()
    return res

def registrar_serie(nome_treino, exercicio, serie, carga, reps, rpe=None):
    """Salva uma série executada no log de treinos."""
    conn = get_connection()
    data_hoje = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO treinos_log (data, nome_treino, exercicio, serie, carga_kg, repeticoes, rpe)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (data_hoje, nome_treino, exercicio, serie, carga, reps, rpe))
    conn.commit()
    conn.close()

def obter_historico():
    """Retorna todo o histórico de treinos em DataFrame Pandas."""
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM treinos_log ORDER BY id DESC", conn)
    conn.close()
    if not df.empty:
        df['data'] = pd.to_datetime(df['data'])
    return df

def obter_ultimo_treino_exercicio(exercicio):
    """Retorna o último registro de um exercício específico para referência rápida de carga."""
    conn = get_connection()
    query = """
        SELECT carga_kg, repeticoes, data 
        FROM treinos_log 
        WHERE exercicio = ? 
        ORDER BY id DESC LIMIT 1
    """
    df = pd.read_sql_query(query, conn, params=(exercicio,))
    conn.close()
    return df