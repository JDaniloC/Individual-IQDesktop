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

BOTNAME = "MHI Bot"
BACKCOLOR = "white"
FORECOLOR = "black"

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
            self.widget, text = BOTNAME, 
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
                self.place_widgets()
        else:
            messagebox.showinfo(
                "Aviso", "Preencha todos os campos")

    def place_widgets(self):
        '''
        Mostra os widgets das configurações para começar a oeprar
        '''
        self.abas = t.Notebook(self.widget)
        self.abas.pack()
        
        self.configuracao = t.Label(self.abas)
        self.configuracao.pack(side = TOP)
        
        self.configm1 = t.Label(self.abas)
        self.configm1.pack(side = TOP)
        self.configm5 = t.Label(self.abas)
        self.configm5.pack(side = TOP)
        self.configm15 = t.Label(self.abas)
        self.configm15.pack(side = TOP)

        self.abas.add(self.configuracao, text = "Configurações")
        self.abas.add(self.configm1, text = "Estratégias M1")
        self.abas.add(self.configm5, text = "Estratégias M5")
        self.abas.add(self.configm15, text = "Estratégias M15")

        # Configurações
        self.tipo_conta = StringVar(value = "demo")
        self.valor_entrada = IntVar(value = 2)

        self.gale = StringVar(value = "martingale")
        self.soros = BooleanVar(value = False)
        self.quant_gales = IntVar(value = 1)
        self.quant_soros = IntVar(value = 2)

        self.stop_win = IntVar(value = 2)
        self.stop_loss = IntVar(value = 2)
        
        self.tendencia = BooleanVar(value = False)
        self.tipo_par = StringVar(value = "digital")
        self.paridade = StringVar(value = "EURUSD")

        widgets = [
            {
            "Conta": {
                "Operar na conta": 
                    (self.tipo_conta, ["demo", "real"]),
                "Valor de entrada": self.valor_entrada},
            "Paridade": {
                "Paridade": self.paridade,
                "Tipo de paridade": 
                    (self.tipo_par, ["digital", "binaria"])},
            "Gerenciamento": {
                "Tipo de gale":
                    (self.gale, ["martingale", "sorosgale", "nenhum"])},
            "Operação": {
                "Ativar soros": self.soros,
                "Níveis de soros": self.quant_soros,
                "Max gales": self.quant_gales},
            "Objetivos": {
                "Seguir tendência": self.tendencia,
                "Sua meta": self.stop_win,
                "Seu stoploss": self.stop_loss}
            }
        ]
        
        self.widgets_layout(self.configuracao, widgets)
        
        self.tipo_milhao = StringVar(value = "minoria")
        self.estrategia = StringVar(value = "mhi1")
        widgets = [
            {
            "Estratégia Milhão e preferência": {
                "Milhão": (self.estrategia, ["milhao"]),
                "Operar pela": 
                    (self.tipo_milhao, ["maioria", "minoria"])},
            "Operações afetadas pela maioria/minoria": {
                "MHI e Vetuxo":
                    (self.estrategia, ["vetuxo", "MHI1", "MHI2", "MHI3"])},
            "Estratégias com gale seguido": {
                "3 Vizinhos, DAKA, Padrão 23 e R7": 
                (self.estrategia, ['vizinhos', "DAKA", "23", "R7"])},
            "Outras estratégias": {
                "C3 e MSF": 
                (self.estrategia, ['C3', "MSF"])}
            }
        ]
        self.widgets_layout(self.configm1, widgets)
        
        widgets = [
            {
            "Preferência pela maioria/minoria": {
                "Operar pela": 
                    (self.tipo_milhao, ["maioria", "minoria"])},
            "Quadrante de 6 velas": {
                "Super 5 e Last of Five":
                    (self.estrategia, ["super 5", "last of five"])},
            "Quadrante de 3 velas": {
                "Super 3": 
                (self.estrategia, ["super 3"])},
            }
        ]
        self.widgets_layout(self.configm5, widgets)
        
        widgets = [
            {
            "Quadrante de 2 velas": {
                "Half Hour e Primeiros Trocados": 
                    (self.estrategia, ["half hour", "primeiros trocados"])},
            "Quadrante de 4 velas": {
                "Hora do equilibrio":
                    (self.estrategia, ["hora do equilibrio"])}
            }
        ]
        self.widgets_layout(self.configm15, widgets)

        t.Button(self.widget, text = "Operar", command = self.operar).pack()
        self.carregar_config()

    def widgets_layout(self, local, widgets):
        botoes = t.Label(local)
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
                            botao = t.Radiobutton(espaco, text = name, 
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
                anterior.pack(fill = 'both', expand = True)
            local.pack(side = LEFT, expand = True, fill = 'both')
        botoes.pack(expand = True, fill = 'both')

    def inserir(self):
        for novo in self.novo_id.get().replace(" ", "").split(","):
            self.lista_ids.insert(
                END, str(self.lista_ids.size()) + " - " + novo)
        self.novo_id.delete(0, END)

    def carregar_config(self):
        arquivo = configparser.RawConfigParser()
        try:
            arquivo.read('minhaconfig.ini')	
            
            self.tipo_conta.set(arquivo.get('GERAL', 'tipo_conta'))
            self.valor_entrada.set(
                float(arquivo.get('GERAL', 'valor_entrada')))
            self.tipo_par.set(arquivo.get('GERAL', 'tipo_par'))

            self.stop_win.set(arquivo.get('GERAL', 'stop_win'))
            self.stop_loss.set(arquivo.get('GERAL', 'stop_loss'))
            
            self.gale.set(arquivo.get('GERAL', 'gale'))
            self.quant_gales.set(
                arquivo.get('GERAL', 'max_gale'))
            self.quant_soros.set(
                arquivo.get('GERAL', 'max_soros'))
            self.tendencia.set(arquivo.get(
                'GERAL', "tendencia").lower() == "true")
            self.soros.set(
                arquivo.get('GERAL', "soros").lower() == "true")

            self.tipo_milhao.set(arquivo.get('GERAL', 'tipo_milhao'))
            self.estrategia.set(arquivo.get('GERAL', 'estrategia'))
            self.paridade.set(arquivo.get('GERAL', 'paridade'))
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
            "gale": self.gale.get(),
            "max_gale": self.quant_gales.get(),
            "max_soros": self.quant_soros.get(),
            "stop_win": self.stop_win.get(),
            "stop_loss": self.stop_loss.get(),
            "tendencia": self.tendencia.get(),
            "tipo_par": self.tipo_par.get(),
            "tipo_milhao": self.tipo_milhao.get(),
            "estrategia": self.estrategia.get(),
            "paridade": self.paridade.get()
        }

        if (self.tipo == "pago" and
            self.numerico(inf['valor_entrada']) and
            self.numerico(inf['max_gale']) and
            self.numerico(inf['max_soros']) and
            self.numerico(inf['stop_win']) and
            self.numerico(inf['stop_loss'])):
            for widget in self.widget.winfo_children():
                widget.destroy()

            editor = configparser.ConfigParser()
            editor['GERAL'] = inf
            with open('minhaconfig.ini', 'w') as file:
                del editor['GERAL']['email']
                del editor['GERAL']['senha']
                editor.write(file)

            principal = Frame(self.widget)
            principal.pack()
            
            inf['output'] = Listbox(principal, width = 50, 
                height = 40, justify = CENTER)
            inf['output'].pack(side = LEFT)

            threading.Thread(
                target = main, args = (inf, ), daemon = True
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
    janela.title(BOTNAME)
    try:
        janela.iconbitmap("./assets/icone.ico")
    except:
        print("Não encontrei o ícone na pasta assets...")
    interface = App(janela, email, tipo, mensagem)
    interface.mainloop()
    