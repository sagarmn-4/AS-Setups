# 01 · Bollinger Band MMS/MSS

Source: Avadhut Sathe "Bollinger Band (MMS/MSS) Setup" checklist, with the PAPA notes on
Ungli, BKP and BKT. Terms and timeframes: [shared notes](../../shared/README.md).

![Sample chart](visuals/sample-chart.png)

Sample data, drawn to show the idea. Open [visuals/sample-chart.html](visuals/sample-chart.html)
in a browser for the full page.

## How it works

The strategy runs on any chart from 15 minutes up (backtested on 15m). It looks for a Weapon
candle: a candle that closes outside the Bollinger Band while the trend is gaining strength
(the Ungli) and direction and momentum agree. It enters, puts the stop at the Weapon candle's
extreme, and gets out quickly if the move does not follow through. Rules come from the PAPA
and SMM books (page numbers in `/research/papa-smm-strategy-ideas.md`).

## Entry (buy shown, sell is the mirror)

All on the Weapon candle's close:

1. Close above the upper Bollinger Band (20, 2). The first close outside by default.
2. Ungli: ADX(14) is rising, at least 12, and was at or below 15 within the last 10 candles.
3. +DI is above -DI.
4. RSI(14) is above 60 (sell: below 40).

Order: at the next candle's open (default), or a stop order at the Weapon candle's high / low,
valid for the next candle only.

## Stop loss

The low of the Weapon candle (high for shorts), plus the optional 0.12% buffer. This is 1R.

## Exit

- No follow-up: a follow-up candle is a close beyond the Weapon candle's high (low for shorts).
  If none arrives within 5 candles of the Weapon, exit.
- ADX reaches 60: exit.
- Major support / resistance: the nearest confirmed swing pivot (10 candles each side) beyond
  the entry, placed as a limit exit.
- Option: SN 5 EMA's R targets (T1, T2, T3, stop to entry after T2).

## SMM extras (switches in group 8, all off by default)

| Switch | Rule |
|---|---|
| Risk sizing | Quantity = 2% of equity / stop distance, capped by leverage (SMM p75-76) |
| Reward:risk | Skip if distance to the nearest swing S/R is under 3x the stop (SMM p72) |
| Loss stop | No new setups after 4 losing trades in a row, until the next study day (SMM p75) |
| Tide filter | 4h MACD histogram rising for buys, falling for sells (SMM p70-71) |
| Volume | Weapon candle volume above its 20 candle average (PAPA p42) |

## Defaults and assumptions

- Fixed 0.1 BTC, 1 lakh INR capital, 50x margin, last 10 trades kept on the chart, real Bollinger Bands drawn.
- The 1h and 4h band logic, Heikin Ashi entry and the 8 point confluence score from the first draft are gone. Weapon, Ungli, DI and RSI replace them.
- Ungli "rising from a 12-15 start" is coded as ADX rising now, at least 12, with a low at or below 15 in the last 10 candles.
- The monthly -8% stop and the 5 EMA side filter are not coded.
- Alerts only, no Shark or Delta orders.

## Status

Rebuilt on the book rules (2026-12-21) and compiling on TradingView. First backtest: [backtests/2026-12-21-btc-15m-baseline.md](backtests/2026-12-21-btc-15m-baseline.md). Switch comparisons and ETH still to do.
