from .signal_engine import generate_signal


def advanced_signal(symbol):
    sig = generate_signal(symbol)

    if not sig:
        return None

    return sig if sig.confidence >= 75 else None