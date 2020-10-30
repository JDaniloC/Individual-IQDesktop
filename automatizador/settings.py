import configparser, threading
from bot import (
    abrir_arquivo, configuracoes, Operacao, numerico, escreve_erros)
from tkinter import *
from tkinter import ttk, messagebox
from tkinter.filedialog import askopenfilename
from pprint import pprint
from datetime import datetime
import sys

BACKCOLOR = 'white'
FORECOLOR = 'black'
DEFAULTFILE = "./config/config.ini"

def pegar_configuracoes(tudo, gerais):
    '''
    Método que usa as informações da interface para operar
    '''
    resultado = {}
    for key, value in tudo.items():
        resultado[key] = value.get()
    
    # Adiciona as configurações gerais
    for key, value in gerais.items():
        if key != "lista_entradas":
            resultado[key] = value.get()

    entradas = gerais['lista_entradas'].get(1.0, END)
    entradas = entradas.split("\n")

    configuracoes = parsear(resultado)
    
    return configuracoes, entradas

def parsear(dic):
    '''
    Ajusta as entradas de widgets do tipo entry, radiobutton
    '''
    dic["tipo_conta"] = dic["tipo_conta"].lower()
    dic["tipo_par"] = dic["tipo_par"].lower()
    if dic['tipo_par'] == "maior payout":
        dic["tipo_par"] = "auto"
    dic["tipo_gale"] = dic["tipo_gale"].lower()[:-4]
    dic["tipo_martin"] = dic["tipo_martin"].lower() if not numerico(
        dic['tipo_martin'].replace(",", ".")
        ) else float(dic['tipo_martin'].replace(",", "."))
    dic["tempo"] = int(dic['tempo'])
    dic['tipo_tendencia'] = dic['tipo_tendencia'].lower()
    return dic

def carregar(obj, nome = None, tipo = "SINAIS"):
    '''
    Método que carrega o arquivo do disco na interface
    Vai até onde pode.
    '''
    try:
        info = configuracoes(nome, tipo)
        info['tipo_gale'] += "gale"
        if "auto" == info['tipo_par'].lower():
            info['tipo_par'] = "Maior payout"
        elif "bin" in info['tipo_par'].lower():
            info['tipo_par'] = "Binária"

        for key in obj.variaveis:
            obj.variaveis[key].set(
                info[key].capitalize() if 
                type(info[key]) == str else info[key])

        if info['delay'] == False:
            obj.desativar_delay.set(True)

        if not obj.pago:
            obj.variaveis["tipo_conta"].set("Treino")
    except Exception as e:
        print(type(e), e)

def salvar(tudo, gerais, tipo = "SINAIS"):
        '''
        Método que pega as informações da interface e guarda no arquivo
        '''
        arquivo = configparser.RawConfigParser()
        arquivo.read(DEFAULTFILE)

        editor = configparser.ConfigParser()
        editor.update(arquivo)

        editor["CONTA"] = {
            "email": tudo["email"],
            "senha": tudo["senha"],
            "tipo": tudo["tipo_conta"]
        }
        editor[tipo] = tudo.copy()
        for info in editor[tipo]:
            if info in gerais:
                del editor[tipo][info]

        with open(DEFAULTFILE, "w") as arquivo:
            editor.write(arquivo)

