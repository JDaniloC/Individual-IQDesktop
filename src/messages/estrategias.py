def init_chinese_msg(timeframe: int, ssma_short: int, 
        ssma_long: int, moving_average: int) -> str:
    return f"""🔸 Operando Estratégia Chinesa 🔸
    ⏰ Timeframe: M{timeframe}
    📊 SSMA curto: {ssma_short}
    📊 SSMA longo: {ssma_long}
    📊 Moving Average Deviation: {moving_average}
    """

def init_berman_msg(timeframe: int, bbands_period: int, emma_period: int) -> str:
    return f"""🔸 Operando Estratégia Berman 🔸
    ⏰ Timeframe: M{timeframe}
    📊 Período do bollinger bands: {bbands_period}
    📊 período da EMA: {emma_period}
    """

def init_donchian_msg() -> str:
    return "🔸 Operando Donchian + Fractal 🔸"

def init_value_chart_msg(timeframe: int, superior_line: int, 
    inferior_line: int, candle_amount: int, percent_offset: int) -> str:
    return f"""🔸 Price Action no value chart 🔸
    ⏰ Timeframe: M{timeframe}
    📈 Linha superior: {superior_line}
    📉 Linha inferior: {inferior_line}
    📊 Quantidade de velas: {candle_amount}
    📊 Porcentagem de entrada: {percent_offset}%
    """