from .views.options import (
    Sinais, Taxas, MetaTrader, Estrategia, 
    Catalogador, Gerenciamento)
from .utils.investing import extrair_noticias
from .views.settings import carregar_tabela
from .views.tools import abrir_arquivo, carregar_gerais

from tkinter.filedialog import askopenfilename, askdirectory
from iqoptionapi.stable_api import IQ_Option
from os import listdir, system
from tkinter import messagebox
from tkinter import ttk
from tkinter import *

import threading, sys, json, time, requests
from datetime import datetime, timedelta
from cryptography.fernet import Fernet

with open("config/data.dll", encoding = "utf-8") as infos:
    chave = Fernet(b'CHAVE_REMOVIDA')
    arquivo = chave.decrypt("".join(infos.readlines()).encode())
    informacoes = json.loads(arquivo.decode('utf-8'))

BOT_NAME = informacoes["nome_bot"] 
TITLE = informacoes["titulo"]
BACKCOLOR = informacoes["cor_fundo"]
FORECOLOR = informacoes["cor_texto"]

DEFAULTFILE = "./config/config.ini"
SIGNALSFILE = "./config/sinais.txt"
BGIMGFILE = "./assets/fundo.png"

class Config(Frame):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, email, tipo, mensagem):
        super().__init__(janela, bg = BACKCOLOR)
        
        self.pago = tipo == "pago"
        if email == "" and self.pago:
            self.pago = None
        self.janela = janela
        self.gerais = {}
        self.entradas = {
            "E-mail": None, 
            "Senha": None
        }

        self.pack(fill=BOTH, expand = True, padx=5, pady=5)
        
        estilo = ttk.Style()
        estilo.configure("TLabel",
            background = BACKCOLOR, foreground = FORECOLOR)
        estilo.configure("TRadiobutton", 
            background = BACKCOLOR, foreground = FORECOLOR)
        estilo.configure("TCheckbutton", 
            background = BACKCOLOR, foreground = FORECOLOR)
        estilo.configure("TScale",       
            background = BACKCOLOR, foreground = FORECOLOR)
        estilo.configure("Tbutton",      
            background = BACKCOLOR, foreground = FORECOLOR)
        estilo.configure('TLabelframe', background = 'SystemWindow')

        self.widgets_login(email, mensagem)
        threading.Thread(
            target = self.carregar_noticias, 
            args=(self,), daemon = True
        ).start()

    # def autenticar_licenca(self, email):
    #     if email == "" or self.pago:
    #         return
    #     try:
    #         response = requests.get(
    #             "https://licenciador.tk/clients", 
    #             params = {
    #                 "email": email, "bot": "frankstein"
    #         }).json()
    #         print(response)
    #         if email in response:
    #             tempo_restante = response[email]["timestamp"] - time.time()
    #         else:
    #             tempo_restante = -1
    #     except Exception as e:
    #         print(e)
    #         tempo_restante = -1
    #     mensagem, tipo = devolve_restante(tempo_restante)
    #     self.validade["text"] = mensagem
    #     self.pago = tipo == "pago"

    def widgets_login(self, email, mensagem):
        '''
        Mostra os widgets de email/senha
        '''
        self.gerais = carregar_gerais()

        welcome_view = ttk.Label(self)
        welcome_view.pack(side = LEFT, padx = 30, pady = 30)

        # Lado esquerdo
        imagem = PhotoImage(file = BGIMGFILE)
        imagem = imagem.zoom(2).subsample(3)
        panel = ttk.Label(welcome_view, image = imagem)
        panel.image = imagem
        panel.pack(pady = 10)
        if BOT_NAME != "":
            ttk.Label(
                welcome_view, text = BOT_NAME, 
                font = ("Courier", 24)
            ).pack(pady = 5)
        
        self.validade = ttk.Label(welcome_view, text = mensagem)
        self.validade.pack(pady = 5)
        top = ttk.Label(welcome_view)
        top.pack()
        
        self.entradas = {
            "E-mail": None, 
            "Senha": None
        }

        ttk.Label(top, text = "E-mail IQ:").pack(side = LEFT)
        self.entradas['E-mail'] = ttk.Entry(
            top, width = 30, font = ("Arial", 12))
        if email != "":
            self.entradas['E-mail'].insert(END, email)
            self.entradas['E-mail']['state'] = "disabled"
        else:
            email = self.gerais['email']
            self.entradas['E-mail'].insert(END, email)
        self.entradas['E-mail'].pack(side = LEFT, padx = 10)

        bottom = ttk.Label(welcome_view)
        bottom.pack(pady = 10)
        ttk.Label(bottom, text = "Senha:").pack(
            side = LEFT, padx = 10)
        self.entradas['Senha'] = ttk.Entry(
            bottom, show = "*", width = 30, font = ("Arial", 12)
        )
        self.entradas['Senha'].insert(END, self.gerais['senha'])
        self.entradas['Senha'].pack(side = LEFT, padx = 20)

        buttons = ttk.Label(welcome_view)
        buttons.pack()
        ttk.Button(buttons, text = "Entrar", 
            command = self.entrar).pack(side = LEFT, padx = 10)
        ttk.Button(buttons, text = "Procurar licença",
            command = self.selecionar_licenca
        ).pack(side = LEFT)

        # threading.Thread(target = self.autenticar_licenca, 
        #     args = (email,), daemon = True).start()

    def selecionar_licenca(self):
        mensagem, email, tipo, caminho = procurar_licenca(askdirectory())
        self.pago = tipo == "pago"
        if email != "":
            self.entradas['E-mail'].delete(0, END)
            self.entradas['E-mail'].insert(END, email)
            self.entradas['E-mail']['state'] = "disabled"
        elif email == "" and self.pago:
            self.pago = None
        self.validade["text"] = mensagem
        if caminho != "":
            system(f"copy {caminho} .".replace("/", "\\"))

    def entrar(self):
        '''
        Verifica se o email/senha está preenchido e vai para próxima tela
        '''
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
        self.email = self.entradas['E-mail'].get()
        self.senha = self.entradas['Senha'].get()

        if self.email != "" and self.senha != "":
            self.validade['text'] = "Conectando..."
            self.janela.update()
            if not conectar(self.email, self.senha):
                self.entradas['E-mail'].configure(
                    foreground = "red")
                self.entradas['Senha'].configure(
                    foreground = "red")
                self.validade['text'] = "Ei, você errou a senha!!"
            else:
                for widget in self.winfo_children():
                    widget.forget()
                # if not self.pago: 
                #     self.autenticar_licenca(self.email)
                self.criar_dashboard()
        else:
            messagebox.showinfo(
                "Aviso", "Preencha todos os campos corretamente!")

    def criar_dashboard(self):
        self.abas = ttk.Notebook(self)
        self.abas.pack(fill="both", expand = True)

        self.conta = ttk.Label(self.abas)
        self.conta.pack(side = TOP)
        
        self.abas.add(self.conta, text = "Conta")
        
        self.baixo = ttk.Label(self)
        self.baixo.pack(side = BOTTOM)

        threading.Thread(
            target = self.carregar_noticias, 
            args=(self.conta,), daemon = True
        ).start()
        self.telegram_container(self.conta)

        # Lado direito
        lado_direito = ttk.Label(self.conta)
        lado_direito.pack(side = RIGHT, padx = 20, fill = Y)
        entradas_frame = LabelFrame(
            lado_direito, text = "Entradas",
            bg = BACKCOLOR, fg = FORECOLOR)
        entradas_frame.pack(expand = True, fill = Y)
        
        ttk.Label(entradas_frame, 
            text = "01/01/2000 EURUSD 13:00 PUT M1   |   Taxa: EURUSD 1.12345"
        ).pack()

        self.lista_entradas = Text(
            entradas_frame, width = 45, height = 30)
        self.lista_entradas.pack(
            expand = True, fill = BOTH)
        self.adicionar_entradas(SIGNALSFILE)
        
        opcoes = ttk.Label(lado_direito)
        opcoes.pack()

        ttk.Button(
            opcoes, text = "Importar arquivo", 
            command = self.mudar_entrada
        ).pack(side = LEFT)
        ttk.Button(
            opcoes, text = "Verificar lista", 
            command = self.verifica_lista
        ).pack(side = LEFT, padx = 10)
        ttk.Button(
            opcoes, text = "Limpar lista", 
            command = self.limpar_entradas
        ).pack(side = LEFT)

        self.place_config()

    def telegram_container(self, local):
        def get_chat():
            import amanobot
            telegram = amanobot.Bot(self.token_field.get())
            self.chat_field.delete(0, END)
            try:
                self.chat_field.insert(0, 
                telegram.getUpdates()[1]["message"]["chat"]["id"])
            except: pass
        container =  LabelFrame(
            local, text = "Telegram",
            bg = BACKCOLOR, fg = FORECOLOR)
        token_container = ttk.Label(container)
        chat_container = ttk.Label(container)
        container.pack(side = RIGHT, fill = Y)
        token_container.pack()
        chat_container.pack()

        ttk.Label(token_container, 
            text = "Token do Telegram").pack()
        self.token_field = ttk.Entry(token_container, 
            textvariable = self.gerais["token"], width = 30)
        self.token_field.pack()

        ttk.Label(chat_container, 
            text = "Id do chat/usuário").pack()
        self.chat_field = ttk.Entry(chat_container, 
            textvariable = self.gerais["chat_id"])
        self.chat_field.pack()
        ttk.Button(container, text = "Capturar ID", 
            command = get_chat).pack(pady = 5)
        ttk.Label(container, text = """
Enviador de mensagens para o telegram, 
receba as mensagens do bot diretamente no
telegram, primeiramente criando um bot de
telegram pelo @BotFather, e preenchendo o
campo de Token (que será dado na criação),
e o campo de ID é o seu ID do telegram que
irá receber as mensagens.

Para capturar o seu ID do telegram e assim
receber as mensagens direto no telegram, 
basta preencher o token do bot criado no 
@BotFather, falar com ele e clicar no botão.

Se você já tem, não esqueça de falar com o 
bot no telegram antes de iniciar o bot.
        """).pack()

    def place_config(self):
        def widget_trade(local):
            local_operacao = LabelFrame(local, text = "Operação", 
                bg = BACKCOLOR, fg = FORECOLOR)
            output = Listbox(local_operacao, width = 70, height = 30)
            scroll = ttk.Scrollbar(
                local_operacao, command = output.yview)
            output.config(yscrollcommand = scroll.set, justify = CENTER)
            
            local_operacao.pack(
                side = LEFT, padx = 10, fill = BOTH, expand = True)
            output.pack(side = LEFT, fill = BOTH, expand = True)
            scroll.pack(side = RIGHT, fill = Y)

            return output

        def widget_resultado(local, tipo):
            local_resultados = ttk.Label(local)
            local_resultados.pack(
                side = RIGHT, padx = 10, expand = True, fill = BOTH)

            if tipo != "Taxas":
                tabela = self.forma_tabela(local_resultados, [
                    ("data", "Data", 100),
                    ("hora", "Hora", 70),
                    ("moeda", "Moeda", 120),
                    ("ordem", "Ordem", 80),
                    ("timeframe", "Time", 60),
                    ("resultado", "Resultado", 80)
                ])
            else:
                tabela = self.forma_tabela(local_resultados, [
                    ("moeda", "Moeda", 100),
                    ("taxa", "Taxa", 60),
                    ("resultado", "Resultado", 60)
                ])

            return tabela
        
        self.gerais.update({
            "email": self.entradas["E-mail"],
            "senha": self.entradas["Senha"],
            "lista_entradas": self.lista_entradas
        })
        self.configs = []
        labels = [("Lista", Sinais), 
            ("Taxas", Taxas), ("MT4", MetaTrader), 
            ("Estrategias", Estrategia)] 
        
        novo_local = ttk.Label(self.abas)
        self.abas.add(novo_local, text = f"Gerenciamento")
        Gerenciamento(novo_local, self.gerais, BACKCOLOR, FORECOLOR)

        for i in range(len(labels)):
            novo_local = ttk.Label(self.abas)
            self.abas.add(novo_local, text = f"Operação {labels[i][0]}")
            cima = ttk.Label(novo_local)
            baixo = ttk.Label(novo_local)
            cima.pack(fill = BOTH, expand = True)
            baixo.pack()

            output = widget_trade(cima)
            resultado = widget_resultado(cima, labels[i][0])

            operacao_btn = ttk.Button(baixo if 
                labels[i][1].tipo_opcao == "METATRADER" 
                else self.baixo, text = f"Operar com {labels[i][0]}")
            operacao_btn.grid(row = 0, column = i, padx = 10)
            if not self.pago and self.pago != None:
                operacao_btn["state"] = "disabled"
            
            config = labels[i][1](
                self.abas, self.gerais, self.pago, output, resultado, 
                operacao_btn, BACKCOLOR, FORECOLOR)
            self.configs.append(config)

            stop_btn = ttk.Button(baixo if 
                labels[i][1].tipo_opcao == "METATRADER" 
                else self.baixo, text = f"Parar {labels[i][0]}", 
                command = config.parar_operacao)
            stop_btn.grid(column = i + len(labels), 
                row = 0, padx = 10)

            self.abas.add(config, text = f"Config de {labels[i][0]}")
        
        # Catalogador
        novo_local = ttk.Label(self.abas)
        self.abas.add(novo_local, text = "Catalogação")
        cima = ttk.Label(novo_local)
        cima.pack(fill = BOTH, expand = True)

        output = widget_trade(cima)
        operacao_btn = ttk.Button(
            cima, text = f"Iniciar catalogação")
        operacao_btn.pack(side = BOTTOM, pady = 20)
        
        if not self.pago:
            operacao_btn["state"] = "disabled"

        config = Catalogador(cima, self.gerais, self.pago, output,
            operacao_btn, BACKCOLOR, FORECOLOR)
        del self.gerais['tipo_conta']

    def forma_tabela(self, local, formacao):
        tabela = ttk.Treeview(local, show = 'headings',
            columns = [x[0] for x in formacao])

        for coluna in formacao:
            tabela.column(coluna[0], width = coluna[2], anchor = N)    
            tabela.heading(coluna[0], text = coluna[1])

        vsb = ttk.Scrollbar(
            local, orient="vertical", command=tabela.yview)
        vsb.pack(side=RIGHT, fill=Y)
        
        tabela.configure(yscrollcommand=vsb.set)
        tabela.pack(side=LEFT, expand = True, fill = BOTH)

        return tabela

    def carregar_noticias(self, local):
        local_noticias = ttk.Label(local)
        local_noticias.pack(fill = BOTH, expand = True, padx = 10, pady = 10)

        tabela = self.forma_tabela(local_noticias, [
            ("hora", "Hora", 40),
            ("moeda", "Moeda", 50),
            ("import", "Import.", 65),
            ("event", "Evento", 170)
        ])
        
        noticias = extrair_noticias()
        noticias.reverse()

        for news in noticias:
            news['horario'] = news['horario'].strftime("%H:%M")
            news['impacto'] = '⭐' * int(news['impacto'])
            tabela.insert("", 0, text="", values = tuple(news.values()))

    def verifica_lista(self):
        entradas = self.lista_entradas.get(1.0, END).split("\n")
        comandos = abrir_arquivo(entradas, False)
        if comandos == []:
            comandos, obj = abrir_arquivo(entradas, True), self.configs[1]
            self.abas.select(3)
        else: 
            obj = self.configs[0]
            self.abas.select(1)
        
        carregar_tabela(obj, comandos)

    def limpar_entradas(self):
        self.lista_entradas.delete(1.0, END)

    def adicionar_entradas(self, local):
        try:    
            with open(local) as file:
                texto = "".join(file.readlines())
                self.lista_entradas.insert(END, texto)
        except:
            pass

    def mudar_entrada(self):
        '''
        Método que seleciona o Entradas
        '''
        self.lista_entradas.delete(1.0, END)
        caminho = askopenfilename()
        self.adicionar_entradas(caminho)