def posicionar_widgets(obj, widgets):
    ao_lado = False
    for dic in widgets:
        local = ttk.Label(obj)
        for key, value in dic.items():
            anterior = LabelFrame(
                local, text = key, bg = BACKCOLOR, fg = FORECOLOR)
            for chave, valor in value.items():
                espaco = ttk.Label(anterior)
                
                ttk.Label(espaco, text = chave).pack(
                    expand = True, padx = 10,
                    side = LEFT if type(valor) != tuple else TOP)

                if type(valor) == tuple:
                    for name in valor[1]:
                        botao = ttk.Radiobutton(
                            espaco, text = name, 
                            variable = valor[0], value = name)
                        if not obj.pago and name.lower() == "real":
                            botao['state'] = 'disabled'
                        botao.pack(side = LEFT, pady = 10, padx = 10)
                elif type(valor) == BooleanVar:
                    ttk.Checkbutton(espaco, variable = valor
                        ).pack(pady = 10, side = LEFT)
                    espaco.pack(anchor = "w", side = LEFT)
                elif type(valor) == list:
                    inf = valor[1]
                    obj.variaveis[valor[0]] = Scale(
                        espaco, from_ = inf[0], 
                        highlightthickness = 0,
                        to = inf[1], orient = HORIZONTAL, 
                        length = 200, resolution = inf[2],
                        bg = BACKCOLOR, fg = FORECOLOR,
                        troughcolor='#73B5FA')
                    obj.variaveis[valor[0]].pack(
                        pady = 10, fill = X, expand = True)
                    espaco.pack(anchor = "w", fill = X, expand = True)
                else:
                    ttk.Entry(espaco, textvariable = valor, width = 10
                        ).pack(pady = 8, padx = 5)  
                    espaco.pack(
                        side = LEFT if not ao_lado else TOP, anchor = "e")
                    ao_lado = True
                            
                espaco.pack(expand = True, padx = 5)
            anterior.pack(fill = 'both', expand = True, padx = 10)
        local.pack(side = LEFT, fill = "both", expand = True)

def carregar_tabela(obj, comandos):
    obj.tabela.delete(*obj.tabela.get_children())
    lista_comandos = [x.copy() for x in comandos]
    lista_comandos.reverse()
    for indice, entrada in enumerate(lista_comandos):
        if isinstance(obj, Sinais):
            data = datetime(
                entrada['data'][2], entrada['data'][1], entrada['data'][0], 
                entrada['hora'][0], entrada['hora'][1]
            )
            entrada['data'] = data.strftime("%d/%m/%Y")
            entrada['hora'] = data.strftime("%H:%M")
            entrada['ordem'] = entrada['ordem'].upper()
            if entrada['timeframe'] == 0:
                entrada['timeframe'] = obj.variaveis['tempo'].get() 
            entrada['timeframe'] = "M" + str(entrada['timeframe'])

        obj.tabela.insert(
            "", 0, text="", values = tuple(entrada.values()) + ("",),
            tags = indice)

def iniciar_operacao(obj, configuracoes, comandos, tipo, tentativas = 0):
    def mostrar_mensagem(mensagem):
        for msg in mensagem.split("\n"):
            obj.output.insert("end", msg)
        obj.output.yview("end")
    
    carregar_tabela(obj, comandos)

    obj.janela.select(1)
    obj.btntrade["state"] = "disabled"
    
    if tentativas < 3:
        try:
            obj.bot = Operacao(
                configuracoes, comandos, output = obj.output, tabela = obj.tabela)
            if tipo == 0:
                obj.bot.operar_lista()
            else:
                obj.bot.operar_taxas()
        except KeyboardInterrupt:
            sys.exit(0)
        except Exception as e:
            if type(e) == ConnectionError:
                mostrar_mensagem(
        "Não conseguiu se conectar na conta".center(70))
                tentativas = 3
            elif tentativas < 2:
                mostrar_mensagem(
        "Aconteceu um erro na API, tentando novamente.".center(70))
            escreve_erros(e)
            
            tentativas += 1
            iniciar_operacao(
                obj, configuracoes, comandos, tipo, tentativas)
    
    obj.btntrade["state"] = "!disabled" 

