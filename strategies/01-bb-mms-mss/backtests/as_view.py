"""AS Setups view: runs AS 01 for a market and period and returns an HTML block (used by the strategy lab page
and by report.py). Next to TradingView's own list when the setup is the one that was checked against it."""
import html
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "backtest_app"))
import as01 as A  # noqa: E402
import as_strategy as S  # noqa: E402
import as02 as B2  # noqa: E402
import engine  # noqa: E402

CAP = 1176.0
SCALP_MIN = 30          # Delta Scalper Offer: no closing fee when closed within 30 minutes
MAX_CARDS = 40
MARKETS = ("BTCUSD", "ETHUSD", "SOLUSD")
BASELINE = dict(symbol="BTCUSD", start="2026-09-01", end="2026-12-21", qty=0.3, minConf=3)   # what TradingView was compared on (script default score 3)
_prep = {}
# Fee schedules. Every order here is a taker order: the entry is a stop order, the exits are the stop or a market close.
BROKERS = {"shark": dict(name="Shark", maker=0.016, taker=0.040), "delta": dict(name="Delta", maker=0.02, taker=0.05)}
REFUND_CAP_INR = 30000.0     # Shark: commission refunded for a profitable month, up to this much per month
USD_INR = 85.0

STYLE = """
.asv{--tv:#e0902b}
.asv .banner{padding:12px 16px;border-radius:10px;margin:0 0 14px;background:var(--pos-bg,#ecfdf3);border:1px solid #a7e3bd;border-left:5px solid var(--good)}
.asv .banner.warn{border-left-color:var(--bad)}
.asv .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px}
.asv .tile{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.asv .tile label{display:block;font-size:12px;color:var(--muted)}
.asv .tile b{font-size:22px;font-weight:650;font-family:'Roboto Mono',Consolas,monospace;font-variant-numeric:tabular-nums slashed-zero}
.asv h2{font-size:16px;font-weight:500;margin:24px 0 8px}
.asv table{font-size:13px}
.asv th{color:var(--muted);font-size:12px}
.asv td:nth-child(2),.asv th:nth-child(2),.asv td:nth-child(8),.asv td:nth-child(9),.asv th:nth-child(8),.asv th:nth-child(9){text-align:left}
.asv .tw{overflow-x:auto}
.asv .chart{height:auto;width:100%;background:var(--card);border-radius:10px}
.asv .chart text{font-size:11px;fill:var(--muted)}
.asv .legend span{margin-right:16px}
.asv .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(430px,100%),1fr));gap:12px}
.asv .cardx{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px}
.asv .ch{display:flex;gap:10px;flex-wrap:wrap;align-items:baseline;margin-bottom:4px}
.asv .mini{height:auto;width:100%;background:none}
.asv small{color:var(--muted)}
.asv tr.lk{cursor:pointer}
.asv tr.lk:hover td{background:#f3f6fb}
.asv .ch.lk{cursor:pointer}
.asv .ch.lk:hover b{text-decoration:underline}
.asv tr[id],.asv .cardx[id]{scroll-margin-top:56px}
.asv tr.flash td{animation:flb 2s}
.asv .cardx.flash{animation:flc 2s}
@keyframes flb{0%,60%{background:#ffe9bf}100%{background:transparent}}
@keyframes flc{0%,60%{box-shadow:0 0 0 3px #e0902b}100%{box-shadow:0 0 0 0 transparent}}
"""
STYLE += S.CSS


_prep2 = {}


def _prepared02(sym):
    if sym not in _prep2:
        _prep2[sym] = B2.tf_prepare(engine.candles(sym, "15"), "1h")
        _prep2[sym]["sig"] = {}
    return _prep2[sym]


def _prepared(sym, p):
    if sym not in _prep:
        _prep[sym] = A.prepare(engine.candles(sym, "15"), p)
    return _prep[sym]


