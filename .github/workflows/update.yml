import json, time, yfinance as yf

etf = yf.Ticker("ACWI").history(period="60d", interval="1h", prepost=True, auto_adjust=False).dropna()
daily = yf.Ticker("ACWI").history(period="1mo", auto_adjust=False)["Close"]

ratio = 7.16  # fallback: index level / ETF price
try:
    idx = yf.Ticker("^892400-USD-STRD").history(period="1mo")["Close"].dropna()
    a = {d.date(): v for d, v in daily.items()}
    pairs = [v / a[d.date()] for d, v in idx.items() if d.date() in a]
    if pairs and 6.5 < pairs[-1] < 8:
        ratio = pairs[-1]
except Exception as e:
    print("Index unavailable, using fallback ratio:", e)

bars, now = [], time.time()
for t, r in etf.iterrows():
    ts = int(t.timestamp())
    if ts + 3600 > now:  # skip the candle that is still forming
        continue
    o, h, l, c = (float(r[k]) * ratio for k in ("Open", "High", "Low", "Close"))
    if bars and abs(c / bars[-1]["c"] - 1) > 0.08:  # bad tick
        continue
    h = min(h, max(o, c) * 1.015)  # trim stray extended-hours wicks
    l = max(l, min(o, c) * 0.985)
    bars.append(dict(t=ts, o=o, h=h, l=l, c=c, v=float(r["Volume"])))

if len(bars) < 50:
    raise SystemExit("Too few candles; keeping the last published site")
with open("data.json", "w") as f:
    json.dump(dict(updated=int(now), bars=bars), f)
