import sys, traceback
def escreve_erros(erro):
    with open("config/errors.log", "a") as file:
        traceback.print_tb(
            erro.__traceback__, file = file)
        traceback.print_tb(erro.__traceback__)

try:
    from src.bot import *

    janela = Tk()
    janela.protocol("WM_DELETE_WINDOW", sys.exit)
    
    try:
        janela.iconbitmap("assets/icone.ico")
    except:
        pass

    janela.title(TITLE)
    janela.protocol("WM_DELETE_WINDOW", sys.exit)
    janela.geometry("+500+100")
    janela['bg'] = BACKCOLOR

    app = Config(janela)
    app.mainloop()
except Exception as e:
    escreve_erros(e)