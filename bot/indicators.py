def sma(data, period=14):
    if not data or len(data) < period:
        return None
    return sum(data[-period:]) / period


def ema(data, period=14):
    if not data or len(data) < period:
        return None

    multiplier = 2 / (period + 1)
    ema_value = data[0]

    for price in data[1:]:
        ema_value = (price * multiplier) + (ema_value * (1 - multiplier))

    return round(ema_value, 6)