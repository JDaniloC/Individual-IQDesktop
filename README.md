# BullGain: IQOption Desktop

> Automatizador para IQ Option em python com frontend em tkinter.

<p align="center">
  <img alt="Operação" src="docs/login.png" width = "100%">
</p>

Esta ferramenta opera automaticamente em várias modalidades de operação na corretora IQ Option.

 - [x] Operação MT4.
 - [x] Operação por taxas, com retração ou reversão.
 - [x] Catalogador interno para M1 - H1, com filtros.
 - [x] Ciclos de gales/soros, tipos de stop loss, gale, soros.
 - [x] Diversos tipos de gerenciamento de risco e personalizações.
 - [x] Controle de Delay, entrada, payout, tipo de paridade e etc.
 - [x] Envia logs para o telegram e verifica notícias e tendência.


## Sobre o projeto

Com o desejo de pôr em prática conceitos de automatização, deu-se início à criação de um simples script para operações na IQ Option. E que com o tempo foi se melhorando, de forma a ser um projeto requisitado e vendido cada vez mais, aperfeiçoando-se em possibilidades de operação, visual e performance. De forma que foi utilizado por **centenas** de usuários, desde o Brasil até a tailandia, gerando um lucro incalculável, uma vez que, com a venda do código fonte, não se sabe quantos "donos" de versões anteriores existem.

## Instruções

Vá para a pasta do projeto através do comando: 
`cd automatizador`

Certifique-se que você tem o python 3.7 ou acima, e rode o comando abaixo para instalar as dependências.

`pip install requirements.txt`

Se você estiver usando Windows, faça o download do [TA_Lib](https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib) e se o nome do arquivo fosse `TA_Lib-0.4.24-cp310-cp310-win_amd64.whl`, então rode:
`pip install TA_Lib-0.4.24-cp310-cp310-win_amd64.whl`

Se você estiver usando Linux, rode o seguinte comando:
`chmod +x ./talib.sh && ./talib.sh`

Então inicie o projeto com o comando `python main.py`

Ou rode `python setup.py build` para compilar o bot.

### Índice de pastas

Essa arquitetura vem sendo mudada de acordo com a necessidade, já com a consciência de que não é a melhor.

    .
    ├── docs
    ├── src 
    |   ├── admin           # Arquivos para modificar as informações do bot e testes
    |   ├── assets          # Ícone e imagem de fundo
    |   ├── config          # Local onde fica o data.dll (informações do bot)
    |   ├── iqoptionapi     # API da IQ Option modificada
    |   ├── main.py         # Arquivo principal
    |   ├── setup.py        # Script para fazer o build
    |   ├── requirements.txt
    |   └── src
    |       ├── utils       # O cérebro do bot
    |       ├── views       # Cada janela da interface
    |       └── bot.py      # Autenticação e interface principal
    ├── .gitignore
    └── README.md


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
