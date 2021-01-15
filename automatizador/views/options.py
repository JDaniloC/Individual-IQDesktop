from .settings import Opcao_operacao, salvar, carregar_catalogador
from utils.extra import Extras
from tkinter import *
from tkinter import ttk
import threading
 
class Sinais(Opcao_operacao):
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "SINAIS"
        
        super().__init__(
            janela, gerais, tipo, output, tabela, trade_button)

    def widgets_settings(self):
        '''
        Monta o esqueleto da interface para ser
        renderizada pelo método posicionar_widgets 
        '''
        self.desativar_delay = BooleanVar(value = False)
        
        self.variaveis = {
            "valor":       IntVar(value = 2),
            "stopwin":     IntVar(value = 10),
            "stoploss":    IntVar(value = 5),
            
            "tendencia":   BooleanVar(value = False),
            "noticias":    BooleanVar(value = False),

            "vez_gale":    StringVar(value = "Vela"),
            "minimo":      IntVar(value = 0), 
            "correcao":    IntVar(value = 1), 
            'delay':       IntVar(value = 0),
            "tempo":       IntVar(value = 5),

            "tipo_conta":  StringVar(value = "Treino"), 
            "tipo_par":    StringVar(value = "Digital"), 

            "tipo_tendencia":    StringVar(value = "Sma"),
            "periodo_tendencia": IntVar(value = 21),
            "noticias_hora":     IntVar(value = 0),
            "noticias_minuto":   IntVar(value = 0),
            "toros":   IntVar(value = 0),

            "scalper_win": IntVar(value = 0),
            "scalper_loss": IntVar(value = 0)
        }

        widgets = [
            {
                "Opções de entrada": {
                    "Tipo de conta": 
                        (self.variaveis["tipo_conta"], ["Treino", "Real"]),
                    "Entrada fixa:": self.variaveis["valor"],
                },
                "Gerenciamento e paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binaria", "Digital", "Maior payout"]),
                    "Timeframe padrão":
                        (self.variaveis['tempo'], ["1", "5", "15", "30"]),
                    "Gale na próxima": 
                        (self.variaveis["vez_gale"], ["Vela", "Entrada"]),
                    "Não operar com payout abaixo de:": 
                        ["minimo", (0, 99, 5)],
                },
                "Tendência e Notícias": {
                    "Não entrar em notícias com toros maior que:": 
                        ["toros", (0, 3, 1)],
                    "Ativar notícias": self.variaveis['noticias'],
                    "Hora:": self.variaveis['noticias_hora'],
                    "Minuto:": self.variaveis['noticias_minuto']
                }
            },
            {
                "Limites": {
                    "Stop Win:": self.variaveis["stopwin"],
                    "Stop Loss:": self.variaveis["stoploss"]
                },
                "Scalper": {    
                    "Scalper Win": ["scalper_win", (0, 100, 10)],
                    "Scalper Loss": ["scalper_loss", (0, 100, 10)]
                },
                "Controle de Delay": {
                    "Antecipar entrada segundos antes:": 
                        ["correcao", (0, 60, 1)],
                    "Pegar o resultado segundos antes/depois:": 
                        ["delay", (-1, 3, 0.1)],
                    "Pegar resultado no histórico":
                        self.desativar_delay
                },
                "Tendência": {
                    "Ativar tendência": self.variaveis["tendencia"],
                    "Tipo de tendência": 
                        (self.variaveis['tipo_tendencia'], 
                            ["Sma", "Velas"]),
                    "Período/velas da tendência SMA": 
                        ["periodo_tendencia", (1, 21, 1)]
                }
            }
        ]

        self.posicionar_widgets(widgets)

