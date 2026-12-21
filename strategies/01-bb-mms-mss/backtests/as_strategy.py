"""The collapsible "Strategy" section of the AS 01 results page: what the strategy does, in plain words, with small pictures.
The text follows the settings of the run (exit mode, targets, minimum score, quantity)."""
import os

_HERE = os.path.dirname(os.path.abspath(__file__))

CSS = """
.asv details.strat{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:18px 0 0;padding:0}
.asv details.strat>summary{cursor:pointer;padding:12px 16px;font-size:16px;font-weight:500;list-style:none}
.asv details.strat>summary::-webkit-details-marker{display:none}
.asv details.strat>summary::before{content:'▸ ';color:var(--muted)}
.asv details.strat[open]>summary::before{content:'▾ '}
.asv details.strat>summary small{font-weight:400;margin-left:8px}
.asv .sbody{padding:2px 16px 16px;font-size:14px;line-height:1.55}
.asv .sbody h3{font-size:14px;font-weight:600;margin:18px 0 6px}
.asv .sbody p{margin:4px 0}
.asv .sbody ul,.asv .sbody ol{margin:4px 0;padding-left:20px}
.asv .steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:8px 0}
.asv .step{border:1px solid var(--line);border-radius:8px;padding:8px 10px;background:#fff}
.asv .step b{display:block;font-size:13px}
.asv .step span{font-size:12px;color:var(--muted)}
.asv .scols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr));gap:16px;align-items:start}
.asv .sbody svg{width:100%;height:auto;background:#fff;border:1px solid var(--line);border-radius:8px}
.asv .cur{border-left:4px solid var(--blue,#2563eb);background:#f1f6ff;padding:8px 12px;border-radius:6px;margin:8px 0}
"""


def _candle(x, h, l, o, c):
    col = "#0a7d28" if c < o else "#c22f2f"     # y grows downwards: close above open = green
    return (f'<line x1="{x}" x2="{x}" y1="{h}" y2="{l}" stroke="{col}" stroke-width="1.5"/>'
            f'<rect x="{x - 8}" y="{min(o, c)}" width="16" height="{max(2, abs(o - c))}" fill="{col}"/>')


def _entry_svg(side):
    buy = side == "BUY"
    m = (lambda y: y) if buy else (lambda y: 230 - y)
    cs = [(40, 60, 110, 70, 104), (80, 80, 130, 86, 124), (120, 96, 172, 110, 118), (160, 84, 120, 118, 90), (200, 52, 98, 92, 58)]
    c = "".join(_candle(x, m(h) if buy else m(l), m(l) if buy else m(h), m(o), m(cl)) for x, h, l, o, cl in cs)
    ey, sy = m(84), m(178)
    up = -4 if buy else 12          # first text line sits above the line for a buy, below it for a sell
    sup = -4 if buy else 12
    band = "lower" if buy else "upper"
    word = "low" if buy else "high"
    ent = "trigger high" if buy else "trigger low"
    return f"""<svg viewBox="0 0 560 235" role="img" aria-label="{'Buy' if buy else 'Sell'} setup: failed challenge of the {band} band, trigger candle, entry and stop">
<path d="M10 {m(128)} Q120 {m(142)} 250 {m(128)} T400 {m(120)}" fill="none" stroke="#8aa4d6" stroke-width="1.5"/>
<text x="240" y="{m(152) + (0 if buy else 4)}" font-size="11" fill="#5b7bb8">{band} Bollinger Band (15m)</text>
{c}
<line x1="150" x2="440" y1="{ey}" y2="{ey}" stroke="#e0902b" stroke-width="1.6"/>
<line x1="108" x2="440" y1="{sy}" y2="{sy}" stroke="#c22f2f" stroke-width="1.6"/>
<text x="446" y="{ey + up}" font-size="11" font-weight="600" fill="#b06d12">Entry</text><text x="446" y="{ey + up + 14}" font-size="11" fill="#b06d12">stop order at</text><text x="446" y="{ey + up + 27}" font-size="11" fill="#b06d12">{ent}</text>
<text x="446" y="{sy + sup}" font-size="11" font-weight="600" fill="#c22f2f">Stop-loss</text><text x="446" y="{sy + sup + 14}" font-size="11" fill="#c22f2f">{'below' if buy else 'above'} failed {word}</text><text x="446" y="{sy + sup + 27}" font-size="11" fill="#c22f2f">(+0.12% buffer)</text>
<text x="120" y="{m(196)}" font-size="11" text-anchor="middle" fill="#555">1 failed challenge</text>
<text x="160" y="{m(40)}" font-size="11" text-anchor="middle" fill="#555">2 trigger candle</text>
<line x1="160" x2="160" y1="{m(44)}" y2="{m(76)}" stroke="#999" stroke-dasharray="2 3"/>
</svg>"""


