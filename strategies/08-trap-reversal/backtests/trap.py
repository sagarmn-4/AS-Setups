"""Trap reversal backtest: BTC and ETH, 15-minute candles, Binance USDT futures.

    python trap.py            download missing candles, then print the results
    python trap.py trades     also print every trade of the last month

Rules are in ../README.md. The sell is the buy on mirrored (negated) prices.
Everything uses closed candles: a swing counts only once the candles after it
have closed. Entry at the next candle's open. If a candle touches the stop and
a target, the stop counts first. Fees: 0.05% taker (entry, stop), 0.02% maker
(targets), plus 18% GST. Slippage and funding are not counted. Needs numpy.
"""
import bisect
import os
import sys
import urllib.error
import urllib.request
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
URL = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/futures/um/{0}/klines/{1}/15m/{1}-15m-{2}.zip"
FIRST_MONTH, LAST_DAY = "2023-01", "2026-12-26"

DAY = 96                    # 15-minute candles
SWING, HOUR_SWING = 2, 3    # candles on each side of a swing, 15 minute and 1 hour
NEAR, BEYOND = 0.0025, 0.01  # a level counts as reached from 0.25% before it to 1% past it
LOOKBACK = 14 * DAY         # how far back levels and targets are taken from
EXPIRY = DAY                # each stage of the setup must come within 24 hours
MIN_R = 1.5                 # nearest target allowed
TAKER, MAKER = 0.0005 * 1.18, 0.0002 * 1.18
PERIODS = (("last month", "2026-11-27"), ("last 12 months", "2025-12-27"), ("since Feb 2023", "2023-02-01"))


def load(symbol):
    """Rows of (open time in ms UTC, open, high, low, close)."""
    os.makedirs(DATA, exist_ok=True)
    last = np.datetime64(LAST_DAY)
    months = np.arange(np.datetime64(FIRST_MONTH), last.astype("datetime64[M]"))
    days = np.arange(last.astype("datetime64[M]").astype("datetime64[D]"), last + np.timedelta64(1, "D"))
    rows = []
    for kind, stamps in (("monthly", months), ("daily", days)):
        for stamp in stamps:
            url = URL.format(kind, symbol, stamp)
            path = os.path.join(DATA, url.rsplit("/", 1)[1])
            if not os.path.exists(path):
                urllib.request.urlretrieve(url, path + ".part")
                os.replace(path + ".part", path)
            with zipfile.ZipFile(path) as z:
                lines = z.read(z.namelist()[0]).decode().splitlines()
            rows += [[float(v) for v in ln.split(",")[:5]] for ln in lines if ln[0].isdigit()]
    bars = np.array(rows)
    if (np.diff(bars[:, 0]) != 900_000).any():
        raise ValueError(f"{symbol}: candles missing or repeated")
    return bars


def swings(values, n):
    """Indexes whose value is the lowest of the n candles on each side."""
    w = np.lib.stride_tricks.sliding_window_view(values, 2 * n + 1)
    return np.flatnonzero(w[:, n] <= w.min(axis=1)) + n


