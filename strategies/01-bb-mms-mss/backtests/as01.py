"""AS 01 BB MMS/MSS: Python copy of the Pine script (AS-Setups repo, strategies/01-bb-mms-mss).

    python as01.py            run Sep 1 - Dec 21 2026 on BTC, 0.3 BTC, and compare with TradingView

The rules are copied from the Pine script (version of 2026-12-20): 4h Tide and 1h Wave Bollinger bands from
the last closed bar, 15m failed band challenge plus Heikin Ashi flip, confluence score, stop-entry at the
trigger candle, AS exits. Orders follow TradingView's rules: an order placed on a candle's close fills on the
next candle (stop orders at their price or the open if it gaps, market orders at the open).
"""
import datetime as dt
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backtest_app"))
import engine  # noqa: E402

PROBE = {}
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

# defaults = the script's inputs
P = dict(bbLen=20, bbMult=2.0, tideLb=6, waveLb=6, bkLb=3, failWin=5, minConf=3, rsiLen=14, rsiBuy=40, rsiSell=60,
         emaLen=50, stochLen=5, stochSm=3, fibMax=61.8, pivLen=5, adxLen=14, ungli=12, slBufPct=0.12,
         haExit=True, timeStop=True, tsBars=4, tsMinR=0.5, adxExit=True, adxLevel=60, revExit=True,
         maxEntries=10, maxSL=10, qty=0.3, tide=14400, wave=3600, stopFrom=1,
         takerPct=0.05, gstPct=18.0, mode="AS", rT=(1.0, 2.0, 3.0), rPct=(25.0, 25.0), slToEntry=True, t2Lock=0.0)


# ---------- indicators (Pine definitions) ----------
def sma(x, n):
    out = np.full(len(x), np.nan)
    if len(x) >= n:
        if np.isnan(x).any():          # a window that holds a NaN gives NaN (Pine), the cumulative sum would poison everything after it
            out[n - 1:] = np.lib.stride_tricks.sliding_window_view(x, n).mean(axis=1)
        else:
            c = np.cumsum(np.insert(x, 0, 0.0))
            out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def stdev(x, n):
    out = np.full(len(x), np.nan)
    w = np.lib.stride_tricks.sliding_window_view(x, n)
    out[n - 1:] = w.std(axis=1)          # population, like ta.stdev / ta.bb
    return out


