from tkinter import END
from iqoptionapi.stable_api import IQ_Option
from investing import extrair_noticias
import csv, time, sys
from datetime import datetime, timedelta
from pathlib import Path
from pprint import pprint

def mostra_mensagem(output, mensagem):
    print(mensagem)
    if output != None:
        for msg in mensagem.split("\n"):
            output.insert(END, msg)
        output.yview(END)

def verificar_noticias(output, paridade, noticias, config):
    '''
    Verifica se há alguma notícia no período especificado pelo:
        config['noticia_hora'], config['noticia_minuto']
    '''    
    for info in noticias:
        agora = datetime.now()
        diferenca = agora - info['horario'] if agora > info['horario'] else info['horario'] - agora
        if diferenca < timedelta(
            hours = config['noticias_hora'], 
            minutes = config['noticias_minuto']):
            if info['par'] in paridade.upper():
                mostra_mensagem(output,
                    f"""
🚨 Cancelando entrada devido notícia: {info['par']} {'⭐' * int(info['impacto'])}
    {info['text']}
                """)
                return False
    return True

def fazer_ordem(
    IQOPT, info, timestamp, paridade, 
    direcao, timeframe, tipo = "digital", 
    output = None, progresso = None):
    valor = info['valor']
    if tipo == "digital":
        _, identificador = IQOPT.buy_digital_spot(
        paridade, info["valor"], direcao.lower(), int(timeframe))
    else:
        _, identificador = IQOPT.buy(valor, paridade, direcao, timeframe)
    horario_entrada = datetime.fromtimestamp(int(timestamp)).strftime("%H:%M")
    mostra_mensagem(output, f"""
------------------------------------------

📈📉 Ativo: {paridade} {tipo}
💲 Valor: R${valor}
⏰ Período: M{timeframe}
🕰 Horário: {horario_entrada}
{"⬆️" if direcao.lower() == "call" else "⬇️"} Direção: {direcao.upper()}

------------------------------------------
       """)

    if identificador != "error":
        info['valor'] = info["valor_inicial"] # Para que a próxima entrada seja sem gale e tals
        if tipo == "digital":
            while True:
                check, lucro = IQOPT.check_win_digital_v2(identificador)
                if check==True:
                    break
        else:
            check, lucro = IQOPT.check_win_v4(identificador)
        if lucro < 0:
            mensagem = f"🤬 Você perdeu R$ {round(lucro, 2)}"
            mostra_mensagem(output, mensagem)

            info['soros_atual'] = 0
            info['ganho_total'] -= abs(lucro)
            info["perda_total"] += abs(lucro)
            if info["perda_total"] >= info["stoploss"]:
                mensagem = f"""
------------------------------------------------
👉 Affs! Bateu no STOPLOSS!
🚫 Mas respeite seu gerenciamento!!
💰Prejuízo: R$ - {round(info['perda_total'], 2)}
-------------------------------------------------
                """
                mostra_mensagem(output, mensagem)
                progress = round(info['ganho_total'], 2)
                if progresso != None:
                    progresso.set(progress if progress >= 0 else 0)
                sys.exit(0)
            elif info["martingale"] and info["gale_atual"] < info["max_gale"]:
                mostra_mensagem(output, f"Martingale: {valor} -> {valor * 2}")
                info['valor'] = valor * 2 # Fator multiplicativo
                info["gale_atual"] += 1
                if info['vez_gale'] == "vela":
                    fazer_ordem(
                    IQOPT, info, timestamp, 
                    paridade, direcao, timeframe, 
                    tipo, output, progresso)
            elif not info['martingale'] and info["gale_atual"] < info["max_gale"]:
                info['valor'] = round(info['perda_total'] / 2, 2)
                info['fazendo_soros'] = True
                info["gale_atual"] += 1
                mostra_mensagem(output, f"Sorogale: {valor} -> {info['valor']}")
            else: 
                info['valor'] = info["valor_inicial"]
                info["fazendo_soros"] = False
                info["gale_atual"] = 0
                mostra_mensagem(output, f"Máximo de gales! Voltando: {valor} -> {info['valor']}")
        else:
            mostra_mensagem(output, f"😜 Você ganhou R$ {round(lucro, 2)}")

            info['ganho_total'] += lucro
            if info['stop'] == "fixo":
                info["perda_total"] -= lucro
                if info['perda_total'] <= 0:
                    info['perda_total'] = 0
            if info['ganho_total'] >= info["stopwin"]:
                mensagem = f"""
------------------------------------------------
👉 Aí simm!!  Meta batida, trader!!
🚫 Mas respeite seu gerenciamento!!
💰Lucro de hoje: R$ {round(info['ganho_total'], 2)}
-------------------------------------------------
                """
                mostra_mensagem(output, mensagem)
                progress = round(info['ganho_total'], 2)
                if progresso != None:
                    progresso.set(progress if progress >= 0 else 0)
                sys.exit(0)
            elif info['fazendo_soros'] or (
                info["soros"] and info['soros_atual'] < info['max_soros']):
                info["valor"] += lucro
                if info['fazendo_soros']:
                    tipo_soros = "Sorosgale"
                    info['perda_total'] -= lucro
                    if info['perda_total'] <= 0:
                        info['perda_total'] = 0
                        info['fazendo_soros'] = False
                        info["valor"] = info["valor_inicial"]
                else: 
                    tipo_soros = "Soros"
                    info['soros_atual'] += 1
                mostra_mensagem(output, f"{tipo_soros}: {round(valor, 2)} -> {round(info['valor'], 2)}")
            else:
                info['soros_atual'] = 0
                info['valor'] = info["valor_inicial"]

            info["gale_atual"] = 0
        
        progress = round(info['ganho_total'], 2)
        mensagens = [
            f"Seu lucro/perda atual é de R$ {progress}",
            f"{'_' * 40}"
        ]
        if progresso != None:
            progresso.set(progress if progress >= 0 else 0)
        for mensagem in mensagens:
            mostra_mensagem(output, mensagem)
    else:
        mensagem = "Ocorreu um erro na ordem."
        mostra_mensagem(output, mensagem)
    return info