class Taxa(Frame):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, gerais, tipo, 
        output, tabela, trade_button):
        super().__init__(janela, bg = BACKCOLOR)
        
        self.pago = tipo == "pago"
        self.tabela = tabela
        self.output = output
        self.btntrade = trade_button

        self.pack(fill=X, padx=5, pady=5)
        self.janela = janela
        self.gerais = gerais    
        self.bot = None

        self.widgets_settings()
        carregar(self, DEFAULTFILE, "TAXA")

    def widgets_settings(self):
        '''
        Coloca os widgets no Frame, e no fim
        roda o método carregar.
        '''
        
        self.desativar_delay = BooleanVar(value = False)

        self.variaveis = {
            "valor": IntVar(value = 2),
            "goal": IntVar(value = 10),
            "stoploss": IntVar(value = 5),

            "tipo_conta": StringVar(value = "Treino"), 
            "tipo_par": StringVar(value = "Digital"), 
            "tipo_gale": StringVar(value = "Sorosgale"),
            "tipo_martin": StringVar(value = "Seguro"),
            "tipo_tendencia": StringVar(value = "Sma"),
            
            "soros": BooleanVar(value = False),
            "tendencia": BooleanVar(value = False),
            "noticias": BooleanVar(value = False),

            "max_gale": IntVar(value = 0),
            "max_soros": IntVar(value = 1),
            "minimo": IntVar(value = 0), 
            "correcao": IntVar(value = 1), 
            'delay': IntVar(value = 0),
            "tempo": IntVar(value = 5),

            "periodo_tendencia": IntVar(value = 21),
            "percent_soros": IntVar(value = 0),
            "percent_martin": IntVar(value = 0),
            "noticias_hora": IntVar(value = 0),
            "noticias_minuto": IntVar(value = 0)
        }

        widgets = [
            {
                "Opções de entrada": {
                    "Tipo de conta": 
                        (self.variaveis["tipo_conta"], ["Treino", "Real"]),
                    "Entrada fixa:": self.variaveis["valor"],
                    "Stop Win:": self.variaveis["goal"],
                    "Stop Loss:": self.variaveis["stoploss"]
                },
                "Tipo de paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binária", "Digital", "Maior payout"]),
                    "Timeframe padrão":
                        (self.variaveis['tempo'], ["1", "5", "15", "30"]),
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)]
                },
                "Opções de gerenciamento": {
                    "Gerenciamento": 
                        (self.variaveis["tipo_gale"], 
                        ["Sorosgale", "Nenhum"]),
                    "Aumentar soros":
                        ["percent_soros", (0, 100, 10)]
                },
            },
            {
                "Soros": {    
                    "Ativar soros:": self.variaveis["soros"],
                    "Nível máximo:": 
                        ["max_soros", (1, 10, 1)]
                },
                "Controle de Delay": {
                    "Atualizar a cada quantos segundos:": 
                        ["correcao", (0, 60, 1)],
                    "Pegar o resultado antes/depois:": 
                        ["delay", (-1, 3, 0.1)],
                    "Pegar resultado no histórico:":
                        self.desativar_delay
                },
                "Notícias": {
                    "Ativar notícias": self.variaveis['noticias'],
                    "  Hora:": self.variaveis['noticias_hora'],
                    "Minuto:": self.variaveis['noticias_minuto']
                }
            }
        ]

        posicionar_widgets(self, widgets)
    
    def operar(self):
        self.output.delete(0, END)
        tudo = self.variaveis
        
        if self.desativar_delay.get():
            tudo['delay'] = BooleanVar(value = False)

        configuracoes, entradas = pegar_configuracoes(
            tudo, self.gerais)
        comandos = abrir_arquivo(entradas, True)

        salvar(configuracoes, self.gerais, "TAXA")
        threading.Thread(
            target = iniciar_operacao, 
            args = (self, configuracoes, comandos, 1),
            daemon = True).start()

    def parar_operacao(self):
        if self.bot != None:
            self.bot.rodando = False

