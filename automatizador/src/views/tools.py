import re, logging, datetime, traceback, json
from configparser import RawConfigParser
from cryptography.fernet import Fernet
from tkinter import StringVar

logging.disable(level = (logging.DEBUG))

LOCALCONFIG = "config/config.ini"
LOCALERROR = "config/errors.log"

print("\n[Comando para parar: Ctrl + C]\n")

def crypto_infos():
    with open("config/data.dll", encoding = "utf-8") as infos:
        chave = Fernet(b'CHAVE_REMOVIDA')
        arquivo = chave.decrypt("".join(infos.readlines()).encode())
        return json.loads(arquivo.decode('utf-8'))

def escreve_erros(erro):
    linhas = " -> ".join(re.findall(
        r'line \d+', str(traceback.extract_tb(erro.__traceback__))))
    with open(LOCALERROR, "a") as file:
        file.write(f"{type(erro)} - {erro}:\n{linhas}\n")

def pegar_comando(texto):
    '''
    Recebe um texto e devolve:
    {
        "data": [dia, mes, ano],
        "hora": [hora, minuto]
        "par": par,
        "ordem": ordem,
        "timeframe": int
    }
    No qual o conteúdo das listas são inteiros
    '''
    def timestamp(data, hora):
        return datetime.datetime(
            data[2], data[1], data[0], hora[0], hora[1]
        ).timestamp()
    try:
        data = re.search(r'\d{2}\W\d{2}\W\d{4}', texto)
        if data:
            data = [int(x) for x in re.split(r"\W", data[0])]
        else:
            hoje = datetime.datetime.now()
            data = [hoje.day, hoje.month, hoje.year]
        hora = re.search(r'\d{2}:\d{2}', texto)[0]
        hora = [int(x) for x in re.split(r'\W', hora)]
        par = re.search(
        r'[A-Za-z]{6}(-OTC)?', texto.upper().replace("/", ""))[0]
        ordem = re.search(r'CALL|PUT', texto.upper())[0].lower()
        timeframe = re.search(
            r'[MH][1-6]?[0-5]', texto.upper())
        if timeframe: 
            if "M" in timeframe[0].upper(): 
                timeframe = int(timeframe[0].strip("M"))
            else: 
                timeframe = int(timeframe[0].strip("H")) * 60
        else: timeframe = 0
    except Exception as e:
        print(type(e), e)
        print(f"Revise o comando {texto}")
        return {}

    comando = {
        "data": data,
        "hora": hora,
        "par": par,
        "ordem": ordem,
        "timeframe": timeframe,
        "timestamp": timestamp(data, hora)
    }

    return comando

def pegar_comando_taxa(texto):
    try:
        primeiro, segundo = re.split(r"[^\w.-]", texto.strip())
        par = re.search(
        r'[A-Za-z]{6}(-OTC)?', primeiro.upper().replace("/", ""))
        if not par:
            par = re.search(
        r'[A-Za-z]{6}(-OTC)?', segundo.upper().replace("/", ""))[0]
            taxa = float(primeiro)
        else:
            par = par[0]
            taxa = float(segundo)
        return {
            "par": par,
            "taxa": taxa}
    except Exception as e:
        print(e)
        return {}

def abrir_arquivo(entradas, taxa = False):
    '''
    Abre o arquivo entradas.txt.
    Usa a função pegar_comando em cada comando
    E devolve uma lista de cada um deles
    '''
    comandos = []
    for entrada in entradas:
        if entrada not in ['', '\n']:
            if not taxa: comando = pegar_comando(entrada)
            else: comando = pegar_comando_taxa(entrada)
            if comando != {}:
                comandos.append(comando)
    if not taxa: 
        comandos.sort(key = lambda x: x["timestamp"])
        for entrada in comandos:
            del entrada["timestamp"]
    return comandos

def numerico(x):
    '''
    Verifica se a string pode ser convertida para float
    '''
    try:
        float(x)
        return True
    except: return False

def atualizar(config, arquivo, tipo, label, func = str, error = ""):
    try:
        valor = arquivo.get(tipo, label)
        if func == float: valor = valor.replace(",", ".")
        config[label] = func(valor)
    except Exception as e: 
        config[label] = error

def configuracoes(nome = LOCALCONFIG, tipo = "SINAIS"):
    '''
    Carrega o arquivo de configuração e devolve um dicionário
    '''
    arquivo = RawConfigParser()
    arquivo.read(nome, encoding='utf-8')
 
    config = {}
    boolean = lambda x: x.capitalize() == "True"
    booleans = ["tendencia", "tendencia", "noticias", "auto"]
    ints = ["tempo", "minimo", "correcao", "toros", 
        "max_par", "noticias_minuto", "periodo_tendencia", 
        "noticias_hora", "scalper_win", "scalper_loss", 
        "max_trades"]
    floats = ["stopwin", "stoploss", "valor"]
    strings = ["tipo_par", "delay", "autotime", "autogale",
        "tipo_tendencia", "vez_gale", "metatrader", 
        "estrategia", "tipo_milhao", "paridade"]
    for opcao in booleans:
        atualizar(config, arquivo, tipo, opcao, boolean, False)
    for opcao in floats:
        atualizar(config, arquivo, tipo, opcao, float, 0)
    for opcao in ints:
        atualizar(config, arquivo, tipo, opcao, int, 0)
    for opcao in strings:
        atualizar(config, arquivo, tipo, opcao)

    # No caso queira pegar o resultado no histórico
    config['delay'] = float(config['delay']
        ) if numerico(config['delay']) else False

    return config

def carregar_gerais(path = LOCALCONFIG):
    arquivo = RawConfigParser()
    arquivo.read(path)
    config = {}

    for opcao in ["email", "senha"]:
        atualizar(config, arquivo, "CONTA", opcao, error = "")
    for opcao in ["token", "chat_id", "tipo_conta"]:
        atualizar(config, arquivo, "CONTA", opcao, 
            lambda x: StringVar(value = x), StringVar(value = ""))
    for opcao in ["max_gale", "max_soros"]:
        atualizar(config, arquivo, "GERENCIAMENTO", opcao, int, 0)
    for opcao in ["tipo_gale", "tipo_martin", "tipo_stop"]:
        atualizar(config, arquivo, "GERENCIAMENTO", opcao, 
            lambda x: x.capitalize())
    for opcao in ["ciclos_soros", "ciclos_gale"]:
        atualizar(config, arquivo, "GERENCIAMENTO", opcao,
            lambda x: json.loads(x), [])
    atualizar(config, arquivo, "GERENCIAMENTO", "on_ciclos_soros", 
        lambda x: x.capitalize() == "True", False)
    return config