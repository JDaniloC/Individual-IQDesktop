# IQOption Bot Desktop

> Automatizador de entradas da IQ Option, majoritariamente utilizando operação com lista de sinais, taxas, estratégias do metatrader entre outras features.

## Versão 3: Frontend em HTML/CSS/JS.

<p align="center">
  <img alt="Operação" src="docs/bear.gif" width = "100%">
</p>

 - [x] Operação de Lista e integração com MT4.
 - [x] Operação por taxas, com retração ou reversão.
 - [x] Operação Donchian, Berman, Price Action e Chinesa.
 - [x] Catalogador interno para M1 - H1, com filtros.
 - [x] Ciclos de gales/soros, tipos de stop loss, gale, soros.
 - [x] Diversos tipos de gerenciamento de risco e personalizações.
 - [x] Controle de Delay, entrada, payout, tipo de paridade e etc.
 - [x] Envia logs para o telegram e verifica notícias e tendência.

### Instruções

Vá para a pasta do projeto através do comando: 
`cd src`

Certifique-se que você tem o python 3.7 ou acima, e rode o comando abaixo para instalar as dependências.

`pip install requirements.txt`

Se você estiver usando Windows, faça o download do [TA_Lib](https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib) e se o nome do arquivo fosse `TA_Lib-0.4.24-cp310-cp310-win_amd64.whl`, então rode:
`pip install TA_Lib-0.4.24-cp310-cp310-win_amd64.whl`

Se você estiver usando Linux, rode o seguinte comando:
`chmod +x ./talib.sh && ./talib.sh`

Então inicie o projeto com o comando `python main.py`

Ou rode `python setup.py build` para compilar o bot, ou no caso de um executável:
`python -m eel .\main.py frontend -w -i .\frontend\images\favicon.ico -F --hidden-import talib.stream` **não esqueça** de colocar a pasta config/ junto ao executável.

### Índice de pastas

Essa arquitetura vem sendo mudada de acordo com a necessidade, já com a consciência de que não é a melhor.

    .
    ├── admin               # Arquivos para modificar as informações do bot e testes
    ├── docs                # Arquivos de documentação
    ├── src 
    |   ├── config          # Pasta do data.dll (informações do bot)
    |   ├── messages        # Pasta de arquivos de mensagens do bot
    |   ├── connector       # pasta dos scripts que interligam Python e JS (Eel)
    |   ├── frontend        # Pasta dos arquivos do frontend (HTML, CSS, JS)
    |   ├── iqoptionapi     # Pasta da API da IQ Option modificada
    |   ├── setup.py        # Script para fazer o build
    |   ├── main.py         # Script principal do bot
    |   ├── bottle.py       # Dependência do Eel
    |   └── utils
    |       ├── catalogador.py  # Catalogador de lista/taxas
    |       ├── conversor.py    # Conversor de objetos (texto, json)
    |       ├── investing.py    # Integração com a API do Investing
    |       ├── IQ.py           # Integração com a API da IQ Option
    |       ├── lista_taxa.py   # Operação de lista e taxas
    |       └── operar.py       # O cérebro do bot
    ├── requirements.txt
    ├── talib.sh
    └── README.md

## Versão 2: Frontend em tkinter.

<p align="center">
  <img alt="Operação" src="docs/login.png" width = "100%">
</p>


Com o desejo de pôr em prática conceitos de automatização, deu-se início à criação de um simples script para operações na IQ Option. E que com o tempo foi se melhorando, de forma a ser um projeto requisitado e vendido cada vez mais, aperfeiçoando-se em possibilidades de operação, visual e performance. De forma que foi utilizado por **centenas** de usuários, desde o Brasil até a tailandia, gerando um lucro incalculável, uma vez que, com a venda do código fonte, não se sabe quantos "donos" de versões anteriores existem.

<p align="center">
  <img alt="Operação" src="docs/main.gif" width = "100%">
</p>

## Configuração VSCode linter

```json
settings.json

{
    "python.autoComplete.extraPaths": ["./automatizador/"],
    "python.analysis.autoSearchPaths": true,
    "python.analysis.extraPaths": [
        "./automatizador/"
    ]
}
```
- - - - -

> Este bot foi amplamente distribuído, de forma que não nos responsabilizamos pelos resultados.
