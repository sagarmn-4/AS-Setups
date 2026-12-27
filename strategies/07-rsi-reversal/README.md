# 07 · RSI reversal

Own rules, not from an Avadhut Sathe sheet. BTC, 15 minute chart.

**Status:** Pine script compiles and runs on TradingView (15m BTC, Delta Exchange India). It loses money after fees there and in the Python backtest, so use it for alerts and paper testing only. Not connected to any trading bot.

![Sample trades](visuals/sample-trades.png)

Real candles from November 2026 (times in IST). Both examples are winners, chosen to show the rules clearly.

## Rules

- **Sell:** RSI 14 closes at 70 or above after closing below 70.
- **Buy:** RSI 14 closes at 25 or below, and the next candle's RSI closes higher.
- **Entry:** at the open of the candle after the signal.
- **Exit:** fixed 400 point target and fixed 400 point stop, measured from the fill price.
- One trade at a time. Signals during a trade are ignored.

## Chart

Same look as the SN 5 EMA strategy (compact tags): an S12 / L13 tag at each entry, Entry, SL and Target lines that end where the trade closes with the level that was hit, and a green or red dot at the exit. The last 100 trades keep their lines, the most TradingView's label limit allows. After adding or updating the script, untick "Trades on chart" in the Style tab.

## Alerts

`pine/SN RSI.pine` sends entry, target and stop messages, plus a message when RSI closes at 70 or 25 even if no trade is taken. Create one TradingView alert on the strategy with the condition "Order fills and alert() function calls" and this message:

```
{{strategy.order.alert_message}}
```

## Backtest

`python backtests/rsi.py` (needs numpy; downloads Binance futures candles on the first run). Points are per 1 BTC. Fees are 0.05% taker and 0.02% maker plus 18% GST. Slippage and funding are not counted.

| Period | Trades | Won | Gross points | Fee points | Net points | Shorts net | Longs net |
|---|---|---|---|---|---|---|---|
| Jan 2023 to Nov 2026 | 2,041 | 45.5% | -73,279 | 150,709 | -223,988 | -143,122 | -80,865 |
| Dec 2025 to Nov 2026 | 575 | 48.5% | -6,800 | 43,489 | -50,289 | -31,837 | -18,452 |

TradingView strategy tester, 1 September to 27 December 2026, 0.1 BTC: -1,414.60 USD after fees, 15.74% maximum drawdown.

The rules lose before fees as well, and fees make up most of the loss. TradingView results will differ a little: the script charges the taker fee on both sides, and prices differ by exchange.