class Sinais(Frame):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        global BACKCOLOR, FORECOLOR
        BACKCOLOR = backcolor
        FORECOLOR = forecolor
        super().__init__(janela, bg = BACKCOLOR)
        
        self.pago = tipo == "pago"
        self.output = output
        self.tabela = tabela
        self.btntrade = trade_button

        self.pack(fill=X, padx=5, pady=5)
        self.janela = janela
        self.gerais = gerais
        self.bot = None

        self.widgets_settings()
        carregar(self, DEFAULTFILE, "SINAIS")

    def widgets_settings(self):
        '''
        Coloca os widgets no Frame, e no fim
        roda o método carregar.
        '''
        self.desativar_delay = BooleanVar(value = False)
        
        self.variaveis = {
            "valor": IntVar(value = 2),
            "goal": IntVar(value = 10),
            "stoploss": IntVar(value = 5),

            "tipo_conta": StringVar(value = "Treino"), 
            "tipo_par": StringVar(value = "Digital"), 
            "tipo_gale": StringVar(value = "Sorosgale"),
            "tipo_martin": StringVar(value = "Seguro"),
            "tipo_tendencia": StringVar(value = "Sma"),
            
            "soros": BooleanVar(value = False),
            "tendencia": BooleanVar(value = False),
            "noticias": BooleanVar(value = False),

            "max_gale": IntVar(value = 0),
            "max_soros": IntVar(value = 1),
            "minimo": IntVar(value = 0), 
            "correcao": IntVar(value = 1), 
            'delay': IntVar(value = 0),
            "tempo": IntVar(value = 5),

            "periodo_tendencia": IntVar(value = 21),
            "percent_soros": IntVar(value = 0),
            "percent_martin": IntVar(value = 0),
            "noticias_hora": IntVar(value = 0),
            "noticias_minuto": IntVar(value = 0)
        }

        widgets = [
            {
                "Opções de entrada": {
                    "Tipo de conta": 
                        (self.variaveis["tipo_conta"], ["Treino", "Real"]),
                    "Entrada fixa:": self.variaveis["valor"],
                    "Stop Win:": self.variaveis["goal"],
                    "Stop Loss:": self.variaveis["stoploss"]
                },
                "Tipo de paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binária", "Digital", "Maior payout"]),
                    "Timeframe padrão":
                        (self.variaveis['tempo'], ["1", "5", "15", "30"]),
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)]
                },
                "Opções de gerenciamento": {
                    "Gerenciamento": 
                        (self.variaveis["tipo_gale"], 
                        ["Martingale", "Sorosgale", "Nenhum"]),
                    "Tipo de martingale": 
                        (self.variaveis["tipo_martin"], ["Seguro", "Simples", "Leve", "Agressivo"]),
                    "Nível máximo:": 
                        ["max_gale", (1, 10, 1)]}
            },
            {
                "Soros": {    
                    "Ativar soros:": self.variaveis["soros"],
                    "Nível máximo:": 
                        ["max_soros", (1, 10, 1)],
                    "Aumentar soros":
                        ["percent_soros", (0, 100, 10)]
                },
                "Controle de Delay": {
                    "Quantos segundos entrar antes:": 
                        ["correcao", (0, 60, 1)],
                    "Pegar o resultado antes/depois:": 
                        ["delay", (-1, 3, 0.1)],
                    "Pegar resultado no histórico:":
                        self.desativar_delay
                },
                "Tendência": {
                    "Tipo de tendência": 
                        (self.variaveis['tipo_tendencia'], 
                            ["Sma", "Velas"]),
                    "Período/velas da tendência SMA": 
                        ["periodo_tendencia", (1, 21, 1)],
                    "Ativar tendência:": self.variaveis["tendencia"],
                    "Ativar notícias": self.variaveis['noticias'],
                    "Hora:": self.variaveis['noticias_hora'],
                    "Minuto:": self.variaveis['noticias_minuto']
                }
            }
        ]

        posicionar_widgets(self, widgets)
    
    def operar(self):
        self.output.delete(0, END)
        tudo = self.variaveis
        
        if self.desativar_delay.get():
            tudo['delay'] = BooleanVar(value = False)

        configuracoes, entradas = pegar_configuracoes(
            tudo, self.gerais)
        comandos = abrir_arquivo(entradas, False)

        salvar(configuracoes, self.gerais, "SINAIS")
        threading.Thread(
            target = iniciar_operacao, 
            args = (self, configuracoes, comandos, 0),
            daemon = True).start()
    
    def parar_operacao(self):
        if self.bot != None:
            self.bot.rodando = False