# 08 · Trap reversal

Not from an Avadhut Sathe sheet. Rules come from the video [Spot The Ultimate Move, Stock Learners](https://www.youtube.com/watch?v=XHOxOGlaAKw). BTC, 15 minute chart.

**Status:** outline and sample trades only. Not backtested, no Pine script yet.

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
| Trap | Price breaks the first low or high | Same; the allowed near miss is an open choice below |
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

## Risks to check in the test

- **Fees.** The stops are small, about 350 points. At the 0.05% taker fee plus GST, a round trip costs about 125 points, a third of the risk.
- **Futures prices differ from spot.** On Binance futures the trap did not break the first level in either example. The buy missed by 228 points and the sell by 1 point. A strict rule would have skipped both trades there.
- **Few trades.** Five conditions must line up in order, so signals may be rare.
- **Hand-picked examples.** The video shows winners chosen after the move, and its large reward claims are not evidence.

## Open choices before testing

- Trap: accept a near miss of up to 0.25% on futures, or require a true break? Proposed: accept the near miss.
- Stop: under the pullback as in the video, or wider under the trap low? Proposed: under the pullback, and test the wider one beside it.

## Files

- `visuals/sample-trades.png` and `sample-trades.html`: the picture above, as an image and as a page.
- `visuals/draw_trades.py`: draws the page (needs numpy; downloads the candles on the first run).
