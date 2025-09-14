import time
import pandas as pd
import yfinance as yf
import requests

TELEGRAM_TOKEN = '8146653675:AAF_uOWIkdqcFvxvECipAiN7XdP-8epAX_I'
CHAT_ID = '7883317229'

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    params = {'chat_id': CHAT_ID, 'text': message}
    requests.get(url, params=params)

def fetch_yahoo(symbol, interval='15m', period='2d'):
    df = yf.download(tickers=symbol, interval=interval, period=period, progress=False)
    if df is not None and not df.empty:
        df['close'] = df['Close'].astype(float)
        return df
    return None

def compute_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

SYMBOLS = [('BTC-USD', 'BTCUSD'), ('XAUUSD=X', 'XAUUSD')]

def main():
    last_bar_time = {}
    while True:
        for yf_sym, name in SYMBOLS:
            df = fetch_yahoo(yf_sym)
            if df is None:
                continue
            close = df['close']
            rsi = compute_rsi(close)
            rsi_prev = rsi.iloc[-2]
            rsi_curr = rsi.iloc[-1]
            bar_time = df.index[-1]
            if last_bar_time.get(name) == bar_time:
                continue
            if rsi_prev > 75 and rsi_curr <= 75:
                send_telegram(f"⚠️ SHORT Alert! RSI at {rsi_curr:.2f} on {name}")
            elif rsi_prev < 25 and rsi_curr >= 25:
                send_telegram(f"✅ LONG Alert! RSI at {rsi_curr:.2f} on {name}")
            else:
                send_telegram(f"No crossover detected for {name} at {bar_time}")
            last_bar_time[name] = bar_time
        time.sleep(300) # 5 min

if __name__ == "__main__":
    main()
