# BTCUSD.P 15m, baseline (all SMM switches off)

- Chart: Delta Exchange India BTCUSD.P perpetual, 15 minute, TradingView strategy tester.
- Range shown: Sep 1, 2026 to Dec 21, 2026 (about 3.5 months).
- Settings: defaults, fixed 0.1 BTC, 1,176 USD starting capital (1 lakh INR at 85), 50x margin, AS exits.

| Metric | Value |
|---|---|
| Total P&L | -154.85 USD (-13.17%) |
| Closed trades | 105 |
| Profitable | 47.62% (50 of 105) |
| Profit factor | 0.92 |
| Max drawdown | 594.35 USD (44.92%) |

Notes
- Slightly under break-even. Not yet profitable; no tuning done.
- An earlier run at 0.3 BTC (a stale saved setting on the chart) hit 3 margin calls, so quantity matters at 50x.
- Not yet compared: R:R >= 3, 2% risk sizing, 4h MACD slope, volume, loss stop, stop-entry mode, ETH.
