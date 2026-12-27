# 08 · Trap reversal

Not from an Avadhut Sathe sheet. Rules come from the video [Spot The Ultimate Move, Stock Learners](https://www.youtube.com/watch?v=XHOxOGlaAKw). BTC, 15 minute chart.

**Status:** backtested, loses money after fees over the last 12 months on BTC and Ethereum. No Pine script, not connected to any trading bot.

Trade a trend reversal only after the market has fooled people once: first turn, trap, second turn, then enter on the pullback.

![Sample trades](visuals/sample-trades.png)

Real candles (Binance spot, times in IST). Both examples are the video's own picks, so they show the rules, not how often they work.

## Buy rules

The sell is the exact mirror.

1. **Liquidity level.** Mark the 1 hour swing lows where price turned before a big move. Wait for price to fall back to one.
2. **First low.** Price reaches the level and leaves a low. Mark it.
3. **First change of character.** Price makes a higher low, then goes above the last swing high. This is only the wake up call. No trade.
4. **Trap.** Price falls again and breaks the first low.
5. **Second change of character.** Price makes a higher low again, then a candle closes above the swing high. The direction is now up.
6. **Entry.** Wait for a pullback. When a green candle closes above the previous candle's high, buy at the next candle.
7. **Stop.** Under the pullback low.
8. **Targets.** The next liquidity levels above. Close one third at each of T1, T2 and T3, and move the stop to entry after T2, as in SN 5 EMA.

## What the video says and what was filled in

The video leaves several rules to the eye. The exact rules below are proposals shaped on the two example trades, so they need testing on other dates.

| Rule | In the video | Proposed exact rule |
|---|---|---|
| Liquidity level | Open a bigger timeframe, mark where price reversed | 1 hour swing with 3 lower or higher candles on each side |
| Swing high or low | Shown by hand | 15 minute swing with 2 candles on each side |
| Trap | Price breaks the first low or high | Same, or a near miss of up to 0.25% |
| Entry candle | "A good green candle" after the pullback, on 5 or 15 minutes | Close beyond the previous candle's high (buy) or low (sell) |
| Stop | Never stated; the drawn box sits just beyond the pullback | Pullback low (buy) or high (sell) |
| Targets | Every level where price turned before | T1 and T2: next two 15 minute swings at least 1.5R away. T3: next 1 hour swing beyond T2 |
| Setup expiry | Not mentioned | Cancel if the trap has not come within 24 hours |

## The two example trades

R is the distance from entry to stop.

| | Buy, 23 Oct 2025 | Sell, 21 Oct 2025 |
|---|---|---|
| Entry | 107,845 at 06:30 | 110,887 at 03:00 |
| Stop | 107,500 (345 points) | 111,272 (385 points) |
| T1 | 108,411, 1.6R, reached | 110,110, 2.0R, reached |
| T2 | 108,796, 2.8R, reached | 109,855, 2.7R, reached |
| T3 | 109,163, 3.8R, reached | 107,402, 9.1R, missed by 71 points |

In the sell, price turned back up after missing T3, so the last third closed at the entry price.

## Backtest

`python backtests/trap.py` (needs numpy; downloads Binance futures candles on the first run). Net percent of the position size, added up over the trades, after fees (0.05% taker, 0.02% maker, plus 18% GST). Slippage and funding are not counted.

| Coin and stop | 27 Nov to 26 Dec 2026 | Last 12 months | Since Feb 2023 |
|---|---|---|---|
| BTC, pullback stop | +2.78% (5 trades) | -21.91% (145) | -69.21% (566) |
| BTC, trap stop | -0.50% (5) | -6.56% (78) | -32.93% (328) |
| ETH, pullback stop | -4.90% (9) | -27.05% (99) | -53.67% (409) |
| ETH, trap stop | -8.21% (6) | -19.13% (58) | -80.37% (261) |

The trap stop sits at the trap low (buy) or high (sell) instead of the pullback. The code finds both example trades at the same times. Details fixed for the test:

- The first low (high) must be the lowest (highest) of the past 24 hours.
- The trap counts from 0.25% before the first low or high to 1% past it. On futures neither example breaks the first level exactly.
- Targets are only levels price has not crossed since, so the sell example gets lower targets than in the picture.

## Files

- `visuals/sample-trades.png` and `sample-trades.html`: the picture above, as an image and as a page.
- `visuals/draw_trades.py`: draws the page (needs numpy; downloads the candles on the first run).
- `backtests/trap.py`: the backtest. Add `trades` to list the last month's trades.
