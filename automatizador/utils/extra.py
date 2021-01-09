from datetime import datetime, timedelta
from cryptography.fernet import Fernet
import threading, json, time
from utils.IQ import IQ_API

SIGNALS = 'config/sinais.txt'

with open("config/data.dll", encoding = "utf-8") as infos:
    chave = Fernet(b'CHAVE_REMOVIDA')
    arquivo = chave.decrypt("".join(infos.readlines()).encode())
    INFO = json.loads(arquivo.decode('utf-8'))

class Extras(IQ_API): 

    def __init__(self, config, output = False):
        self.cadeado = threading.Lock()

        self.config = config
        self.output = output

        super().__init__(
            config['email'], config['senha'], self.mostrar_mensagem, INFO)
        self.mudar_treino()

    def mostrar_mensagem(self, mensagem):
        '''
        Mostra a mensagem no terminal e no listbox.
        '''
        print(mensagem)
        if self.output:
            with self.cadeado:
                for msg in mensagem.split("\n"):
                    self.output.insert("end", msg)
                self.output.yview("end")

    def catalogar(self):
        def cataloga(par, dias, timeframe):
            data = []
            datas_testadas = []
            time_ = time.time()
            sair = False
            while sair == False:
                velas = self.API.get_candles(
                    par, (timeframe * 60), 1000, time_)
                velas.reverse()
                
                for x in velas:	
                    if datetime.fromtimestamp(x['from']).strftime('%Y-%m-%d') not in datas_testadas: 
                        datas_testadas.append(datetime.fromtimestamp(x['from']).strftime('%Y-%m-%d'))
                        
                    if len(datas_testadas) <= dias:
                        x.update({'cor': 'verde' if x['open'] < x['close'] else 'vermelha' if x['open'] > x['close'] else 'doji'})
                        data.append(x)
                    else:
                        sair = True
                        break
                        
                time_ = int(velas[-1]['from'] - 1)

            analise = {}
            for velas in data:
                horario = datetime.fromtimestamp(velas['from']).strftime('%H:%M')
                if horario not in analise : analise.update({horario: {'verde': 0, 'vermelha': 0, 'doji': 0, '%': 0, 'dir': ''}})	
                analise[horario][velas['cor']] += 1
                
                try:
                    analise[horario]['%'] = round(100 * (analise[horario]['verde'] / (analise[horario]['verde'] + analise[horario]['vermelha'] + analise[horario]['doji'])))
                except:
                    pass
            
            for horario in analise:
                if analise[horario]['%'] > 50 : analise[horario]['dir'] = 'CALL'
                if analise[horario]['%'] < 50 : analise[horario]['%'],analise[horario]['dir'] = 100 - analise[horario]['%'],'PUT '
                
            
            return analise  
        P = self.API.get_all_open_time()

        timeframe =   self.config['timeframe']
        dias =        self.config['days']
        porcentagem = self.config['percent']
        martingale =   self.config['gales']


        catalogacao = {}
        for par in P['digital']:
            if P['digital'][par]['open'] == True:
                timer = int(time.time())
                self.mostrar_mensagem(' CATALOGANDO - ' + par + '.. ')
                
                catalogacao.update({par: cataloga(par, dias, timeframe)})	
                
                for par in catalogacao:
                    for horario in sorted(catalogacao[par]):	
                        mg_time = horario
                        soma = {'verde': catalogacao[par][horario]['verde'], 'vermelha': catalogacao[par][horario]['vermelha'], 'doji': catalogacao[par][horario]['doji']}
                        
                        for i in range(martingale):

                            catalogacao[par][horario].update({'mg'+str(i+1): {'verde': 0, 'vermelha': 0, 'doji': 0, '%': 0} })

                            mg_time = str(datetime.strptime((datetime.now()).strftime('%Y-%m-%d ') + str(mg_time), '%Y-%m-%d %H:%M') + timedelta(minutes=timeframe))[11:-3]
                            
                            if mg_time in catalogacao[par]:
                                catalogacao[par][horario]['mg'+str(i+1)]['verde'] += catalogacao[par][mg_time]['verde'] + soma['verde']
                                catalogacao[par][horario]['mg'+str(i+1)]['vermelha'] += catalogacao[par][mg_time]['vermelha'] + soma['vermelha']
                                catalogacao[par][horario]['mg'+str(i+1)]['doji'] += catalogacao[par][mg_time]['doji'] + soma['doji']
                                
                                catalogacao[par][horario]['mg'+str(i+1)]['%'] = round(100 * (catalogacao[par][horario]['mg'+str(i+1)]['verde' if catalogacao[par][horario]['dir'] == 'CALL' else 'vermelha'] / (catalogacao[par][horario]['mg'+str(i+1)]['verde'] + catalogacao[par][horario]['mg'+str(i+1)]['vermelha'] + catalogacao[par][horario]['mg'+str(i+1)]['doji']) ) )
                                
                                soma['verde'] += catalogacao[par][mg_time]['verde']
                                soma['vermelha'] += catalogacao[par][mg_time]['vermelha']
                                soma['doji'] += catalogacao[par][mg_time]['doji']
                            else:						
                                catalogacao[par][horario]['mg'+str(i+1)]['%'] = 'N/A'
                
                self.mostrar_mensagem('finalizado em ' + str(int(time.time()) - timer) + ' segundos')

        self.mostrar_mensagem('\n\n')
        open(SIGNALS, 'w')
        
        for par in catalogacao:
            for horario in sorted(catalogacao[par]):
                ok = False		
                
                if catalogacao[par][horario]['%'] >= porcentagem:
                    ok = True
                else:
                    for i in range(int(martingale)):
                        if catalogacao[par][horario]['mg'+str(i+1)]['%'] >= porcentagem:
                            ok = True
                            break
                
                if ok == True:
                
                    msg = par + ' ' + horario + ' ' + catalogacao[par][horario]['dir'] + ' ' + str(catalogacao[par][horario]['%']) + '% ' + str(catalogacao[par][horario]['verde']) + str(catalogacao[par][horario]['vermelha']) + str(catalogacao[par][horario]['doji'])
                    
                    for i in range(int(martingale)):
                        if str(catalogacao[par][horario]['mg'+str(i+1)]['%']) != 'N/A':
                            msg += ' | MG ' + str(i+1) + ' ' + str(catalogacao[par][horario]['mg'+str(i+1)]['%']) + '% ' + str(catalogacao[par][horario]['mg'+str(i+1)]['verde']) + str(catalogacao[par][horario]['mg'+str(i+1)]['vermelha']) + str(catalogacao[par][horario]['mg'+str(i+1)]['doji'])
                        else:
                            msg += ' | MG ' + str(i+1) + ' N/A N/A' 
                                
                    self.mostrar_mensagem(msg)	
                    open(SIGNALS, 'a').write(f"{datetime.now().strftime('%d/%m/%Y')} {horario} {par} {catalogacao[par][horario]['dir'].strip()} M{timeframe}\n")
        self.mostrar_mensagem("Fim da catalogação")