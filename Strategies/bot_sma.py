from engine import TradingEngine


def sma_strategy(df):
    df['sma_short'] = df['close'].rolling(window=5).mean()
    df['sma_long'] = df['close'].rolling(window=20).mean()

    last = df.iloc[-1]
    prev = df.iloc[-2]

    if prev['sma_short'] <= prev['sma_long'] and last['sma_short'] > last['sma_long']:
        return 'BUY'
    elif prev['sma_short'] >= prev['sma_long'] and last['sma_short'] < last['sma_long']:
        return 'SELL'
    return 'HOLD'


if __name__ == '__main__':
    bot = TradingEngine(name="Bot_SMA", strategy_func=sma_strategy, initial_usdt=10000.0)
    bot.run()