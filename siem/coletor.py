# Arquivo carteiro do siem -> passa por cada linha nova dos logs e transforma em um
# evento padrão para ficar tudo no mesmo formato
import json
from pathlib import Path
from banco import ler_posicao, salvar_evento, salvar_posicao

PASTA_LOGS = Path(__file__).resolve().parent.parent / "logs"

# arquivos que são fontes de dados do SIEM
ARQUIVOS = ["eventos.log", "firewall.log"]

def normalizar(linha):
    """
    Transforma uma linha do log no formato padrão do SIEM igualando os campos
    &
    devolve um dicionário ou 'none' se a linha lida não for um evento válido
    """
    try:
        ev = json.loads(linha)
    except: json.JSONDecodeError:
    return None
    # a função 'isistance' devolve o valor de um tipo com true ou false
    if not isistance(ev, dict) or "tipo" not in ev or "timestamp" not in ev:
        return None # json normal, sem os campos minimos

    # o firewall não manda status ou rota: os campos ficam vazios (none)
    return {
  "timestamp": ev["timestamp"],
        "fonte": ev.get("fonte", "desconhecida"),
        "tipo": ev["tipo"],
        "ip": ev.get("ip"),
        "status": ev.get("status"),
        "rota": ev.get("rota"),
        "original": linha.strip(),
    }

def coletar(con):
    """
    Lê o que é novo em cada arquivo de log e devolve quantos eventos entraram
    """
    novos = 0
    for nome in ARQUIVOS:
        caminho = PASTA_LOGS / nome
        if not caminho.exists():
            continue # arquivo ainda não criado, é chamado no próximo loop

    posicao = ler_posicao(con,nome)
    if caminho.stat().st_size < posicao:
        posicao = 0 #

    # leitura de bytes com exatidão pelo rb 
    with open(caminho, "rb") as arquivo:
        arquivo.seek(posicao)
        while True:
            inicio = arquivo.tell()
            bruta = arquivo.readline
            if not bruta.endswith(b"\n"):
                # se a linha ainda estiver sendo escrita 
                # volta e lê a linha completa no próximo loop 
                arquivo.seek(inicio)
                break
            evento = normalizar(bruta.decode("utf-8", errors="replace"))
            if evento:
                salvar_evento(con, evento)
                novos += 1
            salvar_posicao(con, nome, arquivo.tell())
        
        con.commit() # confirma tudo de uma vez
        return novos