def M(v, d=2, sgn=False, unit=False, tag="span"):
    """A money amount the page can switch between USD and INR: the text is USD, data-usd carries the number."""
    txt = (f"{v:+,.{d}f}" if sgn else f"{v:,.{d}f}") + (" USD" if unit else "")
    return f'<{tag} class="usd" data-usd="{v:.6f}" data-d="{d}" data-sgn="{1 if sgn else 0}" data-unit="{1 if unit else 0}">{txt}</{tag}>'


def as02_section(prevn, minconf, tdesc):
    return f"""<details class="strat"><summary>Strategy <small class="muted">AS 02 fake breakout / breakdown, in plain words</small></summary><div class="sbody">
<p>A fake breakdown is a candle that pushes below the recent low and fails to hold; the next candle breaks above it and the move reverses. A fake breakout is the mirror image.</p>
<h3>Entry (buy; a sell is the mirror image), on the 1-hour chart</h3><ol>
<li>The 4-hour Bollinger Band has not been challenged on the downside, and the previous closed 1-hour bar closed in the lower half of its band.</li>
<li>A candle breaks below the lowest low of the previous <b>{prevn}</b> candles (the breakdown candle) and there was a significant fall before it (at least 2 ATR) - required here.</li>
<li>The next candle breaks above the breakdown candle's high: the entry is a stop order at that high, valid for that one candle.</li></ol>
<p>It also needs a score of at least <b>{minconf}</b> of 10: closed back above the previous low, lower band bounce, reversal candle, Heikin Ashi red to green, MACD uptick, RSI above 40, stochastic up-cross, DI converging, bullish RSI divergence, enough time since the previous bottom.</p>
<h3>Stop-loss and exit</h3><ul><li>Stop-loss just beyond the breakdown candle's low (plus 0.12%).</li><li>{tdesc}.</li></ul>
<p class="muted">Not coded: the sheet's volume and shakeout checks (the candle files have no volume).</p></div></details>"""


