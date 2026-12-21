# AS 01 backtests

Python copy of `pine/AS 01 BB MMS-MSS.pine`, checked trade by trade against TradingView's Strategy Tester.

## Check against TradingView (1 Sep to 21 Dec 2026, BTCUSD.P 15m, Delta India, 0.3 BTC)

| | This backtest | TradingView |
|---|---|---|
| Trades / winners | 21 / 7 | 21 / 7 |
| Net P&L, no fees | +360.91 USD | +360.90 USD |
| Profit factor | 1.399 | 1.399 |

All 21 trades have the same entry candle, exit candle and P&L. Open [as01_report.html](as01_report.html) in a
browser for the tables and a chart of every trade; the trades are also in
[as01_trades_sep-dec2026.csv](as01_trades_sep-dec2026.csv).

- **Minimum confluence score:** the TradingView chart used **2**, the script default and the strategy README say **3**.
  At 3 only 17 of the 21 trades happen (the other four score exactly 2).
- **Fees:** TradingView's tester charges none. With Delta taker fees (0.05% + 18% GST each side; entry, stop and
  signal exits are all taker) the same 21 trades are -161 USD, or -99 USD with the Scalper Offer.

## Files

| File | What it is |
|---|---|
| `as01.py` | The strategy: indicators, setup, order and exit rules as in the Pine script |
| `as_view.py` | Runs it for a market and period and builds the report block |
| `report.py` | Writes `as01_report.html` and the CSV for the TradingView check |

These are a snapshot. The working copy runs inside the `5EMA-TradingView` repository
(`research/as_setups/`) because it uses that repository's candle files and replay helpers
(`research/backtest_app`, the Delta India history), and the **AS Setups** tab of its strategy lab
(`research/backtest_app/lab.py`, port 8771) runs it for any market and period.

## Not yet done

- Longer periods (2024 to 2026) and ETH and SOL, with settings chosen on 2024-2025 and checked on 2026.
- The "R targets" exit mode is not in the Python copy (AS exits only).
