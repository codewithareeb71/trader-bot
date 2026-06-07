MAX_DAILY_TRADES = 10
TRADE_COUNT = 0


def check_trade_allowed():
    return TRADE_COUNT < MAX_DAILY_TRADES


def increment_trade():
    global TRADE_COUNT
    TRADE_COUNT += 1


def reset_trade_count():
    global TRADE_COUNT
    TRADE_COUNT = 0