def devolve_payout(API, par, tipo, timeframe = 1):
    if tipo != 'digital':
        a = API.get_all_profit()
        return a[par]['turbo']
    else:
        if 5 > timeframe > 1: 
            timeframe = 5
        API.subscribe_strike_list(par, timeframe)
        contador = 0
        while contador < 6:
            d = API.get_digital_current_profit(par, timeframe)
            if d != False:
                d = round(d / 100, 2)
                break
            time.sleep(1)
            contador += 1
            if contador == 5:
                return 0.7
        API.unsubscribe_strike_list(par, timeframe)
        return d

def atualizar_abertas(IQOPT, info, paridades, output):
    mostra_mensagem(output, "⚙️ Estamos mantendo a conexão com a iqoption ⚙️")
    abertas = IQOPT.get_all_open_time()
    for par in paridades:
        par = par[1]
        info["abertas"][par] = {
            "turbo": False,
            "binary": False,
            "digital": False
        }
        for key in info["abertas"][par].keys():
            info["abertas"][par][key] = abertas[key][par]['open']
            if info['abertas'][par][key] == {}:
                info['abertas'][par][key] = False

def get_humor(API, par):
    '''
    Devolve o humor ATUAL dos traders
    '''
    API.start_mood_stream(par)
    resultado = int(100 * round(API.get_traders_mood(par), 2))
    # API.stop_mood_stream(par)
    return resultado

mostrados = []

