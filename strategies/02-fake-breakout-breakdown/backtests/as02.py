"""AS 02 Fake breakout / breakdown: first Python backtest (rules from the sheet "Fake Breakout / Breakdown Setup").

    python as02.py            BTC, picks the score on 2024-2025 and checks it on 2026

Buy (sell is the mirror image), on the 15m chart, Tide = 4h, Wave = 1h (previous closed bar):
  required  4h Bollinger Band not challenged on the downside; 1h close in the lower half of the band;
            a 15m candle breaks below the lowest low of the previous 10 candles (the fake breakdown candle);
            the next candle breaks above that candle's high (entry: buy stop at the breakdown candle's high, one candle).
  scored    close back above the previous low, lower band BKP, bullish reversal candle, Heikin Ashi red to green,
            MACD uptick, RSI above 40, stochastic up-cross, DI converging / crossing up, bullish RSI divergence,
            significant fall before the bottom, enough time since the previous bottom.
  not coded no volume in the candle files (volume and shakeout items of the sheet).
  stop      breakdown candle's low minus 0.12%.   exits: "R" = T1/T2/T3 at 1R/2R/3R (25/25/50, stop to entry after T2)
            or "HA" = exit at the open after a Heikin Ashi flip against the trade.
  The AS 01 'best setting' is the R exit with the stop moved to the T1 level after T2 (t2Lock=1), used as default here.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "backtest_app"))
import as01 as A  # noqa: E402
import engine  # noqa: E402

P2 = dict(prevN=50, bufPct=0.12, rsiBuy=40, rsiSell=60, fallAtr=2.0, gapBars=8, divLook=30, minConf=3, qty=0.3,
          exit="R", t2Lock=1.0, needFall=True, takerPct=0.040, gstPct=18.0)
NSCORE = 10
NAMES = ["Close back", "Band", "Candle", "HA", "MACD", "RSI", "Stoch", "DI", "Div", "Fall"]


def tf_prepare(d15, tf, p=None):
    """Indicator arrays for entry timeframe tf ('15m' or '1h'); 1h candles are built from the 15m ones."""
    p = p or P2
    if tf == "15m":
        return prepare2(d15, p)
    orig = engine.agg

    def agg1h(d, sec):                       # engine.agg builds from 15m candles; here the base candles are 1h
        need = sec // 3600
        key = d["t"] // sec
        out = {k: [] for k in ("t", "o", "h", "l", "c")}
        i, n = 0, len(key)
        while i < n:
            j = i
            while j < n and key[j] == key[i]:
                j += 1
            if j - i == need:
                out["t"].append(int(key[i] * sec)); out["o"].append(d["o"][i]); out["h"].append(d["h"][i:j].max())
                out["l"].append(d["l"][i:j].min()); out["c"].append(d["c"][j - 1])
            i = j
        return {k: np.array(v, dtype=np.int64 if k == "t" else float) for k, v in out.items()}
    d60 = orig(d15, 3600)
    engine.agg = agg1h
    try:
        return prepare2(d60, p)
    finally:
        engine.agg = orig


def prepare2(d15, p):
    x = A.prepare(d15, A.P)
    t, o, h, l, c, n = x["t"], x["o"], x["h"], x["l"], x["c"], x["n"]
    d1 = engine.agg(d15, A.P["wave"])
    mid1, up1, lo1 = A.bb(d1["c"], 20, 2.0)
    wv = A.map_htf(t, d1, dict(cl=d1["c"], mid=mid1, lo=lo1, up=up1), A.P["wave"])
    x["w1c"], x["w1m"], x["w1lo"], x["w1up"] = wv["cl"], wv["mid"], wv["lo"], wv["up"]
    e12, e26 = engine.ema(c, 12), engine.ema(c, 26)
    macd = e12 - e26
    x["hist"] = macd - engine.ema(macd, 9)
    x["dip"], x["dim"], _ = A.dmi(h, l, c, 14)
    pc = np.r_[np.nan, c[:-1]]
    x["atr"] = A.rma(np.maximum.reduce([h - l, np.abs(h - pc), np.abs(l - pc)]), 14)
    x["rsi"] = A.rsi(c, 14)
    return x


def signals(x, p):
    """For every closed 15m candle i: (side, entry price, stop, score) of a fake breakdown / breakout candle, else None."""
    t, o, h, l, c, n = x["t"], x["o"], x["h"], x["l"], x["c"], x["n"]
    N, out = p["prevN"], [None] * n
    for i in range(max(60, N + 2), n - 1):
        pl, ph = l[i - N:i].min(), h[i - N:i].max()
        w1c, w1m = x["w1c"][i], x["w1m"][i]
        if w1c != w1c:
            continue
        near = lambda a: a[i] or a[i - 1]
        # ---- fake breakdown -> BUY
        needLo, needFall = p.get("needLo", False), p.get("needFall", False)
        if l[i] < pl and not x["tide"]["cDn"][i] and w1c < w1m and (not needLo or l[i] <= x["w1lo"][i]):
            sc = [c[i] > pl, bool(x["bkpR"][i]), bool(x["revBuy"][i]), bool(x["green"][i] and (x["flipUp"][i] or x["flipUp"][i - 1])),
                  x["hist"][i] > x["hist"][i - 1], x["rsi"][i] > p["rsiBuy"], bool(x["stochUp"][i]),
                  x["dip"][i] > x["dim"][i] or (x["dim"][i] - x["dip"][i]) < (x["dim"][i - 1] - x["dip"][i - 1]),
                  False, False]
            j = i - 1 - int(np.argmin(l[i - p["divLook"]:i][::-1]))           # previous swing low
            sc[8] = bool(l[i] < l[j] and x["rsi"][i] > x["rsi"][j])
            sc[9] = (h[i - 10:i].max() - l[i]) >= p["fallAtr"] * x["atr"][i] and (i - j) >= p["gapBars"]
            if needFall and not sc[9]:
                continue
            out[i] = ("BUY", h[i], l[i], int(sum(bool(v) for v in sc)), " ".join(nm for nm, v in zip(NAMES, sc) if v))
        # ---- fake breakout -> SELL
        elif h[i] > ph and not x["tide"]["cUp"][i] and w1c > w1m and (not needLo or h[i] >= x["w1up"][i]):
            sc = [c[i] < ph, bool(x["bktR"][i]), bool(x["revSell"][i]), bool(x["red"][i] and (x["flipDn"][i] or x["flipDn"][i - 1])),
                  x["hist"][i] < x["hist"][i - 1], x["rsi"][i] < p["rsiSell"], bool(x["stochDn"][i]),
                  x["dim"][i] > x["dip"][i] or (x["dip"][i] - x["dim"][i]) < (x["dip"][i - 1] - x["dim"][i - 1]),
                  False, False]
            j = i - 1 - int(np.argmax(h[i - p["divLook"]:i][::-1]))
            sc[8] = bool(h[i] > h[j] and x["rsi"][i] < x["rsi"][j])
            sc[9] = (h[i] - l[i - 10:i].min()) >= p["fallAtr"] * x["atr"][i] and (i - j) >= p["gapBars"]
            if needFall and not sc[9]:
                continue
            out[i] = ("SELL", l[i], h[i], int(sum(bool(v) for v in sc)), " ".join(nm for nm, v in zip(NAMES, sc) if v))
    return out


def run2(x, p, s_ts, e_ts, sig=None):
    t, o, h, l, c, n = x["t"], x["o"], x["h"], x["l"], x["c"], x["n"]
    sig = sig if sig is not None else signals(x, p)
    q, trades, i = p["qty"], [], 0
    pa = dict(A.P, rT=(1.0, 2.0, 3.0), rPct=(25.0, 25.0), slToEntry=True, t2Lock=p.get("t2Lock", 1.0))
    while i < n - 2:
        s = sig[i]
        if s is None or s[3] < p["minConf"] or not (s_ts <= t[i] < e_ts):
            i += 1
            continue
        side, trig, extreme, score, flags = s
        d = 1 if side == "BUY" else -1
        k = i + 1                                                     # the follow-up candle
        if (d == 1 and h[k] < trig) or (d == -1 and l[k] > trig):
            i += 1
            continue
        fill = max(o[k], trig) if d == 1 else min(o[k], trig)
        sl = extreme - d * extreme * p["bufPct"] / 100
        R = abs(fill - sl)
        if R <= 0 or (d == 1 and sl >= fill) or (d == -1 and sl <= fill):
            i += 1
            continue
        pos = dict(dir=d, plan=fill, R=R, sl=sl, move_from=None, hit=[], rem=1.0, got=0.0)
        j, exit_px, why = k, None, None
        while j < n:
            oo = fill if j == k else o[j]
            if p["exit"] == "R":
                r = A.r_legs(pos, pa, oo, h[j], l[j], j)
                if r:
                    exit_px, why = r
                    break
            else:
                if (l[j] <= sl) if d == 1 else (h[j] >= sl):
                    exit_px, why = (min(oo, sl) if d == 1 else max(oo, sl)), "SL"
                    break
                if j > k and (x["red"][j - 1] if d == 1 else x["green"][j - 1]) and (x["flipDn"][j - 1] if d == 1 else x["flipUp"][j - 1]):
                    exit_px, why = o[j], "HA flip"
                    break
            j += 1
        if exit_px is None:
            break
        pnl = d * (exit_px - fill) * q
        fee = (fill + exit_px) * q * p["takerPct"] / 100 * (1 + p["gstPct"] / 100)
        trades.append(dict(side=side, t_in=int(t[k]), t_out=int(t[min(j, n - 1)]), bar_in=k, bar_out=min(j, n - 1), plan=fill, fill=fill, sl=sl,
                           exit=exit_px, why=why, score=score, flags=flags, pnl=pnl, fee=fee, R=pnl / (R * q)))
        i = j + 1
    return trades


def summarize(tr, usd_inr=85.0, cap_inr=30000.0, refund=True):
    """Totals with the Shark monthly refund: commission (without GST) back, up to the cap, for months profitable after fees."""
    if not tr:
        return dict(n=0)
    months = {}
    for t in tr:
        m = months.setdefault(A.ist(t["t_out"]).strftime("%Y-%m"), [0.0, 0.0, 0.0])
        m[0] += t["pnl"]
        m[1] += t["fee"]
        m[2] += t["fee"] / 1.18
    net, fees = sum(t["pnl"] for t in tr), sum(t["fee"] for t in tr)
    ref = sum(min(m[2], cap_inr / usd_inr) for m in months.values() if m[0] - m[1] > 0) if refund else 0.0
    w = sum(1 for t in tr if t["pnl"] > 0)
    return dict(n=len(tr), win=w, net=net, fees=fees, refund=ref, after=net - fees + ref)


def main():
    d = engine.candles("BTCUSD", "15")
    x = prepare2(d, P2)
    sig = signals(x, P2)
    print("signals:", sum(1 for s in sig if s), " (BUY", sum(1 for s in sig if s and s[0] == "BUY"), ")")
    periods = {"2024": ("2024-01-10", "2024-12-31"), "2025": ("2025-01-01", "2025-12-31"), "2026": ("2026-01-01", "2026-12-21")}
    for ex, lock in (("R", 1.0), ("R", 0.0), ("HA", 0.0)):
        for mc in range(0, 9):
            row = []
            for lab, (a, b) in periods.items():
                p = dict(P2, exit=ex, minConf=mc, t2Lock=lock)
                tr = run2(x, p, A.ts_of(a), A.ts_of(b) + 86400, sig)
                r = summarize(tr)
                row.append(f"{lab}: n={r['n']:3d} net={r.get('net', 0):+8.0f} after={r.get('after', 0):+8.0f}")
            print(ex, "T1lock" if lock else "", mc, " | ".join(row))


if __name__ == "__main__":
    main()