class Taxas(Opcao_operacao):
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "TAXAS"

        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

    def widgets_settings(self):
        '''
        Monta o esqueleto da interface para ser
        renderizada pelo método posicionar_widgets 
        '''
        
        self.desativar_delay = BooleanVar(value = False)

        self.variaveis = {
            "valor":       IntVar(value = 2),
            "stopwin":     IntVar(value = 10),
            "stoploss":    IntVar(value = 5),
            
            "tendencia":   BooleanVar(value = False),
            "noticias":    BooleanVar(value = False),

            "vez_gale":    StringVar(value = "Entrada"),
            "minimo":      IntVar(value = 0), 
            "correcao":    IntVar(value = 1), 
            'delay':       IntVar(value = 0),
            "tempo":       IntVar(value = 5),

            "tipo_conta":  StringVar(value = "Treino"), 
            "tipo_par":    StringVar(value = "Digital"), 

            "tipo_tendencia":    StringVar(value = "Sma"),
            "periodo_tendencia": IntVar(value = 21),
            "noticias_hora":     IntVar(value = 0),
            "noticias_minuto":   IntVar(value = 0),

            "scalper_win": IntVar(value = 0),
            "scalper_loss": IntVar(value = 0)
        }

        widgets = [
            {
                "Opções de entrada": {
                    "Tipo de conta": 
                        (self.variaveis["tipo_conta"], ["Treino", "Real"]),
                    "Entrada fixa:": self.variaveis["valor"],
                },
                "Limites": {
                    "Stop Win:": self.variaveis["stopwin"],
                    "Stop Loss:": self.variaveis["stoploss"]
                },
                "Opções de gerenciamento e paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binaria", "Digital", "Maior payout"]),
                    "Timeframe padrão":
                        (self.variaveis['tempo'], ["1", "5", "15", "30"]),
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)]
                },
            },
            {
                "Scalper": {    
                    "Scalper Win": ["scalper_win", (0, 100, 10)],
                    "Scalper Loss": ["scalper_loss", (0, 100, 10)]
                },
                "Controle de Delay": {
                    "Antecipar entrada segundos antes:": 
                        ["correcao", (0, 60, 1)],
                    "Pegar o resultado segundos antes/depois:": 
                        ["delay", (-1, 3, 0.1)],
                    "Pegar resultado no histórico":
                        self.desativar_delay
                },
                "Notícias": {
                    "Não entrar em notícias com toros maior que:": 
                        ["toros", (0, 3, 1)],
                    "Ativar notícias": self.variaveis['noticias'],
                    "  Hora:": self.variaveis['noticias_hora'],
                    "Minuto:": self.variaveis['noticias_minuto']
                }
            }
        ]

        self.posicionar_widgets(widgets)

class MetaTrader(Opcao_operacao):
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "METATRADER"

        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

    def widgets_settings(self):
        '''
        Monta o esqueleto da interface para ser
        renderizada pelo método posicionar_widgets 
        '''
        self.desativar_delay = BooleanVar(value = False)
        
        self.variaveis = {
            "valor":       IntVar(value = 2),
            "stopwin":     IntVar(value = 10),
            "stoploss":    IntVar(value = 5),

            "tipo_conta":  StringVar(value = "Treino"), 
            "tipo_par":    StringVar(value = "Maior payout"), 
            "tempo":       IntVar(value = 5),
            "metatrader":  StringVar(),
            
            "vez_gale":    StringVar(value = "Vela"),
            "tendencia":   BooleanVar(value = False),

            "minimo":      IntVar(value = 0), 
            "correcao":    IntVar(value = 1), 
            'delay':       IntVar(value = 0),

            "tipo_tendencia":    StringVar(value = "Sma"),
            "periodo_tendencia": IntVar(value = 21),
            "noticias":          BooleanVar(value = False),
            "noticias_hora":     IntVar(value = 0),
            "noticias_minuto":   IntVar(value = 0),
            "max_par":           IntVar(value = 10),

            "scalper_win": IntVar(value = 0),
            "scalper_loss": IntVar(value = 0)
        }

        widgets = [
            {
                "Opções de entrada": {
                    "Tipo de conta": 
                        (self.variaveis["tipo_conta"], ["Treino", "Real"]),
                    "Caminho MQL": self.variaveis['metatrader'],
                    "Entrada fixa:": self.variaveis["valor"],
                    "Stop Win:": self.variaveis["stopwin"],
                    "Stop Loss:": self.variaveis["stoploss"]
                },
                "Scalper": {    
                    "Scalper Win": ["scalper_win", (0, 100, 10)],
                    "Scalper Loss": ["scalper_loss", (0, 100, 10)]
                },
                "Opções de gerenciamento e paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binaria", "Digital", "Maior payout"]),
                    "Gale na próxima": 
                        (self.variaveis["vez_gale"], ["Vela", "Entrada"]),
                    "Máximo de operações com mesma paridade": 
                        ["max_par", (1, 10, 1)],
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)],
                },
            },
            {
                "Controle de Delay": {
                    "Antecipar entrada segundos antes:": 
                        ["correcao", (0, 60, 1)],
                    "Pegar o resultado segundos antes/depois:": 
                        ["delay", (-1, 3, 0.1)],
                    "Pegar resultado no histórico":
                        self.desativar_delay
                },
                "Tendência e notícias": {
                    "Tipo de tendência": 
                        (self.variaveis['tipo_tendencia'], 
                            ["Sma", "Velas"]),
                    "Período/velas da tendência SMA": 
                        ["periodo_tendencia", (1, 21, 1)],
                    "Não entrar em notícias com toros maior que:": 
                        ["toros", (0, 3, 1)],
                    "Ativar tendência": self.variaveis["tendencia"],
                    "Ativar notícias": self.variaveis['noticias'],
                    "Hora:": self.variaveis['noticias_hora'],
                    "Minuto:": self.variaveis['noticias_minuto']
                }
            }
        ]

        self.posicionar_widgets(widgets)

