import os
import sqlite3
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "gym.db")

def get_connection():
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def init_db():
    """Inicializa as tabelas no SQLite e faz migração de schema se necessário."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # --- MIGRAÇÃO AUTOMÁTICA DE SCHEMA ---
    # Verifica se a tabela já existe e se possui a nova coluna 'treino_padrao'
    cursor.execute("PRAGMA table_info(exercicios)")
    colunas = [coluna[1] for coluna in cursor.fetchall()]
    
    # Se a tabela existir mas não tiver a coluna nova, recria para atualizar
    if colunas and 'treino_padrao' not in colunas:
        cursor.execute("DROP TABLE IF EXISTS exercicios")
        cursor.execute("DROP TABLE IF EXISTS treinos_log")
    
    # Tabela de Exercícios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exercicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT UNIQUE NOT NULL,
            grupo_muscular TEXT NOT NULL,
            treino_padrao TEXT
        )
    """)
    
    # Tabela de Log dos Treinos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS treinos_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            nome_treino TEXT NOT NULL,
            exercicio TEXT NOT NULL,
            serie INTEGER NOT NULL,
            carga_kg REAL NOT NULL,
            repeticoes INTEGER NOT NULL,
            rpe REAL,
            1rm_estimado REAL,
            calorias_estimadas REAL
        )
    """)
    
    # Insere a ficha real revisada e corrigida
    cursor.execute("SELECT COUNT(*) FROM exercicios")
    if cursor.fetchone()[0] == 0:
        exercicios_reais = [
            # TREINO A
            ("Esteira Aquecimento 6km/h (10 min)", "Cardio", "Treino A"),
            ("Supino Reto com Barra", "Peito", "Treino A"),
            ("Voador / Peck Deck Máquina", "Peito", "Treino A"),
            ("Cadeira Extensora", "Pernas", "Treino A"),
            ("Cadeira Abdutora", "Pernas", "Treino A"),
            ("Tríceps Pronado no Pulley", "Tríceps", "Treino A"),
            ("Tríceps Testa no Pulley", "Tríceps", "Treino A"),
            ("Cadeira Sóleo (Panturrilha Sentado)", "Pernas", "Treino A"),
            ("Extensão / Flexão Plantar do Pé", "Pernas", "Treino A"),
            ("Abdominal Remador (3x20)", "Core", "Treino A"),
            
            # TREINO B
            ("Puxada Aberta no Pulley", "Costas", "Treino B"),
            ("Remada Aberta no Pulley", "Costas", "Treino B"),
            ("Mesa Flexora", "Pernas", "Treino B"),
            ("Cadeira Flexora", "Pernas", "Treino B"),
            ("Bíceps com Barra Reta", "Bíceps", "Treino B"),
            ("Bíceps Martelo Alternado", "Bíceps", "Treino B"),
            ("Desenvolvimento na Máquina", "Ombros", "Treino B"),
            ("Abdução / Elevação Lateral de Ombros", "Ombros", "Treino B"),
            ("Prancha Vertical Isometria (4x20s)", "Core", "Treino B"),
            
            # TREINO C
            ("Leg Press 45°", "Pernas", "Treino C"),
            ("Hack Machine (Do Rei)", "Pernas", "Treino C"),
            ("Graviton - Pegada Aberta", "Costas", "Treino C"),
            ("Rosca Scott", "Bíceps", "Treino C"),
            ("Agachamento Livre", "Pernas", "Treino C"),
            ("Supino Hammer Declinado", "Peito", "Treino C"),
            ("Remada Baixa / Row", "Costas", "Treino C"),
            ("Abdominal Canivete Alternado (3x20)", "Core", "Treino C")
        ]
        cursor.executemany("INSERT INTO exercicios (nome, grupo_muscular, treino_padrao) VALUES (?, ?, ?)", exercicios_reais)
    
    conn.commit()
    conn.close()

# --- Funções Auxiliares de Cálculo ---

def calcular_1rm(carga, reps):
    """Calcula 1RM Estimado usando a Fórmula de Epley."""
    if reps == 1:
        return carga
    return round(carga * (1 + reps / 30.0), 2)

def calcular_calorias(carga, reps, rpe=8.0):
    """Calcula a estimativa de calorias por série."""
    rpe = rpe if rpe else 8.0
    calorias = ((carga * reps * 0.012) + (reps * 0.4)) * (rpe / 8.0)
    return round(calorias, 2)

# --- Funções com Pandas ---

def carregar_exercicios(treino_filtro=None):
    """Retorna a lista de exercícios filtrada com tratamento defensivo."""
    conn = get_connection()
    if treino_filtro and treino_filtro != "Todos os Exercícios":
        query = "SELECT * FROM exercicios WHERE treino_padrao = ? ORDER BY id"
        df = pd.read_sql_query(query, conn, params=(treino_filtro,))
    else:
        query = "SELECT * FROM exercicios ORDER BY grupo_muscular, nome"
        df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def adicionar_exercicio(nome, grupo_muscular, treino_padrao="Treino Customizado"):
    """Adiciona um novo exercício ao banco."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO exercicios (nome, grupo_muscular, treino_padrao) VALUES (?, ?, ?)", (nome, grupo_muscular, treino_padrao))
        conn.commit()
        res = True
    except sqlite3.IntegrityError:
        res = False
    conn.close()
    return res

def registrar_serie(nome_treino, exercicio, serie, carga, reps, rpe=8.0):
    """Salva uma série executada calculando 1RM e Calorias."""
    conn = get_connection()
    data_hoje = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    rm_1 = calcular_1rm(carga, reps)
    cals = calcular_calorias(carga, reps, rpe)
    
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO treinos_log (data, nome_treino, exercicio, serie, carga_kg, repeticoes, rpe, 1rm_estimado, calorias_estimadas)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (data_hoje, nome_treino, exercicio, serie, carga, reps, rpe, rm_1, cals))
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
    """Retorna a última carga e repetição registradas para um exercício."""
    conn = get_connection()
    query = """
        SELECT carga_kg, repeticoes, data, 1rm_estimado 
        FROM treinos_log 
        WHERE exercicio = ? 
        ORDER BY id DESC LIMIT 1
    """
    df = pd.read_sql_query(query, conn, params=(exercicio,))
    conn.close()
    return df