class Side:
    """One direction, seen as a buy (prices are negated for the sell)."""

    def __init__(self, bars, sign):
        self.sign = sign
        self.o, self.c = bars[:, 1] * sign, bars[:, 4] * sign
        self.h, self.l = (bars[:, 2], bars[:, 3]) if sign > 0 else (-bars[:, 3], -bars[:, 2])
        self.lows, self.highs = swings(self.l, SWING), swings(-self.h, SWING)
        # 1 hour swings, with the 15 minute candle at whose close each one is known
        start = int(np.flatnonzero(bars[:, 0] % 3_600_000 == 0)[0])
        hours = (len(bars) - start) // 4
        cut = slice(start, start + hours * 4)
        low1h, high1h = self.l[cut].reshape(-1, 4).min(axis=1), self.h[cut].reshape(-1, 4).max(axis=1)

        def known(idx):
            return start + (idx + HOUR_SWING) * 4 + 3
        i = swings(low1h, HOUR_SWING)
        self.levels = (known(i), low1h[i])
        i = swings(-high1h, HOUR_SWING)
        self.high1h = (start + i * 4 + 3, known(i), high1h[i])

    def turn(self, i, after, floor):
        """Swing high to beat at candle i: the latest one after `after` that a higher low has followed."""
        b = bisect.bisect_right(self.lows, i - SWING)
        for low in self.lows[:b][::-1]:
            if low <= after:
                return None
            if self.l[low] > floor:
                k = bisect.bisect_left(self.highs, low) - 1
                return self.h[self.highs[k]] if k >= 0 and self.highs[k] > after else None
        return None

    def signals(self):
        """(signal candle, pullback stop, trap stop), entry at the next candle's open."""
        found = {}
        times, prices = self.levels
        for f in self.lows:
            low = self.l[f]
            if f < DAY or low > self.l[f - DAY:f].min():
                continue
            a, b = np.searchsorted(times, (f - LOOKBACK, f))
            level = prices[a:b]
            size = np.abs(level)
            if not ((low <= level + NEAR * size) & (low >= level - BEYOND * size)).any():
                continue
            hit = self.follow(f, low)
            if hit:
                found.setdefault(hit[0], hit)
        return [found[k] for k in sorted(found)]

    def follow(self, f, low):
        n = len(self.c)
        # first change of character
        for i in range(f + SWING, min(f + EXPIRY, n)):
            if self.l[i] < low:
                return None
            top = self.turn(i, f, low)
            if top is not None and self.h[i] > top:
                break
        else:
            return None
        # trap
        near, limit = low + NEAR * abs(low), low - BEYOND * abs(low)
        for i in range(i + 1, min(i + 1 + EXPIRY, n)):
            if self.l[i] <= near:
                break
        else:
            return None
        # second change of character
        x = i
        for i in range(i, min(i + EXPIRY, n)):
            if self.l[i] < self.l[x]:
                x = i
            if self.l[x] < limit:
                return None
            top = self.turn(i, x, self.l[x])
            if top is not None and self.c[i] > top:
                break
        else:
            return None
        # pullback, then a candle closing above the previous candle's high
        turned, pulled = i, False
        for i in range(turned + 1, min(turned + 1 + EXPIRY, n - 1)):
            if self.l[i] < self.l[x]:
                return None
            if self.c[i] < self.o[i]:
                pulled = True
            elif pulled and self.c[i] > self.h[i - 1]:
                return i, self.l[turned + 1:i + 1].min(), self.l[x]
        return None

    def targets(self, s, entry, risk):
        """T1, T2: next 15 minute swing highs price has not passed since. T3: next such 1 hour swing."""
        def untouched(idx, price):
            keep, top = [], -np.inf
            peak = np.maximum.accumulate(self.h[s - LOOKBACK:s + 1][::-1])[::-1]
            for i, p in zip(idx, price):
                later = i + 1 - (s - LOOKBACK)
                top = peak[later] if later < len(peak) else -np.inf
                if p > top:
                    keep.append(p)
            return sorted(keep)
        a, b = bisect.bisect_left(self.highs, s - LOOKBACK), bisect.bisect_right(self.highs, s - SWING)
        near = [p for p in untouched(self.highs[a:b], self.h[self.highs[a:b]]) if p >= entry + MIN_R * risk][:2]
        while len(near) < 2:    # price at a 14 day extreme: no level left above
            near.append((near[-1] if near else entry + (MIN_R - 1) * risk) + risk)
        end, known, price = self.high1h
        keep = (end >= s - LOOKBACK) & (known <= s)
        far = [p for p in untouched(end[keep], price[keep]) if p > near[1]]
        return near + [far[0] if far else near[1] + risk]


