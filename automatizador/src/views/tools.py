from configparser import RawConfigParser
from cryptography.fernet import Fernet
import re, logging, traceback, json
from datetime import datetime
from tkinter import StringVar

logging.disable(level = (logging.DEBUG))

ASSET_REGEX = r'[A-Za-z]{6}(-OTC)?'
DATE_REGEX = r'\d{2}\W\d{2}\W\d{4}'
TIME_REGEX = r'[MH][1-6]?[0-5]'
HOUR_REGEX = r'\d{2}:\d{2}'
DIR_REGEX = r'CALL|PUT'

LOCALCONFIG = "config/config.ini"
LOCALERROR = "config/errors.log"

def crypto_infos():
    with open("config/data.dll", encoding = "utf-8") as infos:
        chave = Fernet(b'CHAVE_REMOVIDA')
        arquivo = chave.decrypt("".join(infos.readlines()).encode())
        return json.loads(arquivo.decode('utf-8'))

def escreve_erros():
    with open(LOCALERROR, "a") as file:
        traceback.print_exc(file = file)

def datetime_brazil():
    return datetime.fromtimestamp(
        datetime.utcnow().timestamp() - 10800)

def pegar_comando_lista(texto):
    '''
    Recebe um texto e devolve:
    {
        "data": [dia, mes, ano],
        "hora": [hora, minuto]
        "par": paridade,
        "ordem": ordem,
        "timeframe": int
        "tipo": "lista"
    }
    No qual o conteúdo das listas são inteiros
    '''
    def timestamp(data, hora):
        return datetime(
            data[2], data[1], data[0], hora[0], hora[1]
        ).timestamp()
    
    texto = texto.upper().replace("/", "")
    try:
        data = re.search(DATE_REGEX, texto)
        if data:
            data = [int(x) for x in re.split(r"\W", data[0])]
        else:
            hoje = datetime_brazil()
            data = [hoje.day, hoje.month, hoje.year]
        
        hora = re.search(HOUR_REGEX, texto)[0]
        hora = [int(x) for x in re.split(r'\W', hora)]

        par = re.search(ASSET_REGEX, texto)[0]
        ordem = re.search(DIR_REGEX, texto)[0].lower()
        has_timeframe = re.search(TIME_REGEX, texto)
        if has_timeframe: 
            if "M" in has_timeframe[0]: 
                timeframe = int(has_timeframe[0].strip("M"))
            else: 
                timeframe = int(has_timeframe[0].strip("H")) * 60
        else: timeframe = 0
    except:
        return {}

    return {
        "data": data,
        "hora": hora,
        "par": par,
        "ordem": ordem,
        "tipo": "lista",
        "timeframe": timeframe,
        "timestamp": timestamp(data, hora)
    }

def pegar_comando_taxas(original_text: str) -> dict:
    '''
    Recebe um texto e devolve:
    {
        par: str,       # Paridade eg. EURUSD-OTC
        taxa: int,      # A taxa eg. 1.12345
        ordem: str,     # "" ou "PUT"|"CALL"
        tipo: "taxas",  # Para ser identificado pelo bot
        timeframe: int, # 0 ou um número se houver
        timestamp: timestamp
    }
    '''
    texto = original_text.strip().upper()
    paridade, taxa, direction, timeframe = "", 0, "", 0
    try:
        has_timeframe = re.search(TIME_REGEX, texto)
        if has_timeframe: 
            texto = re.sub(TIME_REGEX, r'', texto).strip()
            if "M" in has_timeframe[0]: 
                timeframe = int(has_timeframe[0].strip("M"))
            else: 
                timeframe = int(has_timeframe[0].strip("H")) * 60
        
        partitions = re.split(r"[^\w.-]", texto)
        for text_part in partitions: 
            possible_asset = text_part.replace("/", "")
            has_asset = re.search(ASSET_REGEX, possible_asset)
            has_direction = re.search(DIR_REGEX, text_part)
            if has_asset:
                paridade = has_asset[0]
            elif numerico(text_part): 
                taxa = float(text_part)
            elif has_direction:
                direction = has_direction[0].lower()
                    
        if paridade == "" or taxa == 0:
            raise ValueError("Faltando a paridade ou taxa!")
        
    except Exception as e:
        print(type(e), e, original_text)
        return {}
        
    return {
        "par": paridade, 
        "taxa": taxa, 
        "tipo": "taxas",
        "ordem": direction,
        "timeframe": timeframe,
        "timestamp": datetime_brazil()
    }

def abrir_arquivo(entradas, taxa = False):
    '''
    Abre o arquivo entradas.txt.
    Usa a função pegar_comando em cada comando
    E devolve uma lista de cada um deles
    '''
    comandos = []
    for entrada in entradas:
        if entrada not in ['', '\n']:
            if not taxa: comando = pegar_comando_lista(entrada)
            else: comando = pegar_comando_taxas(entrada)
            if comando != {}:
                comandos.append(comando)
    comandos.sort(key = lambda x: x["timestamp"])
    for entrada in comandos:
        del entrada["timestamp"]
    return comandos

def numerico(x):
    '''
    Verifica se a string pode ser convertida para float
    '''
    try:
        float(x.replace(",", "."))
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
        "noticias_hora", "max_trades"]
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
    for opcao in ["tipo_gale", "tipo_martin", 
        "tipo_stop", "tipo_soros"]:
        atualizar(config, arquivo, "GERENCIAMENTO", opcao, 
            lambda x: x.capitalize())
    for opcao in ["ciclos_soros", "ciclos_gale"]:
        atualizar(config, arquivo, "GERENCIAMENTO", opcao,
            lambda x: json.loads(x), [])
    return config