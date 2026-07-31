import utils.trade_utils

load_config = utils.trade_utils.load_config
build_exchange = utils.trade_utils.build_exchange
place_market_order = utils.trade_utils.place_market_order

def main() -> None:
    config = load_config()
    exchange, info = build_exchange(config, network="mainnet")

    print(f"Wallet address: {exchange.wallet.address}")
    print(f"Using base URL: {exchange.base_url}")

    try:
        state = info.user_state(exchange.wallet.address)
        spot_state = info.spot_user_state(exchange.wallet.address)
        portfolio = info.portfolio(exchange.wallet.address)

        print("perp state:", state)
        print("spot state:", spot_state)
        print("portfolio:", portfolio)
    except Exception as exc:
        print(f"Could not fetch wallet state: {exc}")


if __name__ == "__main__":
    main()