def rma(x, n):
    out = np.full(len(x), np.nan)
    ok = np.where(~np.isnan(x))[0]
    if len(ok) < n:
        return out
    s = ok[0] + n - 1
    out[s] = np.mean(x[ok[0]:s + 1])
    for i in range(s + 1, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


def lowest(x, n):
    out = np.full(len(x), np.nan)
    out[n - 1:] = np.lib.stride_tricks.sliding_window_view(x, n).min(axis=1)
    return out


def highest(x, n):
    out = np.full(len(x), np.nan)
    out[n - 1:] = np.lib.stride_tricks.sliding_window_view(x, n).max(axis=1)
    return out


def bb(c, n, m):
    mid = sma(c, n)
    d = m * stdev(c, n)
    return mid, mid + d, mid - d


def dmi(h, l, c, n):
    up = np.r_[np.nan, np.diff(h)]
    down = -np.r_[np.nan, np.diff(l)]
    plus = np.where((up > down) & (up > 0), up, 0.0)
    minus = np.where((down > up) & (down > 0), down, 0.0)
    plus[0] = minus[0] = np.nan
    pc = np.r_[np.nan, c[:-1]]
    tr = np.maximum.reduce([h - l, np.abs(h - pc), np.abs(l - pc)])
    tr[0] = h[0] - l[0]
    trn = rma(tr, n)
    dip = 100 * rma(plus, n) / trn
    dim = 100 * rma(minus, n) / trn
    s = dip + dim
    adx = 100 * rma(np.abs(dip - dim) / np.where(s == 0, 1, s), n)
    return dip, dim, adx


def rsi(c, n):
    ch = np.r_[np.nan, np.diff(c)]
    up, dn = rma(np.where(ch > 0, ch, 0.0) + 0 * ch, n), rma(np.where(ch < 0, -ch, 0.0) + 0 * ch, n)
    return 100 - 100 / (1 + up / dn)


def since(cond):
    """ta.barssince: bars since the condition was last true (0 on the bar itself), nan before the first time."""
    out = np.full(len(cond), np.nan)
    last = None
    for i, v in enumerate(cond):
        if v:
            last = i
        if last is not None:
            out[i] = i - last
    return out


def nz(x, d=999.0):
    return d if x != x else x


def htf_pack(d, p, lb, bklb):
    """Values of the HTF bar itself; the caller uses the previous (closed) bar for each 15m candle."""
    c, h, l = d["c"], d["h"], d["l"]
    mid, up, lo = bb(c, p["bbLen"], p["bbMult"])
    dip, dim, adx = dmi(h, l, c, p["adxLen"])
    with np.errstate(invalid="ignore"):
        chUp, chDn = since(c > up), since(c < lo)
        bkp, bkt = since((l <= lo) & (c > lo)), since((h >= up) & (c < up))
        cUp = (np.nan_to_num(chUp, nan=999) <= lb) & (c > mid)
        cDn = (np.nan_to_num(chDn, nan=999) <= lb) & (c < mid)
        bkpOn = (np.nan_to_num(bkp, nan=999) <= bklb) & (c > lo)
        bktOn = (np.nan_to_num(bkt, nan=999) <= bklb) & (c < up)
    rising = np.r_[False, adx[1:] > adx[:-1]]
    return dict(cUp=cUp, cDn=cDn, bkp=bkpOn, bkt=bktOn, rising=rising, adx=adx, dip=dip, dim=dim)


def map_htf(t15, d_htf, pack, sec):
    """For each 15m candle: the values of the previous HTF bar (the last one closed when this candle opens)."""
    key = {int(t) // sec: i for i, t in enumerate(d_htf["t"])}
    idx = np.array([key.get(int(t) // sec - 1, -1) for t in t15])
    out = {}
    for k, v in pack.items():
        a = np.full(len(t15), np.nan if v.dtype.kind == "f" else 0, dtype=float)
        okm = idx >= 0
        a[okm] = v[idx[okm]]
        out[k] = a
    return out


# ---------- the strategy ----------
def prepare(d15, p):
    t, o, h, l, c = (d15[k] for k in ("t", "o", "h", "l", "c"))
    n = len(t)
    tide = map_htf(t, engine.agg(d15, p["tide"]), htf_pack(engine.agg(d15, p["tide"]), p, p["tideLb"], p["bkLb"]), p["tide"])
    wave = map_htf(t, engine.agg(d15, p["wave"]), htf_pack(engine.agg(d15, p["wave"]), p, p["waveLb"], p["bkLb"]), p["wave"])
    mid, up, lo = bb(c, p["bbLen"], p["bbMult"])
    r = rsi(c, p["rsiLen"])
    e50 = engine.ema(c, p["emaLen"])
    # Pine ta.ema starts from the first SMA; the difference is gone long before the test window
    hc = (o + h + l + c) / 4
    ho = np.empty(n)
    ho[0] = (o[0] + c[0]) / 2
    for i in range(1, n):
        ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    green, red = hc > ho, hc < ho
    flipUp = green & ~np.r_[False, green[:-1]]
    flipDn = red & ~np.r_[False, red[:-1]]
    with np.errstate(invalid="ignore"):
        failDn, failUp = (l < lo) & (c > lo), (h > up) & (c < up)
        bFail, sFail = since(failDn), since(failUp)
    buySl = np.array([np.min(l[max(0, i - int(nz(bFail[i], 0))):i + 1]) for i in range(n)])
    sellSl = np.array([np.max(h[max(0, i - int(nz(sFail[i], 0))):i + 1]) for i in range(n)])
    body, lw, uw = np.abs(c - o), np.minimum(o, c) - l, h - np.maximum(o, c)
    rng = np.maximum(h - l, 0.5)
    pc, po = np.r_[np.nan, c[:-1]], np.r_[np.nan, o[:-1]]
    with np.errstate(invalid="ignore"):
        bullE = (c > o) & (pc < po) & (c >= po) & (o <= pc)
        bearE = (c < o) & (pc > po) & (c <= po) & (o >= pc)
    hammer, star = (lw >= 2 * body) & (lw >= 0.5 * rng), (uw >= 2 * body) & (uw >= 0.5 * rng)
    k = since(np.zeros(n, bool))
    sk = sma(100 * (c - lowest(l, p["stochLen"])) / (highest(h, p["stochLen"]) - lowest(l, p["stochLen"])), p["stochSm"])
    sd = sma(sk, p["stochSm"])
    with np.errstate(invalid="ignore"):
        xUp = np.r_[False, (sk[1:] > sd[1:]) & (sk[:-1] <= sd[:-1])]
        xDn = np.r_[False, (sk[1:] < sd[1:]) & (sk[:-1] >= sd[:-1])]
        bkpR = since((l <= lo) & (c > lo) & (c >= (h + l) / 2))
        bktR = since((h >= up) & (c < up) & (c <= (h + l) / 2))
    near = lambda s: np.nan_to_num(s, nan=999) <= 2
    return dict(t=t, o=o, h=h, l=l, c=c, n=n, tide=tide, wave=wave, mid=mid, up=up, lo=lo, rsi=r, ema50=e50,
                hc=hc, ho=ho, green=green, red=red, flipUp=flipUp, flipDn=flipDn, bFail=bFail, sFail=sFail,
                buySl=buySl, sellSl=sellSl, bullE=bullE, bearE=bearE, hammer=hammer, star=star,
                low4=lowest(l, 4), high4=highest(h, 4), stochUp=near(since(xUp)), stochDn=near(since(xDn)),
                bkpR=near(bkpR), bktR=near(bktR), revBuy=near(since(bullE | hammer)), revSell=near(since(bearE | star)))


def r_legs(pos, p, o, h, l, i):
    """R-targets exit (the Pine 'R targets' mode): T1/T2/T3 as limit orders with the quantity split, one stop for the rest,
    stop moved to the entry after T2 (takes effect one candle later). Returns (average exit price, reason) when the trade is done."""
    d, plan, R = pos["dir"], pos["plan"], pos["R"]
    if pos["move_from"] is not None and i >= pos["move_from"]:
        pos["sl"] = plan + d * R * p["t2Lock"]      # t2Lock 0 = entry (default), 1 = T1 level
    tg = [plan + d * p["pts"]] if p.get("pts") else [plan + d * R * m for m in p["rT"]]
    nt = len(tg)
    pct = p["rPct"]
    stop = pos["sl"]
    def hit_stop():
        return l <= stop if d == 1 else h >= stop
    def hit_t(k):
        return h >= tg[k] if d == 1 else l <= tg[k]
    def stop_px():
        return min(o, stop) if d == 1 else max(o, stop)
    # which comes first inside the candle when both are touched: the nearer to the open (TradingView's assumption)
    target_first = ((abs(o - h) < abs(o - l)) if d == 1 else (abs(o - l) < abs(o - h))) and not p.get("stopFirst")
    k = len(pos["hit"])
    legs_taken = []
    def take(k):
        frac = pct[k] / 100.0 if k < nt - 1 else pos["rem"]
        frac = min(frac, pos["rem"])
        pos["rem"] -= frac
        pos["got"] += frac * tg[k]
        pos["hit"].append(k + 1)
        if k == 1 and p["slToEntry"]:
            pos["move_from"] = i + 1
    stopped = False
    if target_first:
        while len(pos["hit"]) < nt and hit_t(len(pos["hit"])):
            take(len(pos["hit"]))
        if pos["rem"] > 1e-9 and hit_stop():
            stopped = True
    else:
        if hit_stop():
            stopped = True
        else:
            while len(pos["hit"]) < nt and hit_t(len(pos["hit"])):
                take(len(pos["hit"]))
    if stopped:
        pos["got"] += pos["rem"] * stop_px()
        pos["rem"] = 0.0
    if pos["rem"] <= 1e-9:
        label = "/".join("T%d" % k for k in pos["hit"]) or "SL"
        if stopped:
            label = (label + " + " if pos["hit"] else "") + ("SL (entry)" if abs(stop - plan) < 1e-9 else ("SL (T1)" if abs(stop - (plan + d * R)) < 1e-6 else "SL"))
        return (pos["got"], label)
    return None


def run(d15, p, start_ts, end_ts, x=None):
    x = x if x is not None else prepare(d15, p)
    t, o, h, l, c, n = x["t"], x["o"], x["h"], x["l"], x["c"], x["n"]
    L = p["pivLen"]
    q = p["qty"]
    buf = lambda price: price * p["slBufPct"] / 100.0
    # state
    pos = None                # dict while a trade is open
    armed = None              # None | dict(side, hi, lo, sl, trigHo, bar)
    pend_close = None
    flat_prev = True
    day, entries, sl_count = None, 0, 0
    last_trade_end = None
    lastPH = lastPL = waveLowForPH = waveHighForPL = phIdx = plIdx = None
    ph1 = ph2 = rph1 = rph2 = phBar = pl1 = pl2 = rpl1 = rpl2 = plBar = None
    trades, setups = [], []
    prev_profit, trade_dir = 0.0, 0
    for i in range(n):
        # ----- broker: orders from earlier candles fill on this candle -----
        closed_now = None
        if pend_close is not None and pos is not None:
            closed_now = (o[i], pend_close)
            pend_close = None
        if closed_now is None and pos is not None and p.get("mode") == "R" and pos["stop_on"] is not None and i >= pos["stop_on"]:
            closed_now = r_legs(pos, p, o[i], h[i], l[i], i)
        elif closed_now is None and pos is not None and pos["stop_on"] is not None and i >= pos["stop_on"]:
            if pos["dir"] == 1 and l[i] <= pos["sl"]:
                closed_now = (min(o[i], pos["sl"]), "SL")
            elif pos["dir"] == -1 and h[i] >= pos["sl"]:
                closed_now = (max(o[i], pos["sl"]), "SL")
        if closed_now is not None:
            px, why = closed_now
            pnl = pos["dir"] * (px - pos["fill"]) * q
            fee = (pos["fill"] + px) * q * p["takerPct"] / 100 * (1 + p["gstPct"] / 100)
            trades.append(dict(n=len(trades) + 1, side="BUY" if pos["dir"] == 1 else "SELL", t_in=int(t[pos["bar"]]),
                               t_out=int(t[i]), bar_in=pos["bar"], bar_out=i, plan=pos["plan"], fill=pos["fill"], sl=pos["sl0"],
                               exit=px, why=why, pnl=pnl, fee=fee, R=pos["R"], score=pos["score"], flags=pos["flags"]))
            prev_profit = pnl
            pos = None
        if armed is not None and pos is None:
            a = armed
            if a["side"] == 1 and h[i] >= a["hi"]:
                fill = max(o[i], a["hi"])
            elif a["side"] == -1 and l[i] <= a["lo"]:
                fill = min(o[i], a["lo"])
            else:
                fill = None
            if fill is not None:
                plan = a["hi"] if a["side"] == 1 else a["lo"]
                sl = a["sl"] - buf(a["sl"]) if a["side"] == 1 else a["sl"] + buf(a["sl"])
                if trade_dir != 0:
                    if prev_profit < 0:
                        sl_count += 1
                    last_trade_end = i
                pos = dict(rem=1.0, got=0.0, hit=[], sl0=sl, move_from=None, dir=a["side"], bar=i, fill=fill, plan=plan, sl=sl, R=abs(plan - sl), trigHo=a["trigHo"],
                           stop_on=None, placed=False, maxfav=0.0, pending=None, score=a["score"], flags=a["flags"])
                trade_dir = a["side"]
                entries += 1
                armed = None
        # ----- script run at the close of candle i -----
        if t[i] // 86400 != day:
            if day is not None:
                entries, sl_count = 0, 0
                if pos is None:
                    armed = None
            day = t[i] // 86400
        flat = pos is None
        # pivots (confirmed L bars late)
        if i >= 2 * L:
            w = slice(i - 2 * L, i + 1)
            cj = i - L
            if h[cj] >= np.max(h[w][:L]) and h[cj] > np.max(h[w][L + 1:]) and h[cj] >= h[w].max() - 0:
                waveLowForPH, lastPH, phIdx = lastPL, h[cj], cj
                ph2, rph2, ph1, rph1, phBar = ph1, rph1, h[cj], x["rsi"][cj], cj
            if l[cj] <= np.min(l[w][:L]) and l[cj] < np.min(l[w][L + 1:]) and l[cj] <= l[w].min() + 0:
                waveHighForPL, lastPL, plIdx = lastPH, l[cj], cj
                pl2, rpl2, pl1, rpl1, plBar = pl1, rpl1, l[cj], x["rsi"][cj], cj
        if pos is not None and p.get("mode") == "R":
            if not pos["placed"] and i > pos["bar"]:
                pos["placed"] = True
                pos["stop_on"] = i + p["stopFrom"]
        elif pos is not None:                                  # delayed exit order, AS exits
            if not pos["placed"] and i > pos["bar"]:
                pos["placed"] = True
                pos["stop_on"] = i + p["stopFrom"]
            pos["maxfav"] = max(pos["maxfav"], (h[i] - pos["plan"]) if pos["dir"] == 1 else (pos["plan"] - l[i]))
            if pos["pending"] is None and pend_close is None:
                lg = pos["dir"] == 1
                why = ""
                if p["haExit"] and i > pos["bar"] and (x["red"][i] if lg else x["green"][i]):
                    why = "HA flip"
                if not why and p["haExit"] and i == pos["bar"] and (
                        (x["red"][i] and x["hc"][i] < pos["trigHo"]) if lg else (x["green"][i] and x["hc"][i] > pos["trigHo"])):
                    why = "HA flip (early)"
                if not why and p["timeStop"] and i == pos["bar"] + p["tsBars"] and pos["maxfav"] < p["tsMinR"] * pos["R"]:
                    why = "Time stop"
                wadx = x["wave"]["adx"][i]
                if not why and p["adxExit"] and wadx == wadx and wadx >= p["adxLevel"]:
                    why = "ADX 60"
                if not why and p["revExit"] and i > pos["bar"] and (x["bearE"][i] if lg else x["bullE"][i]):
                    why = "Reversal candle"
                if why:
                    pos["pending"] = why
                    pend_close = why
        # setup expiry
        if armed is not None and flat and i > armed["bar"]:
            armed = None
        # setup detection
        allowed = flat and flat_prev and sl_count < p["maxSL"] and entries < p["maxEntries"]
        cool = last_trade_end is None or i - last_trade_end >= 1
        if allowed and cool and t[i] >= start_ts - 86400 * 30:
            w, tdd = x["wave"], x["tide"]
            ungli = bool(w["rising"][i]) and (w["adx"][i] == w["adx"][i] and w["adx"][i] >= p["ungli"])
            r = x["rsi"][i]
            bF = {}
            sF = {}
            if r == r:
                fibB = (waveLowForPH is not None and phIdx is not None and lastPH > waveLowForPH and i - phIdx <= 150
                        and (lastPH - x["buySl"][i]) / (lastPH - waveLowForPH) < p["fibMax"] / 100)
                fibS = (waveHighForPL is not None and plIdx is not None and waveHighForPL > lastPL and i - plIdx <= 150
                        and (x["sellSl"][i] - lastPL) / (waveHighForPL - lastPL) < p["fibMax"] / 100)
                bullDiv = pl2 is not None and pl1 < pl2 and rpl1 > rpl2 and i - plBar <= 40
                bearDiv = ph2 is not None and ph1 > ph2 and rph1 < rph2 and i - phBar <= 40
                bF = dict(RSI=r > p["rsiBuy"], Band=bool(x["bkpR"][i]), Candle=bool(x["revBuy"][i]),
                          EMA50=bool(c[i] > x["ema50"][i] and x["low4"][i] <= x["ema50"][i]), Stoch=bool(x["stochUp"][i]),
                          Fib=bool(fibB), ADX=bool(ungli and w["dip"][i] > w["dim"][i]), Div=bool(bullDiv))
                sF = dict(RSI=r < p["rsiSell"], Band=bool(x["bktR"][i]), Candle=bool(x["revSell"][i]),
                          EMA50=bool(c[i] < x["ema50"][i] and x["high4"][i] >= x["ema50"][i]), Stoch=bool(x["stochDn"][i]),
                          Fib=bool(fibS), ADX=bool(ungli and w["dim"][i] > w["dip"][i]), Div=bool(bearDiv))
            if i in PROBE:
                PROBE[i] = dict(bF=bF, sF=sF, lastPH=lastPH, lastPL=lastPL, wLowPH=waveLowForPH, wHighPL=waveHighForPL, phIdx=phIdx, plIdx=plIdx, ph=(ph1, ph2, rph1, rph2, phBar), pl=(pl1, pl2, rpl1, rpl2, plBar), buySl=x['buySl'][i], sellSl=x['sellSl'][i], allowed=(allowed, cool))
            baseB = (tdd["cUp"][i] > 0 and (w["cUp"][i] > 0 or w["bkp"][i] > 0) and x["flipUp"][i] and nz(x["bFail"][i]) <= p["failWin"])
            baseS = (tdd["cDn"][i] > 0 and (w["cDn"][i] > 0 or w["bkt"][i] > 0) and x["flipDn"][i] and nz(x["sFail"][i]) <= p["failWin"])
            if bF and baseB and bF["RSI"] and sum(bF.values()) >= p["minConf"]:
                armed = dict(side=1, hi=h[i], lo=l[i], sl=x["buySl"][i], trigHo=x["ho"][i], bar=i, score=sum(bF.values()),
                             flags=" ".join(k for k, v in bF.items() if v))
                setups.append((i, 1))
            elif bF and baseS and sF["RSI"] and sum(sF.values()) >= p["minConf"]:
                armed = dict(side=-1, hi=h[i], lo=l[i], sl=x["sellSl"][i], trigHo=x["ho"][i], bar=i, score=sum(sF.values()),
                             flags=" ".join(k for k, v in sF.items() if v))
                setups.append((i, -1))
        flat_prev = pos is None
    return trades, x, setups


def ist(ts):
    return dt.datetime.fromtimestamp(ts, IST)


def ts_of(s):
    return int(dt.datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=IST).timestamp())


# TradingView's list (Strategy Tester, 0.3 BTC), times in IST: no, side (None = not read), entry, exit, pnl, notional
TV = [
    (1, "SELL", "2026-09-02 05:45", "2026-09-02 06:45", 4.65, 23200), (2, "SELL", "2026-09-02 20:30", "2026-09-02 21:15", -92.55, 23110),
    (3, "BUY", "2026-09-04 05:00", "2026-09-04 05:45", -11.70, 24380), (4, "SELL", "2026-09-08 16:15", "2026-09-08 18:15", 94.65, 23590),
    (5, "SELL", "2026-09-08 23:00", "2026-09-08 23:45", -39.00, 23560), (6, "BUY", "2026-09-14 19:00", "2026-09-14 23:45", 292.05, 23350),
    (7, "SELL", "2026-09-16 09:15", "2026-09-16 09:45", -32.70, 22730), (8, None, "2026-09-17 07:30", "2026-09-17 08:15", -26.85, 22890),
    (9, None, "2026-10-08 13:30", "2026-10-08 14:00", -8.85, 24880), (10, None, "2026-10-12 03:45", "2026-10-12 05:00", 18.75, 25080),
    (11, None, "2026-10-26 21:45", "2026-10-26 22:45", -85.05, 24050), (12, None, "2026-11-05 02:00", "2026-11-05 02:30", -51.30, 24090),
    (13, None, "2026-11-10 21:00", "2026-11-10 23:00", 301.05, 22210), (14, None, "2026-11-13 18:15", "2026-11-13 19:00", -135.90, 20750),
    (15, None, "2026-11-14 16:00", "2026-11-14 16:30", -21.15, 20160), (16, None, "2026-11-20 07:15", "2026-11-20 08:30", -89.25, 18590),
    (17, None, "2026-12-02 21:30", "2026-12-02 22:45", -89.40, 17910), (18, None, "2026-12-03 22:30", "2026-12-04 00:15", 553.65, 16200),
    (19, None, "2026-12-05 11:15", "2026-12-05 12:00", -106.35, 13330), (20, None, "2026-12-05 13:30", "2026-12-05 14:00", -114.30, 13410),
    (21, None, "2026-12-10 02:15", "2026-12-10 03:00", 0.45, 15030)]


def tv_ts(s):
    return int(dt.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=IST).timestamp())


def compare(trades, show=True):
    tv = [(no, sd, tv_ts(a), tv_ts(b), pnl, nt) for no, sd, a, b, pnl, nt in TV]
    ours = {x["t_in"]: x for x in trades}
    same_entry = same_both = near_pnl = 0
    rows = []
    for no, sd, a, b, pnl, nt in tv:
        m = ours.get(a)
        if m:
            same_entry += 1
            if m["t_out"] == b:
                same_both += 1
            if abs(m["pnl"] - pnl) <= max(1.0, abs(pnl) * 0.03):
                near_pnl += 1
        rows.append((no, m))
    if show:
        print(f"TradingView {len(tv)} trades | ours {len(trades)} | same entry candle {same_entry} | same entry and exit {same_both} | P&L within 3%: {near_pnl}")
    return rows, (same_entry, same_both, near_pnl)


def main():
    d = engine.candles("BTCUSD", "15")
    start, end = ts_of("2026-09-01"), ts_of("2026-12-22")
    for sf in (1, 2):
        p = dict(P, stopFrom=sf)
        trades, x, setups = run(d, p, start, end)
        tr = [t for t in trades if start <= t["t_in"] < end]
        net = sum(t["pnl"] for t in tr)
        print(f"stop active from entry+{sf}: {len(tr)} trades, net {net:+.2f} USD, wins {sum(t['pnl'] > 0 for t in tr)}")
        compare(tr)
    return


if __name__ == "__main__":
    main()
