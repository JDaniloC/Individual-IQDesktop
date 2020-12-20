from .settings import Opcao_operacao, salvar, carregar_catalogador
from utils.extra import Extras
from tkinter import *
import threading

class Sinais(Opcao_operacao):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "SINAIS"
        
        super().__init__(
            janela, gerais, tipo, output, tabela, trade_button)

    def widgets_settings(self):
        '''
        Coloca os widgets no Frame, e no fim
        roda o método carregar.
        '''
        self.desativar_delay = BooleanVar(value = False)
        
        self.variaveis = {
            "valor":       IntVar(value = 2),
            "goal":        IntVar(value = 10),
            "stoploss":    IntVar(value = 5),
            "tipo_stop":   StringVar(value = "Movel"),
            
            "soros":       BooleanVar(value = False),
            "tendencia":   BooleanVar(value = False),
            "noticias":    BooleanVar(value = False),

            "max_gale":    IntVar(value = 0),
            "max_soros":   IntVar(value = 1),
            "vez_gale":    StringVar(value = "Vela"),
            "minimo":      IntVar(value = 0), 
            "correcao":    IntVar(value = 1), 
            'delay':       IntVar(value = 0),
            "tempo":       IntVar(value = 5),

            "tipo_conta":  StringVar(value = "Treino"), 
            "tipo_par":    StringVar(value = "Digital"), 
            "tipo_gale":   StringVar(value = "Sorosgale"),
            "tipo_martin": StringVar(value = "Seguro"),

            "metatrader":  StringVar(),
            "tipo_milhao": StringVar(),
            "paridade":    StringVar(),
            "estrategia":  StringVar(),

            "tipo_tendencia":    StringVar(value = "Sma"),
            "periodo_tendencia": IntVar(value = 21),
            "noticias_hora":     IntVar(value = 0),
            "noticias_minuto":   IntVar(value = 0)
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
                "Opções de gerenciamento": {
                    "Gerenciamento": 
                        (self.variaveis["tipo_gale"], 
                        ["Martingale", "Sorosgale", "Nenhum"]),
                    "Tipo de martingale": (self.variaveis["tipo_martin"], 
                        ["Seguro", "Simples", "Leve", "Agressivo"]),
                    "Tipo de stoploss": 
                        (self.variaveis["tipo_stop"], ["Fixo", "Movel"]),
                    "Gale na próxima": 
                        (self.variaveis["vez_gale"], ["Vela", "Entrada"]),
                    "Máximo de gales:": 
                        ["max_gale", (1, 10, 1)],
                },
                "Notícias": {
                    "Ativar tendência:": self.variaveis["tendencia"],
                    "Ativar notícias": self.variaveis['noticias'],
                    "Hora:": self.variaveis['noticias_hora'],
                    "Minuto:": self.variaveis['noticias_minuto']
                }
            },
            {
                "Tipo de paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binária", "Digital", "Maior payout"]),
                    "Timeframe padrão":
                        (self.variaveis['tempo'], ["1", "5", "15", "30"]),
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)]
                },
                "Soros": {    
                    "Ativar soros:": self.variaveis["soros"],
                    "Nível máximo:": ["max_soros", (1, 10, 1)]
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
                        ["periodo_tendencia", (1, 21, 1)]
                }
            }
        ]

        self.posicionar_widgets(widgets)

class Taxas(Opcao_operacao):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "TAXAS"

        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

    def widgets_settings(self):
        '''
        Coloca os widgets no Frame, e no fim
        roda o método carregar.
        '''
        
        self.desativar_delay = BooleanVar(value = False)

        self.variaveis = {
            "valor":       IntVar(value = 2),
            "goal":        IntVar(value = 10),
            "stoploss":    IntVar(value = 5),
            "tipo_stop":   StringVar(value = "Movel"),
            
            "soros":       BooleanVar(value = False),
            "tendencia":   BooleanVar(value = False),
            "noticias":    BooleanVar(value = False),

            "max_gale":    IntVar(value = 0),
            "max_soros":   IntVar(value = 1),
            "vez_gale":    StringVar(value = "Entrada"),
            "minimo":      IntVar(value = 0), 
            "correcao":    IntVar(value = 1), 
            'delay':       IntVar(value = 0),
            "tempo":       IntVar(value = 5),

            "tipo_conta":  StringVar(value = "Treino"), 
            "tipo_par":    StringVar(value = "Digital"), 
            "tipo_gale":   StringVar(value = "Sorosgale"),
            "tipo_martin": StringVar(value = "Seguro"),

            "metatrader":  StringVar(),
            "tipo_milhao": StringVar(),
            "paridade":    StringVar(),
            "estrategia":  StringVar(),

            "tipo_tendencia":    StringVar(value = "Sma"),
            "periodo_tendencia": IntVar(value = 21),
            "noticias_hora":     IntVar(value = 0),
            "noticias_minuto":   IntVar(value = 0)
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
                "Paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binária", "Digital", "Maior payout"]),
                    "Timeframe padrão":
                        (self.variaveis['tempo'], ["1", "5", "15", "30"])
                },
                "Opções de gerenciamento": {
                    "Gerenciamento": (self.variaveis["tipo_gale"], 
                        ["Martingale", "Sorosgale", "Nenhum"]),
                    "Tipo de stoploss": 
                        (self.variaveis["tipo_stop"], ["Fixo", "Movel"]),
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)]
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

        self.posicionar_widgets(widgets)

