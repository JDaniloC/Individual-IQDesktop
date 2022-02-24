from .conversor import convert_lines_to_list, convert_list_to_text
from datetime import datetime, timedelta
from datetime import time as time_day
import time

class Catalogador(): 

    def __init__(self, API, mostrar_mensagem):
        self.mostrar_mensagem = mostrar_mensagem
        self.API = API

    def catalogar(self, timeframe, dias, porcentagem, martingale, 
        limite: int, inicio: str, final: str, paridades: list):
        def cataloga(par, dias, timeframe):
            data = []
            datas_testadas = []
            time_ = time.time()
            sair = False
            conta_erros = 0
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
                
                if len(velas) > 0:
                    time_ = int(velas[-1]['from'] - 1)
                else:
                    conta_erros += 1
                    if conta_erros == 5:
                        self.mostrar_mensagem(f"""
Não consegui pegar as velas, verifique as configurações:
Catalogando {dias} dias de M{timeframe} até {limite} sinais com {porcentagem}% até {martingale} gales das {inicio} - {final}
                        """)
                        return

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

        catalogacao = {}
        for par in P['digital']:
            if par not in paridades: 
                print("PULANDO ", par)
                continue
            if P['digital'][par]['open'] == True:
                timer = int(time.time())
                self.mostrar_mensagem(f' CATALOGANDO - {par}...')
                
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
                
                self.mostrar_mensagem(
                    f'Finalizado em {int(time.time()) - timer} segundos.')
        
        entradas, result, formatted_result = [], [], []
        hoje = datetime.now().strftime('%d/%m/%Y')
        
        try: 
            inicio = time_day(*tuple(map(int, inicio.split(":"))))
            if inicio >= time_day(23, 59): inicio = time_day()
        except: inicio = time_day()
        try: 
            final = time_day(*tuple(map(int, final.split(":"))))
            if final <= inicio: final = time_day(23, 59)
            if inicio >= final: inicio = time_day()
        except: final = time_day(23, 59)

        for par in catalogacao:
            for horario in sorted(catalogacao[par]):
                ok = False		
                if catalogacao[par][horario]['%'] >= porcentagem:
                    ok = True
                else:
                    for i in range(int(martingale)):
                        porcentagem_sinal = catalogacao[par][horario]['mg'+str(i+1)]['%']
                        if porcentagem_sinal != "N/A" and porcentagem_sinal >= porcentagem:
                            ok = True
                            break
                
                if ok == True:   
                    direction = catalogacao[par][horario]['dir'].strip()
                    if not direction: continue
                    
                    texto_entrada = f"{hoje} {horario} {par} {direction} M{timeframe}\n"
                    entrada = convert_lines_to_list([texto_entrada], False)[0]
                    if entrada != {} and inicio <= datetime.fromtimestamp(
                        entrada["timestamp"]).time() <= final:
                        entradas.append((texto_entrada, entrada))

        self.mostrar_mensagem("Ordenando e removendo entradas antigas.")
        entradas.sort(key = lambda x: x[1]["timestamp"])
        contagem = 0
        for texto, entrada in entradas:
            if entrada["timestamp"] > time.time():
                contagem += 1
                if contagem < limite:
                    formatted_result.append(entrada)
                    result.append(texto)
                else: break
        self.mostrar_mensagem(convert_list_to_text(formatted_result))
        self.mostrar_mensagem(f"Fim da catalogação: {contagem} computadas.")	

        return formatted_result, "".join(result)
