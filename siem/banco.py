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
        ip TEXT NOT NULL,
        alerta TEXT NOT NULL,
        detalhes TEXT

    );
    
    CREATE TABLE IF NOT EXISTS leituras (
        arquivo TEXT PRIMARY KEY,
        posicao INTEGER NOT NULL
    );
    """)
    return con