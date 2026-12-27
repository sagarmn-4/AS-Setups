"""Draws sample-trades.html: the two example trades of the trap reversal setup.

    python draw_trades.py

Downloads Binance spot BTCUSDT 15-minute candles for October 2025 on the first
run (saved in data/). Levels are the ones listed in ../README.md; this script
only draws them, it does not search for setups. Needs numpy.
sample-trades.png is a screenshot of the page, 1500 px wide at 2x scale.
"""
import os
import urllib.request
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MONTH = "2025-10"
URL = ("https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/spot/monthly/klines/"
       f"BTCUSDT/15m/BTCUSDT-15m-{MONTH}.zip")

WIDTH, LEFT, RIGHT, CHART_H = 1500, 70, 1270, 560
BG, GRID, TEXT, MUTED = "#ffffff", "#e6e8ee", "#131722", "#5d6475"
UP, DOWN, LIQUIDITY = "#089981", "#e0343f", "#8a6d00"
ENTRY, T_COLOURS = "#c96a00", ("#1f5fe0", "#9226b0", "#00796b")

# Candle times are IST, written as day + "T" + time of October 2025.
BUY = dict(
    title="BUY example, 22 to 23 Oct 2025",
    subtitle="BTC 15 minute, the same trade the video explains (times in IST)",
    window=("22T12:00", "23T13:00"), prices=(106450, 110400), side=1,
    level=107473, level_text="Liquidity 107,473 (base of the last rise)", level_end=None, level_dy=20,
    first=("22T16:30", 106708), trap="23T02:30",
    breaks=[("22T16:45", "22T18:00", 108207), ("23T03:30", "23T04:45", 107683)],
    entry="23T06:30", stop=107500, targets=(108411, 108796, 109163),
    marks=[("22T16:30", 106708, -26, 0), ("22T18:00", 108250, -6, -42), ("23T02:30", 106666, -28, 6),
           ("23T04:45", 107760, -14, -44), ("23T05:30", 107500, 14, 40)],
    steps=["Price falls to the liquidity level and leaves a low (106,708). Mark that low.",
           "First change of character: higher low, then a break of the last swing high. "
           "This is only the wake up call, no trade.",
           "The trap: price comes back and breaks the first low (106,667), taking out early buyers.",
           "Second change of character: again a higher low, then a close above the swing high. Direction is now up.",
           "Pullback, then a green candle closes above the previous candle’s high. "
           "Buy next candle, stop under the pullback low.",
           "Exit one third at each target. Here all three were reached by 12:00 the same day."])
SELL = dict(
    title="SELL example, 20 to 21 Oct 2025",
    subtitle="BTC 15 minute, the reverse trade from the same video (times in IST)",
    window=("20T10:00", "21T12:00"), prices=(107150, 112000), side=-1,
    level=111679, level_text="Liquidity 111,679 (top of the last rise)", level_end="20T14:00", level_dy=-34,
    first=("20T14:00", 111679), trap="20T21:15",
    breaks=[("20T15:00", "20T16:30", 110691), ("20T22:15", "20T23:00", 110110)],
    entry="21T03:00", stop=111272, targets=(110110, 109855, 107402),
    marks=[("20T14:00", 111679, 26, -10), ("20T16:30", 110600, 0, 34), ("20T21:15", 111705, 26, -8),
           ("20T23:00", 109855, 0, 28), ("21T01:30", 111272, 0, -26)],
    steps=["Price rises to a top and falls away. Mark that high (111,679).",
           "First change of character: lower high, then a lower low. Wake up call only, no trade.",
           "The trap: price comes back and breaks the first high (111,705), taking out early sellers.",
           "Second change of character: again a lower high, then a close below the swing low. Direction is now down.",
           "Pullback, then a red candle closes below the previous candle’s low. "
           "Sell next candle, stop above the pullback high.",
           "Exit one third at each target. T1 and T2 were reached. T3 was missed by 71 points, "
           "so the last third closed at the entry price (21 Oct, 20:15)."])


def load():
    """Rows of (IST time, open, high, low, close)."""
    path = os.path.join(DATA, os.path.basename(URL))
    if not os.path.exists(path):
        os.makedirs(DATA, exist_ok=True)
        urllib.request.urlretrieve(URL, path)
    with zipfile.ZipFile(path) as z:
        lines = z.read(z.namelist()[0]).decode().splitlines()
    rows = np.array([[float(v) for v in ln.split(",")[:5]] for ln in lines if ln[0].isdigit()])
    ms = rows[:, 0] / (1000 if rows[0, 0] > 1e14 else 1)  # newer files use microseconds
    return (ms / 1000 + 19800).astype("int64").astype("datetime64[s]"), rows[:, 1:]


def text(x, y, s, size=15, colour=TEXT, weight=400, anchor="start"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{colour}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>')


def line(x1, y1, x2, y2, colour, width=1.5, dash=""):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{colour}" stroke-width="{width}" stroke-dasharray="{dash}"/>')


def rect(x, y1, y2, width, colour, extra=""):
    return (f'<rect x="{x:.1f}" y="{min(y1, y2):.1f}" width="{width:.1f}" '
            f'height="{max(1.2, abs(y1 - y2)):.1f}" fill="{colour}" {extra}/>')


def badge(x, y, n, radius=12):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" fill="{TEXT}"/>'
            + text(x, y + 5, n, radius + 2, BG, 700, "middle"))


