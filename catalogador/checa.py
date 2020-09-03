from IQ import IQ_API
from datetime import datetime
import re, time

def pegar_comando(texto):
    '''
    Recebe um texto e devolve:
    {
        "data": [dia, mes, ano],
        "hora": [hora, minuto]
        "par": par,
        "ordem": ordem
    }
    No qual o conteúdo das listas são inteiros
    '''
    try:
        data = re.search(r'\d{2}\W\d{2}\W\d{4}', texto)
        if data:
            data = [int(x) for x in re.split(r"\W", data[0])]
        else:
            hoje = datetime.datetime.now()
            data = [hoje.day, hoje.month, hoje.year]
        hora = re.search(r'\d{2}:\d{2}', texto)[0]
        hora = [int(x) for x in re.split(r'\W', hora)]
        par = re.search(r'[A-Za-z]{6}', texto.replace("/", ""))[0]
        ordem = re.search(r'CALL|PUT|call|put', texto)[0].lower()
    except:
        return None

    comando = {
        "data": data,
        "hora": hora,
        "par": par,
        "ordem": ordem
    }

    return comando

def abrir_arquivo(nome):
    '''
    Abre o arquivo entradas.txt.
    Usa a função pegar_comando em cada comando
    E devolve uma lista de cada um deles
    '''
    nome = re.sub(r'.txt', "", nome)
    try:
        with open(nome + ".txt") as file:
            entradas = file.readlines()
    except:
        with open("config/" + nome + ".txt") as file:
            entradas = file.readlines()
    comandos = []
    for entrada in entradas:
        if entrada not in ['', '\n']:
            comando = pegar_comando(entrada)
            if comando != None:
                comandos.append(comando)
    return comandos


class IQ_BOT(IQ_API): # Checar se é OTC
    def __init__(self, email, senha):
        super().__init__(email, senha)
        self.mudar_treino()
        self.agendamento = self.API.get_all_init_v2()
        self.identificadores = self.API.get_all_ACTIVES_OPCODE()

    def ver_resultado(self, entrada, timeframe):
        data = entrada['data']
        hora = entrada['hora']
        paridade = entrada['par']
        direcao = entrada['ordem'].lower()

        timestamp = datetime(
            data[2], data[1], data[0], hora[0], hora[1]
        ).timestamp()
        
        print(paridade, ":".join(map(
            lambda x: "0" + str(x) if len(str(x)) == 1 else str(x), hora)),
            end = " ")
        
        if not self.ver_condicao(paridade, timestamp):
            return "🔐"

        resultado = self.pegar_cores(
            paridade, timestamp + ((timeframe * 60) * 2), timeframe)

        gales = 0
        win = False
        while gales < 3 and not win:
            win = resultado[gales] == 1 if direcao == "call" else resultado[gales] == -1
            if not win:
                gales += 1
        
        if gales == 3:
            return ("❌")
        elif gales > 0:
            return (f"{gales}G" + "✅")
        else:
            return ("✅")

    def mandar_resultado(self, paridade):
        timeframe = 300
        direcao = "acima"
        print(datetime.now())
        time.sleep(timeframe * 3)

        print(datetime.now())
        velas = self.API.get_candles(paridade, timeframe, 3, time.time())
        for vela in velas:
            print(datetime.fromtimestamp(vela['at']/1000000000))
        velas = [
            1 if x['close'] - x['open'] > 0 else 
            0 if x['close'] - x['open'] == 0 else 
            -1 for x in velas
        ]
        print(velas)

        win = False
        gales = 0
        while gales < 2 and not win:
            win = velas[gales] == 1 if direcao == "acima" else velas[gales] == -1
            if not win:
                gales += 1
        
        resposta = f"""
        📊 Par: {paridade}
        {'⬆' if direcao.lower() == "acima" else '⬇'} Direção: {direcao}
        ⏰ Tempo: {timeframe // 60}
        Resultado: {(gales * 'G') + '✅' if win else '❌'}
        """

        print(resposta)

    def pegar_cores(self, paridade, timestamp, timeframe):
        velas = self.pegar_velas(paridade, timeframe * 60, 3, timestamp)
        # for vela in velas:
        #     print(datetime.fromtimestamp(vela['at']/1000000000))
        return [
            1 if x['close'] - x['open'] > 0 else 
            0 if x['close'] - x['open'] == 0 else 
            -1 for x in velas
        ] 
        
    def ver_condicao(self, paridade, horario, tipo = "turbo"):
        '''
        Verifica se a paridade está aberta naquele determinado horário
        param:
            paridade = EURUSD..
            horario = timestamp
            tipo = binary ou turbo (M1)
        '''
        ID = self.identificadores[paridade]
        try:
            agenda = self.agendamento[tipo]['actives'][str(ID)]['schedule']
        except:
            return True
        for abertura, fechamento in agenda:
            if abertura > horario:
                return False
            elif abertura <= horario:
                if fechamento > horario:
                    return True

a = IQ_BOT("email@exemplo.com", "SENHA_REMOVIDA")
# horario = datetime(2020, 8, 5, 0, 0).timestamp()
# entrada = {
#     "data": [5, 8, 2020],
#     "hora": [0, 0],
#     "ordem": "put",
#     "par": "EURUSD"
# }

# for i in range(10):
#     data = datetime.fromtimestamp(horario)
#     entrada['hora'] = [data.hour, data.minute]
#     horario += 300
#     a.ver_resultado(entrada, 5)

entradas = abrir_arquivo("entradas")
for entrada in entradas:
    print(a.ver_resultado(entrada, 15))

