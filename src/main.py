from utils.conversor import convert_lines_to_list, convert_list_to_text
from websocket._exceptions import WebSocketConnectionClosedException
import connector, requests, traceback, json, threading, time, socket
from utils.estrategias import Estrategias as IQOption
from utils.investing import extrair_noticias
from utils.catalogador import Catalogador
from cryptography.fernet import Fernet
from datetime import datetime
from messages import *

api: IQOption = None
config: dict = {
    "lista_sinais": "",
    "tipo_soros": "normal", 
    "licensor_password": "",
    "periodo_tendencia": 21,
    "taxas_vela": "retracao",
    "tipo_operacao": "lista", 
    "tipo_gale": "martingale",
    "tipo_martin": "agressivo",
    "valor": 2, "metatrader": "",
    "stoploss": 10, "max_gale": 2,
    "delay": False, "max_soros": 0, 
    "flexible": False, "assets": [],
    "gale_pct": 100, "max_trades": 3,
    "tipo_stop": "fixo", "token": "",
    "porcentagem": False, "minimo": 0, 
    "ciclos_soros": [], "chat_id": "", 
    "correcao": 0, "stop_ciclos": True,
    "tipo_conta": "treino", "toros": 0, 
    "licensor_email": "", "stopwin": 10,
    "noticias_pre": 0, "noticias_pos": 0, 
    "prestopwin": 0, "prestoploss": False,
    "tendencia": False, "ciclos_gale": [],
    "tipo_par": "auto", "vez_gale": "vela",
}

def sendMessage(*args): connector.addLog(*args)
def sendToHistory(*args): connector.addHistory(*args)
def changeProfileScores(*args): connector.changeStops(*args)
def switchOffTradeBtn(*args): connector.switchOffTradeBtn(*args)
def sendToListArea(*args): connector.addToListArea(*args)
def sendToCatalog(*args): connector.addToCatalog(*args)
def changePayout(*args): connector.changePayout(*args)
def showPopUp(*args): connector.animatePopUp(*args)
def addChartMark(*args): connector.addChartMark(*args)
def addChartLine(*args): connector.addChartLine(*args)
def displayTime(*args): connector.displayTime(*args)
def addCandles(*args): connector.addCandles(*args)

def mostra_erros(err):
    today = datetime.now()
    arquivo = open(f"./config/{today.strftime('%d-%m-%Y')}.log", 
        "a", encoding = "utf-8", errors = "??")
    print(type(err), err, file = arquivo)
    traceback.print_exc(file = arquivo)
    sendMessage(f"Ocorreu um problema: {type(err)}")
    arquivo.close()

def create_app(configuration: dict) -> IQOption:
    return IQOption(configuration, sendMessage, sendToHistory, 
                changeProfileScores, showPopUp, changePayout, 
                switchOffTradeBtn, displayTime, addChartMark,
                addChartLine, addCandles)

@connector.expose
def autenticar_licenca(email):
    validacao, mensagem = False, "Adquira uma licença!"
    try:
        response = requests.get("https://licenciador.vercel.app/api/clients", 
            params = { "email": email, "botName": "desktop"}).json()
        if int(response["timestamp"]) > 0:
            validacao, mensagem = True, response["message"]
        else:
            validacao, mensagem = False, "Compre uma licença!"
    except Exception as e:
        mostra_erros(e)
        validacao, mensagem = False, "Servidor em manutenção!"
    return validacao, mensagem

@connector.expose
def login(email, password):
    global api
    config['email'] = email
    config['senha'] = password
    validacao, mensagem = autenticar_licenca(email)
    if validacao:
        try:
            api = create_app(config)
            return True, mensagem
        except Exception as e:
            print(e)
            return False, "Verifique suas credenciais!"
    return False, mensagem

