import requests
from .config import OANDA_API_KEY, OANDA_BASE_URL

HEADERS = {"Authorization": f"Bearer {OANDA_API_KEY}"}


def fetch(symbol):
    url = f"{OANDA_BASE_URL}/v3/instruments/{symbol}/candles"
    r = requests.get(url, headers=HEADERS, params={"count": 50, "granularity": "M1", "price": "M"})
    data = r.json()

    candles = data.get("candles", [])
    closes = [float(c["mid"]["c"]) for c in candles if c["complete"]]

    return closes if len(closes) > 3 else None


def last_price(symbol):
    d = fetch(symbol)
    return d[-1] if d else 0


def trend(symbol):
    d = fetch(symbol)
    if not d:
        return "WEAK"

    if d[-1] > d[-2] > d[-3]:
        return "BULLISH"
    if d[-1] < d[-2] < d[-3]:
        return "BEARISH"
    return "WEAK"