class MetaTrader(Opcao_operacao):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "METATRADER"

        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

    def widgets_settings(self):
        '''
        Coloca os widgets no Frame, e no fim
        roda o método carregar.
        '''
        self.desativar_delay = BooleanVar(value = False)
        
        self.variaveis = {
            "valor":       IntVar(value = 2),
            "goal":        IntVar(value = 10),
            "stoploss":    IntVar(value = 5),
            "tipo_stop":   StringVar(value = "Movel"),

            "tipo_conta":  StringVar(value = "Treino"), 
            "tipo_par":    StringVar(value = "Maior payout"), 
            "tempo":       IntVar(value = 5),
            "metatrader":  StringVar(),
            
            "tipo_gale":   StringVar(value = "Martingale"),
            "vez_gale":    StringVar(value = "Vela"),
            "tipo_martin": StringVar(value = "Seguro"),
            "max_gale":    IntVar(value = 0),

            "soros":       BooleanVar(value = False),
            "max_soros":   IntVar(value = 1),
            "tendencia":   BooleanVar(value = False),

            "minimo":      IntVar(value = 0), 
            "correcao":    IntVar(value = 1), 
            'delay':       IntVar(value = 0),

            "tipo_milhao": StringVar(),
            "estrategia":  StringVar(),
            "paridade":    StringVar(),

            "tipo_tendencia":    StringVar(value = "Sma"),
            "periodo_tendencia": IntVar(value = 21),
            "noticias":          BooleanVar(value = False),
            "noticias_hora":     IntVar(value = 0),
            "noticias_minuto":   IntVar(value = 0)
        }

        widgets = [
            {
                "Opções de entrada": {
                    "Tipo de conta": 
                        (self.variaveis["tipo_conta"], ["Treino", "Real"]),
                    "Caminho MQL": self.variaveis['metatrader'],
                    "Entrada fixa:": self.variaveis["valor"],
                    "Stop Win:": self.variaveis["goal"],
                    "Stop Loss:": self.variaveis["stoploss"]
                },
                "Tipo de paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binária", "Digital", "Maior payout"]),
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)]
                },
                "Opções de gerenciamento": {
                    "Gerenciamento": 
                        (self.variaveis["tipo_gale"], 
                        ["Martingale", "Sorosgale", "Nenhum"]),
                    "Tipo de martingale": (self.variaveis["tipo_martin"], 
                        ["Seguro", "Simples", "Leve", "Agressivo"]),
                    "Tipo de stoploss": 
                        (self.variaveis["tipo_stop"], ["Fixo", "Movel"]),
                    "Gale na próxima": 
                        (self.variaveis["vez_gale"], ["Vela", "Entrada"]),
                    "Máximo de gales:": 
                        ["max_gale", (1, 10, 1)],
                }
            },
            {
                "Soros": {    
                    "Ativar soros:": self.variaveis["soros"],
                    "Nível máximo:": 
                        ["max_soros", (1, 10, 1)]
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

        self.posicionar_widgets(widgets)

class Estrategia(Opcao_operacao):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "ESTRATEGIA"

        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

    def widgets_settings(self):
        '''
        Coloca os widgets no Frame, e no fim
        roda o método carregar.
        '''
        self.desativar_delay = BooleanVar(value = False)
        
        self.variaveis = {
            "valor":       IntVar(value = 2),
            "goal":        IntVar(value = 10),
            "stoploss":    IntVar(value = 5),
            "paridade":    StringVar(value = "EURUSD"),
            "tipo_stop":   StringVar(value = "Movel"),

            "tipo_conta":  StringVar(value = "Treino"), 
            "tipo_par":    StringVar(value = "Maior payout"), 
            "tempo":       IntVar(value = 5),
            
            "tipo_gale":   StringVar(value = "Martingale"),
            "vez_gale":    StringVar(value = "Vela"),
            "tipo_martin": StringVar(value = "Simples"),
            "max_gale":    IntVar(value = 2),
            "minimo":      IntVar(value = 0), 
            "correcao":    IntVar(value = 1), 
            'delay':       IntVar(value = 0),
            
            "soros":       BooleanVar(value = False),
            "max_soros":   IntVar(value = 1),
            "tendencia":   BooleanVar(value = False),
            "tipo_milhao": StringVar(value = "Minoria"),
            "estrategia":  StringVar(value = "MHI1"),
            "metatrader":  StringVar(),
            
            "tipo_tendencia":    StringVar(value = "Sma"),
            "periodo_tendencia": IntVar(value = 21),
            "noticias":          BooleanVar(value = False),
            "noticias_hora":     IntVar(value = 0),
            "noticias_minuto":   IntVar(value = 0)
        }

        widgets = [
            {
                "Opções de entrada": {
                    "Tipo de conta": 
                        (self.variaveis["tipo_conta"], ["Treino", "Real"]),
                    "Entrada fixa:": self.variaveis["valor"],
                    "Paridade:": self.variaveis["paridade"],
                    "Stop Win:": self.variaveis["goal"],
                    "Stop Loss:": self.variaveis["stoploss"]
                },
                "Tipo de paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binária", "Digital", "Maior payout"]),
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)]
                },
                "Opções de gerenciamento": {
                    "Gerenciamento": 
                        (self.variaveis["tipo_gale"], 
                        ["Martingale", "Sorosgale", "Nenhum"]),
                    "Tipo de martingale": (self.variaveis["tipo_martin"], 
                        ["Seguro", "Simples", "Leve", "Agressivo"]),
                    "Tipo de stoploss": 
                        (self.variaveis["tipo_stop"], ["Fixo", "Movel"]),
                }
            },
            {
                "Máximo de gales e soros": {    
                    "Ativar soros:": self.variaveis["soros"],
                    "Gale máximo:": 
                        ["max_gale", (0, 2, 1)],
                    "Soros máximo:": 
                        ["max_soros", (1, 10, 1)]
                },
                "Controle de Delay e Tendência": {
                    "Quantos segundos entrar antes:": 
                        ["correcao", (0, 60, 1)],
                    "Pegar o resultado antes/depois:": 
                        ["delay", (-1, 3, 0.1)],
                    "Ativar tendência:": self.variaveis["tendencia"],
                    "Pegar resultado no histórico:":
                        self.desativar_delay
                },
                "Tendência": {
                    "Tipo de tendência": 
                        (self.variaveis['tipo_tendencia'], 
                            ["Sma", "Velas"]),
                    "Período/velas da tendência SMA": 
                        ["periodo_tendencia", (1, 21, 1)]
                }
            },
            {
                "Estratégias M1": {
                    "Operar pela": (self.variaveis["tipo_milhao"], 
                        ["Maioria", "Minoria"]),
                    "Estratégias maioria/minoria": 
                        (self.variaveis['estrategia'], [
                            "Milhao", "Vetuxo", "MHI1", "MHI2", "MHI3"]),
                    1: (self.variaveis['estrategia'], 
                        ['C3', "MSF", "HOPE", "Padrão impar"]),
                    2: (self.variaveis['estrategia'], 
                        ['Três vizinhos', "DAKA", "Padrão 23", "R7"]),
                    3: (self.variaveis['estrategia'], 
                        ['Torres gêmeas', "Três mosqueteiros", "Melhor de 3"]),
                },
                "Estratégias M5": {
                    1: (self.variaveis['estrategia'], 
                        ["Super 5", "Super 3", "Last of five", "Five flip"]),
                    2: (self.variaveis['estrategia'],
                        ["M5: Três mosqueteiros", "M5: Torres gêmeas", "M5: Milhão"]),
                    3: (self.variaveis['estrategia'],
                        ["M5: MHI1", "M5: MHI2", "M5: MHI3"])
                },
                "Estratégias M15": {"": (self.variaveis['estrategia'], 
                    ["Half hour", "Primeiros trocados", "Hora do equilibrio"])
                }
            }
        ]

        self.posicionar_widgets(widgets)

class Catalogador(Opcao_operacao):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, gerais, tipo, output, 
        startbtn, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        self.tipo_opcao = "CATALOGADOR"

        super().__init__(janela, gerais, tipo, 
            output, None, startbtn)

    def widgets_settings(self):
        '''
        Coloca os widgets no Frame, e no fim
        roda o método carregar.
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