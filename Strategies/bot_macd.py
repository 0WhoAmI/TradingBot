from engine import TradingEngine


def macd_strategy(df):
    # Obliczanie linii MACD (Różnica między EMA 12 a EMA 26)
    df['ema_12'] = df['close'].ewm(span=12, adjust=False).mean()
    df['ema_26'] = df['close'].ewm(span=26, adjust=False).mean()
    df['macd_line'] = df['ema_12'] - df['ema_26']

    # Obliczanie linii Sygnału (EMA 9 z linii MACD)
    df['signal_line'] = df['macd_line'].ewm(span=9, adjust=False).mean()

    last = df.iloc[-1]
    prev = df.iloc[-2]

    # MACD przebija Signal od dołu -> KUP
    if prev['macd_line'] <= prev['signal_line'] and last['macd_line'] > last['signal_line']:
        return 'BUY'
    # MACD przebija Signal od góry -> SPRZEDAJ
    elif prev['macd_line'] >= prev['signal_line'] and last['macd_line'] < last['signal_line']:
        return 'SELL'
    return 'HOLD'


if __name__ == '__main__':
    bot = TradingEngine(name="Bot_MACD", strategy_func=macd_strategy, initial_usdt=10000.0)
    bot.run()