from cryptography.fernet import Fernet
import json

chave = Fernet(b'CHAVE_REMOVIDA')

'''
                        INSTRUÇÕES
    Você pode mudar todo texto tirando os textos dentro de {}
    No caso dos textos dentro de {} você pode remove-los.
    Se dentro de 3 aspas, não é necessário usar \n, dê Enter
    As variáveis de operação não estão disponíveis no geral
    As gerais podem ser usadas na operação (não recomendado)

            Funções
cor_fundo          = A cor de fundo da interface gráfica
cor_texto          = A cor do texto da interface gráfica
nome_bot           = O título da janela e da tela principal
resultado_operacao = Resultado a cada trade
stop               = Caso bater em algum stopwin/loss
stop_loss          = Mensagem caso bater no stoploss
resultado_final    = Mensagem de fim das operações
operacao           = Mensagem se deu win/loss

        Variáveis gerais
stop_win    = Stop win
stop_loss   = Stop loss
ganho       = Ganho Total
perda       = Perda total
win_prct    = Porcentagem próxima ao stopwin
loss_prct   = Porcentagem próxima ao stoploss

    Variáveis só para operação
par         = Paridade (EURUSD por exemplo)
tipo        = Binário ou digital
direcao     = CALL ou PUT
tempo       = 1/5/15/30 conforme o timeframe
hora        = O momento da entrada
valor       = O valor investido
lucro       = O valor ganho/perdido
resultado   = WIN/LOSS/DOJI a depender do resultado
'''

infos = json.dumps({
    "cor_fundo": "white",
    "cor_texto": "black",
    "nome_bot": "Automatizador",
    "titulo": "AutoBot",
    
    "resultado_operacao": """
    R$ {ganho} - R$ {stop_win}     R$ {perda} - R$ {stop_loss}
    | {win_prct}% perto do objetivo | {loss_prct}% perto do stoploss |""",
    
    "stoploss": """BATEU NO STOPLOSS: R$ {perda}!""",
    
    "resultado_final": """
    Fim da operação resultado final: R$ {ganho}
    """,
    
    "stop": """
    - - - - - - - - - - - - - - - - - - - - 
    Stopwin:       {stop_win}
    Total ganho:   {ganho}
    Stoploss:      {stop_loss}
    Total perdido: {perda}
    """,

    "operacao": """
    - - - - - - - - - - - - - - - - - - - - 
    Paridade: {par}|{tipo}
    Direção: {direcao}
    tempo: M{tempo}

    Hora: {hora}
    Valor: R${valor}
    {resultado}: R${lucro} 
    - - - - - - - - - - - - - - - - - - - - 
    """
}).encode()


with open('data.dll', 'w', encoding='utf-8') as file:
    file.write(chave.encrypt(infos).decode('utf-8'))

print("Arquivo gerado")