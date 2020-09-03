try:
    from cryptography.fernet import Fernet
except:
    print("instalando dependências...")
    from os import system
    system("pip install cryptography")
    from cryptography.fernet import Fernet

import sys
from os import listdir, system
from datetime import datetime, timedelta

from tkinter import *
from tkinter import messagebox
from tkinter import ttk as t

from bot import main, conectar
import threading, configparser

BACKCOLOR = "black"
FORECOLOR = "white"

class App(Frame):
    def __init__(self, master = None, email = "", tipo = "", mensagem = ""):
        '''
        Construtor da classe, define os estilos
        '''
        super().__init__(master = master)
        self.email = email
        self.tipo = tipo
        self.mensagem = mensagem
        self.janela = master

        self.janela['background'] = BACKCOLOR
        self.configure(background = BACKCOLOR)
        self.pack(padx = 10, pady = 10)

        self.widget = t.Label(self)
        self.widget.pack(side = LEFT)

        estilo = t.Style()
        estilo.configure(
            "TLabel", background = BACKCOLOR, 
            font = ("Arial", 12), foreground = FORECOLOR
        )
        estilo.configure(
            "TRadiobutton", background = BACKCOLOR, 
            font = ("Arial", 12), foreground = FORECOLOR
        )
        estilo.configure(
            "TCheckbutton", background = BACKCOLOR, 
            font = ("Arial", 12), foreground = FORECOLOR
        )
        estilo.configure("TButton", font = ("Arial", 12))

        self.entrada()

    def entrada(self):
        '''
        Mostra os widgets de email/senha
        '''
        imagem = PhotoImage(file = "./assets/fundo.png")
        imagem = imagem.subsample(2)
        panel = t.Label(self.widget, image = imagem)
        panel.image = imagem
        panel.pack(pady = 10)
        t.Label(
            self.widget, text = "Copy Trader", 
            font = ("Courier", 24)).pack(pady = 5)

        self.validade = t.Label(
            self.widget, text = self.mensagem)
        self.validade.pack(pady = 5)
        top = t.Label(self.widget)
        top.pack()
        t.Label(top, text = "E-mail IQ:").pack(side = LEFT)
        self.login = t.Entry(top, width = 30, font = ("Arial", 12))
        if self.email != "":
            self.login.insert(END, self.email)
            self.login['state'] = "disabled"
        self.login.pack(side = LEFT, padx = 10)

        bottom = t.Label(self.widget)
        bottom.pack(pady = 10)
        t.Label(bottom, text = "Senha:").pack(
            side = LEFT, anchor = "w", padx = 10)
        self.password = t.Entry(
            bottom, show = "*", width = 30, font = ("Arial", 12)
        )
        self.password.pack(side = RIGHT, anchor = "e")

        t.Button(
            self.widget, text = "Entrar", 
            command = self.entrar).pack()

    def entrar(self):
        '''
        Verifica se o email/senha está preenchido e vai para próxima tela
        '''
        self.email = self.login.get()
        self.senha = self.password.get()

        if self.email != "" and self.senha != "":
            self.validade['text'] = "Conectando..."
            self.janela.update()
            if not conectar(
                self.email, self.senha, None):
                self.login.configure(
                    foreground = "red")
                self.password.configure(
                    foreground = "red")
                self.validade['text'] = "Verifique suas credenciais"
            else:
                for widget in self.widget.winfo_children():
                    widget.destroy()
                self.configuracoes()
        else:
            messagebox.showinfo(
                "Aviso", "Preencha todos os campos")

    def configuracoes(self):
        '''
        Mostra os widgets das configurações para começar a oeprar
        '''
        t.Label(
            self.widget, text = "Configurações", 
            font=("Courier", 24)).pack()

        # Lista de ID's
        self.lateral = t.Label(self)
        self.lateral.pack(fill = BOTH, expand = True)
        t.Label(
            self.lateral, text = "Seguir traders específicos").pack()
        espaco_interno = t.Label(self.lateral)
        espaco_interno.pack(fill = BOTH, expand = True)
        self.lista_ids = Listbox(
            espaco_interno, font = ("Arial", 12))
        scroll = t.Scrollbar(
            espaco_interno, command = self.lista_ids.yview)
        self.lista_ids.config(yscrollcommand = scroll.set)
        scroll.pack(side = RIGHT, fill = Y)
        self.lista_ids.pack(fill = BOTH, expand = True)
        self.novo_id = t.Entry(self.lateral)
        self.novo_id.pack(fill = X)
        botoes = t.Label(self.lateral)
        botoes.pack()
        t.Button(
            botoes, text = "salvar", 
            command = self.inserir).pack(side = LEFT)
        t.Button(
            botoes, text = "limpar",
            command = lambda: self.lista_ids.delete(0, END)
        ).pack(side = LEFT)

        # Configurações
        self.tipo_conta = StringVar(value = "demo")
        self.valor_entrada = IntVar(value = 2)
        self.soros = BooleanVar(value = False)
        self.timeframes = [
            BooleanVar(value = False),
            BooleanVar(value = False),
            BooleanVar(value = False),
            BooleanVar(value = False)]  
        self.quant_gales = IntVar(value = 1)
        self.quant_soros = IntVar(value = 2)
        self.stop_win = IntVar(value = 2)
        self.stop_loss = IntVar(value = 2)
        self.valor_minimo = IntVar(value = 1)
        self.delay = IntVar(value = 10)
        self.filtro_traders_inicio = IntVar(value = 0)
        self.filtro_traders_final = IntVar(value = 0)
        self.invertido = BooleanVar(value = False)
        self.tendencia = BooleanVar(value = False)
        self.gale = StringVar(value = "martingale")
        self.country = StringVar(value = "todos")
        self.stop_type = StringVar(value = "movel")

        widgets = [
            {
            "Conta": {
                "Operar na conta": 
                    (self.tipo_conta, ["demo", "real"]),
                "Valor de entrada": self.valor_entrada},
            "Operação": {
                "Soros": self.soros,
                "Níveis de soros": self.quant_gales,
                "Delay": self.delay},
            "Ranking": {
                "Valor minimo": self.valor_minimo,
                "Começo": self.filtro_traders_inicio,
                "Final": self.filtro_traders_final},
            "Limites": {
                "Sua meta": self.stop_win,
                "Seu stoploss": self.stop_loss,
                "Max gales": self.quant_gales}
            },
            {
            "Timeframes": {
                "1": self.timeframes[0],
                "5": self.timeframes[1],
                "15": self.timeframes[2],
                "30": self.timeframes[3]},
            "Gerenciamento": {
                "Tipo de gale":
                    (self.gale, ["martingale", "sorosgale", "nenhum"])},
            "Extras": {
                "Inverter entradas": self.invertido,
                "Seguir tendência": self.tendencia},
             "Detalhes": {
                 "País": 
                     (self.country, ["todos", "br"]),
                 "Stop": 
                     (self.stop_type, ["fixo", "movel"])}
            }
        ]
        botoes = t.Label(self.widget)
        for dic in widgets:
            local = t.Label(botoes)
            for key, value in dic.items():
                anterior = LabelFrame(
                    local, text = key, bg = BACKCOLOR)
                for chave, valor in value.items():
                    espaco = t.Label(anterior)
                    
                    t.Label(espaco, text = chave).pack(expand = True)

                    if type(valor) == tuple:
                        for name in valor[1]:
                            botao = t.Radiobutton(
                                espaco, text = name, 
                                variable = valor[0], value = name)
                            if self.tipo != "pago" and name == "real":
                                botao['state'] = 'disabled'
                            botao.pack(side = LEFT, pady = 7, padx = 10)
                    elif type(valor) == BooleanVar:
                        t.Checkbutton(espaco, variable = valor
                            ).pack(pady = 10)
                    else:
                        t.Entry(espaco, textvariable = valor,
                            width = 8).pack(pady = 10)   
                                
                    espaco.pack(side = LEFT, expand = True, padx = 5)
                anterior.pack(fill = X, expand = True)
            local.pack(side = LEFT, expand = True)
        botoes.pack(expand = True)

        t.Button(self.widget, text = "Operar", command = self.operar).pack()
        self.carregar_config()

    def inserir(self):
        for novo in self.novo_id.get().replace(" ", "").split(","):
            self.lista_ids.insert(
                END, str(self.lista_ids.size()) + " - " + novo)
        self.novo_id.delete(0, END)

    def carregar_config(self):
        arquivo = configparser.RawConfigParser()
        try:
            arquivo.read('config.ini')	
            
            self.valor_entrada.set(float(arquivo.get('GERAL', 'valor_entrada')))
            
            timeframes = list(map(int, 
                arquivo.get('GERAL', 'timeframe').replace(" ", "").split(",")))
            if 1 in timeframes: 
                self.timeframes[0].set(True)
            if 5 in timeframes: 
                self.timeframes[1].set(True)
            if 15 in timeframes: 
                self.timeframes[2].set(True)
            if 30 in timeframes: 
                self.timeframes[3].set(True)
            
            self.stop_win.set(arquivo.get('GERAL', 'stop_win'))
            self.stop_loss.set(arquivo.get('GERAL', 'stop_loss'))
            
            self.gale.set("martingale" if arquivo.get(
                    'GERAL', 'martingale').lower() == "true" else "sorosgale")
            self.quant_gales.set(arquivo.get('GERAL', 'max_gale'))
            self.quant_soros.set(arquivo.get('GERAL', 'max_soros'))
            self.valor_minimo.set(arquivo.get('GERAL', 'valor_minimo'))
            self.filtro_traders_inicio.set(arquivo.get('GERAL', 'filtro_traders_inicio'))
            self.filtro_traders_final.set(arquivo.get('GERAL', 'filtro_traders_final'))
            self.invertido.set(arquivo.get('GERAL', "invertido").lower() == "true")
            self.tendencia.set(arquivo.get('GERAL', "tendencia").lower() == "true")
            self.soros.set(arquivo.get('GERAL', "soros").lower() == "true")
            self.delay.set(arquivo.get('GERAL', "filtro_diferenca_sinal"))
            self.stop_type.set(arquivo.get('GERAL', "stop_type"))

            seguir_ids = list(map(
                int, arquivo.get(
                    'GERAL', 'seguir_ids').replace(" ", "").split(",")
                )) if arquivo.get('GERAL', 'seguir_ids') != "" else []
            
            for trader in seguir_ids:
                self.lista_ids.insert(
                    END, str(self.lista_ids.size()) + " - " + str(trader))
        except:
            pass

    def operar(self):
        '''
        Recolhe as informações para começar a operar
        '''
        inf = {
            "email": self.email,
            "senha": self.senha,
            "tipo_conta": self.tipo_conta.get(),
            "soros": self.soros.get(),
            "valor_entrada": self.valor_entrada.get(),
            "sorosgale": self.gale.get() == "sorosgale",
            "martingale": self.gale.get() == "martingale",
            "max_gale": self.quant_gales.get(),
            "max_soros": self.quant_soros.get(),
            "stop_win": self.stop_win.get(),
            "stop_loss": self.stop_loss.get(),
            "valor_minimo": self.valor_minimo.get(),
            "filtro_traders_inicio": self.filtro_traders_inicio.get(),
            "filtro_traders_final": self.filtro_traders_final.get(),
            "invertido": self.invertido.get(),
            "tendencia": self.tendencia.get(),
            "seguir_ids": list(map(
                lambda x: int(x.strip().split(" - ")[1]), 
                self.lista_ids.get(0, END))),
            "stop_type": self.stop_type.get(),
            "filtro_pais": self.country.get(),
            "filtro_diferenca_sinal": self.delay.get(),
            # Predefinidos
            "fator": 2.3,
            "total_perdido": 0
        }

        inf['timeframe'] = []
        if self.timeframes[0].get():
            inf['timeframe'].append(1)
        if self.timeframes[1].get():
            inf['timeframe'].append(5)
        if self.timeframes[2].get():
            inf['timeframe'].append(15)
        if self.timeframes[3].get():
            inf['timeframe'].append(30)
            
        if (self.tipo == "pago" and
            self.numerico(inf['valor_entrada']) and
            self.numerico(inf['max_gale']) and
            self.numerico(inf['max_soros']) and
            self.numerico(inf['stop_win']) and
            self.numerico(inf['stop_loss']) and
            self.numerico(inf['valor_minimo']) and
            self.numerico(inf['filtro_diferenca_sinal']) and
            self.numerico(inf['filtro_traders_inicio']) and
            self.numerico(inf['filtro_traders_final'])
            ):
            for widget in self.widget.winfo_children():
                widget.destroy()
            self.lateral.pack_forget()

            editor = configparser.ConfigParser()
            editor['GERAL'] = inf
            with open('config.ini', 'w') as file:
                del editor['GERAL']['email']
                del editor['GERAL']['senha']
                editor['GERAL']['timeframe'] = str(inf['timeframe'])[1:-1]
                editor['GERAL']['seguir_ids'] = str(inf['seguir_ids'])[1:-1]
                editor.write(file)

            principal = Frame(self.widget)
            principal.pack()
            
            output = Listbox(principal, width = 80, height = 40)
            scroll = t.Scrollbar(principal, command = output.yview)
            output.config(yscrollcommand = scroll.set)
            output.pack(side = LEFT)
            scroll.pack(side = RIGHT, fill = Y)
            
            progresso = DoubleVar()
            t.Progressbar(
                self.widget, variable = progresso, 
                maximum = float(inf['stop_win'])
            ).pack(side = BOTTOM, fill = X)

            threading.Thread(
                target = main, args = (inf, output, progresso), daemon = True
            ).start()
        elif self.tipo != "pago":
            messagebox.showwarning("Aviso", "Compre uma nova licença")
        else:
            messagebox.showinfo(
                "Aviso", 
                "Há campos com valores que devem ser numéricos!")

    def numerico(self, num):
        '''
        Verifica se o campo é numérico
        '''
        try:
            float(num)
            return True
        except:
            return False

