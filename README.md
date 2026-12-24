# BullGain / Bear: IQ Option Desktop

> Automatizador de entradas na IQ Option: lista de sinais, taxas, estratégias e sinais do MetaTrader.
>
> **Projeto encerrado.** Este repositório está arquivado e não recebe mais atualizações. As instruções abaixo foram conferidas contra o código, mas a execução e a compilação não foram testadas novamente no encerramento.

<p align="center">
  <img alt="Tela de operação da versão 3" src="docs/bear.gif" width="100%">
</p>

## Versão 3: frontend em HTML/CSS/JS

- Operação por lista de sinais e integração com MT4.
- Operação por taxas, com retração ou reversão.
- Estratégias Donchian, Berman, Price Action (Value Chart) e Chinesa.
- Catalogador interno de M1 a H1, com filtros.
- Ciclos de gale e soros, tipos de stop e de gerenciamento de risco.
- Controle de delay, valor de entrada, payout e tipo de paridade.
- Envio de logs para o Telegram, verificação de notícias e de tendência.

## Como rodar

Pré-requisitos:

- Python 3.7 a 3.9 (o `numpy` fixado em `requirements.txt` não instala em versões mais novas).
- Google Chrome, usado para abrir a interface.
- A biblioteca C do [TA-Lib](https://ta-lib.org/) e o pacote Python `TA-Lib` 0.4.x. No Linux, o script `talib.sh` compila a biblioteca e instala o pacote.
- Uma licença ativa do bot `desktop` no [Licenciador](https://licenciador.vercel.app), exigida no login.

Instalação, a partir da raiz do projeto:

```bash
pip install -r requirements.txt
pip install eel TA-Lib   # usados pelo código, mas ausentes do requirements.txt
```

Execução (os caminhos são relativos a `src/`):

```bash
cd src
python main.py
```

A interface abre no Chrome, servida localmente a partir da porta 4949.

### Configuração da marca

Nome, título, cores, links de suporte e de licença ficam cifrados em `src/config/data.dll`. Para gerar de novo, edite `admin/configurar.py` e rode:

```bash
cd src/config
python ../../admin/configurar.py
```

## Como compilar

```bash
pip install pyinstaller
cd src
python build.py
```

O executável é gerado em `src/dist/`. Copie a pasta `config/` para junto dele antes de distribuir.

`src/setup.py` (cx_Freeze) está **obsoleto**: o executável gerado por ele não encontra o frontend, porque o código espera o empacotamento do PyInstaller.

## Estrutura

```
.
├── admin/              # gera o data.dll
├── docs/               # página pública (GitHub Pages) e imagens
├── src/
│   ├── config/         # data.dll e logs de erro
│   ├── connector/      # ponte entre Python e JavaScript (substitui o Eel)
│   ├── frontend/       # HTML, CSS, JS, áudios e imagens
│   ├── iqoptionapi/    # API da IQ Option modificada
│   ├── messages/       # textos das mensagens do bot
│   ├── utils/          # estratégias, catalogador, operação e integrações
│   ├── main.py         # ponto de entrada
│   └── build.py        # compilação com PyInstaller
├── requirements.txt
└── talib.sh
```

## Versão 2: frontend em Tkinter (obsoleta)

> A versão 2 foi substituída pela versão 3. O código dela não está mais neste repositório, e as instruções antigas (pasta `automatizador/`) não se aplicam. As imagens ficam como registro.

<p align="center">
  <img alt="Login da versão 2" src="docs/login.png" width="100%">
</p>

<p align="center">
  <img alt="Operação da versão 2" src="docs/main.gif" width="100%">
</p>

## História

O projeto começou como um script simples para praticar automação de operações na IQ Option. Com o tempo passou a ser pedido e vendido cada vez mais, ganhando opções de operação, visual e desempenho, e foi usado por centenas de usuários, do Brasil à Tailândia.

---

> Este bot foi amplamente distribuído, e não nos responsabilizamos pelos resultados.
