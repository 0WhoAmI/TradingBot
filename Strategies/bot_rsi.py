from engine import TradingEngine


def rsi_strategy(df):
    # Ręczne wyliczanie RSI (14 okresów) zgodne ze wzorem J. W. Wildera
    delta = df['close'].diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.ewm(com=14 - 1, min_periods=14).mean()
    avg_loss = loss.ewm(com=14 - 1, min_periods=14).mean()

    rs = avg_gain / avg_loss
    df['rsi'] = 100 - (100 / (1 + rs))

    last = df.iloc[-1]
    prev = df.iloc[-2]

    # Przebicie poziomu 30 od dołu (koniec paniki) -> KUP
    if prev['rsi'] <= 30 and last['rsi'] > 30:
        return 'BUY'
    # Przebicie poziomu 70 od góry (koniec euforii) -> SPRZEDAJ
    elif prev['rsi'] >= 70 and last['rsi'] < 70:
        return 'SELL'
    return 'HOLD'


if __name__ == '__main__':
    bot = TradingEngine(name="Bot_RSI", strategy_func=rsi_strategy, initial_usdt=10000.0)
    bot.run()