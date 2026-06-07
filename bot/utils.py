from datetime import datetime, timedelta

TIMEZONE_OFFSETS = {
    "PKT": 5,
    "IST": 5.5,
    "UK": 0,
    "NY": -5
}

def get_local_time(tz: str):
    offset = TIMEZONE_OFFSETS.get(tz, 0)
    now = datetime.utcnow() + timedelta(hours=offset)

    # FIX: remove fake "14" issue -> show 24H clean time
    return now.strftime("%H:%M:%S")


def is_strong_market(candles):
    if not candles or len(candles) < 10:
        return False

    up = sum(1 for i in range(-5, 0) if candles[i] > candles[i-1])
    down = sum(1 for i in range(-5, 0) if candles[i] < candles[i-1])

    return abs(up - down) >= 3