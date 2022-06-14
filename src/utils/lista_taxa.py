from utils.operar import Operacao
import threading, time, traceback
from datetime import datetime
from messages import *

class ListaTaxa(Operacao):
    def operar_lista_taxa(self):
        """
        1 - Percorre todos os comandos.
        2 - Pausa o script até a próxima hora:min
        3 - Calcula o payout da paridade
        4 - Cria uma thread para o método operar
        """
        def formatHour(number):
            """
            Converte números de 1 dígito para 2 dígitos:
                0:0 -> 00:00
                2/1/2000 -> 02/01/2000
            """
            return str(number) if len(str(number)) != 1 else "0" + str(number)

        self.placar(round(self.saldo_inicial, 2), 
            round(self.saldo_inicial, 2), 
            self.stopwin, self.stoploss, 0, 0)
        self.valor = self.valor_inicial
        secao_atual = threading.current_thread().getName()
        self.lista_sinais = self.config.get("comandos", [])

        self.espera, par_taxa = [], {}
        for comando in self.lista_sinais:
            if comando["tipo"] == "taxas":
                paridade = comando["par"]
                valor = (
                    comando["taxa"], 
                    comando["ordem"],
                    comando["timeframe"]
                )
                if paridade not in par_taxa:
                    par_taxa[paridade] = [valor]
                else:
                    par_taxa[paridade].append(valor)
        
        self.tempo = self.config.get("timeframe", 5)
        for paridade, infos in par_taxa.items():
            self.asset, self.timeframe = paridade, self.tempo
            thread = threading.Thread(
                name = secao_atual,
                target = self.esperar_taxa, 
                args = (paridade, infos, secao_atual),
                daemon = True)
            self.espera.append(thread)
            thread.start()

        # Lista
        if len(self.lista_sinais) == 0:
            self.mostrar_mensagem(no_list_found())
            self.verificar_stop(True)
        for index, comando in enumerate(self.lista_sinais):
            if comando["tipo"] == "taxas": continue

            data = comando["data"]
            horas, minutos = comando["hora"]
            timeframe = comando['timeframe'] if comando['timeframe'] != 0 else self.tempo
            segundos = 0
            
            paridade = comando['par']
            direcao = comando['ordem']
            dados = [time.time(), paridade, self.valor,
                direcao.upper(), f"M{timeframe}"]

            if self.esperarAte(horas, minutos, segundos, data, 
                self.config['correcao'] + 1, self.mostrar_mensagem):

                tipo, payout = self.recebe_payout(paridade, timeframe)
                dados[4] = f"{tipo.capitalize()} M{timeframe}"
                following_trend = self.verificar_tendencia(
                    paridade, direcao, timeframe, dados)
                following_news = self.verificar_noticias(paridade)
                following_payout = self.verificar_payout(paridade, payout, dados)
                not_posgale = self.verificar_posgale()

                if self.verificar_stop():
                    break
                
                if (following_payout and following_news 
                    and following_trend and not_posgale
                    and self.trades_now < self.max_trades):
                    nova_secao = f"{time.time()}"
                    self.operacoes_ativas[nova_secao] = True
                    self.trades_now += 1
                    thread = threading.Thread(
                        target = self.realizar_trade, 
                        name = nova_secao, 
                        args = (self.valor, paridade, direcao, 
                            timeframe, payout, tipo, dados),
                        daemon = True)
                    self.espera.append(thread)
                    thread.start()
                self.mostrar_mensagem(remaining_trades(len(self.lista_sinais) - index))
            else:
                self.gravar_resultado("hour", 0, dados)
                self.mostrar_mensagem(trade_hour_passed(comando['par'], 
                    f"{formatHour(horas)}:{formatHour(minutos)}"))
        
            if self.verificar_stop(): break

        for thread in self.espera:
            thread.join()

        time.sleep(1)
        if not self.verificar_stop():
            self.verificar_stop(True)
            self.verificar_stop()
        self.operacoes_ativas[secao_atual] = False

    def esperar_taxa(self, paridade: str, taxas: list, secao_atual: str):
        '''
        1 - Verifica se a taxa atual ultrapassou alguma das especificadas
        2 - Cria uma thread para o método operar
        '''
        def verify_update():
            now_time = time.time()
            last_update = self.last_chart_update
            if (self.asset == paridade and
                (now_time - last_update) < 5):
                for taxa in taxas:
                    self.add_chart_line(taxa[0])
                self.last_chart_update = now_time - 10

        def update_chart(taxa_hitted):
            candles = self.get_chart_candles(paridade, timeframe)
            self.asset, self.timeframe = paridade, timeframe
            self.last_chart_update = time.time()
            self.render_candles(candles)
            for taxa in taxas:
                self.add_chart_line(taxa[0])
            self.add_chart_line(taxa_hitted, "yellow")

        verify_update()
        self.API.start_candles_stream(paridade, 60, 1)
        ultimo = {}
        while ultimo == {}:
            ultimo = self.API.get_realtime_candles(paridade, 60)
            ultimo = ultimo[list(ultimo.keys())[0]]['close']
            time.sleep(1)

        binary_flexible = self.config.get("flexible", False)
        self.mostrar_mensagem(waiting_taxes(paridade, taxas, self.tempo))
        while secao_atual == self.secao_atual and not self.verificar_stop():   
            velas = self.API.get_realtime_candles(paridade, 60)
            try:
                abertura = velas[list(velas.keys())[0]]['open']
                fechamento = velas[list(velas.keys())[0]]['close']
            except:
                traceback.print_exc()
                time.sleep(1)
                continue
            
            for index, (taxa, direcao, timeframe) in enumerate(taxas.copy()):
                timeframe = self.tempo if timeframe == 0 else timeframe
                if (fechamento >= taxa and ultimo < taxa or 
                    fechamento <= taxa and ultimo > taxa):

                    if direcao == "":
                        direcao = "call" if abertura > fechamento else "put"
                    tipo, payout = self.recebe_payout(paridade, timeframe)

                    dados = [time.time(), paridade, self.valor, direcao,
                             f"{tipo.capitalize()} M{timeframe}"]

                    following_trend = self.verificar_tendencia(
                        paridade, direcao, timeframe, dados)
                    following_news = self.verificar_noticias(paridade)
                    following_payout = self.verificar_payout(paridade, payout, dados)


                    if (following_payout and following_news and following_trend
                        and self.trades_now < self.max_trades):
                        self.mostrar_mensagem(taxes_trade(paridade, taxa))
                        threading.Thread(target = update_chart, 
                                         args = (taxa,)).start()

                        if self.config.get("taxas_vela", "retracao") != "retracao":
                            self.esperar_proximo_minuto(segundos = 59)
                            velas = self.API.get_candles(paridade, 
                                60 * timeframe, 1, time.time())
                            direcao = velas[0]["close"] - velas[0]["open"]
                            direcao = "call" if direcao < 0 else "put"

                        if (tipo == "binary" and timeframe == 5 
                            and binary_flexible):
                            atual = datetime.utcnow()
                            if ((atual.minute % 5 == 4 and atual.second < 30) 
                                or atual.minute % 5 < 4): 
                                timeframe = 5 - (atual.minute % 5)
                        
                        self.trades_now += 1
                        self.realizar_trade(self.valor, paridade, 
                            direcao, timeframe, payout, tipo, dados)
                    else:
                        self.gravar_resultado("hour", 0, dados)

                    try: taxas.pop(index)
                    except: traceback.print_exc()
                    break
            verify_update()
            ultimo = fechamento
            time.sleep(self.config.get('correcao', 0) + 0.1)
        self.API.stop_candles_stream(paridade, 60)

    def operar_metatrader(self):
        '''
        Espera receber entradas do metatrader
        Faz a operação e devolve o resultado
        '''

        self.placar(round(self.saldo_inicial, 2), 
            round(self.saldo_inicial, 2), 
            self.stopwin, self.stoploss, 0, 0)
        self.valor = self.valor_inicial
        secao_atual = threading.current_thread().getName()

        ultimos = []
        self.mostrar_mensagem(metatrader_wait())
        self.mostrar_mensagem(searching_metatrader_trades(self.path_to_metatrader()))
        while secao_atual == self.secao_atual and not self.verificar_stop():   
            time.sleep(0.5)
            entradas = self.entradas_metatrader()
            if not entradas: continue
            delay = round(time.time()) - 2

            for entrada in entradas:
                timestamp, paridade, direcao, timeframe = entrada
                timestamp, timeframe = int(timestamp), int(timeframe)
                paridade = paridade.strip().upper()
                direcao = direcao.upper()

                dados = [timestamp, paridade, direcao, f"M{timeframe}"]
                if delay <= timestamp and [
                    paridade, timestamp] not in ultimos:
                    ativos = sum(list(self.current_trades.values()))
                    if (paridade in self.current_trades and 
                        self.current_trades[paridade] >= self.max_par
                        ) or ativos >= self.max_trades:
                        continue
                    ultimos.append([paridade, timestamp])
                    tipo, payout = self.recebe_payout(paridade, timeframe)

                    dados[4] = f"{tipo} {timeframe}"
                    if not self.verificar_tendencia(paridade, 
                        direcao, timeframe, dados):
                        continue

                    if not self.verificar_noticias(paridade):
                        self.gravar_resultado("trend", 0, dados)
                        continue

                    if self.config["minimo"] / 100 <= payout:
                        if paridade in self.current_trades:
                            self.current_trades[paridade] += 1
                        else:
                            self.current_trades[paridade] = 1
                        nova_secao = f"{time.time()}"
                        self.operacoes_ativas[nova_secao] = True
                        threading.Thread(
                            target = self.realizar_trade, name = nova_secao, 
                            args = (self.valor, paridade, direcao, timeframe, 
                            payout, tipo, 0, dados), daemon = True).start()
                    else:
                        self.gravar_resultado("trend", 0, dados)
                        self.mostrar_mensagem(f"{paridade} não atende o payout mínimo {payout * 100}% < {self.config['minimo']}%")
        self.verificar_stop()
        self.operacoes_ativas[secao_atual] = False