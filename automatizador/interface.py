try:
    from cryptography.fernet import Fernet
except:
    print("instalando dependências...")
    from os import system
    system("pip install cryptography")
    from cryptography.fernet import Fernet
from os import listdir, system
from datetime import datetime, timedelta

import configparser, threading, sys, json
from tkinter import *
from tkinter import ttk
from tkinter.filedialog import askopenfilename

from bot import abrir_arquivo
from utils.investing import extrair_noticias
from settings import Taxa, Sinais, carregar_tabela

with open("config/data.dll", encoding = "utf-8") as infos:
    chave = Fernet(b'CHAVE_REMOVIDA')
    arquivo = chave.decrypt("".join(infos.readlines()).encode())
    informacoes = json.loads(arquivo.decode('utf-8'))

BOT_NAME = informacoes["nome_bot"] 
TITLE = informacoes["titulo"]
BACKCOLOR = informacoes["cor_fundo"]
FORECOLOR = informacoes["cor_texto"]

DEFAULTFILE = "./config/config.ini"

class Config(Frame):
    '''
    Objeto para facilitar a configuração
    '''
    def __init__(self, janela, email, tipo, mensagem):
        super().__init__(janela, bg = BACKCOLOR)
        
        self.pago = tipo == "pago"

        self.abas = ttk.Notebook(self)
        self.abas.pack()

        self.conta = ttk.Label(self.abas)
        self.conta.pack(side = TOP)

        self.operacao = ttk.Label(self.abas)
        self.operacao.pack(side = TOP)
        
        self.resultados = ttk.Label(self.abas)
        self.resultados.pack(side = TOP)
        
        self.abas.add(self.conta, text = "Conta")
        self.abas.add(self.operacao, text = "Operação")
        self.abas.add(self.resultados, text = "Resultados")
        
        self.baixo = ttk.Label(self)
        self.baixo.pack(side = BOTTOM)

        self.janela = janela
        self.pack(fill=X, padx=5, pady=5)
        
        estilo = ttk.Style()
        estilo.configure(
            "TLabel",       background = BACKCOLOR,
                foreground = FORECOLOR)
        estilo.configure(
            "TRadiobutton", background = BACKCOLOR,
                foreground = FORECOLOR)
        estilo.configure(
            "TCheckbutton", background = BACKCOLOR,
                foreground = FORECOLOR)
        estilo.configure(
            "TScale",       background = BACKCOLOR,
                foreground = FORECOLOR)
        estilo.configure(
            "Tbutton",      background = BACKCOLOR,
                foreground = FORECOLOR)
        estilo.configure(
            'TLabelframe',  background = 'SystemWindow')

        self.widgets_login(email, mensagem)
        self.widgets_trade()
        self.place_config()
        threading.Thread(
            target = self.carregar_noticias).start()

    def place_config(self):
        
        results = self.widgets_resultado()

        btntradelista = ttk.Button(
            self.baixo, text = "Operar com lista")
        btntradelista.grid(row = 0, column = 0, padx = 10)
        btnstoplista = ttk.Button(
            self.baixo, text = "Parar lista")
        btnstoplista.grid(row = 0, column = 1, padx = 10)
        btntradetaxa = ttk.Button(
            self.baixo, text = "Operar com taxa")
        btntradetaxa.grid(row = 0, column = 2, padx = 10)
        btnstoptaxa = ttk.Button(
            self.baixo, text = "Parar taxas")
        btnstoptaxa.grid(row = 0, column = 3, padx = 10)

        self.gerais = {
            "email": self.entradas["E-mail"],
            "senha": self.entradas["Senha"],
            "lista_entradas": self.lista_entradas
        }

        self.lista_config = Sinais(
            self.abas, self.gerais, tipo, self.output[0], 
            results[0], btntradelista, BACKCOLOR, FORECOLOR)

        self.taxa_config = Taxa(
            self.abas, self.gerais, tipo, self.output[1], 
            results[1], btntradetaxa)

        btntradelista['command'] = self.lista_config.operar
        btnstoplista['command'] = self.lista_config.parar_operacao
        btntradetaxa['command'] = self.taxa_config.operar
        btnstoptaxa['command'] = self.taxa_config.parar_operacao

        self.abas.add(self.lista_config, 
            text = "Configurações de lista")
        self.abas.add(self.taxa_config, 
            text = "Configurações de taxa")

    def carregar_gerais(self):
        arquivo = configparser.RawConfigParser()
        arquivo.read(DEFAULTFILE)
    
        config = {
            "email": arquivo.get("CONTA", "email"),
            "senha": arquivo.get("CONTA", "senha"),
            "tipo_conta": arquivo.get("CONTA", "tipo").lower()}
        
        return config

    def widgets_trade(self):
        
        outputs = []
        for i in range(2):
            local_operacao = LabelFrame(
                self.operacao, text = "Lista" if i == 0 else "Taxa",
                bg = BACKCOLOR, fg = FORECOLOR)
            output = Listbox(local_operacao, width = 55, height = 30)
            scroll = ttk.Scrollbar(
                local_operacao, command = output.yview)
            output.config(yscrollcommand = scroll.set, justify = CENTER)
            
            local_operacao.pack(
                side = LEFT if i == 0 else RIGHT, 
                padx = 20, fill = Y, expand = True)
            output.pack(side = LEFT, fill = Y, expand = True)
            scroll.pack(side = RIGHT, fill = Y, expand = True)

            outputs.append(output)

        self.output = outputs

    def widgets_resultado(self):
        lista_resultados = []
        for x in range(2):
            local_resultados = ttk.Label(self.resultados)
            local_resultados.pack(side = LEFT, padx = 30, expand = True, fill = Y)

            if x == 0:
                tabela = self.forma_tabela(local_resultados, [
                    ("data", "Data", 80),
                    ("hora", "Hora", 50),
                    ("moeda", "Moeda", 80),
                    ("ordem", "Ordem", 60),
                    ("timeframe", "Time", 40),
                    ("resultado", "Result", 45)
                ])
            else:
                tabela = self.forma_tabela(local_resultados, [
                    ("moeda", "Moeda", 80),
                    ("taxa", "Taxa", 50),
                    ("resultado", "Result", 45)
                ])

            lista_resultados.append(tabela)
        return lista_resultados

    def widgets_login(self, email, mensagem):
        '''
        Mostra os widgets de email/senha
        '''
        config = self.carregar_gerais()

        lado_esquerdo = ttk.Label(self.conta)
        lado_direito = ttk.Label(self.conta)

        lado_esquerdo.pack(side = LEFT, padx = 30)
        lado_direito.pack(side = RIGHT, padx = 20)

        # Lado esquerdo
        imagem = PhotoImage(file = "./assets/fundo.png")
        imagem = imagem.zoom(2).subsample(5)
        panel = ttk.Label(lado_esquerdo, image = imagem)
        panel.image = imagem
        panel.pack(pady = 10)
        ttk.Label(
            lado_esquerdo, text = BOT_NAME, 
            font = ("Courier", 24)
        ).pack(pady = 5)
        
        ttk.Label(lado_esquerdo, text = mensagem).pack(pady = 5)
        top = ttk.Label(lado_esquerdo)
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
            self.entradas['E-mail'].insert(END, config['email'])
        self.entradas['E-mail'].pack(side = LEFT, padx = 10)

        bottom = ttk.Label(lado_esquerdo)
        bottom.pack(pady = 10)
        ttk.Label(bottom, text = "Senha:").pack(
            side = LEFT, padx = 10)
        self.entradas['Senha'] = ttk.Entry(
            bottom, show = "*", width = 30, font = ("Arial", 12)
        )
        self.entradas['Senha'].insert(END, config['senha'])
        self.entradas['Senha'].pack(side = LEFT, padx = 20)

        self.lado_esquerdo = lado_esquerdo

        # Lado direito
        entradas_frame = LabelFrame(
            lado_direito, text = "Entradas",
            bg = BACKCOLOR, fg = FORECOLOR)
        entradas_frame.pack()
        
        ttk.Label(
            entradas_frame, 
            text = "01/01/2000 EURUSD 13:00 PUT M1   |   Taxa: EURUSD 1.12345"
        ).pack()

        self.lista_entradas = Text(
            entradas_frame, width = 45, height = 33)
        self.lista_entradas.pack(expand = True, fill = 'both')

        opcoes = ttk.Label(lado_direito)
        opcoes.pack()

        ttk.Button(
            opcoes, text = "Importar arquivo", 
            command = self.mudar_entrada
        ).pack(side = LEFT)
        ttk.Button(
            opcoes, text = "Verificar lista", 
            command = self.verifica_lista
        ).pack(side = LEFT)
        ttk.Button(
            opcoes, text = "Limpar lista", 
            command = self.limpar_entradas
        ).pack(side = LEFT)

    def forma_tabela(self, local, formacao):
        tabela = ttk.Treeview(local, show = 'headings',
            columns = [x[0] for x in formacao])

        for coluna in formacao:
            tabela.column(coluna[0], width = coluna[2])    
            tabela.heading(coluna[0], text = coluna[1])

        vsb = ttk.Scrollbar(
            local, orient="vertical", command=tabela.yview)
        vsb.pack(side='right', fill='y')
        
        tabela.configure(yscrollcommand=vsb.set)
        tabela.pack(side='left', expand = True, fill = 'both')

        return tabela

    def carregar_noticias(self):
        local_noticias = ttk.Label(self.lado_esquerdo)
        local_noticias.pack(fill = X)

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
            comandos = abrir_arquivo(entradas, True)
            obj = self.taxa_config
        else:
            obj = self.lista_config
        
        self.abas.select(2)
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
        dia, mes, ano, hora, minuto = 30, 10, 2020, 0, 0
    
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
    
    try:
        janela.iconbitmap("assets/icone.ico")
    except:
        pass

    janela.title(TITLE)
    janela.protocol("WM_DELETE_WINDOW", sys.exit)
    janela.geometry("+500+150")
    janela['bg'] = BACKCOLOR

    app = Config(janela, email, tipo, mensagem)
    app.mainloop()