def _r_svg(side, lock=False):
    buy = side == "BUY"
    m = (lambda y: y) if buy else (lambda y: 350 - y)
    dy = -9 if buy else 15
    cols = [(20, "SL", "Stop hit first", "Full loss, -1R"), (240, "T1 + SL", "T1 hit, then stop", "Small loss"), (460, "T1/T2 + SL (T1)" if lock else "T1/T2 + SL (entry)", "T1, T2 hit, stop moved", "Win, +1R kept" if lock else "Win")]
    paths = ["M70 230 L90 255 L110 285", "M70 230 L90 175 L110 215 L130 285", "M70 230 L85 175 L110 120 L140 175" if lock else "M70 230 L85 175 L110 120 L140 230"]
    dots = [[(110, 285, "#E24B4A", "100% out", 120)], [(90, 175, "#639922", "25% out", 100), (130, 285, "#E24B4A", "75% out", 138)],
            [(85, 175, "#639922", "25% out", 96), (110, 120, "#639922", "25% out", 120), (140, 175 if lock else 230, "#BA7517", "50% out", 148)]]

    def mp(d):
        out = []
        for tok in d.replace("M", "M ").replace("L", "L ").split():
            out.append(tok)
        res, k = [], 0
        while k < len(out):
            if out[k] in "ML":
                res.append(f"{out[k]}{out[k + 1]} {m(float(out[k + 2])):g}"); k += 3
            else:
                k += 1
        return " ".join(res)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 350" font-family="Segoe UI,Arial,sans-serif" font-size="12" fill="#444" role="img" aria-label="Three exit outcomes with R targets">',
         '<defs><marker id="a%s" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0L8 4L0 8z" fill="#E24B4A"/></marker></defs>' % side]
    for i, (x, t, sub, r) in enumerate(cols):
        o.append(f'<g transform="translate({x},0)"><text x="0" y="24" font-size="14" font-weight="600" fill="#111">{t}</text><text x="0" y="42">{sub}</text>')
        for y, c, d, lab in ((65, "#639922", 1, "T3 3R"), (120, "#639922", 1, "T2 2R"), (175, "#639922", 1, "T1 1R"), (230, "#BA7517", 0, "Entry"), (285, "#E24B4A", 1 if i == 2 else 0, "Stop")):
            dash = ' stroke-dasharray="3 3"' if (d and c == "#639922") else (' stroke-dasharray="1 4"' if d else "")
            o.append(f'<line x1="48" y1="{m(y)}" x2="196" y2="{m(y)}" stroke="{c}"{dash}/><text x="0" y="{m(y) + 4}">{lab}</text>')
        o.append(f'<path d="{mp(paths[i])}" fill="none" stroke="#333" stroke-width="2"/>')
        for cx, cy, c, lab, tx in dots[i]:
            o.append(f'<circle cx="{cx}" cy="{m(cy)}" r="4" fill="{c}"/><text x="{tx}" y="{m(cy) + (-dy + (4 if buy else -4) if (lock and i == 2 and cx == 140) else dy)}">{lab}</text>')
        if i == 2:
            o.append(f'<line x1="186" y1="{m(280)}" x2="186" y2="{m(183 if lock else 238)}" stroke="#E24B4A" stroke-width="1.5" marker-end="url(#a{side})"/><text x="176" y="{m(262) + 4}" text-anchor="end">stop moves to {"T1" if lock else "entry"}</text>')
        o.append(f'<text x="0" y="325" font-size="14" font-weight="600" fill="#111">{r}</text></g>')
    o.append("</svg>")
    return "\n".join(o)


