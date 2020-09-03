from tkinter import *
from cryptography.fernet import Fernet
from tkinter.filedialog import askopenfilename
from tkinter import messagebox
from os import system, remove

class Gerador(Frame):
    def __init__(self, janela):
        super().__init__(janela)
        self.janela = janela
        self.pack(fill = X, padx = 5, pady = 5)
        self.widgets()

    def widgets(self):
        '''
        Instancia todos os widgets e suas respectivas variáveis
        '''
        self.titulos = {
            "email": StringVar(),
            "dia": IntVar(value = 1), 
            "mês": IntVar(value = 1),
            "ano": IntVar(value = 2020),
            "hora": IntVar(value = 0), 
            "minuto": IntVar(value = 0)
        }
        for indice, nome in enumerate(self.titulos):
            Label(self, text = nome).grid(row = indice)
            Entry(self, textvariable = self.titulos[nome]).grid(row = indice, column = 1)
        Button(self, text = "Gerar licença", command = self.gerar).grid(row = 10, columnspan = 2)

    def gerar(self):
        '''
        Pega o valor dos widgets e passa para o criar_licenca
        '''
        email = self.titulos['email'].get()
        dia = str(self.titulos['dia'].get())
        mes = str(self.titulos['mês'].get())
        ano = self.titulos['ano'].get()
        hora = self.titulos['hora'].get()
        minuto = self.titulos['minuto'].get()
        self.criar_licenca(email, dia, mes, ano, hora, minuto)

    def criar_licenca(self, email, dia, mes, ano, hora, minuto): 
        '''
        Criptografa uma mensagem com todos os dados (email e data)
        E escreve em um arquivo.
        '''
        f = Fernet(b'CHAVE_REMOVIDA')
        with open(email + ".key", "wb") as file:
            message = f"{email}|{dia}/{mes}/{ano}|{hora}:{minuto}"
            result = f.encrypt(message.encode())
            file.write(result)
        messagebox.showinfo("Informação", "Arquivo gerado.")

if __name__ == "__main__":
    janela = Tk()
    janela.geometry("+500+150")
    program = Gerador(janela)
    program.mainloop()