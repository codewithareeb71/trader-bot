TRADE_LOG = []

def save_trade(sig, result):
    TRADE_LOG.append({
        "symbol": sig.symbol,
        "direction": sig.direction,
        "price": sig.price,
        "result": result
    })


def get_stats():
    wins = sum(1 for t in TRADE_LOG if t["result"] == "WIN")
    losses = sum(1 for t in TRADE_LOG if t["result"] == "LOSS")

    return {
        "total": len(TRADE_LOG),
        "wins": wins,
        "losses": losses
    }