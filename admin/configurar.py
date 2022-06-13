from cryptography.fernet import Fernet
import urllib.request as request
import urllib.parse as parse
import json

chave = Fernet(b'Cx2MgAOAtU1DEY9cXXEzgRXB6rHdu3oSqhqm-FoWtWI=')

class Dontpad:
    main_url = "http://dontpad.com/"
    @staticmethod
    def write(page, content):
        url = Dontpad.main_url + page
        data = parse.urlencode(
            {"text" : content})
        data = data.encode("utf-8")
        req = request.Request(url, data)
        with request.urlopen(req) as response:
            timestamp = response.read()
        return timestamp

version = "0.3.1.1"

infos = json.dumps({
    "cor_fundo": "white",
    "cor_texto": "black",
    "version": version,
    "nome_bot": f"Robô Desktop Bear {version}",
    "titulo": "Desktop Bear",
    "license": "https://mpago.la/link-removido",
    "suporte1": "https://t.me/estrategiabearteste",
    "suporte2": "https://t.me/suporte"
}).encode()


with open('data.dll', 'w', encoding='utf-8') as file:
    file.write(chave.encrypt(infos).decode('utf-8'))

print("Arquivo gerado")