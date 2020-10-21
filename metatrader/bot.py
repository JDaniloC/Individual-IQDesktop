try:
    from cryptography.fernet import Fernet
except:
    print("instalando dependências...")
    from os import system
    system("pip install cryptography")
    from cryptography.fernet import Fernet
from os import listdir, system
from datetime import datetime, timedelta
from pprint import pprint

from tkinter import *
from tkinter import messagebox
from tkinter import ttk as t
from tkinter.filedialog import askdirectory

from investing import extrair_noticias
from mt4iq import main, IQ_Option
import threading, sys, configparser, time, traceback, re

BACKCOLOR = "white"
FORECOLOR = "black"

def escreve_erros(erro):
    linhas = " -> ".join(re.findall(r'line \d+', str(traceback.extract_tb(erro.__traceback__))))
    with open("errors.log", "a") as file:
        file.write(f"{type(erro)} - {erro}:\n{linhas}\n")

def conectar(email, senha):
    API = IQ_Option(email, senha)
    API.connect()

    cont = 0
    while True:
        if API.check_connect() == False:
            API.connect()
        else:
            break  
        cont += 1
        if cont == 3:
            return False
        time.sleep(0.1)
    
    return API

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
        self.pack(padx = 20, pady = 10)

        self.widget = t.Label(self)
        self.widget.pack()

        estilo = t.Style()
        estilo.configure("TLabel", 
            background = BACKCOLOR, font = ("Arial", 12), foreground = FORECOLOR
        )
        estilo.configure("TRadiobutton", 
            background = BACKCOLOR, font = ("Arial", 12), foreground = FORECOLOR
        )
        estilo.configure("TCheckbutton", 
            background = BACKCOLOR, font = ("Arial", 12), foreground = FORECOLOR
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
            self.widget, text = "MetaTrader Bot", 
            font = ("Courier", 35)).pack(pady = 5)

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
            if not conectar(self.email, self.senha):
                self.login.configure(
                    foreground = "red")
                self.password.configure(
                    foreground = "red")
                self.validade['text'] = "Ei, você errou a senha!!"
            else:
                for widget in self.widget.winfo_children():
                    widget.destroy()
                self.configuracoes()
        else:
            messagebox.showinfo(
                "Aviso", "Preencha todos os campos corretamente!")

    def path(self):
        self.caminho.set(askdirectory())

    def configuracoes(self):
        '''
        Mostra os widgets das configurações para começar a oeprar
        '''
        t.Label(
            self.widget, text = "Configurações", font=("Courier", 24)
        ).pack()

        self.tipo_conta = StringVar(value = "demo")
        self.valor = IntVar(value = 2)
        self.gerenciamento = StringVar(value = "martingale")
        self.max_gale = IntVar(value = 1)
        self.stopwin = IntVar(value = 2)
        self.stoploss = IntVar(value = 2)
        self.payout = IntVar(value = 0)
        self.caminho = StringVar()
        self.stop = StringVar(value = "movel")
        self.vez_gale = StringVar(value = "vela")
        self.tendencia = BooleanVar(value = False)
        self.selectButton = t.Button()
        self.noticias = BooleanVar(value = False)
        self.noticias_hora = IntVar(0)
        self.noticias_minuto = IntVar(0)
        self.otc = StringVar(value = "não")

        self.soros = BooleanVar(value = False)
        self.max_soros = IntVar(value = 0)
        widgets = [
            {
            "Conta:": {
                "Qual conta deseja operar?": 
                    (self.tipo_conta, ["demo", "real"]),
                "Valor de entrada:": self.valor},
            "Operação": {
                "Qual gerênciamento você deseja?": 
                    (self.gerenciamento, ["sorosgale", "martingale"]),
                "Ativar soros": self.soros,
                "payout mínimo": self.payout},
            "Limites": {
                "seu stoploss": self.stopwin,
                "sua meta hoje": self.stoploss,
                "máximo de gales": self.max_gale,
                "máximo de soros": self.max_soros},
            "MetaTrader": {
                "Caminho MT4": self.caminho,
                "": self.selectButton},
            "Stoploss e gale": {
                "Stop": 
                    (self.stop, ["fixo", "movel"]),
                "Gale na próxima": 
                    (self.vez_gale, ["vela", "entrada"])},
            "Ajustes": {
                "Tendência": self.tendencia, 
                "Mercado em OTC": 
                    (self.otc, ["sim", "não"])},
            "Filtro de notícias (não operar antes/depois de)": {
                "Ativar": self.noticias,
                "Horas": self.noticias_hora,
                "Minutos": self.noticias_minuto}
            }
        ]
        botoes = t.Label(self.widget)
        for dic in widgets:
            local = t.Label(botoes)
            for key, value in dic.items():
                anterior = LabelFrame(
                    local, text = key, 
                    bg = BACKCOLOR, fg = FORECOLOR)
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
                    elif type(valor) == t.Button:
                        t.Button(espaco, text = "Selecionar pasta", command = self.path).pack()
                    else:
                        entrada = t.Entry(espaco, textvariable = valor,
                            width = 8)   
                        if chave == "Caminho MT4":
                            entrada['width'] = 30
                        entrada.pack(pady = 10)
                    espaco.pack(side = LEFT, expand = True, padx = 5)
                anterior.pack(fill = X, expand = True)
            local.pack(side = LEFT, expand = True)
        botoes.pack()

        t.Button(self.widget, text = "Operar", command = self.operar).pack()
        self.carregar_config()

    def carregar_config(self):
        arquivo = configparser.RawConfigParser()
        try:
            arquivo.read('config.ini')	
            
            self.valor.set(float(arquivo.get('GERAL', 'valor')))
            self.stopwin.set(arquivo.get('GERAL', 'stopwin'))
            self.stoploss.set(arquivo.get('GERAL', 'stoploss'))
            self.gerenciamento.set(
                "martingale" if arquivo.get(
                    'GERAL', 'martingale').lower() == "true" else "sorosgale")
            self.max_gale.set(arquivo.get('GERAL', 'max_gale'))
            self.caminho.set(arquivo.get('GERAL', 'caminho'))
            self.vez_gale.set(arquivo.get("GERAL", "vez_gale"))
            self.stop.set(arquivo.get("GERAL", "stop"))
            self.payout.set(int(arquivo.get("GERAL", "payout")))
            self.noticias.set(arquivo.get("GERAL", "noticias").lower() == "true")
            self.noticias_hora.set(int(arquivo.get("GERAL", "noticias_hora")))
            self.noticias_minuto.set(int(arquivo.get("GERAL", "noticias_minuto")))
            self.otc.set("sim" if arquivo.get('GERAL', 'otc').lower() == "true" else "não")
            self.max_soros.set(arquivo.get('GERAL', 'max_soros'))
        except Exception as e:
            print(e)

    def carregar_noticias(self, widget):
        def forma_tabela(local, formacao):
            tabela = t.Treeview(local, show = 'headings',
                columns = [x[0] for x in formacao])

            for coluna in formacao:
                tabela.column(coluna[0], width = coluna[2])    
                tabela.heading(coluna[0], text = coluna[1])

            vsb = t.Scrollbar(
                local, orient="vertical", command=tabela.yview)
            vsb.pack(side='right', fill='y')
            
            tabela.configure(yscrollcommand=vsb.set)
            tabela.pack(side='left', expand = True, fill = 'both')

            return tabela

        local_noticias = t.Label(widget)
        local_noticias.pack(fill = BOTH, expand = True) # both?

        tabela = forma_tabela(local_noticias, [
            ("hora", "Hora", 40),
            ("moeda", "Moeda", 50),
            ("import", "Import.", 65),
            ("event", "Evento", 170)
        ])
        
        try:
            noticias = extrair_noticias()
        except Exception as e:
            escreve_erros(e)
            noticias = []
            
        noticias.reverse()
        resultado = [x.copy() for x in noticias]

        for news in noticias:
            news['horario'] = news['horario'].strftime("%H:%M")
            news['impacto'] = '⭐' * int(news['impacto'])
            tabela.insert("", 0, text="", values = tuple(news.values()))
        
        return resultado

    def operar(self):
        '''
        Recolhe as informações para começar a operar
        '''
        inf = {
            "email": self.email,
            "senha": self.senha,
            "tipo_conta": "PRACTICE" if self.tipo_conta.get() == "demo" else "REAL",
            "valor": self.valor.get(),
            "soros": self.soros.get(),
            "martingale": True if self.gerenciamento.get() != "sorosgale" else False,
            "max_gale": self.max_gale.get(),
            "max_soros": self.max_soros.get(),
            "stopwin": self.stopwin.get(),
            "stoploss": self.stoploss.get(),
            "caminho": self.caminho.get(),
            "tendencia": self.tendencia.get(),
            "payout": self.payout.get(),
            "stop": self.stop.get(),
            "vez_gale": self.vez_gale.get(),
            "noticias": self.noticias.get(),
            "noticias_hora": self.noticias_hora.get(),
            "noticias_minuto": self.noticias_minuto.get()
        }

        if (self.numerico(inf['valor']) and
            self.numerico(inf['max_gale']) and
            self.numerico(inf['stopwin']) and
            self.numerico(inf['stoploss'] and
            self.numerico(inf['payout']) and
            self.numerico(inf['max_soros']))
            ):
            for widget in self.widget.winfo_children():
                widget.destroy()

            editor = configparser.ConfigParser()
            editor['GERAL'] = inf
            with open('config.ini', 'w') as file:
                del editor['GERAL']['email']
                del editor['GERAL']['senha']
                editor.write(file)

            principal = Frame(self.widget)
            principal.pack(side = LEFT if inf['noticias'] else TOP)

            direita = Frame(self.widget)
            if inf['noticias']:
                direita.pack(side = LEFT, fill = Y)

                local_noticias = t.Label(direita)
                local_noticias.pack(fill = Y, expand = True)
                noticias = self.carregar_noticias(local_noticias)
            else: noticias = []
            
            output = Listbox(principal, width = 80, height = 35)
            scroll = t.Scrollbar(principal, command = output.yview)
            output.config(yscrollcommand = scroll.set, justify = CENTER)
            output.pack(side = LEFT)
            scroll.pack(side = RIGHT, fill = Y)
            
            progresso = DoubleVar()
            t.Progressbar(
                direita if inf['noticias'] else self.widget, variable = progresso, 
                maximum = float(inf['stopwin'])
            ).pack(side = BOTTOM, fill = X)

            threading.Thread(target = main, daemon = True,
                args = (inf, output, noticias, progresso) 
            ).start()

        else:
            messagebox.showinfo("Aviso", 
                "Valor, quantidade de gales, payout, stopwin/loss são numéricos!")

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
    key = b'CHAVE_REMOVIDA'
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

    if tempo_restante < 0:
        mensagem = "Compre uma licença"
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
    janela.resizable(False, False)
    janela.geometry("+500+150")
    janela.title("MT4Iq")
    try:
        janela.iconbitmap("./assets/icone.ico")
    except:
        print("Não encontrei o ícone na pasta assets...")

    interface = App(janela, email, tipo, mensagem)
    interface.mainloop()
    