def devolve_restante(tempo_restante):
    if  tempo_restante < 0:
        mensagem = "Compre uma nova licença."
        tipo = "gratuito"
    else:
        horas_minutos = timedelta(seconds = tempo_restante)
        duracao = str(horas_minutos)[:-7].replace('days', 'dias')
        if "dias" not in duracao:
            duracao += "h"
        mensagem = f"Sua licença dura {duracao}"
        tipo = "pago"
    return mensagem, tipo

def procurar_licenca(path = "."):
    f = Fernet(b'CHAVE_REMOVIDA')
    try:
        files = listdir(path)
        indice = list(map(lambda x:".key" in x, files)).index(True)
        caminho = f"{path}/{files[indice]}"
        with open(caminho, "rb") as file:
            message = f.decrypt(file.readline())
            message = message.decode()
            email, data, horario = message.split("|")
            dia, mes, ano = list(map(int, data.split("/")))
            hora, minuto = list(map(int, horario.split(":")))
    except:
        email = ""
        caminho = f"{path}/license.key"
        dia, mes, ano = 22, 1, 2021
        hora, minuto = 0, 0
        try:
            with open(caminho, "rb") as file:
                message = f.decrypt(file.readline()).decode()
                dia, mes, ano = list(map(int, message.split("/")))
        except Exception as e: 
            caminho = ""
            print(e)

    data_final = datetime(ano, mes, dia, hora, minuto)
    tempo_restante = datetime.timestamp(data_final
        ) - datetime.timestamp(datetime.now())

    mensagem, tipo = devolve_restante(tempo_restante)
    return mensagem, email, tipo, caminho