from IQ import IQ_API as API
import getpass

class Copy_trader(IQ_API):
    def __init__(self, config, output = None):
        super().__init__(config['email'], config['senha'])
        
        print("_" * 85)
        if config['tipo_conta']:
            API.mudar_treino()
        else:
            API.mudar_real()
        print("_" * 85)
        self.perfil()

        self.total = 0
        self.output = output
        self.config = config

    def operar(self):
        '''
        Método que captura os traders e copia suas entradas
        '''
        self.mostra_mensagem('_' * 50 + '''
        -----------------------------------
        Esperando os traders darem entradas...
        -----------------------------------
        ''')
        old = 0 # O antigo ID do usuário, para não pegar o mesmo
        valor_entrada = self.config['valor_entrada']
        vezes_gale = 0
        valor_perdido = 0
        fazendo_soros = False
    
    def mostra_mensagem(self, mensagem):
        '''
        Printa a mensagem e mostra ela em outro output
        '''
        print(mensagem)
        if self.output != None:
            for msg in mensagem.split("\n"):
                self.output.insert(END, msg)
            self.output.yview(END)

    def configuracoes(self):
        '''
        Carrega as informações importantes para a operação
        Desde a lista de traders ao que vai seguir, até payouts
        '''
        self.mostra_mensagem(f"{'_' * 50}\n\nPegando informação dos traders:")
        # Pega os traders e mostra os online
        if self.config['filtro_top_traders'] != 0:
            self.mostra_mensagem("     Operando com o ranking")
            self.seguir_ids = self.top_ranking(self.config['filtro_top_traders'])
        else:
            self.mostra_mensagem("     Operando com os ID's")
        
        self.mostra_mensagem('_' * 50 + "\nVerificando Traders ONLINE:\n")
        self.mostra_online(self.seguir_ids)

        # Procura todas as paridades abertas
        self.mostra_mensagem(f"\n{'_' * 50}\n\n[Tenha paciência] Procurando paridades abertas e seus respectivos payouts:\n")
        self.config["paridades"] = carregar_abertas()

        remover = []
        for paridades in self.config['paridades']:
            self.mostra_mensagem(
                f"[{paridade['modalidade'].upper()}] {paridade['par']}: {paridade['payout'] * 100}%")

            try:
                if self.config['tendencia']:
                    # Comea a capturar o humor dos traders (digital/binaria)
                    if not self.API.start_mood_stream(paridade['par']):
                        if not self.API.start_mood_stream(
                            paridade['par'], "binary-option"):
                            remover.append(paridade)
                # Começa a capturar as entradas dos traders
                API.subscribe_live_deal(
                    paridade['tipo'], paridade['par'], 
                    paridade['timeframe'], 15)
            except Exception as e:
                print(type(e), e)
                remover.append(paridade)
        for paridade in remover:
            self.mostra_mensagem(f"Removendo {paridade['par']}")
            self.config['paridades'].remove(paridade)

    def carregar_abertas(self):
        '''
        Devolve uma lista com todas as paridades abertas nesse formato:
        [
            {
                "modalidade": "binaria",
                "tipo": "live-deal-binary-option-placed",
                "par": "EURUSD",
                "timeframe": 5
            },
            {...}
        ]
        '''
        abertas = self.aberta_profit(self.config['timeframe'])
        modalidade = "turbo" if self.config['timeframe'] < 5 else "binary"
        if 5 > self.config['timeframe'] > 1:
            self.config['timeframe'] = 5
        time_digital = 'PT'+ str(self.config['timeframe']) +'M'

        binaria = [
            {"modalidade": "binaria", 
            "tipo": "live-deal-binary-option-placed", 
            "par": paridade, 
            "timeframe": modalidade,
            "payout": info[1]} for paridade, info 
            in abertas['binary'].items() if info[0]]

        digital = [
            {"modalidade": "digital",
            "tipo": 'live-deal-digital-option',
            "par": paridade,
            "timeframe": time_digital,
            "payout": info[1]} for paridade, info
            in abertas['digital'].items() if info[0]]

        return binaria + digital

    def mostra_online(self, traders):
        '''
        Mostra os traders online numa lista de ID's
        '''
        for identificador in traders:
            perfil = self.API.get_user_profile_client(identificador)
            nome = perfil['user_name']
            status = perfil['status']
            if status == "online":
                self.mostra_mensagem(f"{nome} está {status}")

def main():
    print("_" * 85) 
    config = {
        "email": input('Digite seu e-mail da Iq Option: '),
        "senha": SENHA_REMOVIDA
            prompt = 'Digite agora sua senha: ', stream = None),
        "tipo_conta": input(
            "Escolha o tipo de conta (demo/real): ").lower() == "demo",
        "seguir_ids": [],
        "filtro_top_traders": 100,
        "timeframe": 1,
        "tendencia": False,
        "valor_entrada": 10
    }
    Copy_trader(config)