if __name__ == "__main__":
    key = b"CHAVE_REMOVIDA"
    f = Fernet(key)
    try:
        files = listdir(".")
        indice = list(map(lambda x:".key" in x, files)).index(True)
        with open(files[indice], "rb") as file:
            message = f.decrypt(file.readline())
            message = message.decode()
            email, data, horario = message.split("|")
            dia, mes, ano = list(map(int, data.split("/")))
            hora, minuto = list(map(int, horario.split(":")))
    except:
        email = ""
        dia, mes, ano, hora, minuto = 1, 1, 2000, 0, 0

    data_final = datetime(ano, mes, dia, hora, minuto)
    tempo_restante = datetime.timestamp(data_final) - datetime.timestamp(datetime.now())

    if  tempo_restante < 0:
        mensagem = "Compre uma nova licença."
        tipo = "gratuito"
    else:
        restante = data_final - datetime.now()
        horas_minutos = timedelta(seconds = tempo_restante)
        duracao = str(horas_minutos)[:-7].replace('days', 'dias')
        if "dias" not in duracao:
            duracao += "h"
        mensagem = f"Sua licença dura {duracao}"
        tipo = "pago"

    janela = Tk()
    janela.protocol("WM_DELETE_WINDOW", sys.exit)
    janela.geometry("+500+150")
    # janela.resizable(False, False)
    janela.title("Copy Trader")
    try:
        janela.iconbitmap("./assets/icone.ico")
    except:
        print("Não encontrei o ícone na pasta assets...")
    interface = App(janela, email, tipo, mensagem)
    interface.mainloop()
    