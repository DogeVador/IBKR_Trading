import asyncio

try:
    asyncio.get_running_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

from ib_insync import IB, Stock
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def fetch_aapl_data():
    """Fetch historical data for AAPL"""
    ib = IB()
    ib.connect('127.0.0.1', 4002, clientId=1)

    contract = Stock('AAPL', 'SMART', 'USD')

    bars = ib.reqHistoricalData(
        contract,
        endDateTime='',
        durationStr='90 D',      # last 90 days for more data
        barSizeSetting='1 day',
        whatToShow='TRADES',
        useRTH=True,
        formatDate=1
    )

    # Convert to DataFrame
    df = pd.DataFrame([{
        'date': bar.date,
        'open': bar.open,
        'high': bar.high,
        'low': bar.low,
        'close': bar.close,
        'volume': bar.volume
    } for bar in bars])

    df.set_index('date', inplace=True)
    ib.disconnect()
    return df

def calculate_signals(df, short_window=5, long_window=20):
    """Calculate moving average crossover signals"""
    df = df.copy()

    # Calculate moving averages with min_periods=1 to avoid NaN for early dates
    df['short_ma'] = df['close'].rolling(window=short_window, min_periods=1).mean()
    df['long_ma'] = df['close'].rolling(window=long_window, min_periods=1).mean()

    # Generate signals
    df['signal'] = 0
    df.loc[df['short_ma'] > df['long_ma'], 'signal'] = 1  # Buy signal
    df.loc[df['short_ma'] < df['long_ma'], 'signal'] = -1  # Sell signal

    # Calculate signal changes (entries/exits)
    df['position'] = df['signal'].shift(1).fillna(0)
    df['position_change'] = df['position'].diff().fillna(0)

    return df

def backtest_strategy(df, initial_capital=10000):
    """Backtest the trading strategy"""
    df = df.copy()
    df = df.dropna()  # Remove rows with NaN values

    # Initialize portfolio
    cash = initial_capital
    position = 0  # Number of shares
    portfolio_value = initial_capital
    trades = []

    for idx, row in df.iterrows():
        signal = row['signal']
        price = row['close']

        # Execute trades based on signal changes
        if row['position_change'] > 0 and position == 0:  # Buy signal
            shares_to_buy = cash // price
            if shares_to_buy > 0:
                cost = shares_to_buy * price
                cash -= cost
                position += shares_to_buy
                trades.append({
                    'date': idx,
                    'type': 'BUY',
                    'price': price,
                    'shares': shares_to_buy,
                    'value': cost
                })

        elif row['position_change'] < 0 and position > 0:  # Sell signal
            value = position * price
            cash += value
            trades.append({
                'date': idx,
                'type': 'SELL',
                'price': price,
                'shares': position,
                'value': value
            })
            position = 0

        # Update portfolio value
        portfolio_value = cash + (position * price)
        df.loc[idx, 'portfolio_value'] = portfolio_value
        df.loc[idx, 'cash'] = cash
        df.loc[idx, 'position'] = position

    # Calculate returns
    df['returns'] = df['portfolio_value'].pct_change()
    df['cumulative_returns'] = (1 + df['returns']).cumprod() - 1

    # Calculate buy and hold returns for comparison
    initial_price = df['close'].iloc[0]
    final_price = df['close'].iloc[-1]
    buy_hold_return = (final_price - initial_price) / initial_price

    return df, trades, buy_hold_return

def plot_results(df):
    """Plot the backtesting results"""
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10))

    # Plot price and moving averages
    ax1.plot(df.index, df['close'], label='Close Price', alpha=0.7)
    ax1.plot(df.index, df['short_ma'], label='Short MA (5)', alpha=0.7)
    ax1.plot(df.index, df['long_ma'], label='Long MA (20)', alpha=0.7)
    ax1.set_title('AAPL Price and Moving Averages')
    ax1.legend()
    ax1.grid(True)

    # Plot signals
    ax2.plot(df.index, df['close'], label='Close Price', alpha=0.7)
    buy_signals = df[df['position_change'] > 0]
    sell_signals = df[df['position_change'] < 0]
    ax2.scatter(buy_signals.index, buy_signals['close'], marker='^', color='green', label='Buy Signal', s=100)
    ax2.scatter(sell_signals.index, sell_signals['close'], marker='v', color='red', label='Sell Signal', s=100)
    ax2.set_title('Trading Signals')
    ax2.legend()
    ax2.grid(True)

    # Plot portfolio value
    ax3.plot(df.index, df['portfolio_value'], label='Strategy Portfolio Value', linewidth=2)
    buy_hold_value = df['close'] / df['close'].iloc[0] * 10000
    ax3.plot(df.index, buy_hold_value, label='Buy & Hold Portfolio Value', alpha=0.7, linestyle='--')
    ax3.set_title('Portfolio Value Comparison')
    ax3.legend()
    ax3.grid(True)

    plt.tight_layout()
    plt.show()

def main():
    print("Fetching AAPL data...")
    df = fetch_aapl_data()
    print(f"Fetched {len(df)} data points")

    print("Calculating signals...")
    df_with_signals = calculate_signals(df)

    print("Backtesting strategy...")
    df_backtest, trades, buy_hold_return = backtest_strategy(df_with_signals)

    # Print results
    print("\n=== BACKTEST RESULTS ===")
    print(f"Initial Capital: $10,000")
    print(".2f")
    print(".2f")
    print(".2f")
    print(f"Buy & Hold Return: {buy_hold_return:.2%}")
    print(f"Number of Trades: {len(trades)}")

    if trades:
        print("\nTrade History:")
        for trade in trades[:10]:  # Show first 10 trades
            print(f"{trade['date'].strftime('%Y-%m-%d')}: {trade['type']} {trade['shares']} shares @ ${trade['price']:.2f} = ${trade['value']:.2f}")
        if len(trades) > 10:
            print(f"... and {len(trades) - 10} more trades")

    # Plot results
    try:
        plot_results(df_backtest)
    except Exception as e:
        print(f"Could not display plot: {e}")

if __name__ == "__main__":
    main()