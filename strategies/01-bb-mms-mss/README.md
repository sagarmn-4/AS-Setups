# 01 · Bollinger Band MMS/MSS

Source: Avadhut Sathe "Bollinger Band (MMS/MSS) Setup" checklist, with the PAPA notes on
Ungli, BKP and BKT. Terms and timeframes: [shared notes](../../shared/README.md).

![Sample chart](visuals/sample-chart.png)

Sample data, drawn to show the idea. Open [visuals/sample-chart.html](visuals/sample-chart.html)
in a browser for the full page.

## How it works

The strategy runs on a 15 minute chart and reads the 1 hour and 4 hour Bollinger Bands in
the background. It trades with the 4 hour trend, enters when a 15 minute pullback against it
fails at the band, and exits on the Heikin Ashi colour change.

## Entry

Required, all four (buy shown, sell is the mirror):

1. Tide 4h: band challenged on the upside.
2. Wave 1h: band challenged on the upside, or BKP.
3. Ripple 15m: downside band challenge failed.
4. Ripple 15m: Heikin Ashi colour changes from red to green.

Confluence, need 3 of 8 and RSI must be one of them:

- RSI above 40 (best crossing above 60); for sells below 60 (best crossing below 40)
- BKP / BKT on the 15m band
- Bullish reversal candle or long lower wick without follow-up
- Support taken at the 50 EMA, or a failed breakdown of it
- Stochastic positive crossover, better from oversold
- Fibonacci retracement under 61.8% of the last swing
- 1h ADX in Ungli state with +DI above -DI
- Bullish divergence (stochastic or RSI)

Order: a stop order at the trigger candle's high (long) or low (short), like SN 5 EMA.

## Stop loss

- At the low of the candle that challenged the band (high for shorts). This is 1R for sizing.
- Exit early if an opposite-colour Heikin Ashi candle closes past the first trigger candle's open.
- Time stop: no follow-up within 4 candles, exit.

## Exit

- Trail: exit when the 15m Heikin Ashi flips back.
- Exit if 1h ADX reaches about 60.
- Exit at an opposite reversal pattern.
- Option: SN 5 EMA's R targets (T1, T2, T3, stop to entry after T2).

## Defaults to confirm

- AS exits are the default; R targets are an option.
- Entry on a stop order at the trigger candle's high or low, not on its close.
- Alerts only, no Shark or Delta orders.
- Band challenge means a close beyond the band, not a wick touch.
- Both directions on; each can be switched off.

## Status

Pine script written (`pine/AS 01 BB MMS-MSS.pine`) and compiling on TradingView, alerts only. The Python backtest reproduces TradingView's trades exactly (21 of 21, 1 Sep to 21 Dec 2026); see [backtests](backtests/). Longer periods and ETH/SOL still to do. Note: the TradingView chart ran with minimum confluence score 2, the default here is 3.
