from .tools import abrir_arquivo, configuracoes, numerico, escreve_erros
from src.utils.operar import Operacao

import configparser, threading, sys, json
from datetime import datetime
from tkinter import ttk
from tkinter import *

DEFAULTFILE = "./config/config.ini"

def carregar_catalogador(obj):
    '''
    Carrega as informações anteriormente salvas
    '''
    try:
        arquivo = configparser.RawConfigParser()
        arquivo.read(DEFAULTFILE)

        config = {
            "timeframe": arquivo.get("CATALOGADOR", "timeframe"),
            "days":      arquivo.get("CATALOGADOR", "days"),
            "percent":   arquivo.get("CATALOGADOR", "percent"),
            "gales":     arquivo.get("CATALOGADOR", "gales")
        }

        for key in obj.variaveis:
            obj.variaveis[key].set(config[key])
        
    except: pass

def pegar_gerais(gerais, resultado):
    for key, value in gerais.items():
        if key not in ["lista_entradas", "ciclos_gale", "ciclos_soros"]:
            resultado[key] = value.get()
        elif key in ["ciclos_gale", "ciclos_soros"]:
            resultado[key] = []
            for ciclo in value:
                resultado[key].append([])
                for nivel in ciclo:
                    valor = nivel.get().strip()
                    if valor == "" or not numerico(valor):
                        break
                    else:
                        resultado[key][-1].append(
                            float(valor.replace(",", "."))
                        )
                if resultado[key][-1] == []:
                    resultado[key].pop()
                    break
    return resultado

def pegar_configuracoes(tudo, gerais):
    def parsear(dic):
        '''
        Ajusta as entradas de widgets do tipo entry, radiobutton
        '''
        for opcao in ["tipo_conta", "tipo_par", 
            "tipo_tendencia", "tipo_stop", "vez_gale"]:
            dic[opcao] = dic[opcao].lower()
        if dic['tipo_par'] == "maior payout":
            dic["tipo_par"] = "auto"
        dic["tipo_gale"] = dic["tipo_gale"].lower()
        dic["tipo_martin"] = dic["tipo_martin"].lower() if not numerico(
            dic['tipo_martin'].replace(",", ".")
            ) else float(dic['tipo_martin'].replace(",", "."))
        dic["tempo"] = int(dic['tempo'])
        if dic.get('paridade'):
            dic['paridade'] = dic['paridade'].upper()
        return dic
    '''
    Método que usa as informações da interface para operar
    '''
    resultado = {}
    for key, value in tudo.items():
        resultado[key] = value.get()
    from pprint import pprint; pprint(resultado)

    # Adiciona as configurações gerais
    resultado = pegar_gerais(gerais, resultado)
    from pprint import pprint; pprint(resultado)

    entradas = gerais['lista_entradas'].get(1.0, END)
    entradas = entradas.split("\n")

    configuracoes = parsear(resultado)
    
    return configuracoes, entradas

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
        "tipo": tudo["tipo_conta"],
        "token": tudo["token"],
        "chat_id": tudo["chat_id"]
    }
    editor["GERENCIAMENTO"] = {
        "ciclos_gale": json.dumps(tudo["ciclos_gale"]),
        "ciclos_soros": json.dumps(tudo["ciclos_soros"]),
        "tipo_gale": tudo["tipo_gale"],
        "tipo_martin": tudo["tipo_martin"],
        "tipo_stop": tudo["tipo_stop"],
        "max_soros": tudo["max_soros"],
        "max_gale": tudo["max_gale"],
        "tipo_soros": tudo["tipo_soros"]
    }
    editor[tipo] = tudo.copy()
    for info in editor[tipo]:
        if info in gerais:
            del editor[tipo][info]

    with open(DEFAULTFILE, "w", encoding="utf-8") as arquivo:
        editor.write(arquivo)

def carregar_tabela(obj, comandos):
    obj.tabela.delete(*obj.tabela.get_children())
    lista_comandos = [x.copy() for x in comandos]
    lista_comandos.reverse()
    for indice, entrada in enumerate(lista_comandos):
        if obj.tipo_opcao == "SINAIS":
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

        obj.tabela.insert("", 0, text="", tags = indice,
            values = tuple(entrada.values()) + ("",))

