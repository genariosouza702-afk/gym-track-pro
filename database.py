import os
import sqlite3
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "gym.db")

def get_connection():
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Mantem as tabelas prontas sem apagar os dados toda hora
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exercicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT UNIQUE NOT NULL,
            grupo_muscular TEXT NOT NULL,
            treino_padrao TEXT
        )
    """)
    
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
            rm_1_estimado REAL,
            calorias_estimadas REAL
        )
    """)
    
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

def calcular_1rm(carga, reps):
    if reps == 1:
        return carga
    return round(carga * (1 + reps / 30.0), 2)

def calcular_calorias(carga, reps, rpe=8.0):
    rpe = rpe if rpe else 8.0
    calorias = ((carga * reps * 0.012) + (reps * 0.4)) * (rpe / 8.0)
    return round(calorias, 2)

def carregar_exercicios(treino_filtro=None):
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
    conn = get_connection()
    data_hoje = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    rm_1 = calcular_1rm(carga, reps)
    cals = calcular_calorias(carga, reps, rpe)
    
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO treinos_log (data, nome_treino, exercicio, serie, carga_kg, repeticoes, rpe, rm_1_estimado, calorias_estimadas)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (data_hoje, nome_treino, exercicio, serie, carga, reps, rpe, rm_1, cals))
    conn.commit()
    conn.close()

def obter_historico():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM treinos_log ORDER BY id DESC", conn)
    conn.close()
    if not df.empty:
        df['data'] = pd.to_datetime(df['data'])
    return df

def obter_ultimo_treino_exercicio(exercicio):
    conn = get_connection()
    query = """
        SELECT carga_kg, repeticoes, data, rm_1_estimado 
        FROM treinos_log 
        WHERE exercicio = ? 
        ORDER BY id DESC LIMIT 1
    """
    df = pd.read_sql_query(query, conn, params=(exercicio,))
    conn.close()
    return df

def obter_proximo_treino_recomendado():
    """Calcula o treino correto: se o banco estiver vazio, usa a escala de Segunda a Sexta."""
    conn = get_connection()
    query = "SELECT nome_treino FROM treinos_log WHERE nome_treino IN ('Treino A', 'Treino B', 'Treino C') ORDER BY id DESC LIMIT 1"
    cursor = conn.cursor()
    cursor.execute(query)
    resultado = cursor.fetchone()
    conn.close()
    
    sequencia = {
        "Treino A": "Treino B",
        "Treino B": "Treino C",
        "Treino C": "Treino A"
    }
    
    # 1. Se já existir registro no banco, pega o próximo da sequência
    if resultado:
        ultimo_treino = resultado[0]
        proximo_treino = sequencia.get(ultimo_treino, "Treino A")
        return proximo_treino, ultimo_treino
    
    # 2. Se o banco estiver vazio, usa o dia da semana como ponto de partida (Quarta = Treino C)
    hoje_num = datetime.now().weekday()  # 0=Seg, 1=Ter, 2=Qua, 3=Qui, 4=Sex
    escala_padrao = {
        0: "Treino A",  # Segunda
        1: "Treino B",  # Terça
        2: "Treino C",  # Quarta (HOJE!)
        3: "Treino A",  # Quinta
        4: "Treino B",  # Sexta
        5: "Treino A",  # Sábado
        6: "Treino A"   # Domingo
    }
    return escala_padrao.get(hoje_num, "Treino C"), None