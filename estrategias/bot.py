from iqoptionapi.stable_api import IQ_Option
from datetime import datetime, timedelta
from pprint import pprint
from tkinter import END
import time, sys

def stop(output, lucro, gain, loss):
	if lucro <= float(abs(loss) * -1):
		mostra_mensagem(output, 'Stop Loss arrived!')
		sys.exit()
		
	if lucro >= float(abs(gain)):
		mostra_mensagem(output, 'Stop Win arrived!')
		sys.exit()

def martingale(valor, payout):
	lucro_esperado = valor * payout
	perca = float(valor)	
		
	while True:
		if round(valor * payout, 2) > round(abs(perca) + lucro_esperado, 2):
			return round(valor, 2)
		valor += 0.01

def pegar_payout(API, par):
	API.subscribe_strike_list(par, 1)
	while True:
		d = API.get_digital_current_profit(par, 1)
		if d != False:
			d = round(int(d) / 100, 2)
			break
		time.sleep(1)
	API.unsubscribe_strike_list(par, 1)
	
	return d

def mostra_mensagem(output, mensagem):
    print(mensagem)
    if output != None:
        for msg in mensagem.split("\n"):
            output.insert(END, msg)
        output.yview(END)

def conectar(email, senha, output):
    API = IQ_Option(email, senha)
    API.connect()

    cont = 0
    while True:
        if API.check_connect() == False:
            mostra_mensagem(output, 'Trying to connect...')
            API.connect()
        else:
            mostra_mensagem(
                output, 'CONNECTED ON IQ OPTION')
            break  
        cont += 1
        if cont == 3:
            return False
        time.sleep(0.1)
    
    return API

def pegar_velas(API, par, quantidade, timeframe = 1, modo = "colors"):
	velas = API.get_candles(par, 60 * timeframe, quantidade, time.time())
	if modo != "colors":
		return [x['close'] for x in velas]

	resultado = []
	for i in range(len(velas)):
		print(datetime.fromtimestamp(velas[i]['from']))
		resultado.append(('CALL' if velas[i]['open'] 
		< velas[i]['close'] else 'PUT' if velas[i]['open'] 
		> velas[i]['close'] else 'DOJI'))

	return resultado

def esperar_proximo_minuto():
	time.sleep(
		(datetime.now() + timedelta(seconds = 50)
	).replace(second = 58).timestamp() - time.time())

def entrada_estrategias_m1(estrategia, minutos):
	if estrategia == "DAKA":
		entrar = (minutos + 1) % 4 == 0
	else:
		if minutos >= 10: minutos = int(str(minutos)[1])
		if estrategia == "R7":
			entrar = minutos == 5 # Quadrante de 10 velas
		elif estrategia == "MSF" or estrategia == "HOPE":
			entrar = minutos == 3 or minutos == 8 # 5° vela
		elif estrategia == 'vizinhos':
			entrar = minutos == 3 or minutos == 8 # 4° vela
		elif estrategia == "23":
			entrar = minutos == 0 or minutos == 5 # 2° vela
		else:
			entrar = minutos == 4 or minutos == 9 # 1° vela
	return entrar

def velas_por_estrategia_m1(API, par, estrategia):
	if estrategia in ["MHI1", "MHI2", "MHI3"]:
		velas = pegar_velas(API, par, 3)
	elif estrategia == "HOPE":
		velas = pegar_velas(API, par, 4)[::2]
	elif estrategia == "milhao":
		velas = pegar_velas(API, par, 5)
	elif estrategia == "vetuxo":
		velas = pegar_velas(API, par, 5)[:3]
	elif estrategia == "C3":
		velas = pegar_velas(API, par, 5)[::2]
	elif estrategia in ["MSF", "R7"]:
		velas = [pegar_velas(API, par, 9)[0]]
	else:
		velas = pegar_velas(API, par, 1)
	return velas

def entrada_estrategias_m5(estrategia, minutos):
	if estrategia == "super 3":
		entrar = minutos == 14 or minutos == 44
	else:
		entrar = minutos == 29 or minutos == 59
	return entrar

def velas_por_estrategia_m5(API, par, estrategia):
	if estrategia == "last of five":
		velas = pegar_velas(API, par, 5, 5)
	else:
		velas = pegar_velas(API, par, 3, 5)
	return velas

def entrada_estrategias_m15(estrategia, minutos):
	if estrategia == "hora do equilibrio":
		entrar = minutos == 59
	else:
		entrar = minutos == 29
	return entrar

def velas_por_estrategia_m15(API, par, estrategia):
	if estrategia == "half hour":
		velas = pegar_velas(API, par, 2, 15)[0]
	elif estrategia == "primeiros trocados":
		velas = pegar_velas(API, par, 2, 15)[0]
		velas = "call" if velas == "put" else "put"
	else:
		velas = pegar_velas(API, par, 4, 15)
	return velas

