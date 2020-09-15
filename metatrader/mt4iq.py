from tkinter import END
from iqoptionapi.stable_api import IQ_Option
import csv, logging, time
from datetime import datetime
from pathlib import Path
import getpass, sys
from pprint import pprint

def mostra_mensagem(output, mensagem):
    print(mensagem)
    if output != None:
        output.insert(END, mensagem)

def fazer_ordem(
    IQOPT, inf, timestamp, paridade, 
    direcao, timeframe, tipo = "digital", 
    output = None, progresso = None):
    if tipo == "digital":
        _, identificador = IQOPT.buy_digital_spot(
        paridade, inf["valor"], direcao, int(timeframe))
    else:
        _, identificador = IQOPT.buy(inf['valor'], paridade, direcao, timeframe)
    mensagem = (f"{identificador} >> {datetime.fromtimestamp(int(timestamp))} " + 
          f">> {inf['valor']}, {paridade}, {direcao}, {timeframe}").center(120, " ")
    mostra_mensagem(output, mensagem)

    if identificador != "error":
        if tipo == "digital":
            while True:
                check, lucro = IQOPT.check_win_digital_v2(identificador)
                if check==True:
                    break
        else:
            check, lucro = IQOPT.check_win_v4(identificador)
        if lucro < 0:
            mensagem = f"Você perdeu R${round(lucro, 2)}".center(155, " ")
            mostra_mensagem(output, mensagem)

            inf['soros_atual'] = 0
            inf['ganho_total'] -= abs(lucro)
            inf["perda_total"] += abs(lucro)
            if inf["perda_total"] >= inf["stoploss"]:
                mensagem = f"Bateu no stoploss! Respeite seu gerenciamento!: {round(inf['perda_total'], 2)}."
                mostra_mensagem(output, mensagem)
                sys.exit(0)
            elif inf["martingale"] and inf["gale_atual"] < inf["max_gale"]:
                inf['valor'] *= 2 # Fator multiplicativo
                inf["gale_atual"] += 1
                if inf['vez_gale'] == "vela":
                    fazer_ordem(
                    IQOPT, inf, timestamp, 
                    paridade, direcao, timeframe, 
                    tipo, output, progresso)
            elif inf['soros_gale']:
                inf['valor'] = round(inf['perda_total'] / 2, 2)
                inf['fazendo_soros'] = True
        else:
            mensagem = f"Você ganhou R${round(lucro, 2)}".center(155, " ")
            mostra_mensagem(output, mensagem)

            inf['ganho_total'] += lucro
            if inf['stop'] == "fixo":
                inf["perda_total"] -= lucro
                if inf['perda_total'] <= 0:
                    inf['perda_total'] = 0
            if inf['ganho_total'] >= inf["stopwin"]:
                mensagem = f"Meta Batida, trader!!: {round(inf['ganho_total'], 2)}".center(145, " ")
                mostra_mensagem(output, mensagem)
                sys.exit(0)
            elif inf['fazendo_soros'] or (
                inf["soros"] and inf['soros_atual'] < inf['max_gale']):
                inf["valor"] += lucro
                if inf['fazendo_soros']:
                    inf['perda_total'] -= lucro
                    if inf['perda_total'] <= 0:
                        inf['perda_total'] = 0
                        inf['fazendo_soros'] = False
                else: inf['soros_atual'] += 1
            else:
                inf['soros_atual'] = 0
                inf['valor'] = inf["valor_inicial"]

            inf["gale_atual"] = 0
        
        progress = round(inf['ganho_total'], 2)
        mensagens = [
            f"Seu lucro/perda atual é de R$ {progress}",
            f"{'_' * 40}"
        ]
        if progresso != None:
            progresso.set(progress if progress >= 0 else 0)
        for mensagem in mensagens:
            mostra_mensagem(output, mensagem)
    else:
        mensagem = "Ocorreu um erro na ordem.".center(145, " ")
        mostra_mensagem(output, mensagem)
    return inf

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

def atualizar_abertas(IQOPT, inf, paridades, output):
    mensagem = ">> Verificando se está aberto digital ou binárias <<".center(130, " ")
    mostra_mensagem(output, mensagem)
    abertas = IQOPT.get_all_open_time()
    for par in paridades:
        par = par[1]
        inf["abertas"][par] = {
            "turbo": False,
            "binary": False,
            "digital": False
        }
        for key in inf["abertas"][par].keys():
            inf["abertas"][par][key] = abertas[key][par]['open']
            if inf['abertas'][par][key] == {}:
                inf['abertas'][par][key] = False
    mensagem = "Esperando entradas".center(150, " ")
    mostra_mensagem(output, mensagem)

def get_humor(API, par):
    '''
    Devolve o humor ATUAL dos traders
    '''
    API.start_mood_stream(par)
    resultado = int(100 * round(API.get_traders_mood(par), 2))
    # API.stop_mood_stream(par)
    return resultado