def build(cfg):
    sym = cfg.get("symbol", "BTCUSD")
    if sym not in MARKETS:
        raise ValueError("market must be BTCUSD, ETHUSD or SOLUSD")
    try:
        qty = float(cfg.get("qty", 0.3))
        minconf = int(cfg.get("minConf", 2))
        s = A.ts_of(str(cfg.get("start") or BASELINE["start"]))
        e = A.ts_of(str(cfg.get("end") or BASELINE["end"])) + 86400      # end date included
    except (TypeError, ValueError) as ex:
        raise ValueError(f"bad setting: {ex}")
    setup = str(cfg.get("setup") or "as01").lower()
    if setup not in ("as01", "as02"):
        raise ValueError("unknown setup")
    NMAX = 10 if setup == "as02" else 8
    if qty <= 0 or not 0 <= minconf <= NMAX or e <= s:
        raise ValueError(f"quantity must be above 0, score 0 to {NMAX}, end after start")
    exit_mode = "r" if setup == "as02" else str(cfg.get("exit") or "ha").lower()
    if exit_mode not in ("ha", "r"):
        raise ValueError("exit must be ha or r")
    p = dict(A.P, qty=qty, minConf=minconf, mode="R" if exit_mode == "r" else "AS")
    tgt = str(cfg.get("targets") or "123")
    tdesc = "AS exits: Heikin Ashi flip, time stop, ADX 60, opposite engulfing"
    if exit_mode == "r":
        if tgt == "123":
            p.update(rT=(1.0, 2.0, 3.0), rPct=(25.0, 25.0)); tdesc = "R targets: 1R / 2R / 3R, 25 / 25 / 50 split, stop to entry after 2R"
        elif tgt == "12":
            p.update(rT=(1.0, 2.0), rPct=(50.0,)); tdesc = "R targets: 1R / 2R, 50 / 50 split, stop to entry after 2R"
        elif tgt == "1":
            p.update(rT=(1.0,), rPct=()); tdesc = "R targets: 1R only (whole position)"
        elif tgt == "pts":
            try:
                pts = float(cfg.get("points"))
            except (TypeError, ValueError):
                raise ValueError("enter the number of points for the fixed target, for example 200")
            if pts <= 0:
                raise ValueError("fixed points must be above 0")
            p.update(pts=pts, rT=(1.0,), rPct=()); tdesc = f"Fixed target: {pts:g} points from the entry (whole position)"
        else:
            raise ValueError("unknown target choice")
    t2lock = "t1" if setup == "as02" else str(cfg.get("t2lock") or "t1")
    if setup == "as02":
        tgt = "123"
    if exit_mode == "r" and tgt == "123" and t2lock == "t1":
        p.update(t2Lock=1.0); tdesc = tdesc.replace("stop to entry after 2R", "stop to T1 (+1R) after 2R")
    else:
        t2lock = "entry"
    d = engine.candles(sym, "15")
    if setup == "as02":
        try:
            prevn = int(cfg.get("prevN") or 50)
        except (TypeError, ValueError):
            raise ValueError("lookback must be a number of candles")
        if not 5 <= prevn <= 200:
            raise ValueError("lookback must be between 5 and 200 candles")
        x = _prepared02(sym)
        p2 = dict(B2.P2, qty=qty, minConf=minconf, prevN=prevn)
        sg = x["sig"].setdefault(prevn, B2.signals(x, p2))
        trades = B2.run2(x, p2, s, e, sg)
    else:
        x = _prepared(sym, p)
        trades, _, _ = A.run(d, p, s, e, x)
    tr = [t for t in trades if s <= t["t_in"] < e]
    if not tr:
        return dict(html=f'<style>{STYLE}</style><div class="asv"><p class="muted">No trades in this period.</p></div>', n=0)
    base = (setup == "as01" and exit_mode == "ha" and sym == BASELINE["symbol"] and abs(qty - BASELINE["qty"]) < 1e-9 and minconf == BASELINE["minConf"]
            and str(cfg.get("start") or "") == BASELINE["start"] and str(cfg.get("end") or "") == BASELINE["end"])
    tv = {A.tv_ts(a): (no, pnl) for no, _, a, _, pnl, _ in A.TV} if base else {}
    if setup == "as02":
        tdesc = "R targets: 1R / 2R / 3R, 25 / 25 / 50 split, stop to T1 (+1R) after 2R"
    broker = str(cfg.get("broker") or "shark").lower()
    if broker not in BROKERS:
        raise ValueError("broker must be shark or delta")
    B = BROKERS[broker]
    shark = broker == "shark"
    gst = p["gstPct"] / 100
    for k, t in enumerate(tr, 1):
        t["no"] = k
        t["comm"] = (t["fill"] + t["exit"]) * qty * B["taker"] / 100          # commission; GST comes on top
        t["fee"] = t["comm"] * (1 + gst)
        dur = (t["t_out"] - t["t_in"]) / 60
        t["fee_scalp"] = (t["fill"] * qty + (0 if dur <= SCALP_MIN else t["exit"] * qty)) * B["taker"] / 100 * (1 + gst)
    # months by IST exit date; Shark refunds the commission (not GST), up to the cap, for a month that is profitable after fees
    cap_usd = REFUND_CAP_INR / USD_INR
    months = {}
    for t in tr:
        m = months.setdefault(A.ist(t["t_out"]).strftime("%Y-%m"), dict(n=0, pnl=0.0, fee=0.0, comm=0.0, last=t["no"]))
        m["n"] += 1
        m["pnl"] += t["pnl"]
        m["fee"] += t["fee"]
        m["comm"] += t["comm"]
        m["last"] = max(m["last"], t["no"])
    for m in months.values():
        m["after"] = m["pnl"] - m["fee"]
        m["refund"] = min(m["comm"], cap_usd) if shark and m["after"] > 0 else 0.0
    refund = sum(m["refund"] for m in months.values())
    refund_at = {m["last"]: m["refund"] for m in months.values()}
    pnl = np.array([t["pnl"] for t in tr])
    eq = CAP + np.cumsum(pnl)
    dd = float(np.max(np.maximum.accumulate(np.r_[CAP, eq])[1:] - eq))
    wins, loss = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum()
    fees, fees_s = sum(t["fee"] for t in tr), sum(t["fee_scalp"] for t in tr)
    net_all = None   # filled below once net is known
    net = float(pnl.sum())
    nwin = int((pnl > 0).sum())
    pf = wins / loss if loss else float("inf")
    matched = sum(1 for t in tr if t["t_in"] in tv and abs(tv[t["t_in"]][1] - t["pnl"]) < 1)
    cls = lambda v: "good" if v > 0 else "bad"
    ist = lambda ts: A.ist(ts)
    pd = 0 if sym == "BTCUSD" else 2          # decimals shown in prices
    # ---- equity chart ----
    W, H, pad = 900, 240, 36
    cum = np.r_[0, np.cumsum(pnl)]
    net_fee = np.r_[0, np.cumsum([t["pnl"] - t["fee"] + refund_at.get(t["no"], 0.0) for t in tr])]
    tvc = np.r_[0, np.cumsum([r[4] for r in A.TV])] if base else None
    lo, hi = min(cum.min(), net_fee.min(), 0), max(cum.max(), 0, 1e-9)
    if hi == lo:
        hi = lo + 1
    X = lambda i: pad + i * (W - 2 * pad) / max(1, len(cum) - 1)
    Y = lambda v: H - pad - (v - lo) / (hi - lo) * (H - 2 * pad)
    poly = lambda arr: " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(arr))
    grid = "".join(f'<line x1="{pad}" x2="{W - pad}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--line)"/><text class="usd" data-usd="{v:.6f}" data-d="0" data-sgn="1" data-unit="0" x="{pad - 6}" y="{Y(v) + 4:.1f}" text-anchor="end">{v:+.0f}</text>'
                   for v in np.linspace(lo, hi, 6))
    step = max(1, len(tr) // 8)
    xl = "".join(f'<text x="{X(i):.1f}" y="{H - 10}" text-anchor="middle">{ist(tr[i - 1]["t_in"]).strftime("%d %b %y")}</text>' for i in range(1, len(cum), step))
    dots = "".join(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4" fill="none" stroke="var(--tv)" stroke-width="1.5"/>' for i, v in enumerate(tvc)) if base else ""
    eqsvg = (f'<svg viewBox="0 0 {W} {H}" class="chart">{grid}{xl}<line x1="{pad}" x2="{W - pad}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="var(--muted)"/>'
             f'<polyline points="{poly(cum)}" fill="none" stroke="var(--blue)" stroke-width="2.5"/>{dots}'
             f'<polyline points="{poly(net_fee)}" fill="none" stroke="var(--bad)" stroke-width="2" stroke-dasharray="5 4"/></svg>')
    # ---- table ----
    shown_nos = {t["no"] for t in tr[-MAX_CARDS:]}
    lk = lambda t: ' class="lk" title="Click to see this trade on the chart below"' if t["no"] in shown_nos else ""

    head_tv = "<th>TradingView</th><th></th>" if base else ""
    rows = ""
    for t in tr:
        ref = tv.get(t["t_in"])
        ok = ref and abs(ref[1] - t["pnl"]) < 1
        sg = 1 if t["side"] == "BUY" else -1
        pts = (t["exit"] - t["fill"]) * sg
        rr = abs(t["fill"] - t["sl"]) or 1.0
        bi, bo = t["bar_in"], t["bar_out"]
        best = max(0.0, (max(x["h"][bi:bo + 1]) - t["fill"]) if sg == 1 else (t["fill"] - min(x["l"][bi:bo + 1])))
        worst = max(0.0, (t["fill"] - min(x["l"][bi + 1:bo + 1])) if sg == 1 else (max(x["h"][bi + 1:bo + 1]) - t["fill"])) if bo > bi else 0.0
        t["best"], t["worst"] = best, worst
        tvcells = (f'<td>{M(ref[1], 2, True) if ref else "-"}</td><td class="{"good" if ok else "bad"}">{"✓" if ok else "✗"}</td>') if base else ""
        rows += (f'<tr id="tr{t["no"]}" data-no="{t["no"]}"{lk(t)}><td>{t["no"]}</td><td class="{"good" if t["side"] == "BUY" else "bad"}">{t["side"]}</td>'
                 f'<td data-v="{t["t_in"]}">{ist(t["t_in"]).strftime("%d %b %H:%M")}</td><td data-v="{t["t_out"]}">{ist(t["t_out"]).strftime("%d %b %H:%M")}</td>'
                 f'<td>{t["fill"]:,.{pd}f}</td><td>{t["sl"]:,.{pd}f}</td><td>{t["exit"]:,.{pd}f}</td>'
                 f'<td class="{cls(pts)}" data-v="{pts:.4f}">{pts:+,.{pd}f}</td>'
                 f'<td class="good" data-v="{best:.4f}">{best:,.{pd}f} <small>{best / rr:.2f}R</small></td><td class="bad" data-v="{worst:.4f}">{worst:,.{pd}f} <small>{worst / rr:.2f}R</small></td><td>{html.escape(t["why"])}</td>'
                 f'<td data-v="{t["score"]}">{t["score"]}/{NMAX} <small>{t["flags"]}</small></td><td class="{cls(t["pnl"])}">{M(t["pnl"], 2, True)}</td>{tvcells}</tr>')

    def mini(t):
        a, b = max(0, t["bar_in"] - 26), min(x["n"] - 1, t["bar_out"] + 8)
        idx = range(a, b + 1)
        vals = [x["h"][i] for i in idx] + [x["l"][i] for i in idx] + [t["sl"], t["plan"]]
        vals += [x["up"][i] for i in idx if x["up"][i] == x["up"][i]] + [x["lo"][i] for i in idx if x["lo"][i] == x["lo"][i]]
        py0, py1 = min(vals), max(vals)
        w, h, pl, pr = 420, 230, 6, 78
        cw = (w - pl - pr) / (b - a + 1)
        xx = lambda i: pl + (i - a + 0.5) * cw
        yy = lambda v: 8 + (py1 - v) / (py1 - py0) * (h - 30)
        out = [f'<svg viewBox="0 0 {w} {h}" class="mini">']
        for name, col in (("up", "#8aa4d6"), ("lo", "#8aa4d6"), ("mid", "#e0902b")):
            pts = " ".join(f"{xx(i):.1f},{yy(x[name][i]):.1f}" for i in idx if x[name][i] == x[name][i])
            out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.2"/>')
        for i in idx:
            col = "#0a7d28" if x["c"][i] >= x["o"][i] else "#c22f2f"
            out.append(f'<line x1="{xx(i):.1f}" x2="{xx(i):.1f}" y1="{yy(x["h"][i]):.1f}" y2="{yy(x["l"][i]):.1f}" stroke="{col}"/>'
                       f'<rect x="{xx(i) - cw * 0.35:.1f}" y="{yy(max(x["o"][i], x["c"][i])):.1f}" width="{cw * 0.7:.1f}" height="{max(1, abs(yy(x["o"][i]) - yy(x["c"][i]))):.1f}" fill="{col}"/>')
        x0, x1 = xx(t["bar_in"]), xx(t["bar_out"])
        for v, col, lab in ((t["plan"], "#e0902b", "Entry"), (t["sl"], "#c22f2f", "SL")):
            out.append(f'<line x1="{x0 - 8:.1f}" x2="{w - pr + 4}" y1="{yy(v):.1f}" y2="{yy(v):.1f}" stroke="{col}" stroke-width="1.6"/>'
                       f'<text x="{w - pr + 8}" y="{yy(v) + 4:.1f}" fill="{col}" font-size="11">{lab} {v:,.{pd}f}</text>')
        win = t["pnl"] > 0
        out.append(f'<circle cx="{x1:.1f}" cy="{yy(t["exit"]):.1f}" r="5" fill="{"#0a7d28" if win else "#c22f2f"}" stroke="#fff"/>'
                   f'<text x="{w - pr + 8}" y="{yy(t["exit"]) + (16 if t["side"] == "SELL" else -8):.1f}" fill="{"#0a7d28" if win else "#c22f2f"}" font-size="11">Exit {t["exit"]:,.{pd}f}</text>')
        out.append(f'<text x="{pl}" y="{h - 6}" font-size="11" fill="#888">{ist(int(x["t"][a])).strftime("%d %b %H:%M")} IST</text></svg>')
        return "".join(out)

    shown = tr[-MAX_CARDS:]
    cards = "".join(
        f'<div class="cardx" id="cd{t["no"]}"><div class="ch lk" data-no="{t["no"]}" title="Click to go to this trade in the table"><b>#{t["no"]} {t["side"]}</b> <span class="{cls(t["pnl"])}">{M(t["pnl"], 2, True, True)}</span>'
        f'<small>{ist(t["t_in"]).strftime("%d %b %y %H:%M")} · {html.escape(t["why"])} · {t["score"]}/{NMAX}</small></div>{mini(t)}</div>' for t in shown)
    banner = ""
    if base:
        ok_all = matched == len(A.TV) == len(tr)
        banner = (f'<div class="banner{"" if ok_all else " warn"}"><b>{matched} of {len(A.TV)} TradingView trades reproduced</b> '
                  f'with the same entry candle, exit candle and P&amp;L ({len(tr)} trades here).</div>')
    tvnote = lambda txt: f"<label>{txt}</label>" if base else ""
    final = net - fees + refund
    if shark:
        fee_tile = (f'<div class="tile"><label>Net after Shark fees and refund</label><b class="{cls(final)}">{M(final, 2, True, True)}</b>'
                    f'<label>fees {M(fees, 2, False, True)} · refund {M(refund, 2, False, True)} · before refund {M(net - fees, 2, True, True)}</label></div>')
    else:
        fee_tile = (f'<div class="tile"><label>Net after Delta fees</label><b class="{cls(final)}">{M(final, 2, True, True)}</b>'
                    f'<label>fees {M(fees, 2, False, True)} · {M(net - fees_s, 2, True, True)} with Scalper Offer</label></div>')
    cum = [CAP]
    for k, m in sorted(months.items()):
        cum.append(cum[-1] + m["after"] + m["refund"])
    capcell = dict(zip(sorted(months), cum[1:]))
    mrows = "".join(
        f'<tr><td>{k}</td><td>{m["n"]}</td><td class="{cls(m["pnl"])}">{M(m["pnl"], 2, True)}</td><td>{M(m["fee"])}</td>'
        f'<td class="{cls(m["after"])}">{M(m["after"], 2, True)}</td>'
        + (f'<td>{"✓ profitable" if m["after"] > 0 else "no refund"}</td><td class="good">{M(m["refund"], 2, True) if m["refund"] else "-"}</td>'
           f'<td class="{cls(m["after"] + m["refund"])}">{M(m["after"] + m["refund"], 2, True)}</td>' if shark else "") + f'<td>{M(capcell[k])}</td></tr>'
        for k, m in sorted(months.items()))
    mhead = "<th>Refund</th><th>Refund amount</th><th>Net after refund</th>" if shark else ""
    month_html = (f'<h2>Month by month{" and Shark fee refund" if shark else ""}</h2><div class="tw"><table><tr><th>Month</th><th>Trades</th>'
                  f'<th>P&amp;L before fees</th><th>Fees</th><th>Net after fees</th>{mhead}<th>Capital at month end</th></tr>{mrows}</table></div>')
    coin = sym[:-3]
    doc = f"""<style>{STYLE}</style><div class="asv" data-rate="{USD_INR}">
<div class="muted">{coin} · {qty:g} {coin} per trade · {"1-hour" if setup == "as02" else "15-minute"} chart, Delta Exchange India data · {ist(s).strftime("%d %b %Y")} to {ist(e - 86400).strftime("%d %b %Y")} · times in IST · minimum confluence score {minconf} of {NMAX} · starting capital ${CAP:,.0f}<br>Exit: <b>{tdesc}</b><br>Broker: <b>{B["name"]}</b>, all orders taker {B["taker"]}% + 18% GST{f" · monthly refund of the commission up to ₹{REFUND_CAP_INR:,.0f} when the month is profitable after fees" if shark else ""}</div>
{banner}
<div class="tiles">
<div class="tile"><label>Net P&amp;L, no fees</label><b class="{cls(net)}">{M(net, 2, True, True)}</b>{tvnote("TradingView: " + M(360.90, 2, True, True))}</div>
{fee_tile}
<div class="tile"><label>Trades · winners</label><b>{len(tr)} · {nwin}</b><label>{100 * nwin / len(tr):.1f}% win rate{" (TradingView 33.33%)" if base else ""}</label></div>
<div class="tile"><label>Profit factor</label><b>{pf:.3f}</b>{tvnote("TradingView: 1.399")}</div>
<div class="tile"><label>Max drawdown, closed trades</label><b>{M(dd, 2, False, True)}</b>{tvnote("TradingView " + M(357.45, 2, False, True) + ", counts open trades too")}</div>
</div>
{S.section(exit_mode, tgt, tdesc, minconf, qty, sym[:-3], t2lock) if setup == "as01" else as02_section(prevn, minconf, tdesc)}
<h2>Cumulative P&amp;L</h2>
<div class="legend muted"><span style="color:var(--blue)">━ no fees{" (as TradingView)" if base else ""}</span>{'<span style="color:var(--tv)">○ TradingView</span>' if base else ""}<span class="bad">┅ after {B["name"]} fees{" and refund" if shark else ""}</span></div>
{eqsvg}
{month_html}
<h2>Trades</h2><div class="tw"><table><tr><th>#</th><th>Side</th><th>Entry</th><th>Exit</th><th>Fill</th><th>Stop</th><th>Exit price</th><th>Points</th><th title="Highest profit the trade showed before it closed">Best move</th><th title="Deepest loss the trade showed before it closed (after the entry candle)">Worst move</th><th>Exit reason</th><th>Score and conditions met</th><th>P&amp;L</th>{head_tv}</tr>{rows}</table></div>
<h2>Each trade: entry, stop-loss and exit{f" (last {MAX_CARDS} of {len(tr)})" if len(tr) > MAX_CARDS else ""}</h2>
<div class="muted">Orange line: entry, red line: stop-loss, dot: exit. Blue lines: Bollinger bands, orange curve: middle band.</div><div class="grid" style="margin-top:8px">{cards}</div>
<h2>Notes</h2><ul>
<li>TradingView's tester charges no fees. Here every order is a taker order: the entry is a stop order, and the exits are the stop or a market close. Fee: {B["taker"]}% plus 18% GST on each side.</li>
{f"<li>Shark refunds the commission (not the GST), up to ₹{REFUND_CAP_INR:,.0f} a month, when the month's realised profit is positive. Here a month counts as profitable when it is positive after fees (the cautious reading; Shark's page does not say). Months are Indian calendar months by exit date, converted at ₹{USD_INR:g} per USD (also the rate used by the USD / INR switch); months at the edges of the chosen period are partial.</li>" if shark else "<li>Delta's Scalper Offer waives the closing fee on trades closed within 30 minutes (the figure shown beside the fee tile).</li>"}
<li>Best move / worst move: the most the price went in favour of, and against, the trade between the fill and the exit, in points and in R (R = distance from entry to the stop). The entry candle is left out of the worst move.</li>
<li>Exit reasons: "HA flip" Heikin Ashi colour change, "Reversal candle" opposite engulfing, "Time stop" 4 candles with under 0.5R, "SL" the stop-loss, "SL (entry)" / "SL (T1)" the stop after it was moved to the entry / to the T1 level.</li></ul></div>"""
    return dict(html=doc, n=len(tr), net=float(net), netAfterFees=float(net - fees + refund), refund=float(refund), broker=broker, matched=int(matched) if base else None,
                trades=[dict(no=t["no"], side=t["side"], entry=ist(t["t_in"]).strftime("%Y-%m-%d %H:%M"), exit=ist(t["t_out"]).strftime("%Y-%m-%d %H:%M"),
                             fill=float(round(t["fill"], 1)), stop=float(round(t["sl"], 1)), exitPrice=float(round(t["exit"], 1)), why=t["why"],
                             score=int(t["score"]), flags=t["flags"], pnl=float(round(t["pnl"], 2)), fee=float(round(t["fee"], 2))) for t in tr])