def simulate(bars, wide=False, sides=(1, -1)):
    """One trade at a time. Results are per coin, in price points."""
    todo = []
    for sign in sides:
        side = Side(bars, sign)
        todo += [(s, sign, side, trap if wide else pull) for s, pull, trap in side.signals()]
    trades, free = [], 0
    for s, sign, side, stop in sorted(todo, key=lambda t: t[0]):
        e = s + 1
        if e < max(free, LOOKBACK + 1):
            continue
        entry = side.o[e]
        risk = entry - stop
        if risk <= 0:
            continue
        targets = side.targets(s, entry, risk)
        gross, fees, hits, now, i = 0.0, TAKER * abs(entry), 0, stop, e
        while i < len(bars):
            if side.l[i] <= now:
                out = min(side.o[i], now)
                left = (3 - hits) / 3
                gross += left * (out - entry)
                fees += left * TAKER * abs(out)
                break
            while hits < 3 and side.h[i] >= targets[hits]:
                gross += (targets[hits] - entry) / 3
                fees += MAKER * abs(targets[hits]) / 3
                hits += 1
                if hits == 2:
                    now = entry
            if hits == 3:
                break
            i += 1
        else:
            gross += (3 - hits) / 3 * (side.c[-1] - entry)     # still open: valued at the last close
            i = len(bars) - 1
        trades.append(dict(signal=s, entry_i=e, exit_i=i, sign=sign, entry=abs(entry), stop=abs(stop),
                           targets=[abs(t) for t in targets], risk=risk, hits=hits, gross=gross, fees=fees,
                           net=gross - fees, time=int(bars[e, 0]), out=int(bars[i, 0])))
        free = i + 1
    return trades


def summary(trades):
    net = np.array([t["net"] / t["entry"] for t in trades])
    r = np.array([t["net"] / t["risk"] for t in trades])
    curve = np.r_[0, np.cumsum(net)]
    wins, losses = net[net > 0].sum(), -net[net <= 0].sum()
    return dict(n=len(net), won=(net > 0).mean(), gross=sum(t["gross"] / t["entry"] for t in trades),
                fees=sum(t["fees"] / t["entry"] for t in trades), net=net.sum(), r=r.sum(),
                pf=wins / losses if losses else float("inf"),
                drop=(np.maximum.accumulate(curve) - curve).max(),
                buys=sum(n for n, t in zip(net, trades) if t["sign"] > 0),
                sells=sum(n for n, t in zip(net, trades) if t["sign"] < 0))


def ist(ms):
    return str(np.datetime64(ms + 19_800_000, "ms"))[:16].replace("T", " ")


def main():
    show = "trades" in sys.argv[1:]
    print("Percentages are of the position size, added up over the trades.")
    for symbol in ("BTCUSDT", "ETHUSDT"):
        bars = load(symbol)
        for wide in (False, True):
            trades = simulate(bars, wide)
            for name, start in PERIODS:
                since = np.datetime64(start, "ms").astype(np.int64)
                part = [t for t in trades if t["time"] >= since]
                label = f"{symbol[:3]} {'trap stop    ' if wide else 'pullback stop'} {name:15}"
                if not part:
                    print(label, "no trades")
                    continue
                m = summary(part)
                print(f"{label} {m['n']:4} trades, won {m['won']:.0%}, gross {m['gross']:+.2%}, fees {m['fees']:.2%}, "
                      f"net {m['net']:+.2%} ({m['r']:+.1f}R), PF {m['pf']:.2f}, worst drop {m['drop']:.2%}, "
                      f"buys {m['buys']:+.2%}, sells {m['sells']:+.2%}")
                if show and name == "last month":
                    for t in part:
                        print(f"    {'BUY ' if t['sign'] > 0 else 'SELL'} in {ist(t['time'])} at {t['entry']:,.1f}, "
                              f"stop {t['stop']:,.1f}, targets {', '.join(f'{x:,.1f}' for x in t['targets'])}, "
                              f"out {ist(t['out'])}, targets hit {t['hits']}, net {t['net']:+,.1f} points")


if __name__ == "__main__":
    main()
