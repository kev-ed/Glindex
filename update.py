import json, time, yfinance as yf

etf = yf.Ticker("ACWI").history(period="6mo", interval="1h", prepost=True, auto_adjust=False).dropna()
es = yf.Ticker("ES=F").history(period="6mo", interval="1h").dropna()  # trades almost 24 hours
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

now = time.time()

def by_hour(frame, skip_flat):
    out = {}
    for t, r in frame.iterrows():
        ts = int(t.timestamp())
        o, h, l, c = (float(r[k]) for k in ("Open", "High", "Low", "Close"))
        if ts + 3600 > now or (skip_flat and h == l):  # forming, or no real trading
            continue
        key = ts - ts % 3600
        if key in out:
            out[key].update(h=max(h, out[key]["h"]), l=min(l, out[key]["l"]), c=c)
        else:
            out[key] = dict(o=o, h=h, l=l, c=c)
    return out

a, f_ = by_hour(etf, True), by_hour(es, False)
bars, link = [], None
for t in sorted(set(a) | set(f_)):
    if t in a:
        x, scale = a[t], ratio
        if t in f_:
            link = x["c"] * ratio / f_[t]["c"]
    elif link:
        x, scale = f_[t], link  # futures movement from the last ETF price
    else:
        continue
    o, h, l, c = (x[k] * scale for k in "ohlc")
    if bars and abs(c / bars[-1]["c"] - 1) > 0.08:  # bad tick
        continue
    h = min(h, max(o, c) * 1.015)  # trim stray wicks
    l = max(l, min(o, c) * 0.985)
    bars.append(dict(t=t, o=o, h=h, l=l, c=c))

if len(bars) < 300:
    raise SystemExit("Too few candles; keeping the last published site")
with open("data.json", "w") as f:
    json.dump(dict(updated=int(now), bars=bars), f)