def section(exit_mode, tgt, tdesc, minconf, qty, coin, t2lock="entry"):
    if exit_mode == "r":
        if tgt == "123":
            ex = ("<p>Three targets, measured in R (R = distance from entry to the stop): <b>1R, 2R and 3R</b>. "
                  "Sell 25% at 1R, 25% at 2R and the last 50% at 3R. After 2R is hit the stop on the rest moves to "
                  + ("the T1 level, so at least +1R of that half is kept." if t2lock == "t1" else "the entry price (breakeven).") + "</p>")
            pic = f'<div class="scols"><div><h3>Buy (long)</h3>{_r_svg("BUY", t2lock == "t1")}</div><div><h3>Sell (short)</h3>{_r_svg("SELL", t2lock == "t1")}</div></div>'
        elif tgt == "12":
            ex = "<p>Two targets: <b>1R and 2R</b>, half the position at each. After 1R the stop on the rest does not move; after 2R everything is out.</p>"
            pic = ""
        elif tgt == "1":
            ex = "<p>One target at <b>1R</b> for the whole position, or the stop, whichever comes first.</p>"
            pic = ""
        else:
            ex = "<p>One fixed target a set number of points from the entry for the whole position, or the stop, whichever comes first.</p>"
            pic = ""
        ex += ("<ul><li>Targets are limit orders placed one candle after the fill, together with the stop.</li>"
               "<li>If one candle touches both a target and the stop, the one nearer its open is taken first.</li></ul>")
    else:
        ex = ("<p>No fixed targets. The trade is closed at the next candle open when any of these happens:</p>"
              "<ul><li><b>Heikin Ashi flip</b>: the Heikin Ashi colour turns against the trade.</li>"
              "<li><b>Time stop</b>: 4 candles after entry and still under 0.5R of profit.</li>"
              "<li><b>1h ADX at 60 or higher</b>: the trend is exhausted.</li>"
              "<li><b>Opposite engulfing</b> candle on the 15m chart.</li></ul>")
        pic = ""
    return f"""<details class="strat"><summary>Strategy: how AS 01 works <small class="muted">(tap to open)</small></summary><div class="sbody">
<div class="cur"><b>Current settings:</b> {coin}, {qty:g} {coin} per trade, minimum score {minconf} of 8.<br>Exit: {tdesc}.</div>
<h3>The idea</h3>
<p>Trade <b>with</b> the bigger trend, but only after the 15-minute chart shows a small fake-out against it has failed. The setup comes from Avadhut Sathe's Bollinger Band MMS/MSS method. The steps below describe a buy; a sell is the exact mirror image (see both pictures).</p>
<h3>Entry: four things must line up (buy)</h3>
<div class="steps">
<div class="step"><b>1. Tide, 4-hour</b><span>Closed above the upper Bollinger Band within the last 6 candles: the big trend is up.</span></div>
<div class="step"><b>2. Wave, 1-hour</b><span>Same on the 1h chart, or a band break/touch (BKP) there.</span></div>
<div class="step"><b>3. Ripple, 15-minute</b><span>Price pokes below the lower band but fails to stay there, within 5 candles: the failed challenge.</span></div>
<div class="step"><b>4. Trigger</b><span>A Heikin Ashi candle flips from red to green. Entry is a stop order at that candle's high.</span></div>
</div>
<p>Higher-timeframe values always come from the last <i>closed</i> candle, never from one still forming.</p>
<div class="scols"><div><h3 style="margin-top:0">Buy (long)</h3>{_entry_svg("BUY")}</div><div><h3 style="margin-top:0">Sell (short)</h3>{_entry_svg("SELL")}</div></div>
<div>
<h3>Score: how many extras agree (0 to 8)</h3>
<p>RSI is always required. One point each for: RSI, Band break/touch, reversal candle, price vs EMA 50, Stochastic, Fibonacci under 61.8, ADX "Ungli", RSI divergence. The trade is taken only when the score is at least <b>{minconf}</b>. A higher minimum means fewer, higher-quality trades.</p>
<h3>Stop-loss</h3>
<p>Just beyond the extreme of the failed challenge (its low for a buy), plus a 0.12% buffer. The stop becomes active one candle after the fill.</p>
<h3>Limits</h3>
<p>At most 10 entries and 10 losing trades a day. The strategy is in the market with one trade at a time.</p>
</div>
<h3>Exit</h3>
{ex}
{pic}
<h3>How to use it</h3>
<ol><li>Pick the market and the dates on the left, then press Run backtest.</li>
<li>Read the net result <i>after fees</i>, not before. Fees are large here: about 24 USD per trade at 0.3 BTC.</li>
<li>Check the month-by-month table and the drawdown: a good total can hide one lucky month.</li>
<li>So far the evidence is BTC only. Score 5 with 1R / 2R / 3R targets was positive in the three periods tested (about 20 trades a year); the other scores lost in at least one period. ETH and SOL are not re-tested yet.</li></ol>
</div></details>"""
