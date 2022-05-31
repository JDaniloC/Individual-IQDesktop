def no_list_found() -> str:
    return "❌ Nenhuma lista de sinais encontrada."

def remaining_trades(remaining: int) -> str:
    return f"🔹 Operando lista: {remaining} sinais restantes."

def trade_hour_passed(asset: str, hours: str) -> str:
    return f" ⏰ {asset} - {hours} passou da hora ⏰ "

def waiting_taxes(asset: str, taxes: list, timeframe: int) -> str:
    taxa_time = lambda x: f"{x[0]} M{x[2]}".replace("M0", f"M{timeframe}")
    return (f"{asset} esperando bater nas taxas:\n" + 
        '\n'.join(list(map(taxa_time, taxes))))

def taxes_trade(asset: str, tax: float) -> str:
    return f"🔹 Entrando na taxa: {asset} {tax}."

def metatrader_wait() -> str:
    return f"🔹 MetaTrader: Procurando por novas entradas..."

def pos_gale_msg() -> str:
    return "[❗️] Cancelando entrada devido gale na última operação. [❗️]"