class Estrategia(Opcao_operacao):
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "ESTRATEGIA"

        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

    def widgets_settings(self):
        '''
        Monta o esqueleto da interface para ser
        renderizada pelo método posicionar_widgets 
        '''
        self.desativar_delay = BooleanVar(value = False)
        
        self.variaveis = {
            "valor":       IntVar(value = 2),
            "stopwin":     IntVar(value = 10),
            "stoploss":    IntVar(value = 5),
            "paridade":    StringVar(value = "EURUSD"),

            "tipo_conta":  StringVar(value = "Treino"), 
            "tipo_par":    StringVar(value = "Maior payout"), 
            "tempo":       IntVar(value = 5),
            
            "vez_gale":    StringVar(value = "Vela"),
            "minimo":      IntVar(value = 0), 
            "correcao":    IntVar(value = 1), 
            'delay':       IntVar(value = 0),
            
            "tendencia":   BooleanVar(value = False),
            "tipo_milhao": StringVar(value = "Minoria"),
            "estrategia":  StringVar(value = "MHI1"),
            
            "tipo_tendencia":    StringVar(value = "Sma"),
            "periodo_tendencia": IntVar(value = 21),
            "noticias":          BooleanVar(value = False),
            "noticias_hora":     IntVar(value = 0),
            "noticias_minuto":   IntVar(value = 0),

            "auto":     BooleanVar(value = False),
            "autotime": StringVar(value = "M1"),
            "autogale": StringVar(value = "2"),

            "scalper_win": IntVar(value = 0),
            "scalper_loss": IntVar(value = 0)
        }

        widgets = [
            {
                "Operação": {
                    "Tipo de conta": 
                        (self.variaveis["tipo_conta"], ["Treino", "Real"]),
                    "Tipo de paridade:":
                        (self.variaveis["tipo_par"], 
                        ["Binaria", "Digital", "Maior payout"]),
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)],
                },
                "Scalper": {    
                    "Scalper Win": ["scalper_win", (0, 100, 10)],
                    "Scalper Loss": ["scalper_loss", (0, 100, 10)]
                },
                "Entrada e limites": {
                    "Entrada fixa:": self.variaveis["valor"],
                    "Paridade:": self.variaveis["paridade"],
                    "Stop Win:": self.variaveis["stopwin"],
                    "Stop Loss:": self.variaveis["stoploss"]
                }
            },
            {
                "Auto trade": {
                    "Ativar": self.variaveis["auto"],
                    "Timeframe": (self.variaveis['autotime'], 
                        ["M1", "M5", "M15"]),
                    "Gales": (self.variaveis['autogale'], ["0", "1", "2"])
                },
                "Estratégias M1": {
                    "Maioria/Minoria": (self.variaveis["tipo_milhao"], 
                        ["Maioria", "Minoria"]),
                    "Estratégias": 
                        (self.variaveis['estrategia'], 
                        ["Milhão", "Vituxo", "MHI", "MHI2", "MHI3"]),
                    1: (self.variaveis['estrategia'], 
                        ['C3', "MSF", "HOPE", "Padrão Impar"]),
                    2: (self.variaveis['estrategia'], 
                        ['Três Vizinhos', "DAKA", "Padrão 23", "R7"]),
                    3: (self.variaveis['estrategia'], 
                        ['Torres Gêmeas', "Três Mosqueteiros", "Melhor de 3"]),
                },
                "Estratégias M5": {
                    1: (self.variaveis['estrategia'], 
                        ["Super 5", "Super 3", "Power",
                        "Last of five", "Five Flip"]),
                    2: (self.variaveis['estrategia'],
                        ["M5: Três Mosqueteiros", "M5: Torres Gêmeas", 
                        "M5: Milhão"]),
                    3: (self.variaveis['estrategia'],
                        ["M5: MHI", "M5: MHI2", "M5: MHI3"])
                },
                "Estratégias M15": {
                    1: (self.variaveis['estrategia'], 
                    ["Half hour", "Primeiros trocados", 
                    "Hora do equilibrio", "Turn Over"])
                }
            }
        ]

        self.posicionar_widgets(widgets)

