import json
import time
from typing import Optional

from quant.data_feed import HyperliquidDataFeed
from quant.executor import ExecutionEngine
from quant.strategy import StrategyConfig, StrategyRunner
from utils.trade_utils import build_exchange, load_config


class TradingBot:
    def __init__(self, config: dict):
        self.exchange, self.info = build_exchange(config, network="mainnet")
        self.strategy = StrategyRunner(StrategyConfig(coin="BTC", size=0.01, slippage=0.01))
        self.executor = ExecutionEngine(self.exchange)
        self.data_feed = HyperliquidDataFeed(self.info, coin="BTC", interval="1m")
        self.data_feed.add_callback(self._handle_candle)

    def start(self) -> None:
        print(f"Wallet address: {self.exchange.wallet.address}")
        self.data_feed.start()

    def stop(self) -> None:
        self.data_feed.stop()

    def _handle_candle(self, payload: dict) -> None:
        signal = self.strategy.process_candle(payload)
        if signal is None:
            return
        print(f"Signal: {signal.side} {signal.size} {signal.symbol} -> {signal.reason}")
        self.executor.run(signal)


def main() -> None:
    config = load_config()
    bot = TradingBot(config)
    bot.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping bot...")
        bot.stop()


if __name__ == "__main__":
    main()
