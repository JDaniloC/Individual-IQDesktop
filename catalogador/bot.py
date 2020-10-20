from IQ import IQ_API
import getpass, time, sys
from datetime import datetime
from pprint import pprint
from tkinter import END

def conectar(email, senha):
    try:
        return IQ_BOT({
            'email': email,
            "senha": senha,
            "tipo_conta": True,
            "output": None})
    except Exception as e:
        print(e)
        return False


class IQ_BOT(IQ_API):
    def __init__(self, config):
        super().__init__(config['email'], config['senha'])
        # self.perfil()

        self.config = config,
        self.output = None
        self.ganho_total, self.perda_total = 0, 0

    def operar(self):
        '''
        Método que captura os traders e copia suas entradas
        '''
        if self.config['tipo_conta']:
            self.mudar_treino()
        else:
            self.mudar_real()

        self.mostra_mensagem(f'''
-----------------------------------
      ANALISANDO...
-----------------------------------
        ''')
        valor_original = self.config['valor_entrada']
        valor_entrada, soros = valor_original, self.config['soros']
        nivel_atual, perda_atual = 0, 0
        fazendo_sorosgale = False

        paridade = self.config["paridade"]
        observar = self.config['observar']
        efetuar = self.config['efetuar']
        seguir = self.config['seguir']
    

        self.mostra_mensagem(f"""
    Milhão/MHI: {self.config['milhao']}
    Pela maioria: {self.config['maioria']}
    Entre {self.config['milhao_comeco']}º vela até a {self.config['milhao_final']}º vela
    
    Quadrante atual: {self.config['quadrante']}
    Observando a {observar}º vela
    
    Entrando na {efetuar}º vela
    Operando a favor: {seguir}
        """.replace("True", "Sim").replace("False", "Não"))

        while True:
            esperar = self.esperar_quadrante(5, 3)
            self.mostra_mensagem(f"""
-----------------------------------
    Esperando até às {esperar.strftime('%H:%M')}
            """)
            time.sleep(esperar.timestamp() - time.time())

            if not self.config['milhao']:
                if self.config['quadrante']:
                    esperar = self.esperar_quadrante(observar, 3)
                    self.mostra_mensagem(f"Capturando a {observar}° vela às {esperar.strftime('%H:%M')}")

                    esperar = esperar.timestamp() - time.time()
                    time.sleep(esperar if esperar > 0 else 0)
                
                    vela = self.pegar_cores(paridade, 2)[0]
                else:
                    self.mostra_mensagem(f"Capturando a {observar}°vela")

                    vela = self.pegar_cores(paridade, 7 - observar)[0]
            else:
                velas = self.pegar_cores(paridade, 6)
                conjunto = velas[self.config['milhao_comeco'] - 1: self.config['milhao_final']]

                print(velas)

                if self.config['maioria']: vela = max(
                        conjunto.count(1), conjunto.count(-1))
                else: vela = min(
                        conjunto.count(1), conjunto.count(-1))
                vela = 1 if vela == conjunto.count(1) else -1

            direcao = "CALL" if (
                (vela > 0  and seguir) or (not seguir and vela < 0)) else "PUT"
            self.mostra_mensagem(f"Direção: {direcao}")

            esperar = self.esperar_quadrante(efetuar)
            self.mostra_mensagem(f"Esperando a {efetuar}° vela às {esperar.strftime('%H:%M')}")

            esperar = esperar.timestamp() - time.time() - 61
            time.sleep(esperar if esperar > 0 else 0)
            self.mostra_mensagem(
                f"Entrou {paridade} {self.config['tipo_par']} {direcao.upper()} R${valor_entrada}")
            resultado, lucro = self.ordem(
                paridade, direcao, valor = valor_entrada, 
                tipo = self.config['tipo_par'])

            if lucro > 0:
                self.ganho_total += lucro
                if self.ganho_total >= self.config['stopwin']:
                    self.mostra_mensagem(self.mostra_resultados())
                    sys.exit(0)
                
                if fazendo_sorosgale or (soros and 
                    nivel_atual < self.config['max_soros']):
                    self.mostra_mensagem(f"{f'[{nivel_atual + 1} SOROS]'}\n{f'R$ {round(valor_entrada, 2)} -> R$ {round(valor_entrada + lucro, 2)}'}")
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
                    self.mostra_mensagem(self.mostra_resultados())
                    sys.exit(0)
                anterior = valor_entrada

                if soros and nivel_atual > 0:
                    nivel_atual = 0
                    if self.config['gale'] == "sorosgale":
                        self.mostra_mensagem(
                        f"[SOROS] {valor_original} <- {valor_entrada}")
                        valor_entrada = valor_original
                
                for i in range(self.config['max_gale']
                    if self.config['gale'] == "martingale" else 1):
                        
                    if self.config['gale'] == "martingale":
                        valor_entrada *= 2
                    elif self.config['gale'] == "sorosgale":
                        valor_entrada = perda_atual / 2
                        fazendo_sorosgale = True
                        if valor_entrada < 1:
                            valor_entrada = 1
                    
                    if self.config['gale'] in [
                        "martingale", "sorosgale"]:
                        self.mostra_mensagem(f"[{i + 1} {'MARTINGALE' if self.config['gale'] == 'martingale' else 'SOROSGALE'}]")
                        self.mostra_mensagem(f"R$ {round(anterior, 2)} -> R$ {round(valor_entrada, 2)}")
                        anterior = valor_entrada

                    if self.config['gale'] == "martingale":
                        resultado, lucro = self.ordem(
                            paridade, direcao, valor = valor_entrada,
                            tipo = self.config['tipo_par'])
                        if (resultado != "loose" or 
                            i == self.config['max_gale'] - 1):
                            if resultado == "win":
                                self.ganho_total += abs(lucro)
                                self.perda_total -= abs(lucro)
                            elif i == self.config['max_gale'] - 1:
                                self.ganho_total -= abs(lucro)
                                self.perda_total += abs(lucro)
                                if self.perda_total >= self.config['stoploss']:
                                    self.mostra_mensagem(self.mostra_resultados())
                                    sys.exit(0)
                            valor_entrada = valor_original
                            break
                        else:
                            self.ganho_total -= abs(lucro)
                            self.perda_total += abs(lucro)
                            if self.perda_total >= self.config['stoploss']:
                                self.mostra_mensagem(self.mostra_resultados())
                                sys.exit(0)
            self.mostra_mensagem(self.mostra_resultados())
                
    def mostra_resultados(self):
        return f"""
    Ganho total: R$ {round(self.ganho_total, 2)} de R$ {self.config['stopwin']}
    Perda total:  R$ {round(self.perda_total, 2)} de R$ {self.config['stoploss']}
    """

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
        for vela in velas:
            direcao = vela['close'] - vela['open']
            infos = {
                "at": datetime.fromtimestamp(vela["at"] / 1000000000),
                "from": datetime.fromtimestamp(vela["from"]).strftime("%H:%M"),
                "to": datetime.fromtimestamp(vela["to"]).strftime("%H:%M"),
                "dir": "CALL" if direcao > 0 else "PUT" if direcao < 0 else "DOJI"
            }
            pprint(infos)
        return [
            1 if x['close'] - x['open'] > 0 else 
            0 if x['close'] - x['open'] == 0 else 
            -1 for x in velas
        ] 