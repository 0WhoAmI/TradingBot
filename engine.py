import ccxt
import pandas as pd
import time
from datetime import datetime


class TradingEngine:
    def __init__(self, name, strategy_func, initial_usdt, symbol='BTC/USDT', timeframe='15m', trade_size=0.001):
        self.name = name
        self.strategy_func = strategy_func  # Funkcja ze strategią przekazana z innego pliku
        self.initial_usdt = initial_usdt
        self.usdt_balance = initial_usdt
        self.btc_balance = 0.0
        self.symbol = symbol
        self.timeframe = timeframe
        self.trade_size = trade_size
        self.in_position = False
        self.trades_count = 0

        # Konfiguracja giełdy
        self.exchange = ccxt.binance({'enableRateLimit': True, 'options': {'defaultType': 'spot'}})
        self.exchange.set_sandbox_mode(True)

    def fetch_data(self, limit=100):
        """Pobiera dane OHLCV z giełdy"""
        bars = self.exchange.fetch_ohlcv(self.symbol, timeframe=self.timeframe, limit=limit)
        df = pd.DataFrame(bars, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        return df

    def run(self):
        """Uruchamia główną pętlę bota"""
        start_time = datetime.now()
        last_summary_time = time.time()
        SUMMARY_INTERVAL = 300  # Raport co 5 minut (300 sekund)

        print(f"[{start_time.strftime('%Y-%m-%d %H:%M:%S')}] 🚀 Uruchamianie bota: {self.name}")
        print(f"💰 Kapitał początkowy: {self.initial_usdt:.2f} USDT\n")

        while True:
            try:
                df = self.fetch_data()

                # Obliczenie sygnału na podstawie przekazanej strategii
                signal = self.strategy_func(df)
                current_price = df.iloc[-1]['close']
                now_str = datetime.now().strftime('%H:%M:%S')

                # Logika Kupna
                if signal == 'BUY' and not self.in_position:
                    cost = self.trade_size * current_price
                    if self.usdt_balance >= cost:
                        self.usdt_balance -= cost
                        self.btc_balance += self.trade_size
                        self.in_position = True
                        self.trades_count += 1
                        print(f"🟢 [{self.name}] [{now_str}] KUPIONO {self.trade_size} BTC po {current_price:.2f} USDT")

                # Logika Sprzedaży
                elif signal == 'SELL' and self.in_position:
                    revenue = self.trade_size * current_price
                    if self.btc_balance >= self.trade_size:
                        self.usdt_balance += revenue
                        self.btc_balance -= self.trade_size
                        self.in_position = False
                        self.trades_count += 1
                        print(
                            f"🔴 [{self.name}] [{now_str}] SPRZEDANO {self.trade_size} BTC po {current_price:.2f} USDT")

                # Raportowanie PnL
                current_time = time.time()
                if current_time - last_summary_time >= SUMMARY_INTERVAL:
                    uptime_str = str(datetime.now() - start_time).split('.')[0]
                    crypto_value = self.btc_balance * current_price
                    current_portfolio_value = self.usdt_balance + crypto_value
                    pnl = current_portfolio_value - self.initial_usdt
                    pnl_percent = (pnl / self.initial_usdt) * 100
                    pnl_symbol = "📈 ZYSK" if pnl >= 0 else "📉 STRATA"

                    print(f"\n{'=' * 45}")
                    print(f"📊 RAPORT: {self.name}")
                    print(f"⏱️ Czas: {uptime_str} | 🔄 Transakcje: {self.trades_count}")
                    print("-" * 45)
                    print(f"💵 Gotówka (USDT): {self.usdt_balance:.4f}")
                    print(f"🪙 Posiadane BTC:  {self.btc_balance:.6f} (~{crypto_value:.2f} USDT)")
                    print("-" * 45)
                    print(f"💰 Wycena łączna:  {current_portfolio_value:.2f} USDT")
                    print(f"🚀 Start:          {self.initial_usdt:.2f} USDT")
                    print(f"{pnl_symbol}: {pnl:.4f} USDT ({pnl_percent:.4f}%)")
                    print(f"{'=' * 45}\n")

                    last_summary_time = current_time

                time.sleep(10)

            except Exception as e:
                print(f"⚠️ [{self.name}] Błąd: {e}")
                time.sleep(10)