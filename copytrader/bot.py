try:
    from cryptography.fernet import Fernet
except:
    print("instalando dependências...")
    from os import system
    system("pip install cryptography")
    from cryptography.fernet import Fernet
from os import listdir, system
from datetime import datetime, timedelta
from tkinter import END

from iqoptionapi.stable_api import IQ_Option
import time, json, logging, configparser
from datetime import datetime, date, timedelta
import sys, getpass
from pprint import pprint

logging.disable(level=(logging.DEBUG))

def mostra_mensagem(output, mensagem):
    print(mensagem)
    if output != None:
        for msg in mensagem.split("\n"):
            output.insert(END, msg)
        output.yview(END)

def perfil(API):
    perfil = json.loads(json.dumps(API.get_profile_ansyc()))
    
    return perfil
    
    '''
        name
        first_name
        last_name
        email
        city
        nickname
        currency
        currency_char 
        address
        created
        postal_index
        gender
        birthdate
        balance		
    '''

def timestamp_converter(x, retorno = 1):
    x = int(x)
    hora = datetime.utcfromtimestamp(x - 10800)
    local = datetime.fromtimestamp(x)
    hora = datetime.strptime(str(hora), '%Y-%m-%d %H:%M:%S')
    local = datetime.strptime(str(local), '%Y-%m-%d %H:%M:%S')
	
    return local if retorno == 1 else hora

def banca(API):
    return API.get_balance()

def devolve_payout(API, par, tipo, timeframe = 1):
    if tipo != 'digital':
        a = API.get_all_profit()
        return a[par]['turbo']
    else:
        if 5 > timeframe > 1: 
            timeframe = 5
        API.subscribe_strike_list(par, timeframe)
        contador = 0
        while contador < 30:
            d = API.get_digital_current_profit(par, timeframe)
            if d != False:
                d = round(d / 100, 2)
                break
            time.sleep(1)
            contador += 1
            if contador == 30:
                return {}
        API.unsubscribe_strike_list(par, timeframe)
        return d

def configuracao(API):
    arquivo = configparser.RawConfigParser()
    arquivo.read('minhaconfig.ini')	
        
    return {
		'seguir_ids': list(map(int, arquivo.get(
                'GERAL', 'seguir_ids').replace(" ", "").split(",")
            )) if arquivo.get('GERAL', 'seguir_ids') != "" else [],
		'stop_win': arquivo.get('GERAL', 'stop_win'), 
		'stop_loss': arquivo.get('GERAL', 'stop_loss'), 
		'banca_inicial': banca(API), 
		'filtro_diferenca_sinal': arquivo.get('GERAL', 'filtro_diferenca_sinal'), 
		'martingale': arquivo.get('GERAL', 'martingale').lower() == 'true',
		'fator': float(arquivo.get('GERAL', 'fator')),
		'sorosgale': arquivo.get('GERAL', 'sorosgale').lower() == 'true',
		'max_gale': int(arquivo.get('GERAL', 'max_gale')), 
		'max_soros': int(arquivo.get('GERAL', 'max_soros')), 
		'filtro_pais': arquivo.get('GERAL', 'filtro_pais'), 
		'filtro_traders_final': arquivo.get('GERAL', 'filtro_traders_final'),
		'valor_minimo': arquivo.get('GERAL', 'valor_minimo'), 
		'valor_entrada': float(arquivo.get('GERAL', 'valor_entrada')), 
		'timeframe': list(map(int, arquivo.get(
            'GERAL', 'timeframe').replace(" ", "").split(","))),
        'total_perdido': 0,
        "invertido": arquivo.get('GERAL', 'invertido').lower() == 'true',
        "tendencia": arquivo.get('GERAL', 'tendencia').lower() == 'true',
        "soros": arquivo.get("GERAL", "soros").lower() == "true"}

def martingale(tipo, valor, payout):
    if tipo == 'simples':
        return valor * 2.2
    else:
        lucro_esperado = float(valor) * float(payout)
        return (abs(valor) + lucro_esperado) / payout
        
