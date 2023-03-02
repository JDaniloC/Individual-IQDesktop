from utils.lista_taxa import ListaTaxa
from messages import *
import time

class Estrategias(ListaTaxa):
    def operar_chinesa(self):
        last_update, paridades = self.update_abertas()
        SSMA_1 = self.config.get("chinesa_1", 3)
        SSMA_2 = self.config.get("chinesa_2", 50)
        MOAVDE = self.config.get("chinesa_mad", 20)
        self.tempo = self.config.get("timeframe", 5)

        self.mostrar_mensagem(init_chinese_msg(
            self.tempo, SSMA_1, SSMA_2, MOAVDE))
        while not self.verificar_stop():
            for paridade in paridades:
                dataframe = self.get_dataframe_candles(
                    paridade, self.tempo, MOAVDE * 10)
                if len(dataframe) == 0: continue

                dev_direction = self.moving_average_deviation(dataframe, MOAVDE)
                indicator_ssma_3_line = self.get_SSMA(dataframe, SSMA_1)
                indicator_ssma_50_line = self.get_SSMA(dataframe, SSMA_2)
                
                was_collision, col_direction = self.indicator_lines_collision(
                    indicator_ssma_3_line, indicator_ssma_50_line)
                is_confluence = dev_direction == col_direction

                if was_collision and is_confluence:
                    tipo, payout = self.recebe_payout(paridade, self.tempo)
                    payout_minimo = self.config.get("minimo", 0) / 100
                    dados = [time.time(), paridade, self.valor, 
                        dev_direction.upper(), 
                        f"{tipo.capitalize()} M{self.tempo}"]

                    if (self.ativar_noticias and not 
                        self.verificar_noticias(paridade)):
                        continue

                    if payout_minimo <= payout:
                        self.realizar_trade(self.valor, paridade, dev_direction, 
                                            self.tempo, payout, tipo, dados)
                        if self.verificar_stop():
                            time.sleep(1)
                            break

                time.sleep(0.1)
            time.sleep(5)

            if (time.time() - last_update) > 600:
                last_update, paridades = self.update_abertas()
        self.finish_trade()

    def operar_berman(self):
        last_update, paridades = self.update_abertas()
        BBANDS_PERIOD = self.config.get("berman_bbands", 20)
        EMA_PERIOD = self.config.get("berman_ema", 100)
        self.tempo = self.config.get("timeframe", 5)

        self.mostrar_mensagem(init_berman_msg(
            self.tempo, BBANDS_PERIOD, EMA_PERIOD))

        while not self.verificar_stop():
            for paridade in paridades:
                taxa_atual, up, low, emma = self.berman_strategy(
                    paridade, EMA_PERIOD, BBANDS_PERIOD)

                if (taxa_atual >= up and emma > up) or (
                    taxa_atual <= low and emma < low):
                    tipo, payout = self.recebe_payout(paridade, self.tempo)
                    payout_minimo = self.config.get("minimo", 0) / 100
                    direcao = 'put' if taxa_atual >= up else 'call'
                    
                    dados = [time.time(), paridade, self.valor, direcao.upper(), 
                        f"{tipo.capitalize()} M{self.tempo}"]
                    
                    if (self.ativar_noticias and not 
                        self.verificar_noticias(paridade)):
                        continue
                    
                    if payout_minimo <= payout:
                        self.realizar_trade(self.valor, paridade, direcao, 
                                            self.tempo, payout, tipo, dados)
                        if not self.verificar_stop():
                            self.esperar(60)
                        else: time.sleep(1)
                elif self.verificar_stop(): break
                time.sleep(0.1)
            time.sleep(5)

            if (time.time() - last_update) > 600:
                last_update, paridades = self.update_abertas()
        self.finish_trade()
        
    def operar_donchian(self):
        self.mostrar_mensagem(init_donchian_msg())
        last_update, paridades = self.update_abertas()
        self.tempo = 3

        while not self.verificar_stop():
            for paridade in paridades:
                try:
                    velas = self.API.get_candles(
                        paridade, 60, 21, time.time())
                except:
                    time.sleep(0.1)
                    continue

                if len(velas) == 0: 
                    time.sleep(0.1)
                    continue

                taxas_min = []
                taxas_max = []
                
                for candles in velas:
                    taxas_min.append(round(candles['min'], 6))
                    taxas_max.append(round(candles['max'], 6))
                
                if len(taxas_min) == 1 or len(taxas_max) == 1:
                    time.sleep(0.1)
                    continue
                
                # Donchian
                maior = sorted(taxas_max, reverse=True)[0]
                menor = sorted(taxas_min)[0]
                
                # Fractal
                fractal = None
                ultima = velas[-1]
                penultima = velas[-2]
                antipenultima = velas[-3]
                if (penultima['max'] > antipenultima['max'] 
                    and penultima['max'] > ultima['max']):
                    fractal = 'CALL'
                elif (penultima['min'] < antipenultima['min'] 
                    and penultima['min'] < ultima['min']):
                    fractal = 'PUT'
                    
                # Ultimas 3 velas respeitam os limites do Donchian
                limite_acima = False if (
                    ultima['max'] > maior or 
                    penultima['max'] > maior or 
                    antipenultima['max'] > maior
                ) else True
                limite_abaixo = False if (
                    ultima['min'] < menor or 
                    penultima['min'] < menor or 
                    antipenultima['min'] < menor
                ) else True
                
                if fractal is not None:
                    is_max = round(penultima['max'], 6) >= maior
                    is_min = round(penultima['min'], 6) <= menor
                    if (fractal == 'CALL' and is_max and limite_acima) or (
                        fractal == 'PUT' and is_min and limite_abaixo
                    ):
                        _, payout = self.recebe_payout(paridade, self.tempo)
                        payout_minimo = self.config.get("minimo", 0) / 100
                        direcao = "CALL" if fractal == "PUT" else "PUT"
                        dados = [time.time(), paridade, self.valor, 
                            direcao.upper(), f"Binary M{self.tempo}"]
                    
                        if (self.ativar_noticias and not 
                            self.verificar_noticias(paridade)):
                            continue
                        
                        if payout_minimo <= payout:
                            self.realizar_trade(self.valor, paridade, 
                                direcao, 3, payout, "binary", dados)
                            if not self.verificar_stop():
                                self.esperar(60)
                            else: time.sleep(1)
                        
                if self.verificar_stop(): break
                time.sleep(0.1)
            time.sleep(5)
            if (time.time() - last_update) > 600:
                last_update, paridades = self.update_abertas()
        self.finish_trade()
        
    def operar_value_chart(self):		
        CANDLE_AMOUNT = self.config.get("vchart_candles", 7)
        SUPERIOR_LINE = self.config.get("vchart_high", 10)
        INFERIOR_LINE = self.config.get("vchart_low", -10)
        PERCENT_OFFSET = self.config.get("vchart_pct", 100)
        self.tempo = self.config.get("timeframe", 5)
        TIMEFRAME = self.tempo * 60

        if CANDLE_AMOUNT == 0: CANDLE_AMOUNT = 1
        if PERCENT_OFFSET < 0: PERCENT_OFFSET = 0
        if INFERIOR_LINE > 0: -INFERIOR_LINE

        if INFERIOR_LINE > SUPERIOR_LINE:
            SUPERIOR_LINE, INFERIOR_LINE = INFERIOR_LINE, SUPERIOR_LINE
        elif INFERIOR_LINE == SUPERIOR_LINE:
            INFERIOR_LINE -= 1
            SUPERIOR_LINE += 1

        self.mostrar_mensagem(init_value_chart_msg(
            self.tempo, SUPERIOR_LINE, INFERIOR_LINE, 
            CANDLE_AMOUNT, PERCENT_OFFSET))
        
        last_update, paridades = self.update_abertas()

        for paridade in paridades:
            self.API.start_candles_stream(paridade, TIMEFRAME, CANDLE_AMOUNT)

        while not self.verificar_stop():
            for paridade in paridades:
                candles = self.API.get_realtime_candles(
                    paridade, TIMEFRAME).copy()
                if len(candles) <= 1: 
                    time.sleep(0.1)
                    continue

                open = list(reversed([ candles[x]['open'] for x in candles ]))
                close = list(reversed([ candles[x]['close'] for x in candles ]))
                high = list(reversed([ candles[x]['max'] for x in candles ]))
                low = list(reversed([ candles[x]['min'] for x in candles ]))
                
                left_range = self.candle_chart_range(CANDLE_AMOUNT, high, low, close)
                
                average = [(high[x] + low[x]) / 2 for x in range(len(high))]
                average_sma = self.list_sma(average, CANDLE_AMOUNT)
                v_close = (close[0] - average_sma) / left_range
                direction = "CALL" if open[0] > close[0] else "PUT"

                try:
                    inferior = round((v_close / SUPERIOR_LINE) * 100, 2)
                    superior = round((v_close / INFERIOR_LINE) * 100, 2)		
                except:
                    inferior, superior = 0, 0

                if inferior >= PERCENT_OFFSET and direction == "PUT":
                    direcao = "PUT"
                elif superior >= PERCENT_OFFSET and direction == "CALL":
                    direcao = "CALL"
                else: 
                    direcao = ""

                if direcao:
                    tipo, payout = self.recebe_payout(paridade, self.tempo)
                    payout_minimo = self.config.get("minimo", 0) / 100
                    dados = [time.time(), paridade, self.valor, direcao.upper(), 
                            f"{tipo.capitalize()} M{self.tempo}"]

                    if (self.ativar_noticias and not 
                        self.verificar_noticias(paridade)):
                        continue
                    
                    if payout_minimo <= payout:
                        self.realizar_trade(self.valor, paridade, direcao, 
                                            self.tempo, payout, tipo, dados)
                        if not self.verificar_stop():
                            self.esperar(60)
                        else: time.sleep(1)

                time.sleep(0.1)
            time.sleep(5)
            if (time.time() - last_update) > 600:
                last_update, paridades = self.update_abertas()
        self.finish_trade()
        