def log_to_csv(IQOPT, MQL_DATA_PATH, info, output, noticias, progresso):

    date = datetime.now()

    log_file = MQL_DATA_PATH / 'Files' / f'{date.strftime("%Y%m%d")}_retorno.csv'
    verificador = False
    while not verificador:
        try:
            with open(log_file) as csv_file:
                csv_reader = csv.reader(csv_file, delimiter=',')
                csv_reader.__next__()

                csv_reader = list(csv_reader)
                delay = round(time.time()) - 1
            verificador = True
        except PermissionError:
            time.sleep(0.3)

    for row in csv_reader:

        if(delay <= int(row[0])):
            pprint(row)
            if info['noticias'] and not verificar_noticias(
                output, row[1], noticias, info):
                continue

            # if info['otc']:
            #     row[1] += "-OTC"
            timeframe = int(row[3])
            aberto = info['abertas'].get(row[1])
            if not aberto or aberto['binary']:
                payout = devolve_payout(IQOPT, row[1], "binary", timeframe)
                if payout * 100 > info['payout']:
                    mostra_mensagem(output, 
                        f"Payout abaixo de {info['payout']}%: {payout * 100}%")
                    continue
                if info['tendencia']:
                    humor = get_humor(IQOPT, row[1])
                    if ((humor < 50 and row[2].lower() == "call") or 
                        (humor >= 50 and row[2].lower() == "put")):
                        output.insert(END, 'Contra a tendência')
                        continue
                try:
                    info = fazer_ordem(
                        IQOPT, info, row[0], row[1], 
                        row[2], timeframe, "binary", 
                        output, progresso)
                except Exception as e:
                    mostra_mensagem(output, "Um problema aconteceu:" + str(e))
                    
            elif aberto['digital']:
                payout = devolve_payout(IQOPT, row[1], "digital", timeframe)
                if payout * 100 > info['payout']:
                    mostra_mensagem(
                        output, f"Payout abaixo de {info['payout']}%: {payout * 100}%")
                    continue
                try:
                    info = fazer_ordem(
                        IQOPT, info, row[0], row[1], 
                        row[2], timeframe, "digital", 
                        output, progresso)
                except Exception as e:
                    mostra_mensagem(output, "Um problema aconteceu:" + str(e))
            else:
                mostra_mensagem(output, 
                    f"{row[1]} não está disponível nem na binária nem na digital")
        else:
            if int(row[0]) not in mostrados:
                mostrados.append(int(row[0]))
                print(datetime.fromtimestamp(int(row[0])))

    if time.time() - info['abertas']['tempo'] > 300:
        info['abertas']['tempo'] = time.time()
        try:
            atualizar_abertas(
                IQOPT, info, csv_reader, output)
        except Exception as e:
            print(type(e), e)
  
def main(info = None, output = None, noticias = None, progresso = None):
    ## Informações

    info.update({
        "valor_inicial": info["valor"],
        "soros_atual": 0,
        "gale_atual": 0,
        "ganho_total": 0,
        "perda_total": 0,
        "abertas": {"tempo":0},
        "fazendo_soros": False
    })
    ultima_atualizacao_noticia = datetime.now()
    
    while True:
        if ultima_atualizacao_noticia.day != datetime.now().day:
            ultima_atualizacao_noticia = datetime.now()
            noticias = extrair_noticias()
        MQL_DATA_PATH = Path(info['caminho'])
        try:
            IQOPT = IQ_Option(info["email"], info["senha"])
            IQOPT.connect()
            
            IQOPT.change_balance(info['tipo_conta'])  # PRACTICE / REAL
            
            while True:
                if IQOPT.check_connect() == False:
                    mostra_mensagem(output, "⚙️ Tentando se conectar... ⚙️")
                    IQOPT.connect()
                else:
                    break
            
            mensagem = """
🤖 ROBÔ MT4 TRADING EM EXECUÇÃO 🤖

    🕘 ESPERANDO SINAIS ⬆️⬇️
            """
            mostra_mensagem(output, mensagem)

            try:
                while True:
                    log_to_csv(IQOPT, MQL_DATA_PATH, info, output, noticias, progresso)
                    print(datetime.now().strftime('%d.%m.%Y %H:%M:%S'), end='\r')
                    time.sleep(0.5)
            except KeyboardInterrupt:
                sys.exit(0)
        except KeyboardInterrupt:
            break
        except FileNotFoundError:
            mostra_mensagem(output, 
                "🚫 Ops, ou você errou o endereço do seu mt4 ou seu mt4 não está ligado!")
        except Exception as e:
            print("Aconteceu esse erro:", type(e), e)
            print("Reiniciando o bot.")


if __name__ == '__main__':
    main()        
    input()           
