from utils.investing import extrair_noticias
from datetime import datetime, timedelta
import threading, time, amanobot
from utils.IQ import IQ_API
from messages import *

class Operacao(IQ_API): 
    def __init__(self, config, output = print, historico = print, 
                 placar = print, show_popup = print, payout = print, 
                 switch_off_trade_btn = print, display_time = print, 
                 add_chart_mark = print, add_chart_line = print,
                 render_candles = print):
        self.switch_off_trade_btn = switch_off_trade_btn
        self.add_chart_mark = add_chart_mark
        self.add_chart_line = add_chart_line
        self.render_candles = render_candles
        self.display_time = display_time
        self.show_popup = show_popup

        self.mudar_payout = payout
        self.historico = historico
        self.output = output
        self.placar = placar
        self.config = config
        self.valor = 2
        self.trades_now = 0
        self.last_chart_update = 0
        self.operacoes_ativas = {}
        
        self.mostrar_mensagem(login_account_msg(config["email"]))
        super().__init__(config["email"], config["senha"])

        self.resetar_status()
        self.salvar_variaveis(config)

    def salvar_variaveis(self, config):
        self.config.update(config)

        if config["tipo_conta"] == "treino":
            self.mudar_treino()
        else: self.mudar_real()

        self.saldo_inicial = self.API.get_balance()
        self.minimium_value = 2 if self.API.get_currency() == "BRL" else 1

        if config["tipo_par"] == "auto":
            self.tipo = config["tipo_par"]
        else:
            self.tipo = "digital" if (
                config["tipo_par"] == "digital"
            ) else "binary"

        self.stopwin = config.get("stopwin", 1)
        self.stoploss = config.get("stoploss", 1)
        self.max_gale = config.get("max_gale", 0)
        self.valor_inicial = config.get("valor", 2)
        self.max_par = self.config.get("max_par", 5)
        self.max_trades = config.get("max_trades", 5)
        self.antecipar_result = -config.get("delay", 0) if (
			config.get("delay", False) != False) else False
        self.gale_porcentagem = config.get("gale_pct", 0) / 100
        
        empty = lambda x: x != []      
        self.ciclos_gale = list(filter(empty, config["ciclos_gale"]))
        if len(self.ciclos_gale) == 0 and config["tipo_gale"] == "ciclos":
            self.mostrar_mensagem(none_cycles_msg())
            self.config["tipo_gale"] = "martingale"
        
        self.ciclos_soros = list(filter(empty, config["ciclos_soros"]))
        if len(self.ciclos_soros) == 0:
            self.config["tipo_soros"] = "normal"
        elif any(map(lambda x: len(x) > 1, self.ciclos_soros)
            ) and self.config["tipo_soros"] == "ciclos":
            self.config["tipo_gale"] = "ciclosoros"

        self.stopwin = 0.1 if (
            self.stopwin == 0
        ) else self.stopwin
        self.stoploss = 0.1 if (
            self.stoploss == 0
        ) else self.stoploss
 
        if config["tendencia"]:
            self.config["correcao"] = self.config.get("correcao", 0) + 3
        self.ativar_noticias = (
			config.get("noticias_pre", 0) > 0 or 
			config.get("noticias_pos", 0) > 0)
        if self.ativar_noticias:
            self.atualizar_noticias()

        poshit = self.config.get("poshit", 0)
        self.config["poshit"] = int(
            self.config.get("autogale", 0)
        ) + 1 if poshit else 0

        if config.get("porcentagem", False):
            self.valor_inicial = round(self.saldo_inicial * self.valor_inicial / 100, 2)
            self.stoploss = round(self.saldo_inicial * self.stoploss / 100, 2)
            self.stopwin = round(self.saldo_inicial * self.stopwin / 100, 2)
            self.valor = round(self.saldo_inicial * self.valor / 100, 2)

        self.chat_id = config.get("chat_id", "")
        self.bottoken = config.get("token", "")
        if self.bottoken != "" and self.chat_id != "":
            self.telegram = amanobot.Bot(self.bottoken)

    def resetar_status(self):
        self.valor = self.config.get("valor", 2)
        self.fim_da_operacao = False
        self.ganhos_perdas = [0, 0]      
        self.perda_atual = 0 # Para sorosgale
        self.ganho_total = 0
        self.perda_total = 0
        self.soros_atual = 0
        self.gale_atual = 0
        self.ocorreu_gale = False
        self.config["ciclos"] = {
            "gales": 0, "soros": 0
        }

    def mostrar_mensagem(self, mensagem, logs = False):
        '''
        Mostra a mensagem na interface e no terminal/arquivo.
        '''
        atual = threading.current_thread().getName()
        today = datetime.now()
        if (atual not in self.operacoes_ativas
            or not self.operacoes_ativas[atual]):
            return

        try:
            print(mensagem, file = open(
                f"config/{today.strftime('%d-%m-%Y')}.log", "a", 
                encoding = "utf-8", errors = "??"))
        except Exception as e: print(type(e), e)
        
        if logs: return

        self.output(today.strftime("%d/%m/%Y"), 
            today.strftime("%H:%M"), 
            mensagem.strip().replace("\n", "<br>"))
        if self.bottoken != "" and self.chat_id != "":
            try:
                self.telegram.sendMessage(self.chat_id, mensagem)
            except Exception as e:
                try:
                    self.telegram = amanobot.Bot(self.bottoken)
                    self.telegram.sendMessage(self.chat_id, mensagem)
                except Exception as e:
                    print("mostrar_mensagem()", type(e), e)

    def gravar_resultado(self, result, lucro, dados = False, gales = 0):
        if not dados: return
        
        translate = [
            ('error', '🚫'), ('close', '🔒'),
            ("trend", "❗️"), ("hour", '⏰')
        ]
        color = "doji"
        if result in ["win", "loose", "equal"]:
            if result == "loose":
                color = "loss"
                result = f"${lucro}"
            elif result == "win":
                result = f"$+{lucro}"
                color = "win"
            else:
                result = f"${lucro}"
        else:
            for i in translate:
                result = result.replace(*i)

        timestamp, asset, valor, dir, type = dados
        data = datetime.fromtimestamp(timestamp + 10)
        moment = data.strftime('%H:%M|%d ')
        date = moment + data.strftime('%c').split(" ")[1]
        if gales > 0: type = f"{type} G{gales}"

        if self.historico:
            self.historico(date, asset, round(valor, 2), 
                dir, type, result, color)

    def recebe_payout(self, paridade, tempo = 1):
        '''
        Caso estiver em automático, verifica qual o maior
        payout, primeiro vendo se estão abertas.
        '''
        self.asset, self.timeframe = paridade, tempo
        
        if self.tipo == "auto":
            try:
                payout_digital = self.payout_digital(paridade)
                payout_binaria = self.payout_binaria(paridade, tempo)
                if (payout_binaria and payout_digital 
                    and payout_binaria < payout_digital):
                    tipo, payout = "digital", payout_digital
                elif (payout_binaria and payout_digital 
                    and payout_binaria > payout_digital):
                    tipo, payout = "binary", payout_binaria
                elif payout_binaria: 
                    tipo, payout = "binary", payout_binaria
                else:
                    payout_digital = payout_digital if payout_digital else 0.7
                    tipo, payout = "digital", payout_digital
            except Exception as e:
                self.mostrar_mensagem(f"recebe_payout() {type(e)} {e}", True)
                self.add_payout_cache(paridade, "digital", 0)
                self.mostrar_mensagem(payout_failed(paridade))
                tipo, payout = "binary", 0.7
        else:
            payout, tipo = (self.payout_binaria(paridade) 
                if self.tipo != "digital" 
                else self.payout_digital(paridade)), self.tipo
        self.mostrar_mensagem(f"Payout de {paridade}: {tipo} {payout * 100}%", True)
        self.mudar_payout(payout, paridade, tipo)
        return tipo, payout

    def verificar_stop(self, parar = False) -> bool:
        '''
        Verifica se bateu no stopwin/loss
        '''
        rodando = True
        thread_name = threading.current_thread().getName()
        if (thread_name not in self.operacoes_ativas
            or not self.operacoes_ativas[thread_name]
            or thread_name != self.secao_atual or parar):
            self.secao_atual = 0
            rodando = False
        
        if (-self.stoploss >= self.perda_total or 
            self.ganho_total >= self.stopwin or parar
            ) or not rodando:

            final_msg = operation_end_msg()
            if self.ganho_total >= self.stopwin:
                final_msg = stop_win_msg()
            elif -self.stoploss >= self.perda_total:
                final_msg = stop_loss_msg()
            
            ganhos, perdas = self.ganhos_perdas
            placar = f"✅ {ganhos} | {perdas} ❌"
            somatorio = sum(self.ganhos_perdas)
            assertividade = ganhos / somatorio * 100 if somatorio > 0 else 0
            
            perca = round(self.perda_total, 2)
            if perca > 0: perca = 0
            if not self.fim_da_operacao and not parar:
                self.mostrar_mensagem(stop_msg(
                    final_msg, placar.center(32, " "),
                    round(self.ganho_total, 2), self.stopwin,
                    perca, -self.stoploss, round(assertividade, 2)
                ))
                atual = round(self.saldo_inicial + self.ganho_total, 2)
                self.placar(round(self.saldo_inicial, 2), 
                    round(atual, 2), self.stopwin, self.stoploss, 
                    round(self.ganho_total, 2), 
                    round(self.perda_total * -1, 2))
                self.operacoes_ativas[thread_name] = False
                self.fim_da_operacao = True
                self.switch_off_trade_btn()
            return True
        self.fim_da_operacao = False
        return False

    def verificar_tendencia(self, paridade, direcao, timeframe, dados):
        periodo_tendencia = self.config.get("periodo_tendencia", 21)
        if (self.config["tendencia"] and not self.calcular_tendencia(
            paridade, direcao, timeframe, periodo_tendencia)):
            self.gravar_resultado("trend", 0, dados)
            self.mostrar_mensagem(tendency_msg(paridade, direcao.upper()))
            return False
        return True

    def verificar_payout(self, paridade, payout, dados): 
        if not self.config.get("minimo", 0) <= payout * 100:
            if payout < 0.5:
                self.mostrar_mensagem(payout_failed(paridade))
            else:
                self.mostrar_mensagem(payout_msg(
                    paridade, payout * 100, 
                    self.config.get("minimo", 0)))
            self.gravar_resultado("trend", 0, dados = dados)
            return False
        return True

    def verificar_posgale(self):
        if self.config.get("no_posgale", False) and self.ocorreu_gale:
            self.ocorreu_gale = False
            self.mostrar_mensagem(pos_gale_msg())
            return False
        return True

    def atualizar_noticias(self):
        '''
        Atualiza a última atualização de notícias realizada
        E substitui as notícias antigas.
        '''
        self.ultima_atualizacao_noticia = datetime.now()
        self.noticias = extrair_noticias()

    def verificar_noticias(self, paridade):
        '''
        Verifica se há alguma notícia no período especificado pelo:
            config['noticia_hora'], config['noticia_minuto']
        '''
        if not self.ativar_noticias: return True

        agora = datetime.fromtimestamp(
            datetime.utcnow().timestamp() - 10800) # -3Horas
        if (self.ultima_atualizacao_noticia.day != agora.day):
            self.atualizar_noticias()
        
        noticias_pre = self.config.get("noticias_pre", 0)
        noticias_pos = self.config.get("noticias_pos", 0)
        toros_amount = self.config.get("toros", 0)

        for info in self.noticias:
            if agora > info["horario"]: 
                diferenca = agora - info["horario"]
                cancelar = timedelta(minutes = noticias_pre) > diferenca
            else: 
                diferenca = info["horario"] - agora
                cancelar = timedelta(minutes = noticias_pos) > diferenca

            if cancelar:
                if info["par"] in paridade.upper() and (
                    int(info["impacto"]) >= toros_amount):
                    self.mostrar_mensagem(news_msg(info["par"], 
                        "⭐" * int(info["impacto"])))
                    self.mostrar_mensagem(f"{info['text']}".center(60))
                    return False
        return True

    def win_case(self, in_soros, valor, lucro, gale_text = ""):
        did_gale = (self.gale_atual > 0 or gale_text != ""
            or self.config["ciclos"]["gales"] > 0)

        tipo_gale = self.config.get("tipo_gale", "martingale")
        if tipo_gale in ["ciclos", "ciclosoros"]:
            self.config["ciclos"]["gales"] = 0
            if tipo_gale == "ciclos":
                self.valor = self.valor_inicial
            else:
                self.gale_atual = 0

        num_gales = 0
        if self.config["tipo_soros"] == "ciclos":
            ciclo_atual = self.config["ciclos"]["soros"] + 1
            ciclos = self.ciclos_soros
            if ciclo_atual < len(ciclos) and not (
                did_gale and self.config.get("stop_ciclos", True)):
                self.valor = ciclos[ciclo_atual][0]
                self.config["ciclos"]["soros"] += 1
                gale_text = soros_cycles_complete_msg(
                    ciclo_atual, valor, self.valor)
            else:
                gale_text = soros_cycles_back_to_first_msg()
                self.config["ciclos"]["soros"] = 0
                self.valor = self.valor_inicial
        elif (self.gale_atual > 0 or did_gale) and not (
            "sorosgale" in tipo_gale and self.perda_atual > 0):
            num_gales = self.gale_atual
            self.gale_atual = 0
            self.perda_atual -= abs(valor)
            self.valor = self.valor_inicial
            if self.perda_atual < 0: self.perda_atual = 0
        elif (self.soros_atual < self.config.get("max_soros", 0) or 
            ("sorosgale" in tipo_gale and self.perda_atual > 0)):
            # Caso estiver em sorosgale
            fazer_soros = True
            if self.perda_atual > 0:
                self.perda_atual -= lucro
                if self.perda_atual < 0: 
                    # Caso terminou o sorosgale
                    fazer_soros = False
                    self.perda_atual = 0
                    self.gale_atual = 0
                    self.valor = self.valor_inicial
                    gale_text = soros_gale_end_msg()
            if fazer_soros:
                novo = valor + lucro
                gale_text = do_soros_msg(round(valor, 2), round(novo, 2))
                self.valor = novo
                self.soros_atual += 1
        elif in_soros:
            self.soros_atual = 0
            self.valor = self.valor_inicial
            gale_text = soros_end_msg(round(valor, 2), self.valor_inicial)

        return gale_text, num_gales

    def realizar_trade(self, valor, paridade, ordem, tempo, 
                       payout, tipo, dados = False):
        '''
        Faz a operação e a depender da configuração faz:
        Martingale/Sorosgale e calcula o ganhoTotal/perdaTotal
        '''
        num_gales = 0
        def mostra_resultado():
            perda_total = round(-self.perda_total, 2)
            if perda_total < 0:
                perda_total = 0
            perto_loss = flex_stop_msg(perda_total, self.stoploss)
            somatorio = sum(self.ganhos_perdas)
            ganhos, perdas = self.ganhos_perdas

            assertividade = ganhos / somatorio * 100 if somatorio > 0 else 0
            flex_msg = perto_loss if self.config["tipo_stop"] != 'fixo' else ''
            self.mostrar_mensagem(trade_msg(
                round(self.saldo_inicial + self.ganho_total, 2), 
                ganhos, perdas, round(self.ganho_total, 2), 
                round(assertividade, 2), flex_msg))

        def desconta_perda(resultado, lucro, 
            in_gale = "", entrada = None):
            inicial = self.saldo_inicial
            atual = round(self.saldo_inicial + self.ganho_total, 2)
            if entrada == None: entrada = valor
            mensagem = "⚪️"
            if resultado == "win":
                self.ganho_total += round(lucro, 2)
                self.ganhos_perdas[0] += 1
                mensagem = (num_gales * "🐔 ") + "✅"
                if self.config["tipo_stop"] == "fixo" or (
                    self.config["vez_gale"] != "vela" and
                    tipo_gale == "martingale" and num_gales > 0
                ):
                    self.perda_total += round(lucro, 2)
            else:
                if resultado == "loose":
                    if "♦️" in in_gale or in_gale == "":
                        self.ganhos_perdas[1] += 1
                        mensagem = "❌"
                    else:
                        mensagem = num_gales * "🐔"
                    lucro = abs(lucro) * -1
                self.ganho_total -= round(abs(lucro), 2)
                self.perda_total -= round(abs(lucro), 2)
            
            self.mostrar_mensagem(self.format_dir(update_value_msg(
                paridade.upper(), tipo.capitalize(), tempo, ordem.upper(),
                round(entrada, 2), round(lucro, 2), mensagem, in_gale)))

            self.show_popup(f"{resultado}.svg", 
                f"{resultado.capitalize()} da operação: $ {round(lucro, 2)}")
            self.placar(round(inicial, 2), round(atual, 2), 
                self.stopwin, self.stoploss,
                round(self.ganho_total, 2), 
                round(self.perda_total * -1, 2))
            
            if dados: 
                dados[2] = valor
                dados[4] = tipo.capitalize() + f" {dados[4].split()[1]}"
            self.gravar_resultado(resultado, lucro, dados, 0)
        
        tipo_gale = self.config.get("tipo_gale", "martingale")
        is_ciclos_gale = tipo_gale in ["ciclos", "ciclosoros"]
        fazendo_soros = self.soros_atual > 0

        ciclo_atual = self.config["ciclos"]["gales"]
        if valor == self.valor_inicial or ciclo_atual > 0:
            if (self.config["tipo_soros"] == "ciclos" 
                and ciclo_atual == 0) or tipo_gale == "ciclosoros":
                ciclo_atual = self.config["ciclos"]["soros"]
                if ciclo_atual >= len(self.ciclos_soros):
                    ciclo_atual = 0
                valor = self.ciclos_soros[ciclo_atual][0]
                modalidade = "soros"
            elif tipo_gale == "ciclos":
                if ciclo_atual >= len(self.ciclos_gale):
                    ciclo_atual = 0
                valor = self.ciclos_gale[ciclo_atual][self.gale_atual]
                modalidade = "gale"
            
            if valor != self.valor_inicial:
                self.mostrar_mensagem(cycle_trade_msg(
                    ciclo_atual + 1, modalidade, round(valor, 2)))

        resultado, lucro = None, 0
        for _ in range(2):
            try:
                resultado, lucro, tipo = self.ordem(
                    paridade, ordem, tempo, valor, tipo, 
                    self.antecipar_result)
                break
            except Exception as error:
                self.mostrar_mensagem(report_trade_error_msg(type(error), error))
                self.conectar()
        if resultado == None:
            raise ConnectionAbortedError(trade_error_msg())
        
        texto_gale = ""
        if resultado == "win" and (self.config.get("max_soros", 0) > 0 or 
			    ("sorosgale" in tipo_gale and self.perda_atual > 0) 
			or self.config["tipo_soros"] == "ciclos" 
			or (self.gale_atual > 0 and tipo_gale == "martingale")
            or (is_ciclos_gale and (self.gale_atual > 0 or 
                self.config["ciclos"]["gales"] > 0))):
            texto_gale, num_gales = self.win_case(
                fazendo_soros, valor, lucro)
            
        elif resultado == "loose" or (
            resultado == "equal" and tipo == "digital"): 
            
            tipo_martin = self.config.get("tipo_martin", "martingale")
            if (self.config["vez_gale"] == "vela" and (
                is_ciclos_gale or tipo_gale == "martingale")):
                perda, num_gales, ciclo_atual, errors = 0, 0, 0, 0
                lucro_esperado = valor * payout
                valor_inicial = valor

                if is_ciclos_gale:
                    if tipo_gale == 'ciclos':
                        ciclo_atual = self.config["ciclos"]["gales"]
                        max_gale = len(self.ciclos_gale[ciclo_atual])
                        if ciclo_atual >= len(self.ciclos_gale):
                            ciclo_atual = 0
                    else:
                        ciclo_atual = self.config["ciclos"]["soros"]
                        max_gale = len(self.ciclos_soros[ciclo_atual])
                        if ciclo_atual >= len(self.ciclos_soros):
                            ciclo_atual = 0
                    tipo_martin = f"ciclo {ciclo_atual+1}"
                    num_gales += 1
                else:
                    self.valor = self.valor_inicial
                    max_gale = self.max_gale
                
                while (max_gale > num_gales and resultado != "win"
                    and self.stopwin > self.ganho_total):

                    if resultado != "error":
                        if resultado != "win":
                            lucro = abs(lucro) * -1
                        
                        label_gale = num_gales if is_ciclos_gale else num_gales + 1
                        desconta_perda(resultado, lucro, do_gale_msg(
                            label_gale, str(tipo_martin).capitalize()), valor)
                        mostra_resultado()
                        
                        perda += abs(lucro)
                        lucro = valor * payout
                        if num_gales == 0: # Incide sobre o valor inicial
                            valor = self.valor_inicial 
                        if resultado == "equal" and tipo != "digital":
                            valor = valor_anterior
                        else: valor_anterior = valor # Caso der doji

                        if tipo_gale == 'ciclos':
                            valor = self.ciclos_gale[ciclo_atual][num_gales]
                        elif tipo_gale == "ciclosoros":
                            valor = self.ciclos_soros[ciclo_atual][num_gales]
                        else:
                            if tipo_martin == "percent":
                                lucro_esperado = valor_inicial * round(
                                    self.gale_porcentagem - 1, 2)
                            valor = self.martingale(
                                tipo_martin, payout, perda, 
                                valor, lucro_esperado)
                        valor = self.minimium_value if valor < self.minimium_value else valor

                    if self.verificar_stop():
                        self.ganhos_perdas[1] += 1
                        return "loose"

                    if dados: dados[0] = time.time()

                    resultado, lucro, tipo = self.ordem(
                        paridade, ordem, tempo, valor, tipo,
                        self.antecipar_result)

                    if resultado == "loose" or (
                        resultado == "equal" and tipo == "digital"):
                        num_gales += 1
                    elif resultado == "error":
                        errors += 1
                        if errors == 2:
                            self.mostrar_mensagem(gale_error_msg())
                            break
                    
                if resultado == "win" and self.config["tipo_stop"] != "fixo":
                    self.perda_total += perda
                
                if is_ciclos_gale:
                    num_gales -= 1
                    if (resultado == "win" or (tipo_gale == "ciclos"
                        and ciclo_atual == len(self.ciclos_gale) - 1)):
                        texto_gale = gale_cycles_come_to_first_msg()
                        if resultado != "win":
                            self.config["ciclos"]["gales"] = 0
                            texto_gale = "♦️" + texto_gale[1:]
                            num_gales += 1
                        else:
                            texto_gale, num_gales = self.win_case(
                                fazendo_soros, valor, lucro, texto_gale)
                    elif resultado == "loose":
                        if tipo_gale == "ciclos":
                            self.config["ciclos"]["gales"] += 1
                            texto_gale = gale_cycles_next_msg(ciclo_atual+2)
                        elif self.config.get("stop_ciclos", True):
                            self.config["ciclos"]["soros"] = 0
                            texto_gale = gale_cycles_come_to_first_msg()
                            texto_gale = "♦️" + texto_gale[1:]
                        self.valor = self.valor_inicial
                        num_gales += 1

                if resultado == "equal" or lucro == 0:
                    lucro = -perda

            elif tipo_gale == "martingale":
                if self.gale_atual < self.max_gale:
                    texto_gale = martingale_next_trade_msg(
                        self.gale_atual + 1, tipo_martin)
                    self.perda_atual += abs(valor)
                    lucro_esperado = valor * payout
                    
                    if self.gale_atual == 0:
                        self.perda_inicial = valor
                        self.valor = self.valor_inicial 
                    self.gale_atual += 1
                    if tipo_martin == "percent":
                        lucro_esperado = self.perda_inicial * round(
                            self.gale_porcentagem - 1, 2)
                    self.valor = self.martingale(tipo_martin, payout, 
                        self.perda_atual, self.valor, lucro_esperado)
                    value, minimum = self.valor, self.minimium_value
                    self.valor = minimum if value < minimum else value
                else:
                    self.valor = self.valor_inicial
                    self.perda_atual = 0
                    self.gale_atual = 0

            elif "sorosgale" in tipo_gale:
                if self.gale_atual < self.max_gale:
                    self.soros_atual = 0
                    self.gale_atual += 1

                    if tipo_gale == "sorosgale":
                        self.perda_atual += abs(valor)
                        self.valor = self.perda_atual / 2
                    else:
                        if self.gale_atual == 1: # Variables created only here
                            win_amount = valor * payout * self.gale_porcentagem
                            win_soros_amount = (valor + win_amount) * payout
                            self.desired = win_amount + win_soros_amount
                            
                            self.perda_atual = abs(self.valor_inicial)
                            self.sorosgale_ratio = win_amount / self.desired / payout
                            print(self.sorosgale_ratio, self.desired, valor)
                            self.valor = (self.desired + valor) * self.sorosgale_ratio
                            self.gale_valor = self.valor
                        else:
                            self.perda_atual += abs(self.gale_valor)
                            self.valor = self.sorosgale_ratio * (
                                self.perda_atual + self.desired)
                            self.gale_valor = self.valor
                            print(self.perda_atual, self.gale_valor, self.valor)

                    self.valor = self.minimium_value if (
                        self.valor < self.minimium_value
                    ) else round(self.valor, 2)
                    texto_gale = soros_gale_new_value_msg(round(valor, 2), self.valor)
                else:
                    self.gale_atual = 0
                    self.perda_atual = 0
                    self.soros_atual = 0
                    self.valor = self.valor_inicial
                    texto_gale = soros_gale_come_to_first_msg()
            
            elif is_ciclos_gale:
                ciclo_atual = self.config["ciclos"]["gales"] if (
                    tipo_gale == "ciclos"
                ) else self.config["ciclos"]["soros"]

                ciclo_gale = self.ciclos_gale if (
                    tipo_gale == "ciclos"
                ) else self.ciclos_soros

                if ciclo_atual < len(ciclo_gale):
                    self.gale_atual += 1
                    if self.gale_atual < len(ciclo_gale[ciclo_atual]):
                        texto_gale = gale_cycles_next_trade(self.gale_atual)
                        self.valor = ciclo_gale[ciclo_atual][self.gale_atual]
                    else:
                        ciclo_atual += 1
                        self.gale_atual = 0
                        self.valor = self.valor_inicial
                        texto_gale = gale_cycles_next_msg(ciclo_atual + 1)
                else:
                    texto_gale = gale_cycles_come_to_first_msg()
                    texto_gale = "♦️" + texto_gale[1:]

                    ciclo_atual = 0
                    self.gale_atual = 0
                    self.valor = self.valor_inicial

                if tipo_gale == "ciclos":
                    self.config["ciclos"]["gales"] = ciclo_atual
                else:
                    self.config["ciclos"]["soros"] = ciclo_atual

            if (resultado == "loose" and (
                (self.config.get("max_soros", 0) > 0 and fazendo_soros 
                ) or self.config["ciclos"]["soros"] > 0)):
                
                self.soros_atual = 0
                if self.config["tipo_soros"] == "ciclos":
                    self.valor = self.ciclos_soros[0][0]
                    if self.config.get("stop_ciclos", True):
                        self.valor = self.valor_inicial
                        self.config["ciclos"]["soros"] = 0
                elif texto_gale == "":
                    self.valor = self.valor_inicial
                    texto_gale = do_soros_msg(round(valor, 2), self.valor)
                    texto_gale = "♦️" + texto_gale[1:]

        if resultado != "error":
            desconta_perda(resultado, lucro, texto_gale)      
            time.sleep(3)          
            mostra_resultado()

        self.trades_now -= 1
        return resultado
