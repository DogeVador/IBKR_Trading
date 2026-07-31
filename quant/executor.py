from typing import Optional

from hyperliquid.exchange import Exchange

from quant.strategy import Signal


class ExecutionEngine:
    def __init__(self, exchange: Exchange):
        self.exchange = exchange

    def run(self, signal: Optional[Signal]) -> Optional[dict]:
        if signal is None:
            return None

        is_buy = signal.side.lower() == "buy"
        return self.exchange.market_open(signal.symbol, is_buy, signal.size, None, 0.01)
