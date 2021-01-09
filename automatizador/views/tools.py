from configparser import RawConfigParser
import re, logging, datetime, traceback

logging.disable(level = (logging.DEBUG))

LOCALCONFIG = "config/config.ini"
LOCALERROR = "config/errors.log"

print("\n[Comando para parar: Ctrl + C]\n")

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

def configuracoes(nome = LOCALCONFIG, tipo = "SINAIS"):
    '''
    Carrega o arquivo de configuração e devolve um dicionário
    '''
    arquivo = RawConfigParser()
    arquivo.read(nome, encoding='utf-8')
 
    config = {
        "email": arquivo.get("CONTA", "email"),
        "senha": arquivo.get("CONTA", "senha"),
        "tipo_conta": arquivo.get("CONTA", "tipo").lower(),
        "goal": float(
            arquivo.get(tipo, "goal").replace(",", ".")),
        "soros": arquivo.get(
            tipo, "soros").capitalize() == "True",
        "max_soros": arquivo.get(
            tipo, "max_soros").capitalize() == "True",
        "stoploss": float(
            arquivo.get(tipo, "stoploss").replace(",", ".")),
        "tipo_gale": arquivo.get(tipo, "tipo_gale").lower(),
        "tipo_martin": arquivo.get(
            tipo, "tipo_martin").lower(),
        "max_gale": int(arquivo.get(tipo, "max_gale")),
        "valor": float(
            arquivo.get(tipo, "valor").replace(",", ".")),
        "tipo_par": arquivo.get(tipo, "tipo_par").lower(),
        "tempo": int(arquivo.get(tipo, "tempo")),
        "minimo": int(arquivo.get(tipo, "minimo")),
        "correcao": int(
            arquivo.get(tipo, "correcao")),
        "delay": arquivo.get(
            tipo, "delay").replace(",", "."),
        "tendencia": arquivo.get(
            tipo, "tendencia").capitalize() == "True",
        "tipo_tendencia": arquivo.get(
            tipo, "tipo_tendencia"),
        "periodo_tendencia": int(arquivo.get(
            tipo, "periodo_tendencia")),
        "noticias": arquivo.get(
            tipo, "noticias").capitalize() == "True",
        "noticias_hora": int(arquivo.get(
            tipo, "noticias_hora")),
        "noticias_minuto": int(arquivo.get(
            tipo, "noticias_minuto")),
        "tipo_stop": arquivo.get(tipo, "tipo_stop"),
        "vez_gale": arquivo.get(tipo, "vez_gale"),
        "metatrader": arquivo.get(tipo, "metatrader"),
        "estrategia": arquivo.get(tipo, "estrategia"),
        "tipo_milhao": arquivo.get(tipo, "tipo_milhao"),
        "paridade": arquivo.get(tipo, "paridade"),
        "max_par": int(arquivo.get(tipo, "max_par"))
    }

    # Caso colocar um float pra multiplicar
    config["tipo_martin"] = config["tipo_martin"] if not numerico(
        config['tipo_martin'].replace(",", ".")
    ) else float(config['tipo_martin'].replace(",", "."))

    # No caso queira pegar o resultado no histórico
    config['delay'] = float(config['delay']
        ) if numerico(config['delay']) else False

    return config