from dataclasses import dataclass
from typing import Optional

from quant.signals import Signal, SimpleMomentumSignalGenerator


@dataclass
class StrategyConfig:
    coin: str = "BTC"
    size: float = 0.01
    slippage: float = 0.01


class StrategyRunner:
    def __init__(self, config: StrategyConfig):
        self.config = config
        self.signal_generator = SimpleMomentumSignalGenerator()
        self.last_signal: Optional[Signal] = None

    def process_candle(self, payload: dict) -> Optional[Signal]:
        candle = payload.get("candle", {})
        signal = self.signal_generator.generate(candle)
        if signal is None:
            return None

        self.last_signal = signal
        return signal
