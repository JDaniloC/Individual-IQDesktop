from src.utils.investing import extrair_noticias
from src.views.tools import crypto_infos
from datetime import datetime, timedelta
import threading, time, sys, amanobot
from .IQ import IQ_API

INFO = crypto_infos()

class Operacao(IQ_API): 
    def __init__(self, config, comandos = [], 
        output = False, tabela = False):
        self.cadeado = threading.Lock()
        self.comandos = comandos
        self.config = config
        self.output = output
        self.tabela = tabela
        self.INFO = INFO
        self.operacoes_ativas = {}	
        
        self.bottoken = config["token"]
        self.chat_id = config["chat_id"]

        if self.bottoken != "" and self.chat_id != "":
            self.telegram = amanobot.Bot(self.bottoken)
            self.telegram.sendMessage(self.chat_id, "Bot iniciado")

        self.mostrar_mensagem(f"Entrando na {config['email']}")
        super().__init__(config['email'], config['senha'])

        self.resetar_status()
        self.salvar_variaveis(config)

    def resetar_status(self):
        self.saldo_inicial = self.API.get_balance()
        self.valor = self.config["valor"]
        self.fim_da_operacao = False
        self.ganhos_perdas = [0, 0]      
        self.ocorreu_gale = False
        self.perda_atual = 0 # Para sorosgale
        self.ganho_total = 0
        self.perda_total = 0
        self.soros_atual = 0
        self.gale_atual = 0
        self.config["ciclos"] = {
            "gales": 0, "soros": 0
        }

    def salvar_variaveis(self, config):
        self.config.update(config)

        if config['tipo_conta'] == "treino":
            self.mudar_treino()
        else: self.mudar_real()

        if config['tipo_par'] == "auto":
            self.tipo = config['tipo_par']
        else:
            self.tipo = "digital" if (
                config['tipo_par'] == 'digital'
            ) else "binary"
        
        self.tempo = config['tempo']
        self.stopwin = config["stopwin"]
        self.stoploss = config["stoploss"]
        self.max_gale = config["max_gale"]
        self.valor_inicial = config["valor"]
        
        self.stopwin = 0.1 if (
            self.stopwin == 0
        ) else self.stopwin
        self.stoploss = 0.1 if (
            self.stoploss == 0
        ) else self.stoploss
        
        empty = lambda x: x != []      
        self.ciclos_gale = list(
            filter(empty, config["ciclos_gale"]))
        if len(self.ciclos_gale) == 0 and config["tipo_gale"] == "ciclos":
            self.mostrar_mensagem(
                "🌀 Nenhum ciclo detectado, mudando para martingale 🌀")
            self.config["tipo_gale"] = "martingale"
        
        self.ciclos_soros = list(
            filter(empty, config["ciclos_soros"]))
        if len(self.ciclos_soros) == 0:
            self.config['tipo_soros'] = "normal"
        elif any(map(lambda x: len(x) > 1, self.ciclos_soros)
            ) and self.config['tipo_soros'] == 'ciclos':
            self.config['tipo_gale'] = "ciclosoros"

        self.config['scalper'] = {
            "win": self.config['scalper_win'],
            "loss": self.config['scalper_loss']
        } if (self.config['scalper_win'] != 0 and 
            self.config['scalper_loss'] != 0) else False
        self.current_trades = {}
        
        if config['tendencia']:
            self.config['correcao'] = self.config.get('correcao', 0) + 3
        self.ativar_noticias = (
            config.get("noticias_pre", 0) > 0 or 
            config.get("noticias_pos", 0) > 0)
        if self.ativar_noticias:
            self.atualizar_noticias()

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
        agora = datetime.fromtimestamp(
            datetime.utcnow().timestamp() - 10800) # -3Horas
        if (self.ultima_atualizacao_noticia.day != agora.day):
            self.atualizar_noticias()
        for info in self.noticias:
            if agora > info['horario']: 
                diferenca = agora - info['horario']
                cancelar = timedelta(minutes = self.config['noticias_pre']) > diferenca
            else: 
                diferenca = info['horario'] - agora
                cancelar = timedelta(minutes = self.config['noticias_pos']) > diferenca

            if cancelar:
                if info['par'] in paridade.upper() and (
                    int(info['impacto']) >= self.config["toros"]):
                    self.mostrar_mensagem(
                        f"Cancelando entrada devido notícia: {info['par']} {'⭐' * int(info['impacto'])}".center(60))
                    self.mostrar_mensagem(f"{info['text']}".center(60))
                    return False
        return True

    def mostrar_mensagem(self, mensagem, logs = False):
        '''
        Mostra a mensagem no terminal e no listbox.
        '''
        if logs: print(mensagem)

        if self.output:
            with self.cadeado:
                for msg in mensagem.split("\n"):
                    self.output.insert("end", msg)
                self.output.yview("end")
        if self.bottoken != "" and self.chat_id != "":
            try:
                self.telegram.sendMessage(self.chat_id, mensagem)
            except Exception as e:
                try:
                    self.telegram = amanobot.Bot(self.bottoken)
                    self.telegram.sendMessage(self.chat_id, mensagem)
                except Exception as e:
                    print(type(e), e)

    def modifica_tabela(self, resultado, indice = 0, dados = False):
        if self.tabela:
            translate = [
                ('win', '✅'), ('loose', '❌'), ('error', '❗️'),
                ('equal', '➖'), ('close', '🔒'),
                ("trend", "❗️"), ("hour", '⏰')
            ]
            for i in translate:
                resultado = resultado.replace(*i)

            if dados == False:
                filhos = self.tabela.get_children()
                if type(indice) == int:
                    nome = filhos[indice]
                else:
                    nome = ""
                    for i in filhos:
                        item = self.tabela.item(i)
                        if (item['values'][0] == indice[0] and 
                            float(item['values'][1]) == indice[1]):
                            nome = i
                            break
                atual = self.tabela.item(nome)
                atual['values'][-1] = resultado
                self.tabela.item(nome, values = atual['values'])
            else:
                data = datetime.fromtimestamp(dados[0])
                hora = data.strftime('%H:%M')
                data = data.strftime('%d/%m/%Y')
                paridade, ordem, timeframe = dados[1],dados[2],f"M{dados[3]}"
                self.tabela.insert("", 0, text = "", values = 
                (data, hora, paridade, ordem.upper(), timeframe, resultado))

    def formatar(self):
        perto_win = round(
                self.ganho_total/self.stopwin * 100, 2)
        perto_loss = round(
            -self.perda_total/self.stoploss * 100, 2)
        return {
            "win_prct": perto_win, "loss_prct": perto_loss, 
            "ganho": round(self.ganho_total, 2), 
            "perda": -round(self.perda_total, 2), 
            "stop_win": self.stopwin, "stop_loss": self.stoploss
        }

    def win_case(self, in_soros, valor, lucro, gale_text = ""):
        tipo_gale = self.config["tipo_gale"]
        if tipo_gale == "ciclos":
            self.config["ciclos"]['gales'] = 0
            self.gale_atual = 1
        elif tipo_gale == "ciclosoros":
            self.gale_atual = 0

        num_gales = 0
        if self.config["tipo_soros"] == "ciclos":
            ciclo_atual = self.config["ciclos"]["soros"] + 1
            ciclos = self.ciclos_soros
            if ciclo_atual < len(ciclos):
                self.valor = ciclos[ciclo_atual][0]
                self.config["ciclos"]["soros"] += 1
                gale_text = f"🔸 Soros: {ciclo_atual}° ciclo completo: \nVariação de $ {valor} -> $ {self.valor}"
            else:
                gale_text = "🔸 Soros: Voltando ao primeiro ciclo"
                self.config["ciclos"]["soros"] = 0
                self.valor = self.valor_inicial
        elif (self.soros_atual < self.config['max_soros'] or 
            (tipo_gale == "sorosgale" and self.perda_atual > 0)):
            # Caso estiver em sorosgale
            fazer_soros = True
            if self.perda_atual > 0:
                self.perda_atual -= lucro
                if self.perda_atual < 0: 
                    # Caso terminou o sorosgale
                    fazer_soros = False
                    self.perda_atual = 0
                    self.valor = self.valor_inicial
                    gale_text = "🔸 Fim do sorosgale!"
            if fazer_soros:
                novo = valor + lucro
                gale_text = f"🔸 Soros: $ {round(valor, 2)} para $ {round(novo, 2)}"
                self.valor = novo
                self.soros_atual += 1
        elif in_soros:
            self.soros_atual = 0
            self.valor = self.valor_inicial
            gale_text = f"🔸 Soros: $ {round(valor, 2)} para $ {self.valor_inicial}"
        elif self.gale_atual > 0:
            num_gales = self.gale_atual
            self.gale_atual = 0
            self.perda_atual -= abs(valor)
            self.valor = self.valor_inicial
            if self.perda_atual < 0: self.perda_atual = 0

        return gale_text, num_gales

    def realizar_trade(self, valor, paridade, ordem, tempo, payout, 
        tipo, indice = 0, dados = False):
        '''
        Faz a operação e a depender da configuração faz:
        Martingale/Sorosgale e calcula o ganhoTotal/perdaTotal
        '''
        num_gales = 0
        def mostra_resultado():
            perda_total = round(-self.perda_total, 2)
            if perda_total < 0:
                perda_total = 0
            perto_loss = f"🔻 Stop Móvel: $ {perda_total} | $ {self.stoploss}"
            somatorio = sum(self.ganhos_perdas)
            assertividade = (self.ganhos_perdas[0] / somatorio * 100 
                if somatorio > 0 else 0)
            self.mostrar_mensagem(f"""
💎 Saldo atual:  R$ {round(self.saldo_inicial + self.ganho_total, 2)}
✅ Vitórias: {self.ganhos_perdas[0]}
❌ Derrotas: {self.ganhos_perdas[1]}
💰 Lucro: {round(self.ganho_total, 2)}
{perto_loss if self.config['tipo_stop'] != 'fixo' else ''}
✴️ Assertividade: {round(assertividade, 2)}%""")

        def desconta_perda(resultado, lucro, 
            in_gale = "", entrada = None):
            if entrada == None: entrada = valor
            mensagem = "⚪️"
            if resultado == "win":
                self.ganho_total += round(lucro, 2)
                self.ganhos_perdas[0] += 1
                mensagem = (num_gales * "🐔 ") + "✅"
                if self.config['tipo_stop'] == "fixo" or (
                    self.config['vez_gale'] != "vela" and
                    tipo_gale == "martingale" and num_gales > 0
                ):
                    self.perda_total += round(lucro, 2)
            else:
                if resultado == 'loose':
                    if "♦️" in in_gale or in_gale == "":
                        self.ganhos_perdas[1] += 1
                        mensagem = "❌"
                    else:
                        mensagem = num_gales * "🐔"
                    lucro = abs(lucro) * -1
                self.ganho_total -= round(abs(lucro), 2)
                self.perda_total -= round(abs(lucro), 2)
            
            self.mostrar_mensagem(self.format_dir(f"""
{paridade.upper()}|{tipo.capitalize()} M{tempo} {ordem.upper()}
❇️ Valor: $ {round(entrada, 2)} 
❇️ Resultado: $ {round(lucro, 2)} {mensagem}   
{in_gale}"""))
        
        tipo_gale = self.config['tipo_gale']
        is_ciclos_gale = tipo_gale in ['ciclos', 'ciclosoros']
        fazendo_soros = self.soros_atual > 0

        ciclo_atual = self.config['ciclos']['gales']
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
                valor = self.ciclos_gale[ciclo_atual][0]
                modalidade = "gale"
            
            if valor != self.valor_inicial:
                self.mostrar_mensagem(
                    f"❇️ Operando no {ciclo_atual + 1}° ciclo de {modalidade}: R$ {round(valor, 2)}")

        resultado, lucro = None, 0
        for _ in range(2):
            try:
                resultado, lucro, tipo = self.ordem(
                    paridade, ordem, tempo, valor, tipo, 
                    self.cadeado, self.config['delay'], 
                    self.config["scalper"])
                break
            except Exception as e:
                self.mostrar_mensagem(
                    f"Ocorreu um erro na operação:\n {type(e)}: {e}")
                self.conectar()
        if resultado == None:
            raise ConnectionAbortedError(
                "Não estou conseguindo fazer as operações.")
        
        texto_gale = ""
        if resultado == "win" and (self.config['max_soros'] > 0 or 
                (tipo_gale == "sorosgale" and self.perda_atual > 0) 
            or self.config["tipo_soros"] == "ciclos" 
            or (self.gale_atual > 0 and tipo_gale == "martingale")
            or (is_ciclos_gale and (self.gale_atual > 1 or 
                self.config["ciclos"]["gales"] > 0))):
            texto_gale, num_gales = self.win_case(
                fazendo_soros, valor, lucro)
        elif resultado == "loose": 
            self.ocorreu_gale = True
            tipo_martin = self.config['tipo_martin']
            if (self.config['vez_gale'] == "vela" and (
                is_ciclos_gale or tipo_gale == "martingale")):
                perda, num_gales, ciclo_atual, errors = 0, 0, 0, 0
                lucro_esperado = valor * payout
                if is_ciclos_gale:
                    if tipo_gale == 'ciclos':
                        ciclo_atual = self.config["ciclos"]['gales']
                        max_gale = len(self.ciclos_gale[ciclo_atual])
                        if ciclo_atual >= len(self.ciclos_gale):
                            ciclo_atual = 0
                    else:
                        ciclo_atual = self.config['ciclos']['soros']
                        max_gale = len(self.ciclos_soros[ciclo_atual])
                        if ciclo_atual >= len(self.ciclos_soros):
                            ciclo_atual = 0
                    tipo_martin = f"ciclo {ciclo_atual+1}"
                    num_gales += 1
                else:
                    max_gale = self.max_gale
                
                while (max_gale > num_gales and resultado == "loose"
                    and self.stopwin > self.ganho_total):

                    if resultado not in ["error", "equal"]:
                        if resultado == "loose":
                            lucro = abs(lucro) * -1
                        
                        label_gale = num_gales if is_ciclos_gale else num_gales + 1
                        desconta_perda(resultado, lucro, 
                            f"🔸 Iniciando {label_gale}° Martingale: {str(tipo_martin).capitalize()} 🔸", valor)
                        mostra_resultado()
                        perda += abs(lucro)
                        lucro = valor * payout
                        if tipo_gale == 'ciclos':
                            valor = self.ciclos_gale[ciclo_atual][num_gales]
                        elif tipo_gale == "ciclosoros":
                            valor = self.ciclos_soros[ciclo_atual][num_gales]
                        else:
                            if tipo_martin == "percent":
                                lucro = self.config['martin_pct'] / 100
                            valor = self.martingale(
                                tipo_martin, payout, perda, 
                                valor, lucro_esperado)
                        valor = 2 if valor < 2 else valor # Caso der doji

                    if self.verificar_stop():
                        self.ganhos_perdas[1] += 1
                        sys.exit(0)

                    resultado, lucro, tipo = self.ordem(
                        paridade, ordem, tempo, valor, tipo,
                        self.cadeado, self.config['delay'])
                    if resultado == "loose":
                        num_gales += 1
                    elif resultado == "error":
                        errors += 1
                        if errors == 2:
                            self.mostrar_mensagem("Não consigo fazer o gale...")
                            break
                    
                if (resultado == "win" and 
                    self.config['tipo_stop'] != "fixo"):
                    self.perda_total += perda
                
                if is_ciclos_gale:
                    num_gales -= 1
                    if (resultado == "win" or (tipo_gale == "ciclos"
                        and ciclo_atual == len(self.ciclos_gale) - 1)):
                        texto_gale = "🔸 Voltando ao primeiro ciclo"
                        self.config['ciclos']['gales'] = 0
                        if resultado != "win":
                            texto_gale = "♦️" + texto_gale[1:]
                            num_gales += 1
                        else:
                            texto_gale, num_gales = self.win_case(
                                fazendo_soros, valor, lucro, texto_gale)
                    elif resultado == "loose":
                        if tipo_gale == "ciclos":
                            self.config['ciclos']['gales'] += 1
                            texto_gale = f"♦️ Avançando para o {ciclo_atual+2}° ciclo"
                        elif self.config.get("stop_ciclos", True):
                            self.config["ciclos"]["soros"] = 0
                            texto_gale = f"♦️ Voltando ao primeiro ciclo"
                        self.valor = self.valor_inicial
                        num_gales += 1

                if resultado == "equal" or lucro == 0:
                    lucro = -perda

            elif tipo_gale == "martingale":
                if self.gale_atual < self.max_gale:
                    texto_gale = f"🔸 {self.gale_atual + 1}° Martingale: {tipo_martin} para o próximo sinal"
                    self.perda_atual += abs(valor)
                    self.gale_atual += 1
                    lucro_esperado = valor * payout
                    if tipo_martin == "percent":
                        lucro_esperado = self.config['martin_pct'] / 100
                    self.valor = self.martingale(
                        tipo_martin, payout, self.perda_atual, 
                        valor, lucro_esperado)
                    self.valor = 2 if self.valor < 2 else self.valor
                else:
                    self.valor = self.valor_inicial
                    self.gale_atual = 0

            elif tipo_gale == 'sorosgale':
                if self.gale_atual < self.max_gale:
                    self.soros_atual = 0
                    self.gale_atual += 1
                    self.perda_atual += abs(valor)
                    self.valor = self.perda_atual / 2
                    self.valor = 2 if self.valor < 2 else round(self.valor, 2)
                    texto_gale = f"🔸 Sorosgale: {round(valor, 2)} para {self.valor}"
                else:
                    self.gale_atual = 0
                    self.perda_atual = 0
                    self.soros_atual = 0
                    self.valor = self.valor_inicial
                    texto_gale = f"♦️ Sorosgale: Voltando ao valor inicial"

            elif is_ciclos_gale:
                ciclo_atual = self.config["ciclos"]['gales'] if (
                    tipo_gale == "ciclos"
                ) else self.config["ciclos"]["soros"]

                ciclo_gale = self.ciclos_gale if (
                    tipo_gale == "ciclos" ) else self.ciclos_soros

                if ciclo_atual < len(ciclo_gale):
                    if self.gale_atual < len(ciclo_gale[ciclo_atual]):
                        self.valor = ciclo_gale[ciclo_atual][self.gale_atual]
                        self.gale_atual += 1
                    else:
                        texto_gale = f"🔸 Gale {ciclo_atual}° completo."
                        ciclo_atual += 1
                        self.gale_atual = 1
                        self.valor = self.valor_inicial
                else:
                    texto_gale = f"♦️ Gale: Voltando ao primeiro ciclo"
                    ciclo_atual = 0
                    self.gale_atual = 1
                    self.valor = self.valor_inicial

                if tipo_gale == "ciclos":
                    self.config["ciclos"]["gales"] = ciclo_atual
                else:
                    self.config["ciclos"]["soros"] = ciclo_atual

            if (resultado == "loose" and (
                (self.config['max_soros'] > 0 and fazendo_soros 
                ) or self.config["ciclos"]["soros"] > 0)):
                
                if self.config.get("stop_ciclos", True):
                    self.config["ciclos"]["soros"] = 0
                self.soros_atual = 0
                
                if self.config["tipo_soros"] == "ciclos":
                    self.valor = self.ciclos_soros[0][0]
                if texto_gale == "" and self.config.get("stop_ciclos", True):
                    self.valor = self.valor_inicial
                    texto_gale = f"♦️ Soros: R$ {round(valor, 2)} para R$ {self.valor}"

        if resultado != "error":
            if resultado != "equal": 
                desconta_perda(resultado, lucro, texto_gale)      
            else:
                self.mostrar_mensagem(self.format_dir(f"""
⚪️ {paridade.upper()}|{tipo.capitalize()} M{tempo} {ordem.upper()}
	💰 $ {round(valor, 2)} | $ 0,00 💰"""))
            time.sleep(3)          
            mostra_resultado()

        if paridade in self.current_trades:        
            self.current_trades[paridade] -= 1
        self.modifica_tabela(resultado, indice, dados)
        return resultado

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
                tipo, payout = "binary", 0.7
        else:
            payout, tipo = (self.payout_binaria(paridade) 
                if self.tipo != "digital" 
                else self.payout_digital(paridade)), self.tipo
        self.mostrar_mensagem(f"Payout de {paridade}: {tipo} {payout * 100}%", True)
        self.mudar_payout(payout, paridade, tipo)
        return tipo, payout

    def verificar_stop(self, parar = False):
        '''
        Verifica se bateu no stopwin/loss
        Devolve um booleano
        '''
        if (-self.stoploss >= self.perda_total or 
            self.ganho_total >= self.stopwin or parar):

            mensagem = "❇️ Placar Final ❇️"
            if self.ganho_total >= self.stopwin:
                mensagem = " Stop WIN batido! "
            elif -self.stoploss >= self.perda_total:
                mensagem = " Stop LOSS batido! "
            placar = f" {self.ganhos_perdas[0]} | {self.ganhos_perdas[1]} "
            somatorio = sum(self.ganhos_perdas)
            assertividade = self.ganhos_perdas[0] / somatorio * 100 if somatorio > 0 else 0
            
            perca = round(self.perda_total, 2)
            if perca > 0: perca = 0
            if not self.fim_da_operacao:
                self.mostrar_mensagem(f'''{mensagem}
{placar.center(32, " ")}
 Saldo: $ {round(self.ganho_total, 2)} | $ {self.stopwin}
 Perca: $ {perca} | $ {-self.stoploss}
 Assertividade: {round(assertividade, 2)}%
                     Bot parado ''')
                self.fim_da_operacao = True
            return True
        return False

    def verificar_tendencia(self, paridade, direcao, 
        timeframe, indice, dados = False):
        '''
        Verifica se a opção de tendência está habilitado
        Em caso positivo, verifica se está a favor da tendência
        Devolve um booleano
        '''
        if (self.config['tendencia'] and not self.calcular_tendencia(
            self.config['tipo_tendencia'], paridade, direcao, 
            timeframe, self.config['periodo_tendencia'])):
            self.modifica_tabela("trend", indice, dados)
            self.mostrar_mensagem(f"[❗️] {paridade}|{direcao.upper()} está contra a tendência. [❗️]")
            return True
        return False

    def operar_lista_taxa(self):
        '''
        1 - Percorre todos os comandos.
        2 - Pausa o script até a próxima hora:min
        3 - Calcula o payout da paridade
        4 - Cria uma thread para o método operar
        '''
        def formatHour(number):
            '''
            Converte números de 1 dígito para 2 dígitos:
                0:0 -> 00:00
                2/1/2000 -> 02/01/2000
            '''
            return str(number) if len(str(number)) != 1 else "0" + str(number)

        self.espera = []

        par_taxa = {}  
        for comando in self.comandos:
            if comando["tipo"] == "taxas":
                paridade = comando['par']
                valor = (comando['taxa'], comando['timeframe'])
                if paridade not in par_taxa:
                    par_taxa[paridade] = [valor]
                else:
                    par_taxa[paridade].append(valor)
        
        for paridade, taxas in par_taxa.items():
            thread = threading.Thread(
                target = self.esperar_taxa, 
                name = f"{time.time()}", 
                args = (paridade, taxas),
                daemon = True)
            self.espera.append(thread)
            thread.start()
        
        if len(self.comandos) == 0:
            self.mostrar_mensagem("Nenhuma lista de sinais encontrada.")
        for index, comando in enumerate(self.comandos):
            if comando["tipo"] == "taxas": continue
            
            data = comando["data"]
            horas, minutos = comando["hora"]
            tempo = comando['timeframe'] if comando['timeframe'] != 0 else self.config["tempo"]
            segundos = 0

            if self.esperarAte(horas, minutos, segundos, data, 
                self.config['correcao'] + 1, self.mostrar_mensagem):

                par = comando['par']
                ordem = comando['ordem']
                valor = self.valor
                tipo, payout = self.recebe_payout(par, tempo)
                
                if self.verificar_tendencia(
                    par, ordem, tempo, index):
                    continue

                if (self.config['noticias'] and
                    not self.verificar_noticias(par)):
                        self.modifica_tabela("trend", index)
                        continue
                
                if self.verificar_stop():
                    self.modifica_tabela("trend", index)
                    break

                if self.config["minimo"] / 100 <= payout:
                    thread = threading.Thread(
                        target = self.realizar_trade, 
                        name = f"{time.time()}", 
                        args = (valor, par, ordem, tempo, payout, tipo, index),
                        daemon = True)
                    self.espera.append(thread)
                    thread.start()
                    self.valor = self.valor_inicial
                else:
                    self.modifica_tabela("trend", index)
                    self.mostrar_mensagem(f"{par} não atende o payout mínimo {payout * 100}% < {self.config['minimo']}%")
                self.mostrar_mensagem(f"Operando lista: {len(self.comandos) - index} sinais restantes.")
            else:
                self.modifica_tabela("hour", index)
                self.mostrar_mensagem(
                    f" ⏰ {comando['par']} - {formatHour(horas)}:{formatHour(minutos)} passou da hora ⏰ ")
        
        for thread in self.espera:
            thread.join()

        time.sleep(1)
        self.verificar_stop(True)

    def esperar_taxa(self, par, taxas):
        '''
        1 - Verifica se a taxa atual ultrapassou alguma das especificadas
        2 - Cria uma thread para o método operar
        '''
        def normalize(number):
            return int(str(number).replace(".", "")[3:])

        self.API.start_candles_stream(par, 60, 1)
        ultimo = {}
        while ultimo == {}:
            ultimo = self.API.get_realtime_candles(par, 60)
            ultimo = ultimo[list(ultimo.keys())[0]]['close']
            time.sleep(1)

        taxa_time = lambda x: f"{x[0]} M{x[1]}".replace(
            "M0", f"M{self.config['tempo']}")
        self.mostrar_mensagem(f"{par.upper()} esperando bater nas taxas:\n" + 
            '\n'.join(list(map(taxa_time, taxas))))
        chegou_perto = 0
        while not self.verificar_stop() and taxas != []:
            velas = self.API.get_realtime_candles(par, 60)
            abertura = velas[list(velas.keys())[0]]['open']
            fechamento = velas[list(velas.keys())[0]]['close']

            for taxa, timeframe in taxas:
                timeframe = self.config["tempo"] if timeframe == 0 else timeframe
                if (fechamento >= taxa and ultimo < taxa or 
                    fechamento <= taxa and ultimo > taxa):

                    direcao = "call" if abertura > fechamento else "put"
                    tipo, payout = self.recebe_payout(par, timeframe)

                    if (self.ativar_noticias and
                        not self.verificar_noticias(par)):
                        continue

                    if self.config["minimo"] / 100 <= payout:
                        self.mostrar_mensagem(f"Taxas: {par} {taxa} ")

                        if self.config.get("taxas_vela", "atual") != "atual":
                            self.esperar_proximo_minuto()

                        thread = threading.Thread(
                            target = self.realizar_trade, 
                            name = f"{time.time()}", 
                            args = (self.valor, par, direcao, 
                                timeframe, payout, tipo),
                            daemon = True)
                        self.espera.append(thread)
                        thread.start()
                    else:
                        self.mostrar_mensagem(f"{par} {taxa} não atende o payout mínimo {payout} {self.config['minimo']}")

                    taxas.remove((taxa, timeframe))
                else:
                    if (abs(normalize(taxa) - normalize(fechamento)) <= 2 and 
                        chegou_perto != abs(taxa - fechamento)):
                        chegou_perto = abs(taxa - fechamento)
                        self.mostrar_mensagem(f"{par} perto da taxa {taxa}")
            ultimo = fechamento
            time.sleep(self.config['correcao'])
        self.API.stop_candles_stream(par, 60)

    def operar_metatrader(self):
        '''
        Espera receber entradas do metatrader
        Faz a operação e devolve o resultado
        '''
        self.mostrar_mensagem("Esperando entradas")
        ultimos = []
        while not self.verificar_stop():
            time.sleep(0.5)
            entradas = self.entradas_metatrader()
            if not entradas: continue
            delay = round(time.time()) - 2

            for entrada in entradas:
                timestamp, paridade, direcao, timeframe = entrada
                timestamp, timeframe = int(timestamp), int(timeframe)
                direcao = direcao.upper()

                if delay <= timestamp and [
                    paridade, timestamp] not in ultimos:
                    ativos = sum(list(self.current_trades.values()))
                    if (paridade in self.current_trades and 
                        self.current_trades[paridade] >= self.config["max_par"]
                        ) or ativos >= self.config["max_trades"]:
                        continue
                    ultimos.append([paridade, timestamp])
                    tipo, payout = self.recebe_payout(paridade, timeframe)

                    dados = (timestamp, paridade, direcao, timeframe)
                    if self.verificar_tendencia(
                        paridade, direcao, timeframe, 0, dados):
                        continue

                    if (self.config['noticias'] and
                        not self.verificar_noticias(paridade)):
                        self.modifica_tabela("trend", dados = dados)
                        continue

                    if self.config["minimo"] / 100 <= payout:
                        if paridade in self.current_trades:
                            self.current_trades[paridade] += 1
                        else:
                            self.current_trades[paridade] = 1
                        threading.Thread(
                            target = self.realizar_trade, name = f"{time.time()}", 
                            args = (self.valor, paridade, direcao, timeframe, 
                            payout, tipo, 0, dados), daemon = True).start()
                    else:
                        self.modifica_tabela("trend", dados = dados)
                        self.mostrar_mensagem(f"{paridade} não atende o payout mínimo {payout * 100}% < {self.config['minimo']}%")
        self.mostrar_mensagem(
            INFO["resultado_final"].format(**self.formatar()))