def log_to_csv(IQOPT, MQL_DATA_PATH, inf, output, progresso):

    date = datetime.now()

    log_file = MQL_DATA_PATH / 'Files' / f'{date.strftime("%Y%m%d")}_retorno.csv'
    verificador = False
    while not verificador:
        try:
            with open(log_file) as csv_file:
                csv_reader = csv.reader(csv_file, delimiter=',')
                csv_reader.__next__()

                csv_reader = list(csv_reader)
                delay = round(time.time())-1
            verificador = True
        except PermissionError:
            time.sleep(0.3)

    for row in csv_reader:

        if(delay <= int(row[0])):
            if inf['otc']:
                row[1] += "-OTC"
            timeframe = int(row[3])
            aberto = inf['abertas'].get(row[1])
            if not aberto or aberto['binary']:
                payout = not devolve_payout(
                    IQOPT, row[1], "binary", timeframe)
                if payout * 100 >= inf['payout']:
                    mostra_mensagem(
                        output, f"Payout abaixo de {inf['payout']}%: {payout * 100}")
                    continue
                if inf['tendencia']:
                    humor = get_humor(IQOPT, row[1])
                    if ((humor < 50 and row[2].lower() == "call") or 
                        (humor >= 50 and row[2].lower() == "put")):
                        output.insert(END, 'Contra a tendência')
                        continue

                mensagem = "Fazendo operação na binária".center(145, " ")
                mostra_mensagem(output, mensagem)
                try:
                    inf = fazer_ordem(
                        IQOPT, inf, row[0], row[1], 
                        row[2], timeframe, "binary", 
                        output, progresso)
                except Exception as e:
                    mensagem = "Um problema aconteceu:" + str(e)
                    mostra_mensagem(output, mensagem)
                    
            elif aberto['digital']:
                payout = not devolve_payout(
                    IQOPT, row[1], "digital", timeframe)
                if payout * 100 >= inf['payout']:
                    mostra_mensagem(
                        output, f"Payout abaixo de {inf['payout']}%: {payout * 100}")
                    continue
                mensagem = "Fazendo operação na digital".center(145, " ")
                mostra_mensagem(output, mensagem)
                try:
                    inf = fazer_ordem(
                        IQOPT, inf, row[0], row[1], 
                        row[2], timeframe, "digital", 
                        output, progresso)
                except Exception as e:
                    mensagem = "Um problema aconteceu:" + str(e)
                    mostra_mensagem(output, mensagem)
            else:
                mensagem = f"{row[1]} não está disponível nem na binária nem na digital".center(125, " ")
                mostra_mensagem(output, mensagem)

    if time.time() - inf['abertas']['tempo'] > 300:
        inf['abertas']['tempo'] = time.time()
        try:
            atualizar_abertas(
                IQOPT, inf, csv_reader, output)
        except Exception as e:
            print(type(e), e)
  
def main(inf = None, output = None, progresso = None):
    ## Informações
    if inf == None:
        inf = {
            "email": input("Digite seu e-mail: "),
            "senha": input("Digite sua senha: "),
            "tipo_conta": input(60 * "-" + '\nTipo de conta? [demo/real]: ').lower(),
            "valor": float(input(60 * "-" + "\nQual é o valor de entradas?: ").replace(",", ".")),
            "soros": input(60 * "-" + "\nDeseja a opção de soros (sim/nao): "),                  # True/False                  
            "martingale": input(60 * "-" + "\nDeseja a opção de martingale (sim/nao): "), # True/False
            "max_gale": int(input("\nQual é a quantidade de martingales/soros que deseja? ")),
            "stopwin": float(input(60 * "-" + "\nQual é o seu StopWin (sua meta de hoje): ").replace(",", ".")),
            "stoploss": float(input("\nQual é o seu StopLoss(valor de perda para que o bot pare): ").replace(",", ".")),
            "caminho": input(60 * "-" + "Coloque o caminho do MT4:"),
            "otc": input(60 * "-" + "Hoje é dia de OTC (sim/nao)?"),
            "tendencia": False
        }


        inf['tipo_conta'] = "REAL" if inf['tipo_conta'] == "real" else "PRACTICE"
        inf['soros'] = True if inf['soros'].lower() in ["sim", "s"] else False
        inf['martingale'] = True if inf['martingale'].lower() in ["sim", "s"] else False
        inf["otc"] = inf['otc'].lower() == "sim" 
    
    inf.update({
        "valor_inicial": inf["valor"],
        "soros_atual": 0,
        "gale_atual": 0,
        "ganho_total": 0,
        "perda_total": 0,
        "abertas": {"tempo":0},
        "fazendo_soros": False
    })
    
    while True:
        MQL_DATA_PATH = Path(inf['caminho'])
        try:
            # Agora ele só vai pedir o login se a licenca pedir
            # 'C:/Users/Santiago/AppData/Roaming/MetaQuotes/Terminal/98A82F92176B73A2100FCD1F8ABD7255/MQL4'
            print("************************************************************")
            IQOPT = IQ_Option(inf["email"], inf["senha"])
            IQOPT.connect()
            
            IQOPT.change_balance(inf['tipo_conta'])  # PRACTICE / REAL
            
            while True:
                if IQOPT.check_connect() == False:
                    print('\n>> Erro ao se conectar!\n')
                    IQOPT.connect()
                else:
                    print('\n>> CONECTADO COM SUCESSO NA IQOPTION! <<\n')
                    break
            
            mensagens = [
                "Robô mt4 em execução!".center(145, " "), 
                ">> Aguardando só o sinal.. <<".center(140, " "), 
            ]
            for mensagem in mensagens:
                print(mensagem)
                if output != None:
                    output.insert(END, mensagem)

            try:
                while True:
                    log_to_csv(IQOPT, MQL_DATA_PATH, inf, output, progresso)
                    print(datetime.now().strftime('%d.%m.%Y %H:%M:%S'), end='\r')
                    time.sleep(0.5)
            except KeyboardInterrupt:
                sys.exit(0)
        except KeyboardInterrupt:
            break
        except FileNotFoundError:
            mensagem = "Ops, ou você errou o endereço do seu mt4 ou seu mt4 não está ligado".center(55, " ")
            print(mensagem)
            if output != None:
                output.insert(END, mensagem)
        except Exception as e:
            print("Aconteceu esse erro:", type(e), e)
            print("Reiniciando o bot.")


if __name__ == '__main__':
    main()        
    input()           
