# Shared notes

## Timeframes (triple screen)

| Screen | Role | Timeframe |
|---|---|---|
| Tide | Direction of the trend. Trade only with it. | 4 hour |
| Wave | Pullback against the Tide | 1 hour |
| Ripple | Entry timing, stop and trailing | 15 minute (the chart the strategy runs on) |

ADX + Bollinger + RSI is not applied below 15 minutes (PAPA notes).

## Terms

- **Band challenged:** a candle closes beyond the Bollinger Band (upper for upside, lower for downside).
- **Challenge failed:** price pokes through a band but closes back inside and the next candle does not extend the move.
- **BKP (Bhagwan Ka Prasad):** price is falling, the lower Bollinger Band supports it, the fall stops and price moves up a little.
- **BKT (Bapu Ki Tapli):** the mirror of BKP at the upper band.
- **Ungli setup:** ADX turns up like a finger, ideally rising from the 12 to 15 zone. Below 12 to 15, don't trust the trend.
- **ADX unsustainable:** ADX around 60. Exit.
- **Asta system:** the Avadhut Sathe method from the SMM and PAPA courses.

## Default indicator settings

Bollinger Bands 20, 2 · ADX/DMI 14 · RSI 14 (above 60 bullish, below 40 bearish) ·
Stochastic 5, 3, 3 · MACD 12, 26, 9 · EMA 50 · Heikin Ashi · heavy volume = 50% above the
10-candle average.

## Risk rules (every strategy)

- Reward to risk at least 3 to 1 before entry (SMM).
- Risk at most 2% of capital per trade.
- Stop trading for the month after an 8% loss.
- No trade if any checklist signal contradicts the direction.
- Never add to a losing trade.
