from IQ import IQ_API
import getpass, time, sys
from datetime import datetime
from pprint import pprint

class IQ_BOT(IQ_API):
    def __init__(self, config, output = None):
        super().__init__(config['email'], config['senha'])
        
        if config['tipo_conta']:
            self.mudar_treino()
        else:
            self.mudar_real()
        print("_" * 55)
        # self.perfil()

        self.output = output
        self.config = config
        self.ganho_total, self.perda_total = 0, 0

    def operar(self):
        '''
        Método que captura os traders e copia suas entradas
        '''
        self.mostra_mensagem('''
        -----------------------------------
                    ANALISANDO...
        -----------------------------------
        ''')
        valor_original = self.config['valor_entrada']
        martingale = self.config['gale'] != "soros"
        valor_entrada, soros = valor_original, self.config['soros']
        nivel_atual, perda_atual = 0, 0
        fazendo_sorosgale = False

        paridade = self.config["paridade"]
        observar = self.config['observar'] - 1
        efetuar = self.config['efetuar'] - 1
        seguir = self.config['seguir']

        while True:
            esperar = self.esperar_quadrante(5, 3)
            print(f"""
        -----------------------------------
               Esperando até às {esperar.strftime('%H:%M')}""")
            time.sleep(esperar.timestamp() - time.time())

            esperar = self.esperar_quadrante(observar + 1, 2)
            print(f"Capturando a {observar + 1}° vela às {esperar.strftime('%H:%M')}".center(52))

            esperar = esperar.timestamp() - time.time()
            time.sleep(esperar if esperar > 0 else 0)
            
            vela = self.pegar_cores(paridade, 2)[0]
            direcao = "CALL" if (
                (vela > 0  and seguir) or (not seguir and vela < 0)) else "PUT"
            print(f"Direção: {direcao}".center(51))

            esperar = self.esperar_quadrante(efetuar + 1)
            print(f"Esperando a {efetuar + 1}° vela às {esperar.strftime('%H:%M')}".center(51))

            esperar = esperar.timestamp() - time.time() - 61
            time.sleep(esperar if esperar > 0 else 0)
            resultado, lucro = self.ordem(
                paridade, direcao, valor = valor_entrada)

            if lucro > 0:
                self.ganho_total += lucro
                if self.ganho_total >= self.config['stopwin']:
                    input(self.mostra_resultados())
                    sys.exit(0)
                
                if fazendo_sorosgale or (
                    soros and nivel_atual < self.config['niveis']):
                    print(f"{f'[{nivel_atual + 1} SOROS]'.center(50)}\n{f'R$ {round(valor_entrada, 2)} -> R$ {round(valor_entrada + lucro, 2)}'.center(52)}")
                    valor_entrada += lucro
                    if not fazendo_sorosgale: nivel_atual += 1
                    else: fazendo_sorosgale = False
                else:
                    valor_entrada = valor_original
                    nivel_atual = 0
                perda_atual -= lucro
                if perda_atual < 0:
                    perda_atual = 0
            
            if lucro < 0:
                self.ganho_total -= abs(lucro)
                self.perda_total += abs(lucro)
                perda_atual += abs(lucro)
                if self.perda_total >= self.config['stoploss']:
                    input(self.mostra_resultados())
                    sys.exit(0)
                anterior = valor_entrada

                if soros and nivel_atual > 0:
                    nivel_atual = 0
                    if not martingale:
                        print(
                        f"[SOROS] {valor_original} <- {valor_entrada}".center(52))
                        valor_entrada = valor_original
                
                for i in range(self.config['niveis']
                    if martingale else 1):
                        
                    if martingale:
                        valor_entrada *= 2
                    else:
                        valor_entrada = perda_atual / 2
                        fazendo_sorosgale = True
                        if valor_entrada < 1:
                            valor_entrada = 1
                    print(f"[{i + 1} {'MARTINGALE' if martingale else 'SOROSGALE'}]".center(52)) 
                    print(f"R$ {round(anterior, 2)} -> R$ {round(valor_entrada, 2)}".center(52))
                    anterior = valor_entrada

                    if martingale:
                        resultado, lucro = self.ordem(
                            paridade, direcao, 
                            valor = valor_entrada)
                        if resultado != "loose" or i == self.config['niveis'] - 1:
                            valor_entrada = valor_original
                            break
                        else:
                            self.ganho_total -= abs(lucro)
                            self.perda_total += abs(lucro)
                            if self.perda_total >= self.config['stoploss']:
                                input(self.mostra_resultados())
                                sys.exit(0)
                
    def mostra_resultados(self):
        return f"""
    Ganho total: {round(self.ganho_total, 2)}|{self.config['stopwin']}
    Perda total: {round(self.perda_total, 2)}|{self.config['stoploss']}
    """.center(5)

    def esperar_quadrante(self, quadrante, delay = 0):
        esperar = time.time() + 300 - (
            datetime.now().minute % 5) * 60
        esperar = esperar - 60 * (5 - quadrante)
        return datetime.fromtimestamp(esperar).replace(second = delay)

    def mostra_mensagem(self, mensagem):
        '''
        Printa a mensagem e mostra ela em outro output
        '''
        print(mensagem)
        if self.output != None:
            for msg in mensagem.split("\n"):
                self.output.insert(END, msg)
            self.output.yview(END)

    def pegar_cores(self, paridade, quantidade):
        velas = self.pegar_velas(paridade, 60, quantidade)[:-1]
        return [
            1 if x['close'] - x['open'] > 0 else 
            0 if x['close'] - x['open'] == 0 else 
            -1 for x in velas
        ] 

def main():
    print("_" * 85) 
    config = {
        "email": input("Digite seu e-mail: "),
        "senha": SENHA_REMOVIDA"Digite sua senha: "),
        "tipo_conta": True,
        "paridade": input("Paridade: ").upper(),
        "valor_entrada": int(
            input("Valor de entrada: ").replace(",", ".")),
        "seguir": input("A favor (sim|nao)? ").lower() == "sim",
        "observar": int(input(
            "Qual vela do quadrante ir contra|favor (1-5): "
            ).strip()),
        "efetuar": int(
            input("Entrar em que vela (1-5)? ").strip()),
        "stopwin": int(
            input("Valor do stopwin: ").replace(",", ".")),
        "stoploss": int(
            input("Valor do stoploss: ").replace(",", ".")),
        "soros": input(
            "Ativar soros (sim|nao)? ").lower() == "sim",
        "gale": input(
            "Qual gerenciamento (soros|martin)? ").lower(),
        "niveis": int(input("Máximo de nívels: "))
    }
    return IQ_BOT(config)

a = main()
a.operar()