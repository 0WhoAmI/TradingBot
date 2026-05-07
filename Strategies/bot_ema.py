from engine import TradingEngine


def ema_strategy(df):
    # Wyliczanie EMA przy użyciu metody .ewm() w Pandas
    df['ema_short'] = df['close'].ewm(span=5, adjust=False).mean()
    df['ema_long'] = df['close'].ewm(span=20, adjust=False).mean()

    last = df.iloc[-1]
    prev = df.iloc[-2]

    if prev['ema_short'] <= prev['ema_long'] and last['ema_short'] > last['ema_long']:
        return 'BUY'
    elif prev['ema_short'] >= prev['ema_long'] and last['ema_short'] < last['ema_long']:
        return 'SELL'
    return 'HOLD'


if __name__ == '__main__':
    bot = TradingEngine(name="Bot_EMA", strategy_func=ema_strategy, initial_usdt=10000.0)
    bot.run()