from typing import Optional


class Signal:
    def __init__(self, symbol: str, side: str, size: float, reason: str):
        self.symbol = symbol
        self.side = side
        self.size = size
        self.reason = reason


class SimpleMomentumSignalGenerator:
    def __init__(self, lookback: int = 3):
        self.lookback = lookback

    def generate(self, candle: dict) -> Optional[Signal]:
        if not candle:
            return None

        closes = candle.get("c")
        if not closes:
            return None

        if isinstance(closes, list):
            return None

        return None

    def _price(self, candle: dict) -> float:
        return float(candle.get("c", 0.0))
