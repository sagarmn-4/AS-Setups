# AS Setups

Avadhut Sathe (AS) trading setups turned into TradingView Pine strategies, one at a time.
Every strategy reuses the SN 5 EMA strategy's framework (entry, exit and stop-loss visuals,
summary table, alerts) from `sagarmn-4/5EMA-TradingView`. Only the setup logic changes.
They are tested on BTC and ETH.

## Layout

```
README.md            this file: list of strategies and their status
shared/              notes common to all strategies (terms, timeframes, risk rules)
strategies/
  NN-name/
    README.md        outline, entry and exit rules
    visuals/         sample chart page and image
    pine/            the TradingView script
    backtests/       results
```

## Strategies

| # | Strategy | Source sheet | Status |
|---|---|---|---|
| 01 | [Bollinger Band MMS/MSS](strategies/01-bb-mms-mss/) | Bollinger Band (MMS/MSS) Setup | Rebuilt on PAPA/SMM rules, compiles on TradingView (15m BTC), first BTC backtest done: not profitable yet |
| 02 | Fake breakout / breakdown | Fake Breakout / Breakdown Setup | Planned |
| 03 | SMM double screen | SMM Decision Check List | Planned |
| 04 | 3rd wave | Check List for 3rd Wave Setup | Planned |
| 05 | PAPA genuine breakout / breakdown | PAPA Decision Sheet | Planned |
| 06 | Ending diagonal (experimental) | Ending Diagonal Setup | Planned |

Not planned, because they can't be coded faithfully: Elliott Wave counting, gap up / gap down
(crypto trades 24/7), and the Futures and Options guide (it picks instruments, not signals).
