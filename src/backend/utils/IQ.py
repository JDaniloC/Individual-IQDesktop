from iqoptionapi.stable_api import IQ_Option
from datetime import datetime, timedelta
import time, numpy, threading, csv
from pathlib import Path
from messages import *

class IQ_API:
    def __init__(self, login, senha):
        '''
        Recebe o login, e tenta se conectar
        '''
        self.asset, self.timeframe, self.payout_cache = False, False, {}
        self.display_time = lambda *args: args
        self.render_chart = lambda *args: args
        self.switch_off = lambda *args: args

        self.cadeado = threading.Lock()
        self.API = IQ_Option(login, senha)
        if not self.conectar():
            raise ConnectionError(connection_error_msg())

    def mostrar_mensagem(self, msg, logs = False): print(msg, logs)
    def conectar(self, tentativas = 5):
        '''
        Método para se conectar a plataforma.

        1 - Verifica se está conectado
        2 - Se não, espera 1 segundo e tenta se conectar

        Params:
            tentativas: Quantas vezes irá tentar se conectar caso falhar
        Return:
            Boolean True/False dependente do sucesso.
        '''
        self.API.connect()
        for tentativas in range(tentativas):
            if self.API.check_connect():
                self.mostrar_mensagem(connection_success_msg())
                return True
            else:
                self.mostrar_mensagem(connection_trying_msg())
                self.API.connect()
                time.sleep(1)
        return False

    def mudar_treino(self):
        '''
        Muda para a conta treino
        '''
        if self.API.get_balance_mode() != "PRACTICE":
            self.mostrar_mensagem(demo_account_msg())
            self.API.change_balance("PRACTICE")
    
    def mudar_real(self):
        '''
        Muda para a conta real
        '''
        if self.API.get_balance_mode() != "REAL":
            self.mostrar_mensagem(real_account_msg())
            self.API.change_balance("REAL")

    def add_payout_cache(self, paridade, modalidade, payout):
        if paridade not in self.payout_cache:
            self.payout_cache[paridade] = {
                "binary": 0, "digital": 0
            }
        paridade = paridade.upper()
        self.payout_cache[paridade][modalidade] = payout

    def payout_digital(self, paridade):
        '''
        Devolve o payout de uma paridade digital
        '''
        try:
            payout = self.API.get_digital_payout(paridade) / 100
            self.add_payout_cache(paridade, "digital", payout)
            return payout
        except:
            return False

    def payout_binaria(self, paridade, tempo = 1):
        '''
        Devolve o payout de uma paridade binária
        caso não tiver este par, então devolve False
        '''
        payouts = self.API.get_all_profit()
        valor = payouts.get(paridade)
        if valor == None:
            result = False
        else:
            if tempo > 5:
                result = valor['binary'] if valor.get(
                    "binary"
                ) else False
            else:
                result = valor['turbo'] if valor.get(
                    "turbo"
                ) else False
        self.add_payout_cache(paridade, "binary", result)
        return result

    def catalogar_erros(self, mensagem):
        def is_in_list(nome, lista):
            for item in lista:
                if item in nome.lower():
                    return True
            return False
        
        if is_in_list(mensagem, ["is not available", "active_suspended"]):
            self.mostrar_mensagem(closed_asset_msg())
        elif "invalid instrument" in mensagem:
            self.mostrar_mensagem(invalid_asset_msg())
        else: 
            self.mostrar_mensagem(trade_error_msg())

    def ordem(self, paridade, direcao = "call", tempo = 1, 
        valor = 1, tipo = "binary", delay = False, trying = False):
        '''
        Faz uma ordem e devolve o resultado.
        Params:
            direcao: "call" para comprar ou "put" para vender
            tempo: 1, 10, 15
            valor: dinheiro investido 2 - saldo
            tipo: binary ou digital
            delay: tempo para pegar o resultado antes/depois
            Scalper: porcentagem de ganho sobre o valor investido
        return:
            (resultado, lucro)
        '''
        direcao = direcao.lower()

        if self.config.get('prestoploss', False) and (
            self.perda_total - valor <= -self.stoploss):
            self.mostrar_mensagem(pre_stop_loss_msg())
            self.verificar_stop(True)
            return 'error', 0, tipo
        elif self.config.get('prestopwin', 0) > 0:
            missing = (100 - self.config['prestopwin']) / 100
            if self.ganho_total >= self.stopwin * missing:
                self.mostrar_mensagem(pre_stop_win_msg())
                self.verificar_stop(True)
                return 'error', 0, tipo
        
        with self.cadeado:
            if tipo == "binary":
                status, identificador = self.API.buy(
                    valor, paridade, direcao, tempo)
            else:
                status, identificador = self.API.buy_digital_spot_v2(
                    paridade, valor, direcao, tempo)

        if not status:
            if tipo == "digital":
                identificador = str(identificador['message'])
            else: identificador = str(identificador)
            self.catalogar_erros(identificador)
            
            if not trying:
                if self.tipo != "auto": 
                    self.tipo = "binary" if self.tipo == "digital" else "digital"

                tipo = "binary" if tipo == "digital" else "digital"
                self.mostrar_mensagem(switch_trade_type_msg(tipo))
                
                opcoes_modalidade = self.payout_cache.get(paridade.upper())
                payout_modalidade = opcoes_modalidade.get(tipo) if opcoes_modalidade else -1
                payout_atual = round(payout_modalidade * 100) if payout_modalidade else -1
                if payout_atual >= self.config['minimo']:
                    return self.ordem(paridade, direcao, 
                        tempo, valor, tipo, delay, True)
                else:
                    if payout_atual < 0:
                        reason = payout_not_found_msg()
                    else:
                        reason = f"{payout_atual}% < {self.config['minimo']}%"
                    self.mostrar_mensagem(payout_below_minimum_msg(tipo, reason))
            return "error", 0, tipo

        self.popup("add.svg", trade_realized_msg(), direcao.lower())
        self.mostrar_mensagem(self.format_dir(
            f" 🔸 {paridade} | {tipo.capitalize()} | M{tempo} | $ {round(valor, 2)} | {direcao.upper()}"))
        
        self.display_time(self.API.get_remaining(tempo))

        lucro = 0
        if delay == False:
            # Versão que pega no histórico
            if tipo == "binary":
                resultado, lucro = self.API.check_win_v4(identificador) 
            else:
                status = False
                start = time.time()
                time.sleep((tempo * 60) - 10)
                while not status:
                    status, lucro = self.API.check_win_digital_v2(identificador)
                    time.sleep(0.5)
                    if time.time() - start > ((tempo + 1) * 60):
                        raise Exception(digital_loop_error_msg())
                if lucro > 0:
                    resultado = "win"
                elif lucro < 0:
                    resultado = "loose"
                else:
                    resultado = "equal"
        else:
            # Versão que pega na hora
            resultado, lucro = self.API.check_win_v5(
                identificador, tipo, delay)

        return resultado, round(lucro, 2), tipo

    def show_candle_analysis(self, asset: str, amount: int, timeframe: int):
        velas = self.API.get_candles(asset, 
            60 * timeframe, amount, time.time())

        horarios = []
        if velas != [] and velas != None:
            for i in range(len(velas)):
                horarios.append(datetime.fromtimestamp(
                    velas[i]['from']).strftime("%H:%M"))
        self.chart_control("quadrante", horarios)

    def calcular_tendencia(self, par, direcao, timeframe, periodo = 21):
        '''
        Verifica se está em uma tendência forte
        '''
        # pega a última vela
        try:
            dados = [
                x['close'] for x in self.API.get_candles(
                par, timeframe * 60, periodo * 2, time.time())
            ]
        except:
            return True
        # Calcula a SMA
        pesos = numpy.repeat(1.0, periodo) / periodo
        if len(pesos) == 0:
            self.mostrar_mensagem(verify_tendency_period())
            return True
        
        mov_avg = numpy.convolve(
            dados, pesos, 'valid').tolist()
        diferenca = mov_avg[-1] - mov_avg[-periodo]

        return True if (
            direcao.lower() == "call" 
            and diferenca > 0) or (
            direcao.lower() == "put" 
            and diferenca < 0) else False
    
    def get_chart_candles(self, asset = "", timeframe = 0, candles = []):
        if asset == "" or timeframe == 0:
            asset, timeframe = self.asset, self.timeframe

        if not asset or not timeframe: return

        if candles == []:
            candles = self.API.get_candles(
                asset, timeframe * 60, 20, time.time())
        
        total = 0
        result = []
        for candle in candles:
            direction = ("call" if candle['open'] < candle['close'] else "put" 
                if candle['open'] > candle['close'] else "doji")
            volume = candle['open'] - candle['close']
            total += volume
            result.append({'dir': direction, 'volume': volume, "from": candle['from']})

        factor = total / len(candles) if len(candles) > 0 else 1
        variation = 0
        for candle in result:
            variation += (candle['volume'] - factor) ** 2

        variation /= len(candles) - 1 if len(candles) > 1 else 1
        menor = float('inf')

        for candle in result:
            candle['volume'] = round((variation - candle['volume']) * 100000)
            if (candle['dir'] != "doji" and abs(candle['volume']) < menor 
                and candle['volume'] != 0):
                menor = abs(candle['volume'])
            candle['from'] = datetime.fromtimestamp(candle['from']).strftime("%H:%M")

        for candle in result:
            candle['volume'] /= menor

        return result

    def entradas_metatrader(self):
        '''
        Abre o arquivo na pasta do metatrader
        E devolve a lista de entradas.
        '''
        date = datetime.now()
        metatrader_path = self.config.get('metatrader', "")
        log_file = Path(metatrader_path) / 'Files' / f'{date.strftime("%Y%m%d")}_retorno.csv'
        self.mostrar_mensagem(searching_metatrader_trades())
        procurando = False
        while not procurando:
            try:
                with open(log_file) as csv_file:
                    csv_reader = csv.reader(csv_file, delimiter=',')
                    csv_reader.__next__()
                    csv_reader = list(csv_reader)
                return csv_reader
            except PermissionError:
                time.sleep(0.3)
            except Exception as error:
                self.mostrar_mensagem(report_trade_error_msg(
                    type(error), error), True)
                procurando = True
        return False

    def format_dir(self, text):
        return text.replace("CALL", "⬆️").replace("PUT", "⬇️")

    def format_candles(self, text):
        return text.replace("CALL", "🟢"
            ).replace("PUT", "🔴").replace("DOJI", "⚪️")

    @staticmethod
    def martingale(tipo_martin, payout, 
        perca, valor = 1, lucro = 1):
        '''
        Calcula o martingale onde:
            tipo_martin:
                type: float (valor * tipo_martin)
                type: string
                    simples (valor * 2)
                    agressivo (perca * 2.3)
                    leve (vai manter o lucro inicial)
                    seguro (apenas recupera o valor)
                    porcento (vai aumentar uma porcentagem)
            payout: profit da paridade
            perca: valor perdido
            valor: entrada do valor
            lucro: alvo inicial
        '''

        if type(tipo_martin) == float:
            return round(valor * tipo_martin, 2)
        tipo_martin = tipo_martin.lower()
        if tipo_martin == "agressivo":
            return round(abs(perca) * 2.3, 2)
        elif tipo_martin == "simples":
            return round(valor * 2)
        elif tipo_martin == "leve":
            return (abs(perca) + lucro) / payout
        elif tipo_martin == "seguro":
            return round(abs(perca)/payout, 2)
        elif tipo_martin == "percent":
            return round((abs(perca) + lucro) / payout, 2)
        else:
            return round((abs(perca) + abs(perca) * lucro)/payout, 2)

    @staticmethod
    def esperarAte(horas, minutos, segundos = 0, 
        data = (), tolerance = 0, output = False):
        '''
        Espera até determinada data/hora:minuto:segundo do dia
        Se a data não for passada, será considerada a data atual
        formato da data: (dia, mes, ano)
        '''
        if data == ():
            data = datetime.now()
        else:
            data = datetime(*data[::-1])
        alvo = datetime.fromtimestamp(
            data.replace(
                hour = horas, 
                minute = minutos, 
                second = segundos, 
                microsecond = 0
            ).timestamp() - tolerance)
        agora = datetime.utcnow().timestamp() - 10800 # -3Horas
        segundos = alvo.timestamp() - agora
        if segundos > 10:
            if output:
                # Isso daqui é a correção
                alvo = alvo.fromtimestamp(
                    alvo.timestamp() + tolerance
                )
                output(f"\n ⏳ Próxima operação às {alvo.strftime('%H:%M:%S')} ⏳")
            time.sleep(segundos)
            return True
        if segundos > (-10 - tolerance):
            return True
        return False

    def esperar_proximo_minuto(self, minutos = 1, segundos = 56):
        correcao = self.config.get('correcao', 0)
        espera = (((datetime.now() + timedelta(
            seconds = 50 * minutos)
        ).replace(second = segundos) - timedelta(
            seconds = correcao)
        ).timestamp() - time.time())
        
        if espera < 0: espera = 0
        self.display_time(round(espera))
        time.sleep(espera)
