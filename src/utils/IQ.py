import time, numpy, threading, csv, pandas, finta, math
from iqoptionapi.stable_api import IQ_Option
from talib.abstract import BBANDS, EMA
from datetime import datetime
from functools import reduce
from pathlib import Path
from messages import *

class IQ_API:
    def __init__(self, login, senha):
        '''
        Recebe o login, e tenta se conectar
        '''
        self.asset, self.timeframe, self.payout_cache = False, False, {}
        self.active_threads, self.espera = dict(), list()

        self.cadeado = threading.Lock()
        self.API = IQ_Option(login, senha)
        if not self.conectar():
            raise ConnectionError(connection_error_msg())

    def mostrar_mensagem(self, msg: str, logs = False): print(msg, logs)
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
                self.mostrar_mensagem(connection_success_msg(), True)
                return True
            else:
                self.mostrar_mensagem(connection_trying_msg(), True)
                self.API.connect()
                time.sleep(1)
        return False

    def mudar_treino(self):
        '''
        Muda para a conta treino
        '''
        if self.API.get_balance_mode() != "PRACTICE":
            self.mostrar_mensagem(demo_account_msg(), True)
            self.API.change_balance("PRACTICE")
    
    def mudar_real(self):
        '''
        Muda para a conta real
        '''
        if self.API.get_balance_mode() != "REAL":
            self.mostrar_mensagem(real_account_msg(), True)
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
                new_time = tempo
                if tempo == 5:
                    atual = datetime.utcnow()
                    if ((atual.minute % 5 == 4 and atual.second < 30) 
                        or atual.minute % 5 < 4): 
                        new_time = 5 - (atual.minute % 5)
                
                status, identificador = self.API.buy(
                    valor, paridade, direcao, new_time)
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

        self.show_popup("add.svg", trade_realized_msg(), direcao.lower())
        self.mostrar_mensagem(self.format_dir(
            f" 🔸 {paridade} | {tipo.capitalize()} | M{tempo} | $ {round(valor, 2)} | {direcao.upper()}"))
        
        now = datetime.now()
        remain_minute = tempo - (now.minute % tempo)
        remaining_time = remain_minute * 60 - now.second
        if tempo > 1 and remaining_time < 60:
            remaining_time += tempo * 60
        self.display_time(remaining_time)

        lucro = 0
        if delay == False:
            # Versão que pega no histórico
            if tipo == "binary":
                resultado, lucro = self.API.check_win_v4(identificador) 
            else:
                status = False
                start = time.time()
                time.sleep(max(remaining_time - 5, 0))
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
            self.mostrar_mensagem(verify_tendency_period_msg())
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
        def normalize(value: float, min_value: float, 
                      max_value: float) -> float:
            if max_value != min_value:
                return (value - min_value) / (max_value - min_value)
            return value / len(result)

        if asset == "" or timeframe == 0:
            asset, timeframe = self.asset, self.timeframe

        if not asset or not timeframe: return

        if candles == []:
            candles = self.API.get_candles(asset, 
                timeframe * 60, 80, time.time())
        
        result = []
        min_value, max_value = float("inf"), float("-inf")
        for candle in candles:
            _open, _close = candle['open'], candle['close']
            direction = ("call" if _open < _close else "put" 
                            if _open > _close else "doji")
            
            if _open < min_value:
                min_value = _open
            
            if _open > max_value:
                max_value = _open
            
            if _close < min_value:
                min_value = _close
            
            if _close > max_value:
                max_value = _close
            
            from_hour = datetime.fromtimestamp(
                candle['from']).strftime("%H:%M")
            result.append({
                "open": _open,
                "close": _close,
                "dir": direction,
                "from": from_hour,
            })

        for candle in result:
            c_open = normalize(candle['open'] , min_value, max_value)
            c_close = normalize(candle['close'], min_value, max_value)
            candle['volume'] = (c_open - c_close) * 400
            candle['min'] = min_value
            candle['max'] = max_value

        return result

    def path_to_metatrader(self):
        date = datetime.now()
        metatrader_path = self.config.get('metatrader', "")
        log_file = Path(metatrader_path) / 'Files' / f'{date.strftime("%Y%m%d")}_retorno.csv'
        return log_file

    def entradas_metatrader(self):
        '''
        Abre o arquivo na pasta do metatrader
        E devolve a lista de entradas.
        '''
        log_file = self.path_to_metatrader()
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

    def berman_strategy(self, paridade: str, ema_period: int, 
                        bbands_period: int) -> tuple:
        quantidade = 1000
        velas = self.API.get_candles(
            paridade, self.tempo * 60, 
            quantidade, time.time())
        if velas is None or len(velas) == 0:
            return 0, 0, 0, 0

        dados = {
            'open': numpy.empty(quantidade),
            'high': numpy.empty(quantidade), 
            'low': numpy.empty(quantidade),
            'close': numpy.empty(quantidade),
            'volume': numpy.empty(quantidade)
        }
        
        for x in range(quantidade):
            for key in dados:
                new_key = key.replace(
                    "high", "max"
                ).replace("low", "min")
                if len(velas) <= x: continue
                dados[key][x] = velas[x][new_key]

        emma_result = EMA(dados, timeperiod=ema_period)
        up, _, low = BBANDS(dados, matype=0, nbdevdn=2.5,
            timeperiod=bbands_period, nbdevup=2.5)
        
        up = round(up[len(up) - 2], 5)
        low = round(low[len(low) - 2], 5)
        taxa_atual = round(velas[-1]['close'], 5)
        emma = round(emma_result[-1], 5)

        return taxa_atual, up, low, emma

    def get_dataframe_candles(self, asset: str, 
            timeframe: int, periods: int = 200
        ) -> pandas.DataFrame:
        """
        Recebe X velas e transforma em um dataframe
        Por fim renomeia as colunas max e min
        """
        velas = self.API.get_candles(
            asset, timeframe * 60, 
            periods, time.time())
        
        dataframe = pandas.DataFrame(velas)
        dataframe.rename(columns={ 
            "max": "high", "min": "low" 
        }, inplace=True)
        
        return dataframe
        
    def update_abertas(self) -> tuple:
        try:
            abertas = self.API.get_all_open_time()
            turbo, last_update = abertas["turbo"], time.time()
            paridades = set([x for x in turbo if turbo[x]["open"]])
        except:
            self.mostrar_mensagem(cannot_get_candles_msg())
            self.API.connect()
            last_update, paridades = time.time() + 500, []
        if self.config.get("assets"):
            new_paridades = [x for x in paridades if x in self.config.get("assets")]
            self.mostrar_mensagem(assets_count_msg(len(paridades), len(new_paridades)))
            paridades = new_paridades
        return last_update, paridades

    @staticmethod
    def moving_average_deviation(
        dataframe: pandas.DataFrame, 
        periods: int = 20) -> str:
        '''
        Devolve a direção do indicador moving average deviation
        Com base na diferença do penúltimo com o último MAD
        '''
        src = finta.TA.SSMA(dataframe, periods)
        
        diff_right_now = dataframe.iloc[-1]['close'] - src.iloc[-1]
        diff_before_now = dataframe.iloc[-2]['close'] - src.iloc[-2]
        is_increasing = diff_right_now >= diff_before_now

        return 'CALL' if is_increasing else 'PUT'			
        
    @staticmethod
    def indicator_lines_collision(
            first: pandas.core.series.Series, 
            second: pandas.core.series.Series
        ) -> tuple:
        """
        Devolve se as linhas colidiram e o sentido
        """
        BEFORE, NOW = -2, -1
        is_greater_before = first.iloc[BEFORE] > second.iloc[BEFORE]
        is_less_right_now = first.iloc[NOW] <= second.iloc[NOW]
        is_decreasing = is_greater_before and is_less_right_now

        if is_decreasing:
            return True, "PUT"

        is_less_before = first.iloc[BEFORE] < second.iloc[BEFORE]
        is_greater_now = first.iloc[NOW] >= second.iloc[NOW]
        is_increasing = is_less_before and is_greater_now

        if is_increasing:
            return True, "CALL"

        return False, "DOJI"

    @staticmethod
    def get_SSMA(dataframe: pandas.DataFrame, period: int):
        return finta.TA.SSMA(dataframe, period)

    @staticmethod
    def list_sma(candles, periodo):
        candles = candles[:periodo]
        candle_sum = reduce((lambda last, x: last + x), candles)
        return candle_sum / len(candles)

    def candle_chart_range(self, candle_amount: int, 
                            high: list, low: list, close: list) -> float:
        def access(array, index):
            if abs(round(index)) >= len(array):
                return 0
            return array[abs(round(index))]
        
        if candle_amount > 7:
            quadrantes = round(candle_amount / 5)
            high_sorted = sorted(high[quadrantes:], reverse=True)
            low_sorted = sorted(low[quadrantes:])

            if len(high_sorted) < 1 or len(low_sorted) < 1: return 0

            has_one_quadrante = quadrantes == 1
            previous = high_sorted[0] - low_sorted[0]

            var_1 = abs(close[0] - close[quadrantes]) if (
                previous == 0 and has_one_quadrante) else -quadrantes
            previous = access(high_sorted, -quadrantes+1) - access(low_sorted, -quadrantes)

            var_2 = abs(access(close, -quadrantes) - access(close, -quadrantes*2)) if (
                previous == 0 and has_one_quadrante) else previous
            previous = access(high_sorted, -quadrantes*2) - access(low_sorted, -quadrantes*2)
            
            var_3 = abs(access(close, -quadrantes*2) - access(close, -quadrantes*3)) if (
                previous == 0 and has_one_quadrante) else previous
            previous = access(high_sorted, -quadrantes*3) - access(low_sorted, -quadrantes*3)
            
            var_4 = abs(access(close, -quadrantes*3) - access(close, -quadrantes*4)) if (
                previous == 0 and has_one_quadrante) else previous
            previous = access(high_sorted, -quadrantes*4) - access(low_sorted, -quadrantes*4)
            
            var_5 = abs(access(close, -quadrantes*4) - access(close, -quadrantes*5)) if (
                previous == 0 and has_one_quadrante) else previous
            
            left_range = ((var_1 + var_2 + var_3 + var_4 + var_5) / 5) * .2
        else:
            candle_delta = [abs(x - close[1]) for x in close]
            var0 = candle_delta if (
                candle_delta[0] > (high[0] - low[0]) or high[0] == low[0]
            ) else [high[x] - low[x] for x in range(len(high))]
            
            left_range = self.list_sma(var0, 5) * .2
        
        return left_range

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

    def esperarAte(self, horas, minutos, segundos = 0, 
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
            self.display_time(round(segundos))
            time.sleep(segundos)
            return True
        if segundos > (-10 - tolerance):
            return True
        return False

    def esperar(self, segundos = 0):
        self.display_time(round(segundos))
        time.sleep(segundos)

    def start_thread(self, func, *args, **kwargs):
        current_session = f"{time.time()}"
        self.active_threads[current_session] = True
        thread = threading.Thread(
            name = current_session,
            target = func,
            args = args,
            daemon = True,
            kwargs = kwargs
        )
        self.espera.append(thread)
        thread.start()
        return thread

    def is_running(self, thread_name: str = None):
        if thread_name is None:
            thread_name = threading.current_thread().getName()
        return (thread_name in self.active_threads
                and self.active_threads[thread_name])
