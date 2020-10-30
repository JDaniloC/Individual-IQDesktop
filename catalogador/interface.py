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

from bot import conectar
import threading, configparser
from pprint import pprint

BOTNAME = "EM trader Bot"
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

        self.modo_milhao = False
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
            self.bot = conectar(
                self.email, self.senha)
            if not self.bot:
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
        
        self.estrategias = t.Label(self.abas)
        self.estrategias.pack(side = TOP)

        self.abas.add(self.configuracao, text = "Configurações")
        self.abas.add(self.estrategias, text = "Estratégias")

        # Configurações
        self.tipo_conta = StringVar(value = "demo")
        self.valor_entrada = IntVar(value = 2)

        self.gale = StringVar(value = "martingale")
        self.soros = BooleanVar(value = False)
        self.quant_gales = IntVar(value = 1)
        self.quant_soros = IntVar(value = 2)

        self.stop_win = IntVar(value = 2)
        self.stop_loss = IntVar(value = 2)
        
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
                    (self.tipo_par, ["digital", "binary"])},
            "Gerenciamento": {
                "Tipo de gale":
                    (self.gale, ["martingale", "sorosgale", "nenhum"])},
            "Operação": {
                "Ativar soros": self.soros,
                "Níveis de soros": self.quant_gales,
                "Max gales": self.quant_gales},
            "Objetivos": {
                "Sua meta": self.stop_win,
                "Seu stoploss": self.stop_loss}
            }
        ]
        
        self.widgets_layout(self.configuracao, widgets)
        
        self.maioria = StringVar(value = "maioria")
        self.seguir = StringVar(value = "a favor")
        self.quadrante = StringVar(value = "atual")
        self.milhao = BooleanVar(value = False)
        self.milhao_comeco = IntVar(value = 1)
        self.milhao_final = IntVar(value = 5)
        self.observar = IntVar(value = 1)
        self.efetuar = IntVar(value = 5)
        widgets = [
            {
            "Operar pela maioria/minoria": {
                "Ativar maioria/minoria": self.milhao,
                "Operar pela": 
                    (self.maioria, ["maioria", "minoria"])},
            "Quadrante análise (operando pela maioria/minoria)": {
                "Vela inicial": self.milhao_comeco,
                "Vela final": self.milhao_final},
            "Operar por análise de velas": {
                "Operar no quadrante": 
                    (self.quadrante, ["atual", "anterior"]),
                "Operar": 
                    (self.seguir, ["a favor", "contra"])},
            "Vela análise/operação (vela da entrada)": {
                "Observar a vela": self.observar,
                "Operar na vela": self.efetuar}
            }
        ]
        
        self.widget_list = self.widgets_layout(self.estrategias, widgets)
        mudar_tipo = self.widget_list[
            "Ativar maioria/minoria"].winfo_children()[1]
        mudar_tipo["command"] = self.mudar_modo
        self.mudar_modo()

        t.Button(self.widget, text = "Operar", command = self.operar).pack()
        self.carregar_config()

    def mudar_modo(self):
        def desabilitar_widget(espaco):
            for widget in espaco.winfo_children():
                widget['state'] = DISABLED

        for widget in self.widget_list.values():
            for filho in widget.winfo_children():
                filho['state'] = NORMAL
        
        if not self.modo_milhao:
            desabilitar_widget(self.widget_list["Observar a vela"])
            desabilitar_widget(self.widget_list["Operar no quadrante"])
            self.modo_milhao = (True)
        else:
            desabilitar_widget(self.widget_list["Vela inicial"])
            desabilitar_widget(self.widget_list["Vela final"])
            desabilitar_widget(self.widget_list["Operar pela"])
            self.modo_milhao = (False)

    def widgets_layout(self, local, widgets):
        widget_list = {}
        parent_placer = t.Label(local)
        for dic in widgets:
            local = t.Label(parent_placer)
            for key, value in dic.items():
                botoes = LabelFrame(
                    local, text = key, bg = BACKCOLOR)
                for chave, valor in value.items():
                    espaco = t.Label(botoes)
                    widget_list[chave] = espaco
                    t.Label(espaco, text = chave).pack(expand = True)

                    if type(valor) == tuple:
                        for name in valor[1]:
                            botao = t.Radiobutton(
                                espaco, text = name, 
                                variable = valor[0], value = name)
                            if self.tipo != "pago" and name == "real":
                                botao['state'] = DISABLED
                            botao.pack(side = LEFT, pady = 7, padx = 10)
                    elif type(valor) == BooleanVar:
                        t.Checkbutton(espaco, variable = valor
                            ).pack(pady = 10)
                    else:
                        t.Entry(espaco, textvariable = valor,
                            width = 8).pack(pady = 10)   

                    espaco.pack(
                        side = LEFT, expand = True, padx = 5)
                botoes.pack(fill = 'both', expand = True)
            local.pack(side = LEFT, expand = True, fill = 'both')
        parent_placer.pack(expand = True, fill = 'both')
        return widget_list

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

            self.paridade.set(arquivo.get('GERAL', 'paridade'))
            self.stop_win.set(arquivo.get('GERAL', 'stopwin'))
            self.stop_loss.set(arquivo.get('GERAL', 'stoploss'))
            
            self.gale.set(arquivo.get('GERAL', 'gale').lower())
            self.quant_gales.set(arquivo.get('GERAL', 'max_gale'))
            self.quant_soros.set(arquivo.get('GERAL', 'max_soros'))
            self.soros.set(
                arquivo.get('GERAL', "soros").lower() == "true")

            if arquivo.get('GERAL', "milhao").lower() == "true":
                self.widget_list["Ativar maioria/minoria"
                ].winfo_children()[1].state(['selected'])
            else:
                self.mudar_modo()

            self.maioria.set("maioria" if 
                arquivo.get('GERAL', 'maioria') == "true" 
                else "minoria")
            self.seguir.set("a favor" if
                arquivo.get('GERAL', "seguir").lower() == "true" 
                else "contra")
            self.quadrante.set("atual" if
                arquivo.get('GERAL', "quadrante").lower() == "true" 
                else "anterior")

            self.observar.set(int(arquivo.get('GERAL', 'observar')))
            self.efetuar.set(int(arquivo.get('GERAL', 'efetuar')))
            self.milhao_comeco.set(
                int(arquivo.get('GERAL', 'milhao_comeco')))
            self.milhao_final.set(
                int(arquivo.get('GERAL', 'milhao_final')))
        except Exception as e:
            print(e)
            pass

    def operar(self):
        '''
        Recolhe as informações para começar a operar
        '''
        inf = {
            "email": self.email,
            "senha": self.senha,
            "tipo_conta": self.tipo_conta.get(),
            "paridade": self.paridade.get(),
            "tipo_par": self.tipo_par.get(),
            "valor_entrada": self.valor_entrada.get(),
            "soros": self.soros.get(),
            "gale": self.gale.get(),
            "max_gale": self.quant_gales.get(),
            "max_soros": self.quant_soros.get(),
            "stopwin": self.stop_win.get(),
            "stoploss": self.stop_loss.get(),
            "milhao": self.milhao.get(),
            "maioria": self.maioria.get() == "maioria",
            "seguir": self.seguir.get() != "contra",
            "quadrante": self.quadrante.get() == "atual",
            "milhao_comeco": self.milhao_comeco.get(),
            "milhao_final": self.milhao_final.get(),
            "observar": self.observar.get(),
            "efetuar": self.efetuar.get()
        }

        if (self.numerico(inf['valor_entrada']) and
            self.numerico(inf['max_gale']) and
            self.numerico(inf['max_soros']) and
            self.numerico(inf['stopwin']) and
            self.numerico(inf['stoploss']) and
            self.numerico(inf['milhao_comeco']) and
            self.numerico(inf['milhao_final']) and
            self.numerico(inf['observar']) and
            self.numerico(inf['efetuar'])
            ):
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
            
            inf['output'] = Listbox(principal, width = 37, height = 40)
            inf['output'].configure(justify = CENTER)
            inf['output'].pack(side = LEFT)
            self.bot.config = inf
            self.bot.output = inf['output']

            threading.Thread(
                target = self.bot.operar, daemon = True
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
        tipo = "pago"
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
    janela.resizable(False, False)
    janela.title(BOTNAME)
    try:
        janela.iconbitmap("./assets/icone.ico")
    except:
        print("Não encontrei o ícone na pasta assets...")
    interface = App(janela, email, tipo, mensagem)
    interface.mainloop()
    