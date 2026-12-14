"""
Esse arquivo é um database SQLite que armazena os eventos e alertas do GuardPost.
funciona como um 'siem.db' sem precisar de servidor externo

"""
import json
import sqlite3
from pathlib import Path

CAMINHO_DB = Path(__file__).resolve().parent / "siem.db"

def conectar():
    """cria um banco de dados (se não houver) e garante a existência da tabela de eventos;
    usa do objeto 'con' para executar comandos sql.  
    """
    con = sqlite3.connect(CAMINHO_DB)
    con.row_factory = sqlite3.Row # permite pesquisar as colunas pelo nome
    con.executescript("""
    CREATE TABLE IF NOT EXISTS eventos ( 
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        ip TEXT NOT NULL,
        evento TEXT NOT NULL,
        detalhes TEXT
    );
    
    
    CREATE TABLE IF NOT EXISTS alertas (""
    
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        regra TEXT NOT NULL,
        severidade TEXT NOT NULL,
        ip TEXT,
        detalhes TEXT NOT NULL

    );
    
    CREATE TABLE IF NOT EXISTS leituras (
        arquivo TEXT PRIMARY KEY,
        posicao INTEGER NOT NULL
    )
    """)
    return con

def salvar_evento(con, ev):
    """ Grava um evento normalizado na tabela evento """
    # os ? são preenchidos pelo próprio sqlite contra sql injection
    con.execute(
        "INSERT INTO eventos (timestamp. fonte, tipo, ip, status, rota, original) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (ev["timestamp"], ev["fonte"], ev["tipo"], ev["ip"],
         ev["status"], ev["rota"], ev["original"])
    )

def salvar_alerta(con, alerta):
    """ Grava um alerta e devolve um jason para o arquivo 'alertas.log' """
    con.execute (
        "INSERT INTO alertas (timestamp, regra, severidade, ip, detalhes) VALUES (?, ?, ?, ?, ?)",
        (alerta["timestamp"], alerta["regra"], alerta["severidade"], alerta["ip"], alerta["descricao"]),
    )
    return json.dumps(alerta, ensure_ascii=False)

def ler_posicao(con, arquivo):
    """ Na leitura dos bytes, qual foi o byte que parou na hora de ler o arquivo? """
    linha = con.execute("SELECT posicao FROM leituras WHERE arquivo = ?", (arquivo,)).fetchone()
    return linha["posicao"] if linha else 0

def salvar_posicao(con, arquivo, posicao):
    """ Atualiza o marcador de página do arquivo """
    con.execute(
        "INSERT INTO leituras (arquivo, posicao) VALUES (?, ?)"
        "ON CONFLICT(arquivo) DO UPDATE SET posicao = excluded.posicao",
        (arquivo, posicao),
    )


