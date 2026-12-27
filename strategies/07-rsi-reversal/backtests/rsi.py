"""SN RSI backtest: BTC, 15-minute candles, Binance USDT futures.

    python rsi.py            download missing months, then print the results
    python rsi.py trades     also print the last 20 trades

The candle where RSI 14 closes at or above 70 from below is the sell alert
candle. SELL when RSI later closes below that candle's RSI. BUY is the mirror:
alert at or below 25, buy when RSI closes above the alert candle's RSI. Entry at the next candle's open, fixed
400 point target and stop, one trade at a time. If a candle touches both
levels, the stop counts first. Fees: 0.05% taker, 0.02% maker (target), plus
18% GST. Slippage and funding are not counted. Needs numpy.
"""
import os
import sys
import urllib.request
import zipfile

import numpy as np

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
URL = ("https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/futures/um/monthly/klines/"
       "BTCUSDT/15m/BTCUSDT-15m-{}.zip")
FIRST, LAST = (2023, 1), (2026, 11)
SELL, BUY, LENGTH = 70, 25, 14
TARGET, STOP = 400, 400
TAKER, MAKER = 0.0005 * 1.18, 0.0002 * 1.18
WARMUP = 600
YEAR_START = np.datetime64("2025-12-01T00:00", "ms").astype(np.int64)


def months():
    y, m = FIRST
    while (y, m) <= LAST:
        yield f"{y}-{m:02d}"
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)


def candles():
    """Rows of open time (ms), open, high, low, close."""
    os.makedirs(DATA, exist_ok=True)
    rows = []
    for month in months():
        path = os.path.join(DATA, f"{month}.zip")
        if not os.path.exists(path):
            urllib.request.urlretrieve(URL.format(month), path + ".part")
            os.replace(path + ".part", path)
        with zipfile.ZipFile(path) as z:
            for line in z.read(z.namelist()[0]).decode().splitlines():
                if line[0].isdigit():
                    rows.append([float(x) for x in line.split(",")[:5]])
    return np.array(rows)


def rma(x, n):
    out = np.empty(len(x))
    v = x[:n].mean()
    out[:n] = v
    for i in range(n, len(x)):
        v += (x[i] - v) / n
        out[i] = v
    return out


def rsi(close):
    d = np.diff(close, prepend=close[0])
    up, down = rma(np.maximum(d, 0), LENGTH), rma(np.maximum(-d, 0), LENGTH)
    return 100 * up / np.maximum(up + down, 1e-12)


def signals(r):
    """Rows of entry candle index, side, alert candle index."""
    out, sell, buy = [], None, None
    for i in range(1, len(r)):
        if sell is None:
            if r[i - 1] < SELL <= r[i]:
                sell = i
        elif r[i] < r[sell]:
            out.append((i, -1, sell))
            sell = None
        if buy is None:
            if r[i - 1] > BUY >= r[i]:
                buy = i
        elif r[i] > r[buy]:
            out.append((i, 1, buy))
            buy = None
    return out


def backtest(a):
    """Rows of entry index, exit index, side, entry price, gross points, fee points."""
    t, o, h, l, c = a.T
    trades, free = [], 0
    for i, side, _ in signals(rsi(c)):
        j = i + 1
        if i < WARMUP or j >= len(a) or j < free:
            continue
        entry = o[j]
        stop, target = entry - side * STOP, entry + side * TARGET
        for k in range(j, len(a)):
            if (l[k] <= stop) if side > 0 else (h[k] >= stop):
                px, fee = (min(stop, o[k]) if side > 0 else max(stop, o[k])), TAKER
                break
            if (h[k] >= target) if side > 0 else (l[k] <= target):
                px, fee = target, MAKER
                break
        else:
            break
        trades.append((j, k, side, entry, side * (px - entry), entry * TAKER + px * fee))
        free = k + 1
    return np.array(trades)


def main():
    a = candles()
    t = backtest(a)
    net = t[:, 4] - t[:, 5]
    recent = a[t[:, 0].astype(int), 0] >= YEAR_START
    print("| Period | Trades | Won | Gross points | Fee points | Net points | Shorts net | Longs net |")
    print("|---|---|---|---|---|---|---|---|")
    for name, m in (("Jan 2023 to Nov 2026", np.ones(len(t), bool)), ("Dec 2025 to Nov 2026", recent)):
        s = t[m, 2] < 0
        print(f"| {name} | {m.sum():,} | {100 * (t[m, 4] > 0).mean():.1f}% | {t[m, 4].sum():,.0f} | {t[m, 5].sum():,.0f} | "
              f"{net[m].sum():,.0f} | {net[m][s].sum():,.0f} | {net[m][~s].sum():,.0f} |")
    if sys.argv[1:] == ["trades"]:
        for x, n in zip(t[-20:], net[-20:]):
            print(a[int(x[0]), 0].astype("datetime64[ms]"), "BUY " if x[2] > 0 else "SELL", x[3], f"{n:+.1f}")


if __name__ == "__main__":
    main()
