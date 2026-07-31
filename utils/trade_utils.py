import json
import os
from typing import Optional, Tuple

from eth_account import Account

from hyperliquid.exchange import Exchange
from hyperliquid.info import Info
from hyperliquid.utils import constants


def load_config(path: str = "config.json") -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def build_exchange(config: dict, network: Optional[str] = None) -> Tuple[Exchange, Info]:
    private_key = config.get("secret_key") or os.getenv("HYPERLIQUID_PRIVATE_KEY")
    if not private_key:
        raise ValueError("Set secret_key in config.json or HYPERLIQUID_PRIVATE_KEY")

    if private_key.startswith("0x"):
        private_key = private_key[2:]

    wallet = Account.from_key(private_key)
    account_address = config.get("account_address") or wallet.address

    network_name = (network or os.getenv("HYPERLIQUID_NETWORK") or "testnet").lower()
    if network_name == "mainnet":
        base_url = constants.MAINNET_API_URL
    else:
        base_url = constants.TESTNET_API_URL

    info = Info(
        base_url=base_url,
        skip_ws=True,
        meta=None,
        spot_meta=None,
        perp_dexs=None,
        timeout=None,
    )

    exchange = Exchange(
        wallet=wallet,
        base_url=base_url,
        account_address=account_address,
        vault_address=config.get("vault_address"),
    )
    return exchange, info


def place_market_order(exchange: Exchange, coin: str, is_buy: bool, size: float, slippage: float = 0.01) -> dict:
    print(f"Submitting {'buy' if is_buy else 'sell'} order for {size} {coin}...")
    result = exchange.market_open(coin, is_buy, size, None, slippage)
    print(json.dumps(result, indent=2))
    return result