class Opcao_operacao(Frame):
    def __init__(self, janela, gerais, pago, output, tabela, trade_button):
        super().__init__(janela, bg = self.BACKCOLOR)
        
        self.tabela = tabela
        self.output = output
        self.pago   = pago
        self.btntrade = trade_button
        self.btntrade['command'] = self.operar

        self.pack(fill=X, padx=5, pady=5)
        self.janela = janela
        self.gerais = gerais    
        self.bot = None

        self.widgets_settings()
        self.carregar(DEFAULTFILE, self.tipo_opcao)

    def carregar(self, nome = None, tipo = "SINAIS"):
        '''
        Método que carrega o arquivo do disco na interface
        Vai até onde pode.
        '''
        try:
            info = configuracoes(nome, tipo)
            if "auto" == info['tipo_par'].lower():
                info['tipo_par'] = "Maior payout"

            for key in self.variaveis:
                if self.variaveis.get(key) and info.get(key) != None:
                    self.variaveis[key].set(info[key].capitalize() 
                    if type(info[key]) == str else info[key])

            if tipo == "ESTRATEGIA":
                self.variaveis['paridade'].set(
                    info['paridade'].upper())
                self.variaveis["estrategia"].set(
                    info['estrategia'])
            elif tipo == "AUTO":
                self.variaveis["auto"].set(True)

            if info['delay'] == False:
                self.desativar_delay.set(True)
            if not self.pago:
                self.variaveis["tipo_conta"].set("Treino")
        except Exception as e:
            print(e)

    def posicionar_widgets(self, widgets):
        local_entrada = None
        for dic in widgets:
            local = ttk.Label(self)
            for key, value in dic.items():
                entradas = 0
                anterior = LabelFrame(local, text = key, 
                    bg = self.BACKCOLOR, fg = self.FORECOLOR)
                for chave, valor in value.items():
                    espaco = ttk.Label(anterior)
                    
                    if type(valor) in [tuple, BooleanVar, list]:
                        if type(chave) != int and type(valor) != BooleanVar:
                            ttk.Label(espaco, text = chave).pack(
                            expand = True, padx = 10, side = LEFT 
                            if type(valor) == BooleanVar else TOP)
                    else:
                        if entradas % 2 == 0:
                            local_entrada = ttk.Label(espaco)
                            local_entrada.pack(pady = 8, side = LEFT, 
                                fill = X, expand = True)
                            espaco.pack(side = RIGHT, expand = True, fill = X)
                        ttk.Label(local_entrada, text = chave
                            ).pack(padx = 10)
                        ttk.Entry(local_entrada, justify = CENTER,
                            textvariable = valor, width = 10
                            ).pack(padx = 5, fill = X, expand = True) 
                        entradas += 1 
                        continue
                    
                    if type(valor) == tuple:
                        for name in valor[1]:
                            botao = ttk.Radiobutton(
                                espaco, text = name, 
                                variable = valor[0], value = name)
                            if not self.pago and name.lower() == "real":
                                botao['state'] = 'disabled'
                            botao.pack(side = LEFT, pady = 10, padx = 10)
                    elif type(valor) == BooleanVar:
                        ttk.Checkbutton(espaco, 
                            variable = valor, text = chave
                            ).pack(pady = 10, side = LEFT)
                        espaco.pack(anchor = "w", side = LEFT)
                    elif type(valor) == list:
                        inf = valor[1]
                        self.variaveis[valor[0]] = Scale(
                            espaco, from_ = inf[0], 
                            highlightthickness = 0,
                            to = inf[1], orient = HORIZONTAL, 
                            length = 200, resolution = inf[2],
                            bg = self.BACKCOLOR, fg = self.FORECOLOR,
                            troughcolor='#73B5FA')
                        self.variaveis[valor[0]].pack(
                            pady = 10, fill = X, expand = True)
                        espaco.pack(anchor = "w", fill = X, expand = True)
                                
                    espaco.pack(expand = True, padx = 5)
                anterior.pack(fill = 'both', expand = True, padx = 10)
            local.pack(side = LEFT, fill = "both", expand = True)

    def iniciar_operacao(self, configuracoes, entradas, tentativas = 0):
        if self.tipo_opcao == "SINAIS":
            comandos = abrir_arquivo(entradas, False)
            self.janela.select(2)
        elif self.tipo_opcao == "TAXAS":
            comandos = abrir_arquivo(entradas, True)
            self.janela.select(4)
        else: 
            if self.tipo_opcao == "METATRADER":
                self.janela.select(6)
            elif self.tipo_opcao == "ESTRATEGIA":
                self.janela.select(8)
            elif self.tipo_opcao == "AUTO":
                self.janela.select(10)
            comandos = []

        def mostrar_mensagem(mensagem):
            for msg in mensagem.split("\n"):
                self.output.insert("end", msg)
            self.output.yview("end")
        threading.Thread(target = carregar_tabela, 
            args = (self, comandos), daemon = True).start()

        self.btntrade["state"] = "disabled"
        
        if tentativas < 3:
            try:
                self.bot = Operacao(configuracoes, comandos, 
                    output = self.output, tabela = self.tabela)
                if self.tipo_opcao == "SINAIS":
                    self.bot.operar_lista()
                elif self.tipo_opcao == "TAXAS":
                    self.bot.operar_taxas()
                elif self.tipo_opcao == "METATRADER":
                    self.bot.operar_metatrader()
                else:
                    self.bot.operar_estrategia()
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
                self.iniciar_operacao(
                    configuracoes, entradas, tentativas)
        
        self.btntrade["state"] = "!disabled" 

    def operar(self):
        self.output.delete(0, END)
        tudo = self.variaveis
        
        if self.desativar_delay.get():
            tudo['delay'] = BooleanVar(value = False)

        configuracoes, entradas = pegar_configuracoes(
            tudo, self.gerais)

        salvar(configuracoes, self.gerais, self.tipo_opcao)
        threading.Thread(
            target = self.iniciar_operacao, 
            args = (configuracoes, entradas),
            daemon = True).start()

    def parar_operacao(self):
        if self.bot != None:
            self.bot.rodando = False
