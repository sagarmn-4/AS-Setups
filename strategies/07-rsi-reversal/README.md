# 07 · RSI reversal

Own rules, not from an Avadhut Sathe sheet. BTC, 15 minute chart.

**Status:** Pine script compiles and runs on TradingView (15m BTC, Delta Exchange India). It loses money after fees there and in the Python backtest, so use it for alerts and paper testing only. Not connected to any trading bot.

![Short example](visuals/short-example.png)

23 December 2026 on the TradingView chart (times in IST). RSI crosses 70 at 01:45 and closes near 79: the alert candle. RSI rises to about 90 and closes below the alert candle's RSI at 04:30: the entry candle. The sell fills at 04:45. This example is a winner, chosen to show the rule clearly.

## Rules

- **Sell alert candle:** RSI 14 closes at 70 or above after closing below 70. No trade yet.
- **Sell entry candle:** the first later candle whose RSI closes below the alert candle's RSI, however high RSI went in between.
- **Buy (mirror):** the alert candle closes at 25 or below after closing above 25. The entry candle is the first later one whose RSI closes above the alert candle's RSI.
- After an entry candle, a new alert candle is needed for the next signal.
- **Entry:** at the open of the candle after the entry candle closes.
- **Exit:** fixed 400 point target and fixed 400 point stop, measured from the fill price.
- One trade at a time. Signals during a trade are ignored.

## Chart

Same look as the SN 5 EMA strategy (compact tags): an S12 / L13 tag at each entry, Entry, SL and Target lines that end where the trade closes with the level that was hit, and a green or red dot at the exit. In the RSI pane, an orange line runs at the alert candle's RSI until it is broken. The last 100 trades keep their lines, the most TradingView's label limit allows. After adding or updating the script, untick "Trades on chart" in the Style tab.

## Alerts

`pine/SN RSI.pine` sends entry, target and stop messages, plus a message when RSI closes at 70 or 25 even if no trade is taken. Create one TradingView alert on the strategy with the condition "Order fills and alert() function calls" and this message:

```
{{strategy.order.alert_message}}
```

## Backtest

`python backtests/rsi.py` (needs numpy; downloads Binance futures candles on the first run). Points are per 1 BTC. Fees are 0.05% taker and 0.02% maker plus 18% GST. Slippage and funding are not counted.

| Period | Trades | Won | Gross points | Fee points | Net points | Shorts net | Longs net |
|---|---|---|---|---|---|---|---|
| Jan 2023 to Nov 2026 | 1,999 | 46.1% | -62,131 | 145,531 | -207,662 | -144,664 | -62,999 |
| Dec 2025 to Nov 2026 | 557 | 48.8% | -5,200 | 41,938 | -47,138 | -35,855 | -11,283 |

The first version sold as soon as RSI crossed 70 and bought on the first uptick after 25. It lost 223,988 points net over the full period and 50,289 over the last 12 months.

TradingView strategy tester, 1 September to 27 December 2026, 0.1 BTC: -1,314.54 USD after fees, 16.69% maximum drawdown.

The rules lose before fees as well, and fees make up most of the loss. TradingView results will differ a little: the script charges the taker fee on both sides, and prices differ by exchange.