class Catalogador(Opcao_operacao):
    def __init__(self, janela, gerais, tipo, output, 
        startbtn, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "CATALOGADOR"

        super().__init__(janela, gerais, tipo, 
            output, None, startbtn)

    def widgets_settings(self):
        '''
        Monta o esqueleto da interface para ser
        renderizada pelo método posicionar_widgets 
        '''
        self.variaveis = {
            "timeframe":  IntVar(value = 1),
            "days":       IntVar(value = 7),
            "percent":    IntVar(value = 70),
            "gales":      IntVar(value = 2),

            "tipo_conta": StringVar(value = "Treino")
        }
        
        widgets = [
            {
            "Catalogação:": {
                "Timeframe (minutos)": 
                    (self.variaveis["timeframe"], 
                    ["1", "5", "15", "30", "60"]),
                "Dias:": ["days", (1, 30, 1)],
            },
            "Filtro": {
                "Porcentagem": ["percent", (50, 100, 1)],
                "Martingales": ["gales", (0, 2, 1)]
                }
            }
        ]
        self.posicionar_widgets(widgets)
    
    def carregar(self, a = None, b = None):
        carregar_catalogador(self)
    
    def iniciar_operacao(self, configuracoes):
        self.btntrade["state"] = "disabled"
        self.bot = Extras(configuracoes, output = self.output)
        self.bot.catalogar()
        self.btntrade["state"] = "!disabled"

    def operar(self):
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

            return resultado

        self.output.delete(0, END)
        tudo = self.variaveis

        configuracoes = pegar_configuracoes(tudo, self.gerais)
        salvar(configuracoes, self.gerais, self.tipo_opcao)

        threading.Thread(target = self.iniciar_operacao,
            args = (configuracoes, ), daemon = True).start()

class Gerenciamento(Frame):
    def __init__(self, janela, config, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        
        super().__init__(janela, bg = self.BACKCOLOR)
        self.pack(fill=X, pady=3)
        self.esquerda = Frame(self, bg = backcolor)
        self.direita = Frame(self, bg = backcolor)
        self.esquerda.pack(side = LEFT, expand = True, fill = BOTH)
        self.direita.pack(side = LEFT, expand = True, fill = BOTH)
        self.ciclos_gale = self.posicionar_widgets("Ciclos de Gales")
        self.ciclos_soros = self.posicionar_widgets("Ciclos de Soros")

        self.tipo_gale = StringVar(value = "Martingale")
        self.tipo_martin = StringVar(value = "Simples")
        self.tipo_stop = StringVar(value = "Movel")
        self.on_ciclos_soros = BooleanVar(value = False)

        self.options()
        self.carregar(config)

    def options(self):
        Label(self.direita, text = """
    O valor de entrada fica nas configurações do bot
    escolhido, na opção "entrada fixa".

    O ciclos de gales é habilitado ao escolher "ciclos",
    o ciclo de gales não é leva em consideração opções
    como: máximo de gales, tipo de gale...
    """, fg = self.FORECOLOR, bg = self.BACKCOLOR).pack()

        self.gerar_radiobutton("Gerenciamento de perda", [
            "Martingale", "Sorosgale", "Ciclos", "Nenhum"
        ], self.tipo_gale)
        Label(self.direita, text = """
    Para ativar o soros normal, desative o ciclos de soros
    e aumente o máximo de soros, para desativar qualquer
    soros, desative o ciclo de soros e zere o máximo de soros
        """, fg = self.FORECOLOR, bg = self.BACKCOLOR).pack()
        local = self.gerar_radiobutton(
            "Tipo de stoploss e ciclos de soros", 
            ["Fixo", "Movel"], self.tipo_stop)
        ttk.Checkbutton(local, text = "Ciclos de Soros",
            variable = self.on_ciclos_soros
        ).grid(row = 0, column = 2)
        self.max_soros = self.gerar_escala("Máximo de soros")
        Label(self.direita, text = """
    As opções abaixo só serão ativadas se o gerenciamento
    não for o de ciclos (como martingale ou sorosgale).
        """, fg = self.FORECOLOR, bg = self.BACKCOLOR).pack()
        
        self.max_gale = self.gerar_escala("Máximo de gales")
        self.gerar_radiobutton("Tipo de gale", [
            "Seguro", "Simples", "Leve", "Agressivo"
        ], self.tipo_martin)

    def gerar_radiobutton(self, label, options, variable):
        local = LabelFrame(self.direita, text = label,
            bg = self.BACKCOLOR, fg = self.FORECOLOR)
        local.pack(expand = True)
        row = 0
        for index, nome in enumerate(options):
            ttk.Radiobutton(local, text = nome, 
                variable = variable, value = nome
            ).grid(row = row, column = index % 2, 
                padx = 10, pady = 10)
            if index == 1: row = 1
        return local

    def gerar_escala(self, label):
        local = LabelFrame(self.direita, text = label,
            bg = self.BACKCOLOR, fg = self.FORECOLOR)
        local.pack(expand = True)
        escala = Scale(local, to = 10, 
            highlightthickness = 0, troughcolor='#73B5FA',
            bg = self.BACKCOLOR, fg = self.FORECOLOR,
            length = 250, orient = HORIZONTAL)
        escala.pack(fill = X, expand = True)
        return escala

    def carregar(self, config):
        try:
            for ciclo_index, ciclo in enumerate(config["ciclos_gale"]):
                for index, valor in enumerate(ciclo):
                    self.ciclos_gale[ciclo_index][index].set(valor)
            for ciclo_index, ciclo in enumerate(config["ciclos_soros"]):
                for index, valor in enumerate(ciclo):
                    self.ciclos_soros[ciclo_index][index].set(valor)
            self.tipo_martin.set(config["tipo_martin"])
            self.max_soros.set(config["max_soros"])
            self.tipo_gale.set(config["tipo_gale"])
            self.tipo_stop.set(config["tipo_stop"])
            self.max_gale.set(config["max_gale"])
            self.on_ciclos_soros.set(config["on_ciclos_soros"])
        except Exception as e: print(e)
        finally:
            config["ciclos_gale"] = self.ciclos_gale
            config["ciclos_soros"] = self.ciclos_soros
            config["tipo_gale"] = self.tipo_gale
            config["tipo_martin"] = self.tipo_martin
            config["tipo_stop"] = self.tipo_stop
            config["max_soros"] = self.max_soros
            config["max_gale"] = self.max_gale
            config["on_ciclos_soros"] = self.on_ciclos_soros

    def testar(self):
        for ciclo_index, ciclo in enumerate(self.ciclos_gale):
            for index, nivel in enumerate(ciclo):
                if nivel.get() != "": 
                    print(ciclo_index, index, nivel.get())
        for ciclo_index, ciclo in enumerate(self.ciclos_soros):
            for index, nivel in enumerate(ciclo):
                if nivel.get() != "": 
                    print(ciclo_index, index, nivel.get())

    def posicionar_widgets(self, text):        
        lista_vars = []
        container = LabelFrame(self.esquerda, text = text, 
            bg = self.BACKCOLOR, fg = self.FORECOLOR)
        text = "gale" if text == "Ciclos de Gales" else "mão"
        container.pack(fill = Y, expand = True, pady = 5)
        for ciclo in range(1, 11):
            lista_vars.append([])
            for gale in range(11):
                if ciclo == 1 and gale != 10:
                    Label(container, text = f"{gale + 1}° {text}", 
                        bg = self.BACKCOLOR, fg = self.FORECOLOR
                    ).grid(row = 0, column = gale + 1)
                if gale == 0:
                    Label(container, text = f"Ciclo {str(ciclo).zfill(1)}",
                        bg = self.BACKCOLOR, fg = self.FORECOLOR
                    ).grid(row = ciclo, column = gale)
                else:
                    lista_vars[-1].append(StringVar())
                    Entry(container, width = 10,
                        textvariable = lista_vars[-1][-1],
                    ).grid(row = ciclo, column = gale, padx = 5, pady = 5)
        return lista_vars