@connector.expose
def init_configuration():
    # Update settings about title/image/sellers
    try:
        with open("config/data.dll", encoding = "utf-8") as infos:
            chave = Fernet(b'Cx2MgAOAtU1DEY9cXXEzgRXB6rHdu3oSqhqm-FoWtWI=')
            arquivo = chave.decrypt("".join(infos.readlines()).encode())
            informacoes = json.loads(arquivo.decode('utf-8'))
            connector.updateInfos(informacoes)
    except: pass

    # Add each news in the frontend
    noticias = extrair_noticias()
    for noticia in noticias:
        horario = noticia["horario"].strftime("%H:%M")
        connector.addNews(horario, noticia['par'], 
            int(noticia['impacto']) * "⭐️", noticia['text'])

@connector.expose
def start_trade():
    def trade_capturing_errors():
        global api
        
        try:
            api.config["comandos"] = verify_list(
                api.config["lista_sinais"])
            estrategia = api.config["estrategia"]
            if estrategia == "lista":
                api.operar_lista_taxa()
            elif estrategia == "metatrader":
                api.operar_metatrader()
            elif estrategia == "chinesa":
                api.operar_chinesa()
            elif estrategia == "berman":
                api.operar_berman()
            elif estrategia == "donchian":
                api.operar_donchian()
            elif estrategia == "chart":
                api.operar_value_chart()
        except WebSocketConnectionClosedException as e:
            today = datetime.now()
            sendMessage(today.strftime("%d/%m/%Y"), 
                        today.strftime("%H:%M"),
                        websocket_connection_error_msg())
            mostra_erros(e)
            api = create_app(config)
        except Exception as e:
            mostra_erros(e)

    def update_candles():  
        while not api.asset:
            time.sleep(1)
        atual = threading.current_thread().getName()
        while (atual in api.operacoes_ativas
            and api.operacoes_ativas[atual]):
            asset, timeframe = api.asset, api.timeframe
            candles = api.get_chart_candles(asset, timeframe)
            api.last_chart_update = time.time()
            connector.addCandles(candles)
            time.sleep(50)
        connector.addCandles([])

    atual = str(time.time())
    api.secao_atual = atual
    api.operacoes_ativas = {
        key: False for key in api.operacoes_ativas}
    api.operacoes_ativas[atual] = True

    api.asset = False
    api.timeframe = False
    api.resetar_status()

    threading.Thread(
        target = trade_capturing_errors,
        name = atual, daemon = True
    ).start()

    threading.Thread(
        target = update_candles, 
        name = atual, daemon = True
    ).start()

@connector.expose
def change_settings(config):
    api.salvar_variaveis(config)

@connector.expose
def stop_trade():
    api.verificar_stop(True)
    connector.addCandles([])

@connector.expose
def verify_list(text: str) -> list:
    converted = convert_lines_to_list(
        text.split("\n"))
    result = convert_list_to_text(converted)
    connector.showListVerified(result)
    return converted

@connector.expose
def catalogar(timeframe: int, dias: int, porcentagem: int, martingale: int, 
              limite: int, inicio: str, final: str, assets: list):
    sendToCatalog("Iniciando catalogação...")
    cataloguer = Catalogador(api.API, sendToCatalog)
    _, text = cataloguer.catalogar(timeframe, dias, porcentagem, 
        martingale, limite, inicio, final, assets)
    sendToListArea(text)

@connector.expose
def catalogar_taxas(timeframe: int, acertos: int, velas: int, assets: list):
    sendToCatalog("Iniciando catalogação...")
    cataloguer = Catalogador(api.API, sendToCatalog)
    _, text = cataloguer.catalogar_taxas(timeframe, velas, acertos, assets)
    sendToListArea(text)

def verify_port(port):
    a_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    location = ("127.0.0.1", port)
    result_of_check = a_socket.connect_ex(location)

    is_available = True if result_of_check == 0 else False
    a_socket.close()
    return is_available

porta = 4949
for x in range(10):
    if not verify_port(4949 + x):
        porta = 4949 + x
        break
    print("Porta não disponível:", 4949 + x)

connector.start(port = porta, quiet = True)