def entradas(
    API, tipo, paridade, config, entrada, direcao, timeframe, payout):
    if tipo == "digital":
        if 5 > timeframe > 1:
            timeframe = 5
        status, identificador = API.buy_digital_spot(
            paridade, entrada, direcao, timeframe)
    else:
        status, identificador = API.buy(entrada, paridade, direcao, timeframe)
	
    if status:
        # STOP WIN/STOP LOSS
        banca_att = banca(API)
        stop_loss = False
        stop_win = False
        
        loss_stop = round((banca_att - float(config['banca_inicial'])) if 
            config['stop_type'] == "fixo" else 
            -round(config["total_perdido"], 2))
        
        if  loss_stop - float(entrada) <= (
            abs(float(config['stop_loss'])) * -1.0):
            stop_loss = True
			
        if round((banca_att - float(config['banca_inicial'])) + (
            float(entrada) * float(payout)) + float(entrada), 2) >= abs(
            float(config['stop_win'])):
            stop_win = True
		
        while True:
            if tipo == "digital":
                status, lucro = API.check_win_digital_v2(identificador)
            else:
                status, lucro = API.check_win_v3(identificador)
			
            if status:
                if lucro > 0:		
                    return '>> win ✔',round(lucro, 2),stop_win
                else:
                    return '>> loss ✖',lucro,stop_loss
    else:
        return 'error',0,False

def filtro_ranking(API, output, config):
    '''
	This function will search the trop traders
    If the process fail, it will try twice.
    Return:
        followed_ids + [int, int, int]
    '''	
    user_id = config["seguir_ids"]
    try:
        if int(config['filtro_traders_final']) != 0:
            ranking = None
            contador = 0
            while contador < 3 and ranking == None:
                ranking = API.get_leader_board(
                'Worldwide' if config['filtro_pais'] == 'todos' 
                else config['filtro_pais'].upper(), 
                int(config['filtro_traders_inicio']), 
                int(config['filtro_traders_final']), 0)
                contador += 1
            
            if ranking == None:
                mostra_mensagem(
                    output, "Não consegui pegar os top ranking")

            mostra_mensagem(
                output, f"   Operando com o ranking: {config['filtro_pais'].upper()}")
            if ranking != None:
                for n in ranking['result']['positional']:
                    id = ranking['result']['positional'][n]['user_id']
                    user_id.append(id)	
        else:
            mostra_mensagem(output, "   Operando com os ID's")
    except Exception as e:
        mostra_mensagem(output, e)
    return user_id

def mostra_online(API, output, traders):
    mostra_mensagem(output, "\nVerificando Traders ONLINE:\n")
    for identificador in traders:
        perfil = API.get_user_profile_client(identificador)
        nome = perfil['user_name']
        status = perfil['status']
        if status == "online":
            mostra_mensagem(output, f"{nome} está {status}")
    mostra_mensagem(output, " ")

def procura_abertas(API, paridades, tempo):
    abertas = []
    modalidade = "turbo" if tempo < 5 else "binary"
    if 5 > tempo > 1:
        tempo = 5
    time_digital = 'PT'+ str(tempo) +'M'

    for par in paridades[modalidade]:
        if paridades[modalidade][par]["open"]: 
            abertas.append({
				"modalidade": "binaria",
				"tipo": 'live-deal-binary-option-placed',
				"par": par,
				"timeframe": modalidade,
				"expiracao": tempo
			})
    for par in paridades["digital"]:
        if paridades['digital'][par]["open"]: 
            abertas.append({
				"modalidade": "digital",
				"tipo": 'live-deal-digital-option',
				"par": par,
				"timeframe": time_digital,
				"expiracao": tempo
			})

    return abertas

def humor(API, par):
    '''
    Devolve o humor ATUAL dos traders
    '''
    API.start_mood_stream(par)
    resultado = int(100 * round(API.get_traders_mood(par), 2))
    API.stop_mood_stream(par)
    return resultado

def verifica_stop(API, output, resultado, stop, config):
    if stop:
        mostra_mensagem(output, f'''
    Stop {resultado.capitalize()} batido
    StopWin: {config["stop_win"]}
    StopLoss: {config["stop_loss"]}
    Resultado: {round((banca(API) - float(config["banca_inicial"])), 2)}
    {"_" * 50}''')
        sys.exit(0)

def conectar(email, senha, output):
    API = IQ_Option(email, senha)
    API.connect()

    mostra_mensagem(output, "_" * 85)
    cont = 0
    while True:
        if API.check_connect() == False:
            mostra_mensagem(output, 'Tentando se conectar')
            API.connect()
        else:
            mostra_mensagem(
                output, '\n   CONECTADO COM SUCESSO NA IQ OPTION ')
            break  
        cont += 1
        if cont == 3:
            return False
        time.sleep(0.1)
    
    return API