def main(config):
	output = config['output']
	API = conectar(config['email'], config['senha'], output)
	if config['tipo_conta'] == "demo":
		API.change_balance("PRACTICE")
	else:
		API.change_balance("REAL")

	operacao = config['tipo_par']
	tipo_milhao = config['tipo_milhao']
	par = config['paridade']
	estrategia = config['estrategia']
	timeframe = 5 if estrategia in [
		"super 5", "super 3", "last of five"
	] else 1

	vezes_soros = 0
	fazendo_soros = False
	total_perdido = 0
	fazendo_sorosgale = False

	valor_entrada = config['valor_entrada']
	valor_entrada_b = valor_entrada
	
	max_gale = config['max_gale'] if config['gale'] == "martingale" else 0
	max_gale += 1

	stop_loss = config['stop_loss']
	stop_gain = config['stop_win']

	lucro = 0
	payout = pegar_payout(API, par)
	mostra_mensagem(output, f"Following {estrategia} by {tipo_milhao}")
	mostra_mensagem(output, "Bot started, waiting the opportunity")
	while True:
		minutos = datetime.now().minute
		if timeframe == 1:
			entrar = entrada_estrategias_m1(estrategia, minutos)
		elif timeframe == 5:
			entrar = entrada_estrategias_m5(estrategia, minutos)
		else:
			entrar = entrada_estrategias_m15(estrategia, minutos)
		
		if entrar:
			mostra_mensagem(output, 'Verifying the direction...')
			direcao = False
			
			if timeframe == 1:
				velas = velas_por_estrategia_m1(API, par, estrategia)
			elif timeframe == 5:
				velas = velas_por_estrategia_m5(API, par, estrategia)
			else:
				velas = velas_por_estrategia_m15(API, par, estrategia)
			mostra_mensagem(output, " ".join(velas))

			if velas.count("DOJI") == 0:
				if estrategia in ["super 5", "super 3", "last of five",
					"milhao", "mhi1", "mhi2", "mhi3", "vetuxo", 
					"hora do equilibrio"]:	
					direcao = velas.count('CALL') > velas.count('PUT')
					direcao = "call" if direcao else "put"
					if tipo_milhao == "minoria" or estrategia in [
						"mhi1", "mhi2", "mhi3", "hora do equilibrio"]:
						direcao = "put" if direcao == "call" else "call"
				else:
					if estrategia != "HOPE" or velas[0] == velas[1]:
						direcao = velas[0].lower()
			
			if direcao:
				mostra_mensagem(output, f'Direction: {direcao.upper()}')
				
				if config['tendencia']:
					tendencia = pegar_velas(API, par, 20, timeframe, "!")
					if ((tendencia[-1] - tendencia[0] > 0 and 
						direcao != "call") or 
						(tendencia[-1] - tendencia[0] < 0 and 
						direcao != "put")):
						print(tendencia[0], tendencia[-1])
						mostra_mensagem(output, "Against the tendency.")
						continue

				if not fazendo_soros and not fazendo_sorosgale:
					valor_entrada = valor_entrada_b
				
				hora_atual = datetime.now().replace(second = 0)
				if estrategia == "MHI2":
					time.sleep(time.time() - hora_atual.timestamp())
				elif estrategia in ["MHI3", "Vetuxo"]:
					time.sleep(time.time() - hora_atual.timestamp() + 60)

				i = 0
				while i < max_gale:
					if estrategia == "MSF" and i == 1: 
						esperar_proximo_minuto()
					mostra_mensagem(output, 'Starting trade!')	
					i += 1
					status, id = (
						API.buy_digital_spot(par, valor_entrada, direcao, timeframe) 
						if operacao == "digital" else 
						API.buy(valor_entrada, par, direcao, timeframe))
					if status:
						try:
							if operacao == "digital":
								status = False
								while not status:
									status, valor = API.check_win_digital_v2(id)
									time.sleep(0.5)
							else:
								status, valor = API.check_win_v4(id)
						except Exception as e:
							print(e)
							status, valor = True, 0
						if status:
							lucro += round(valor, 2)
							
							mostra_mensagem(output, f"Result: {'WIN: ' if valor > 0 else 'LOSS: '} $ {round(valor, 2)} -> $ {round(lucro, 2)}")
							if i < max_gale and valor <= 0:
								mostra_mensagem(output, f"{str(i) + ' GALE' if i > 0 else ''}")
							
							if valor < 0:
								valor_entrada = martingale(valor_entrada, payout)
								fazendo_soros = False
								vezes_soros = 0
								if config['gale'] == 'sorosgale':
									mostra_mensagem(output, 
										f"Sorosgale: {valor_entrada/2}")
									total_perdido += abs(valor)
									valor_entrada /= 2
							elif (valor > 0 and 
								(config['soros'] or fazendo_sorosgale) 
								and vezes_soros < config['max_soros']):
								valor_entrada += valor
								mostra_mensagem(output, f"Soros: {valor_entrada}")
								fazendo_soros = True
								if not fazendo_sorosgale:
									vezes_soros += 1
								else:
									total_perdido -= valor
									if total_perdido <= 0:
										total_perdido = 0
										fazendo_sorosgale = False
							else:
								vezes_soros = 0
							
							stop(output, lucro, stop_gain, stop_loss)
							
							
							if estrategia == "C3": direcao = velas[min(i, len(velas) - 1)]
						if valor == None or valor > 0: 
							i = max_gale
						
					else:
						mostra_mensagem(output, 'ERROR')
				mostra_mensagem(output, "Waiting next...\n")
		esperar_proximo_minuto()