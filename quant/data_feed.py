import json
import threading
import time
from typing import Callable, Dict, List, Optional

from hyperliquid.info import Info


class HyperliquidDataFeed:
    def __init__(self, info_client: Info, coin: str = "BTC", interval: str = "1m"):
        self.info_client = info_client
        self.coin = coin
        self.interval = interval
        self._stop_event = threading.Event()
        self._thread = None
        self._callbacks: List[Callable[[dict], None]] = []
        self._latest_candle: Optional[dict] = None

    def add_callback(self, callback: Callable[[dict], None]) -> None:
        self._callbacks.append(callback)

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2)

    def _run(self) -> None:
        while not self._stop_event.is_set():
            try:
                self._fetch_snapshot()
                time.sleep(5)
            except Exception as exc:
                print(f"Data feed error: {exc}")
                time.sleep(5)

    def _fetch_snapshot(self) -> None:
        now = int(time.time() * 1000)
        start = now - 15 * 60 * 1000
        candles = self.info_client.candles_snapshot(self.coin, self.interval, start, now)
        if candles:
            self._latest_candle = candles[-1]
            payload = {
                "coin": self.coin,
                "interval": self.interval,
                "candle": self._latest_candle,
            }
            for callback in self._callbacks:
                callback(payload)

    def latest_candle(self) -> Optional[dict]:
        return self._latest_candle


class HyperliquidWebsocketFeed:
    def __init__(self, info_client: Info, coin: str = "BTC"):
        self.info_client = info_client
        self.coin = coin

    def subscribe(self, callback: Callable[[dict], None]) -> None:
        if self.info_client.ws_manager is None:
            raise RuntimeError("Websocket is disabled. Recreate Info with skip_ws=False")

        subscription = {
            "type": "candle",
            "coin": self.coin,
            "interval": "1m",
        }
        self.info_client.subscribe(subscription, callback)

    def unsubscribe(self, subscription_id: int) -> None:
        self.info_client.unsubscribe({"type": "candle", "coin": self.coin, "interval": "1m"}, subscription_id)
