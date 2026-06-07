from dataclasses import dataclass
from datetime import datetime
from .market_data import last_price, trend

@dataclass
class Signal:
    symbol: str
    direction: str
    confidence: int
    price: float
    trend: str
    seconds_left: int = 20


def generate_signal(symbol):

    price = last_price(symbol)
    tr = trend(symbol)

    if not price:
        return None

    if tr == "BULLISH":
        direction = "BUY"
        confidence = 80
    elif tr == "BEARISH":
        direction = "SELL"
        confidence = 82
    else:
        direction = "BUY" if int(price * 1000) % 2 == 0 else "SELL"
        confidence = 75

    return Signal(
        symbol=symbol,
        direction=direction,
        confidence=confidence,
        price=price,
        trend=tr,
        seconds_left=20
    )