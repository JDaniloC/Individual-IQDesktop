from views.settings import Opcao_operacao, DEFAULTFILE
from tkinter import *
 
class Sinais(Opcao_operacao):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, gerais, tipo, output, 
        tabela, trade_button, backcolor, forecolor):
        self.BACKCOLOR = backcolor
        self.FORECOLOR = forecolor
        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

        self.tipo_opcao = "SINAIS"
        self.carregar(DEFAULTFILE, "SINAIS")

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
                    "Tipo de martingale": (self.variaveis["tipo_martin"], 
                        ["Seguro", "Simples", "Leve", "Agressivo"]),
                    "Nível máximo:": 
                        ["max_gale", (1, 10, 1)]}
            },
            {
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
                },
                "Notícias": {
                    "Ativar tendência:": self.variaveis["tendencia"],
                    "Ativar notícias": self.variaveis['noticias'],
                    "Hora:": self.variaveis['noticias_hora'],
                    "Minuto:": self.variaveis['noticias_minuto']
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
        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

        self.tipo_opcao = "TAXAS"
        self.carregar(DEFAULTFILE, "TAXA")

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
                "Paridade": {
                    "Operar em:":
                        (self.variaveis["tipo_par"], 
                        ["Binária", "Digital", "Maior payout"]),
                    "Timeframe padrão":
                        (self.variaveis['tempo'], ["1", "5", "15", "30"])
                },
                "Opções de gerenciamento": {
                    "Gerenciamento": 
                        (self.variaveis["tipo_gale"], 
                        ["Sorosgale", "Nenhum"]),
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
        super().__init__(janela, gerais, tipo, output, tabela, trade_button)

        self.tipo_opcao = "METATRADER"
        self.carregar(DEFAULTFILE, "METATRADER")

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
            "metatrader": StringVar(),

            "tipo_conta": StringVar(value = "Treino"), 
            "tipo_par": StringVar(value = "Maior payout"), 
            "tipo_gale": StringVar(value = "Martingale"),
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
            "stop": StringVar(value = "movel"),
            "vez_gale": StringVar(value = "vela"),

            "periodo_tendencia": IntVar(value = 21),
            "percent_martin": IntVar(value = 0),
            "noticias_hora": IntVar(value = 0),
            "noticias_minuto": IntVar(value = 0)
        }

        widgets = [
            {
                "Opções de entrada": {
                    "Caminho MQL": self.variaveis['metatrader'],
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
                    "Payout mínimo:": 
                        ["minimo", (0, 99, 5)]
                },
                "Opções de gerenciamento": {
                    "Gerenciamento": 
                        (self.variaveis["tipo_gale"], 
                        ["Martingale", "Sorosgale", "Nenhum"]),
                    "Tipo de martingale": (self.variaveis["tipo_martin"], 
                        ["Seguro", "Simples", "Leve", "Agressivo"]),
                    "Nível máximo:": 
                        ["max_gale", (1, 10, 1)],
                    "Tipo de stoploss": (self.variaveis["stop"], ["fixo", "movel"]),
                    "Gale na próxima": (self.variaveis["vez_gale"], ["vela", "entrada"])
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