def panel(times, candles, t, top):
    start, end = (np.datetime64(f"{MONTH}-{w}") for w in t["window"])
    keep = (times >= start) & (times < end)
    times, candles = times[keep], candles[keep]
    low, high = t["prices"]
    long = t["side"] > 0
    y0 = top + 70

    def at(when):
        return int(np.flatnonzero(times == np.datetime64(f"{MONTH}-{when}"))[0])

    def px(i):
        return LEFT + 8 + i * (RIGHT - LEFT - 16) / (len(candles) - 1)

    def py(price):
        return y0 + (high - price) / (high - low) * CHART_H

    out = [text(24, top + 26, t["title"], 23, TEXT, 700), text(24, top + 51, t["subtitle"], 15, MUTED)]
    for price in range(int(low // 500 + 1) * 500, int(high) + 1, 500):
        out += [line(LEFT, py(price), RIGHT, py(price), GRID, 1),
                text(LEFT - 8, py(price) + 4, f"{price:,}", 12, MUTED, anchor="end")]
    for i, when in enumerate(times):
        clock = str(when)[11:16]
        if clock.endswith("00") and int(clock[:2]) % 3 == 0:
            out.append(text(px(i), y0 + CHART_H + 20, clock, 12, MUTED, anchor="middle"))

    e = at(t["entry"])
    entry, stop, targets = candles[e, 0], t["stop"], t["targets"]
    risk = abs(entry - stop)
    out += [rect(px(e), py(entry), py(stop), RIGHT - px(e), DOWN, 'opacity=".13"'),
            rect(px(e), py(entry), py(targets[1]), RIGHT - px(e), UP, 'opacity=".09"')]

    level_end = px(at(t["level_end"])) if t["level_end"] else RIGHT
    out += [line(LEFT, py(t["level"]), level_end, py(t["level"]), LIQUIDITY),
            text(LEFT + 6, py(t["level"]) + t["level_dy"], t["level_text"], 13, LIQUIDITY, 600)]
    when, price = t["first"]
    out.append(line(px(at(when)), py(price), px(at(t["trap"])) + 20, py(price), LIQUIDITY, 1.5, "7 4"))
    for a, b, price in t["breaks"]:
        out.append(line(px(at(a)), py(price), px(at(b)), py(price), TEXT, 1.5, "2 3"))

    for i, (o, h, l, c) in enumerate(candles):
        colour = UP if c >= o else DOWN
        out += [line(px(i), py(h), px(i), py(l), colour, 1.3), rect(px(i) - 4, py(o), py(c), 8, colour)]

    levels = [(stop, "SL", DOWN), (entry, "Entry", ENTRY)] + list(zip(targets, ("T1", "T2", "T3"), T_COLOURS))
    for price, name, colour in levels:
        reward = f" {abs(price - entry) / risk:.1f}R" if name[0] == "T" else ""
        out += [line(px(e), py(price), RIGHT, py(price), colour, 2, "2 4"),
                text(RIGHT + 8, py(price) + 5, f"{name} {price:,.0f}{reward}", 14, colour, 600)]
    for price, colour in zip(targets, T_COLOURS):  # dot on the candle that reached the target
        reached = candles[e:, 1] >= price if long else candles[e:, 2] <= price
        if reached.any():
            out.append(f'<circle cx="{px(e + int(reached.argmax())):.1f}" cy="{py(price):.1f}" r="6" '
                       f'fill="{colour}" stroke="{BG}" stroke-width="2"/>')

    y = py(candles[e, 2]) + 14 if long else py(candles[e, 1]) - 34
    out += [rect(px(e) - 17, y, y + 20, 34, UP if long else DOWN, 'rx="3"'),
            text(px(e), y + 15, "L1" if long else "S1", 13, BG, 700, "middle")]
    for n, (when, price, dx, dy) in enumerate(t["marks"], 1):
        x, y = px(at(when)), py(price)
        out += [line(x, y, x + dx, y + dy, MUTED, 1), badge(x + dx, y + dy, n)]
    for n, step in enumerate(t["steps"], 1):
        y = y0 + CHART_H + 60 + (n - 1) * 25
        out += [badge(82, y - 5, n, 10), text(102, y, step)]
    return "".join(out)


def main():
    times, candles = load()
    page = (f'<!DOCTYPE html><meta charset="utf-8"><title>Trap reversal: sample trades</title>'
            f'<style>body{{margin:0;background:{BG};color:{TEXT};width:{WIDTH}px;padding:24px 0;'
            f'font-family:Inter,system-ui,"Liberation Sans",Arial,sans-serif}}'
            f'h1{{font-size:28px;margin:0 24px 6px}}p{{margin:0 24px 14px;color:{MUTED};font-size:16px}}</style>'
            f'<h1>Trap strategy: how an entry and exit would look</h1>'
            f'<p>Real candles. Colours follow your SN 5 EMA script. Both are the video’s own picks, '
            f'so they show the rules, not how often they work.</p>'
            f'<svg width="{WIDTH}" height="1710" font-family="inherit">'
            f'{panel(times, candles, BUY, 10)}{panel(times, candles, SELL, 875)}</svg>')
    with open(os.path.join(HERE, "sample-trades.html"), "w", encoding="utf-8") as f:
        f.write(page)


if __name__ == "__main__":
    main()
