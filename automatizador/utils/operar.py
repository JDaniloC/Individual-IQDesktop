import threading, traceback, time, re, sys
from utils.investing import extrair_noticias
from datetime import datetime, timedelta
from utils.IQ import IQ_API
from pprint import pprint

LOCALERROR = "config/errors.log"
CENTER = 70

def escreve_erros(erro):
    linhas = " -> ".join(re.findall(r'line \d+', str(traceback.extract_tb(erro.__traceback__))))
    with open(LOCALERROR, "a") as file:
        file.write(f"{type(erro)} - {erro}:\n{linhas}\n")

class Operacao(IQ_API): 

    def __init__(
        self, config, comandos, output = False, 
        tabela = False):
        self.cadeado = threading.Lock()

        self.config = config
        self.comandos = comandos
        self.ganho_total = 0
        self.perda_total = 0
        self.perda_atual = 0 # Para sorosgale
        self.output = output
        self.tabela = tabela
        self.rodando = True

        self.mostrar_mensagem(
            f"Entrando na {config['email']}".center(CENTER))
        super().__init__(
            config['email'], config['senha'], self.mostrar_mensagem)

        if config['tipo_conta'] == "treino":
            self.mudar_treino()
        else:
            self.mudar_real()

        if config['tipo_par'] == "auto":
            self.tipo = config['tipo_par']
        else:
            self.tipo = "digital" if config['tipo_par'] == 'digital' else "binary"

        # Para soros
        self.valor_inicial = config['valor']
        self.soros_atual = 0

        self.valor = config['valor']
        self.tempo = config['tempo']
        self.max_gale = config["max_gale"]

        if config['tendencia']:
            self.config['correcao'] += 3
        if config['noticias']:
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
        if self.ultima_atualizacao_noticia.day != datetime.now().day:
            self.atualizar_noticias()
        for info in self.noticias:
            if datetime.now() > info['horario']: 
                diferenca = datetime.now() - info['horario']
            else: diferenca = info['horario'] - datetime.now()
            if diferenca < timedelta(
                hours = self.config['noticias_hora'], 
                minutes = self.config['noticias_minuto']):
                if info['par'] in paridade.upper():
                    self.mostrar_mensagem(
                        f"Cancelando entrada devido notícia: {info['par']} {'⭐' * int(info['impacto'])}".center(CENTER))
                    self.mostrar_mensagem(f"{info['text']}".center(CENTER))
                    return False
        return True

    def mostrar_mensagem(self, mensagem):
        '''
        Mostra a mensagem no terminal e no listbox.
        '''
        print(mensagem)
        if self.output:
            with self.cadeado:
                for msg in mensagem.split("\n"):
                    self.output.insert("end", msg)
                self.output.yview("end")

    def modifica_tabela(self, resultado, indice = 0):
        if self.tabela:
            translate = [
                ('win', '✅'), ('loose', '❌'), ('error', '🚫'),
                ('equal', '➖'), ('close', '🔒'),
                ("trend", "❗️"), ("hour", '⏰')
            ]
            for i in translate:
                resultado = resultado.replace(*i)
    
            filhos = self.tabela.get_children()
            if type(indice) == int:
                nome = filhos[indice]
            else:
                for i in filhos:
                    item = self.tabela.item(i)
                    if (item['values'][0] == indice[0] and 
                        float(item['values'][1]) == indice[1]):
                        nome = i
                        break
            atual = self.tabela.item(nome)
            atual['values'][-1] = resultado
            self.tabela.item(nome, values = atual['values'])

    def operar(self, valor, par, ordem, tempo, payout, tipo, indice):
        '''
        Faz a operação e a depender da configuração faz:
        Martingale/Sorosgale e calcula o ganhoTotal/perdaTotal
        '''
        def mostrar_resultado():
            perto_win = round(
                self.ganho_total/self.config['goal'] * 100, 2)
            perto_loss = round(
                -self.perda_total/self.config['stoploss'] * 100, 2)
            self.mostrar_mensagem(
                f" | {perto_win}% perto do objetivo | {perto_loss}% perto do stoploss |".center(CENTER + 5))

        def desconta_perda(resultado, lucro):
            with self.cadeado:
                if resultado == "win":
                    self.ganho_total += round(lucro, 2)
                    # self.perda_total += round(lucro, 2)
                else:
                    self.ganho_total -= round(abs(lucro), 2)
                    self.perda_total -= round(abs(lucro), 2)

        resultado = None
        for i in range(2):
            try:
                resultado, lucro = self.ordem(
                    par, ordem, tempo, valor, tipo, 
                    self.cadeado, self.config['delay'])
                break
            except Exception as e:
                self.mostrar_mensagem(
                    f"Ocorreu um erro na operação:\n {type(e)}: {e}".center(CENTER))
                self.conectar()
        if resultado == None:
            raise ConnectionAbortedError(
                "Não estou conseguindo fazer as operações.")
        
        if resultado == "win" and (
            self.config['soros'] or self.perda_atual > 0):
            if self.soros_atual < self.config['max_soros']:
                with self.cadeado:
                    # Caso estiver em sorosgale
                    verificador = True
                    if self.perda_atual > 0:
                        self.perda_atual -= lucro
                        if self.perda_atual < 0: 
                            # Caso terminou o sorosgale
                            verificador = False
                            self.perda_atual = 0

                    if verificador:
                        novo = (valor + lucro if self.config["percent_soros"] == 0 
                            else valor + valor * self.config["percent_soros"] / 100)
                        self.mostrar_mensagem(
                            f"\n [SOROS] : {round(valor, 2)} -> {round(novo, 2)}".center(CENTER))
                        self.valor = novo
                        self.soros_atual += 1
            else:
                self.soros_atual = 0
                self.mostrar_mensagem(
                    f" [SOROS] Preservando capital: R$ {round(valor, 2)} -> R$ {self.valor_inicial}".center(CENTER))
                self.valor = self.valor_inicial
        
        if resultado == "loose":
            if self.config['soros'] and self.soros_atual > 0:
                self.soros_atual = 0
                self.mostrar_mensagem(
                    f" [SOROS] Preservando capital: R$ {round(valor, 2)} -> R$ {self.valor_inicial}".center(CENTER))
                self.valor = self.valor_inicial
            
            if self.config['tipo_gale'] == "martin":
                perda = 0
                num_gales = 0
                while (self.max_gale > num_gales and
                self.config['goal'] > self.ganho_total and 
                    lucro < 0):
                    desconta_perda(resultado, lucro)
                    mostrar_resultado()
        
                    # self.esperar_anteriores(threading.currentThread().name)
                    # threading.currentThread().setName(str(time.time()))

                    if self.perda_total <= -(self.config['stoploss']):
                        self.mostrar_mensagem(
                            f"BATEU NO STOPLOSS: R$ {round(self.perda_total, 2)}!")
                        sys.exit(0)

                    perda += abs(lucro)

                    self.mostrar_mensagem(
                        f"\n [MARTINGALE] do tipo {self.config['tipo_martin']} na operação {par}|{ordem}".center(CENTER))
                        
                    lucro = (valor * payout if self.config["tipo_martin"] != "porcento" 
                            else self.config["percent_martin"] / 100)
                    valor = self.martingale(self.config['tipo_martin'], 
                        payout, perda, valor, lucro)
                    
                    valor = 1 if valor < 1 else valor # Caso der doji

                    resultado, lucro = self.ordem(
                        par, ordem, tempo, valor, tipo, 
                        self.cadeado, self.config['delay'])
                
                    num_gales += 1
                if resultado == "win":
                    self.perda_total += perda

            elif self.config['tipo_gale'] == 'soros':
                mensagem = f"\n [SOROSGALE] na operação {par}|{ordem} {valor} -> "
                self.perda_atual += abs(valor)
                self.soros_atual = 0
                self.valor = self.perda_atual / 2
                self.valor = 1 if self.valor < 1 else self.valor
                self.mostrar_mensagem(
                    (mensagem + str(self.valor)).center(CENTER))

        if resultado not in ["error", "equal"]:
            desconta_perda(resultado, lucro)                
            mostrar_resultado()
        elif resultado == "error":
            self.mostrar_mensagem(
    f"\nErro na operação às {str(datetime.utcnow())[:-7]}".center(CENTER))
        
        self.modifica_tabela(resultado, indice)

    def operar_lista(self):
        '''
        1 - Percorre todos os comandos.
        2 - Pausa o script até a próxima hora:min
        3 - Calcula o payout da paridade
        4 - Cria uma thread para o método operar
        '''
        self.espera = []

        if self.tipo == "auto":
            ultima_vez = time.time()
            paridades = []
            for par in self.comandos:
                paridade = par['par']
                paridades.append(paridade)
            self.payouts = self.abertas(paridades)

            def atualizar_profits(comando):
                '''
                Atualiza os payouts do comando em diante.
                '''
                paridades = []
                for par in self.comandos[self.comandos.index(comando):]:
                    paridade = par['par']
                    paridades.append(paridade)
                novo = self.abertas(paridades)
                if novo == None:
                    raise ConnectionAbortedError(
                "Não estou conseguindo pegar as paridades. Reinicie o bot")
                self.payouts.update(novo)

        indice = -1
        for comando in self.comandos:
            indice += 1
            
            data = comando["data"]
            horas, minutos = comando["hora"]
            tempo = comando['timeframe'] if comando['timeframe'] != 0 else self.tempo
            segundos = 0
            if self.esperarAte(
                horas, minutos, segundos, data, 
                self.config['correcao'] + 1, self.mostrar_mensagem):

                par = comando['par']
                ordem = comando['ordem']
                valor = self.valor

                if self.tipo == "auto":
                    maior = self.maior_payout(par, tempo)
                    if maior:
                        tipo, payout = maior
                    else:
                        tipo, payout = "binary", 0.5
                else:
                    payout = self.payout_binaria(par) / 100 if self.tipo == "binary" else self.payout_digital(par) / 100
                    tipo = self.tipo

                if (self.config['tendencia'] and 
                    not self.calcular_tendencia(par, ordem, tempo, 
                        self.config['periodo_tendencia'])):
                    self.mostrar_mensagem(
    f"[ ❗️] {par}|{ordem} às {horas}:{minutos} entrou contra a tendência. [ ❗️]".center(CENTER))
                    continue
                
                if (self.config['noticias'] and
                    not self.verificar_noticias(par)):
                        self.modifica_tabela("trend", indice)
                        continue
                
                # self.esperar_anteriores()

                if self.verificar_stop() or not self.rodando:
                    self.modifica_tabela("trend", indice)
                    break

                if self.config["minimo"] / 100 <= payout:
                    thread = threading.Thread(
                        target = self.operar, 
                        name = f"{time.time()}", 
                        args = (valor, par, ordem, tempo, payout, tipo, indice),
                        daemon = True
                        )
                    self.espera.append(thread)
                    thread.start()
                else:
                    self.mostrar_mensagem(f"{par} não atende o payout mínimo {payout}% < {self.config['minimo']}%")
                    self.modifica_tabela("trend", indice)

                if self.tipo == "auto":
                    if time.time() - ultima_vez > 900:
                        threading.Thread(
                        target = atualizar_profits,
                        args = (comando,)
                        ).start()
            else:
                self.modifica_tabela("hour", indice)
                momento = datetime.utcnow().timestamp() - 10800 # -3Horas
                self.mostrar_mensagem(
    f" - {datetime.fromtimestamp(momento).strftime('dia %d - %H:%M')} | {comando['par']} - {horas}:{minutos} passou da hora - ".center(CENTER))
        
        for thread in self.espera:
            thread.join()

        self.mostrar_mensagem(
    f"\nFim da operação resultado final: R$ {round(self.ganho_total, 2)}\n".center(CENTER))
        
        try:
            if self.tipo == "auto":
                for comando in self.comandos:
                    par = comando["par"]
                    self.API.unsubscribe_strike_list(par, self.config["tempo"])
        except:
            pass
    
    def maior_payout(self, par, tempo):
        '''
        Caso estiver em automático, verifica qual o maior
        payout, primeiro vendo se estão abertas.
        '''
        tipo_binaria = "turbo" if tempo <= 5 else "binary"
        if ((self.payouts["binary"][tipo_binaria][par][0] and 
            self.payouts["digital"][par][0])
            and 
            (self.payouts["binary"][tipo_binaria][par][1] < 
            self.payouts["digital"][par][1])):
            tipo = "digital"
            payout = self.payouts["digital"][par][1]
        elif self.payouts["binary"][tipo_binaria][par][0]:
            tipo = "binary"
            payout = self.payouts["binary"][tipo_binaria][par][1]
        elif self.payouts["digital"][par][0]:
            tipo = "digital"
            payout = self.payouts["digital"][par][1]
        else:
            return False
        return tipo, payout

    def verificar_stop(self):
        with self.cadeado:
            if (-self.config['stoploss'] >= self.perda_total or 
                self.ganho_total >= self.config['goal']):
                self.mostrar_mensagem(f'''{"- " * 20}
    Stopwin: {self.config['goal']}
    Total ganho: {round(self.ganho_total, 2)}
    Stoploss: {-self.config['stoploss']}
    Total perdido: {round(self.perda_total, 2)}''')
                return True
        return False

    def operar_taxas(self):
        '''
        1 - Organiza a lista de taxas
        2 - Procura payouts
        3 - Inicia a busca pelas taxas para cada paridade
        '''
        par_taxa = {}  
        for comando in self.comandos:
            paridade = comando['par']
            if paridade not in par_taxa:
                par_taxa[paridade] = [comando['taxa']]
            else:
                par_taxa[paridade].append(comando['taxa'])
        self.comandos = par_taxa

        ultima_vez = time.time()
        paridades = list(self.comandos.keys())
        self.payouts = self.abertas(paridades)

        lista_taxas = [{"par": key, "taxas": value} for key, value in self.comandos.items()]
        self.comandos = lista_taxas

        self.espera = []

        for comando in self.comandos:
            thread = threading.Thread(
                target = self.esperar_taxa, 
                name = f"{time.time()}", 
                args = (comando['par'], comando['taxas']),
                daemon = True)
            self.espera.append(thread)
            thread.start()

        while (self.rodando and
            self.verificar_ativos() and
            not self.verificar_stop()):
            time.sleep(10)
            if time.time() - ultima_vez > 600:
                ultima_vez = time.time()
                self.payouts = self.abertas(paridades)
                if self.payouts == None:
                    raise ConnectionAbortedError(
        "Não estou conseguindo pegar as paridades. Reinicie o bot")

        self.mostrar_mensagem(
    f"\nFim da operação resultado final: R$ {round(self.ganho_total, 2)}\n".center(CENTER))

    def verificar_ativos(self):
        '''
        Verifica se alguma thread no self.esperar
        Está ativa, devolve um boolean
        '''
        for thread in self.espera:
            if thread.is_alive():
                return True
        return False

    def esperar_taxa(self, par, taxas):
        '''
        1 - Verifica se a taxa atual ultrapassou alguma das especificadas
        2 - Cria uma thread para o método operar
        '''
        self.API.start_candles_stream(par, 60, 1)
        ultimo = {}
        while ultimo == {}:
            ultimo = self.API.get_realtime_candles(par, 60)
            ultimo = ultimo[list(ultimo.keys())[0]]['close']
            time.sleep(1)

        self.mostrar_mensagem(f"{par.upper()} esperando bater nas taxas:")
        self.mostrar_mensagem('\n'.join(list(map(str, taxas))))
        chegou_perto = 0
        while not self.verificar_stop() and taxas != [] and self.rodando:
            velas = self.API.get_realtime_candles(par, 60)
            abertura = velas[list(velas.keys())[0]]['open']
            fechamento = velas[list(velas.keys())[0]]['close']

            for taxa in taxas:
                if (fechamento >= taxa and ultimo < taxa or 
                    fechamento <= taxa and ultimo > taxa):

                    direcao = "call" if abertura > fechamento else "put"

                    maior = self.maior_payout(par, self.tempo)
                    if maior: tipo, payout = maior
                    else: tipo, payout = "binary", 0.5

                    if (self.config['noticias'] and
                        not self.verificar_noticias(par)):
                        self.modifica_tabela("trend", (par, taxa))
                        continue

                    if self.config["minimo"] / 100 <= payout:
                        thread = threading.Thread(
                            target = self.operar, 
                            name = f"{time.time()}", 
                            args = (
                                self.valor, par, direcao, 
                                self.tempo, payout, tipo, 
                                (par, taxa)),
                            daemon = True
                        )
                        self.espera.append(thread)
                        thread.start()
                    else:
                        self.modifica_tabela("trend", (par, taxa))
                        self.mostrar_mensagem(f"{par} não atende o payout mínimo {payout} {self.config['minimo']}")

                    taxas.remove(taxa)
                else:
                    if (abs(taxa - fechamento) < 0.00001 and 
                        chegou_perto != abs(taxa - fechamento)):
                        chegou_perto = abs(taxa - fechamento)
                        self.mostrar_mensagem(f"{par} perto da taxa {taxa}".center(80))
            ultimo = fechamento
            time.sleep(self.config['correcao'])
        self.API.stop_candles_stream(par, 60)


    def esperar_anteriores(self, atual = 0):
        '''
        Espera as operações anteriores acabar para poder liberar a próxima
        '''
        esperar_anteriores = True

        while esperar_anteriores:
            esperar_anteriores = False
            ativos = [
                datetime.fromtimestamp(float(x.name)) for x in threading.enumerate() if self.istime(x.name) and x.name != atual]
            for timing in ativos:
                momento_atual = datetime.fromtimestamp(time.time())
                anteriores = (atual == 0 or datetime.fromtimestamp(float(atual)) > timing)

                perto_de_terminar = (self.tempo * 60 + 30 >= 
                                 (momento_atual - timing).seconds >= 
                                 self.tempo * 60 - 30)
                if anteriores and perto_de_terminar:
                    time.sleep(1)
                    self.mostrar_mensagem(
    "Esperando as operações anteriores acabar...".center(CENTER))
                    esperar_anteriores = True
                    break

    def istime(self, string):
        '''
        Verifica se é numérico (timestamp)
        '''
        try:
            float(string)
            return True
        except:
            return False