def main(config = None, output = None, progresso = None):
    print("_" * 85) 
    if config == None:
        email = input('Digite seu e-mail da Iq Option: ')
        senha = SENHA_REMOVIDA
        prompt = 'Digite agora sua senha (sua senha não aparecerá por segurança): ',
        stream = None)
    else:
        email, senha = config['email'], config['senha']
    
    API = conectar(email, senha, output)
    if API == False: return

    print("_" * 85)
    tipo_conta = input(
        "Escolha o tipo de conta (demo/real): "
    ).lower() if config == None else config['tipo_conta']
    if tipo_conta == "demo":
        API.change_balance("PRACTICE") 
    else:
        API.change_balance("REAL") # Demo / Real
    
    mostra_mensagem(output, "_" * 85)
    usuario = perfil(API)
    mostra_mensagem(output, f'''
    Nome do Trader:
    {usuario['name']}
    -----------------------------------
    E-mail:
    {usuario['email']}
    ''')

    # Carrega as configuracoes
    if config != None:
        config['banca_inicial'] = banca(API)
    else:
        config = configuracao(API)

    mostra_mensagem(
        output, f"{'_' * 50}\n\n" + "Pegando informação dos traders:".center(70))
    # Pega os traders e mostra os online
    filtro_top_traders = filtro_ranking(API, output, config)
    if int(config['filtro_traders_final']) == 0:
        mostra_mensagem(output, '_' * 50)
        mostra_online(API, output, filtro_top_traders)

    # Procura todas as paridades abertas
    mostra_mensagem(output, f"{'_' * 50}\n\n[Tenha paciência] Procurando paridades abertas e seus respectivos payouts:\n")
    payouts_binaria = API.get_all_profit()
    paridades = API.get_all_open_time()

    config['paridades'] = []
    for tempo in config['timeframe']:
        config["paridades"].extend(procura_abertas(API, paridades, tempo))

        tempo_binaria = "turbo" if tempo == 1 else "binary"
        tempo_digital = tempo
        if  5 > tempo_digital > 1:
            tempo_digital = 5
        remover = []
        for paridade in config['paridades']:
            # Captura o Payout
            if paridade['modalidade'] == 'digital':
                paridade['payout'] = devolve_payout(
                        API, paridade['par'], 
                        paridade['modalidade'], tempo_digital)
            else:
                paridade['payout'] = payouts_binaria[paridade['par']][tempo_binaria]
            
            if paridade['payout'] == {}:
                remover.append(paridade)
                continue

            mostra_mensagem(output, f"[{paridade['modalidade'].upper()}] {paridade['par']}: {paridade['payout'] * 100}%")

            try:
                # Coloca para procurar nas paridades
                if config['tendencia']:
                    if not API.start_mood_stream(paridade['par']):
                        if not API.start_mood_stream(paridade['par'], "binary-option"):
                            remover.append(paridade)
                API.subscribe_live_deal(
                    paridade['tipo'], paridade['par'], 
                    paridade['timeframe'], 15)
            except Exception as e:
                print(type(e), e)
                remover.append(paridade)
        for paridade in remover:
            config['paridades'].remove(paridade)

    mostra_mensagem(output, '_' * 50 + '''
    -----------------------------------
    Esperando os traders darem entradas
    -----------------------------------
    ''')
    old = 0 # O antigo ID do usuário, para não pegar o mesmo
    valor_entrada = config['valor_entrada']
    vezes_gale = 0
    vezes_soros = 0
    valor_perdido = 0
    fazendo_sorosgale = False

    while True:
        for paridade in config['paridades']:
            tipo = paridade['tipo']
            par = paridade['par']
            payout = paridade['payout']
            timeframe = paridade['timeframe']
            modalidade = paridade['modalidade']
            expiracao = paridade['expiracao']

            trades = API.get_live_deal(tipo, par, timeframe)
            
            if (len(trades) > 0 and 
                old != trades[0]['user_id'] and 
                trades[0]['amount_enrolled'] >= 
                float(config['valor_minimo'])):

                ok = True
                
                # Correcao de bug em relacao ao retorno de datas errado
                horario = timestamp_converter(
                    trades[0]['created_at'] / 1000, 2)
                tempo_restante = round(
                    (datetime.utcnow().timestamp() - 10800) - datetime.timestamp(horario), 2)
                ok = True if tempo_restante <= int(config['filtro_diferenca_sinal']) else False
                
                # Filtro de traders
                if len(filtro_top_traders) > 0:
                    if trades[0]['user_id'] not in filtro_top_traders:
                        ok = False
                direcao = trades[0]['instrument_dir'] if modalidade == "digital" else trades[0]['direction']
                
                if ok:
                    # Dados sinal
                    mostra_mensagem(output, f'''
    {"_" * 50}

    Trader:    [{trades[0]['flag']}] {trades[0]['name']} ({trades[0]['user_id']})
    Paridade:   {par} | {direcao.upper()} | {modalidade.capitalize()}
    Timeframe:  M{expiracao}
    Valor:      R$ {round(trades[0]['amount_enrolled'], 2)}
    Atraso:     {tempo_restante} segundos''')
                    
                    if config['invertido']:
                        direcao = "call" if direcao == "put" else "put"

                    if config['tendencia']:
                        humor = int(100 * round(API.get_traders_mood(par), 2))
                        if ((humor < 50 and direcao == "call") or 
                            (humor >= 50 and direcao == "put")):
                            mostra_mensagem(output, f'''
    O trader deu entrada contra a tendência, descartando a entrada...
    {"_" * 50}''')
                            continue

                    resultado,lucro,stop = entradas(
                        API, modalidade, par, config, valor_entrada, 
                        direcao, expiracao, payout)
                    
                    mostra_mensagem(output, f'''
    ------------------------------------
    Entrada: R$ {round(valor_entrada, 2)}
    {resultado.upper()}: R$ {lucro}
    ------------------------------------''')

                    verifica_stop(API, output, resultado, stop, config)
                    
                    # Martingale
                    if lucro < 0 and config['martingale'] and vezes_gale < config['max_gale']:
                        config["total_perdido"] += abs(valor_entrada)

                        anterior = valor_entrada
                        valor_entrada = martingale('auto', valor_entrada, payout)
                        mostra_mensagem(output, f"""
    [{vezes_gale + 1} MARTINGALE]: {round(anterior, 2)} -> {round(valor_entrada, 2)}""")
                        vezes_gale += 1
                                
                    elif lucro < 0 and config['sorosgale']: 
                        # SorosGale
                        config["total_perdido"] += abs(valor_entrada)
                        valor_perdido += abs(valor_entrada)
                        vezes_soros = 0

                        if valor_entrada >= 4:
                            mostra_mensagem(output, f'''
    [SOROSGALE] R$ {round(valor_entrada, 2)} -> R$ {round(valor_perdido/2, 2)}''')

                            valor_entrada = valor_perdido / 2
                            fazendo_sorosgale = True
                        else:
                            mostra_mensagem(output, f'''
    [SOROSGALE] R$ {round(valor_entrada, 2)} <- R$ {round(config["valor_entrada"], 2)}''')
                            valor_entrada = config["valor_entrada"]	
                            fazendo_sorosgale = False
                            valor_perdido = 0
                    else:
                        if lucro <= 0:
                            config["total_perdido"] += abs(valor_entrada)
                            valor_entrada = config["valor_entrada"]	
                            vezes_gale = 0
                        elif fazendo_sorosgale:
                            valor_perdido -= lucro
                            if valor_perdido < 0:
                                fazendo_sorosgale = False
                                valor_perdido = 0
                                mostra_mensagem(output, f'''
    [SOROSGALE] R$ {round(config["valor_entrada"], 2)} <- {round(valor_entrada, 2)}''')
                                valor_entrada = config["valor_entrada"]	
                            else:
                                mostra_mensagem(output, f'''
    [SOROSGALE] R$ {round(valor_entrada, 2)} -> R$ {round(valor_entrada + lucro, 2)}''')
                                valor_entrada += lucro
                        elif config['soros']:
                            if vezes_soros < config['max_soros']:
                                mostra_mensagem(output, f'''
	[{vezes_soros + 1} SOROS]: R$ {round(valor_entrada, 2)} -> R$ {round(valor_entrada + lucro, 2)}''')
                                valor_entrada += lucro
                                vezes_soros += 1
                            else:
                                mostra_mensagem(output, f'''
	[SOROS]: R$ {round(valor_entrada, 2)} <- R$ {round(config["valor_entrada"], 2)}''')
                                valor_entrada = config['valor_entrada']
                                vezes_soros = 0
                        else:
                            valor_entrada = config["valor_entrada"]	
                            vezes_gale = 0

                    banca_att = banca(API)
                    ganho_atual = round(banca_att - float(config["banca_inicial"]), 2)
                    if progresso != None:
                        progresso.set(ganho_atual if ganho_atual >= 0 else 0)
                    mostra_mensagem(output, f'''
    Seu saldo atual é de R$ {ganho_atual}
    {"_" * 50}''')
                old = trades[0]['user_id']
        print(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), end = "\r")	
        time.sleep(0.2)

    for paridade in config['paridades']:
        API.unscribe_live_deal(tipo, paridade['par'], timeframe)
        if config['tendencia']:
            API.stop_mood_stream(paridade['par'])

if __name__ == "__main__":
    main()