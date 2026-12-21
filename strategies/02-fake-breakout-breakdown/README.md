# AS 02 Fake breakout / breakdown

Source sheet: Fake Breakout / Breakdown Setup. **Status:** Python backtest only (no Pine script yet); runs in the AS Setups tab of the strategy lab (5EMA-TradingView repository, `research/as_setups`).

Rules as coded (`backtests/as02.py`, needs the helpers in `../01-bb-mms-mss/backtests/`): 1h entry candle, 4h Bollinger Band not challenged, 1h close on the right side of its middle band, a candle breaks the lowest low (highest high) of the previous 50 candles after a significant fall (rally), next candle breaks back through it (stop-entry), 10-point score (minimum 3), stop beyond the failed candle, exits 1R / 2R / 3R (25/25/50) with the stop moved to +1R after 2R. Volume and shakeout checks are not coded (no volume in the candle files).

Results on BTC after Shark fees and refund, 0.3 BTC (lookback 50, score 3): 2024 +1,120, 2025 +512, 2026 +1,602 USD (56 trades). Ethereum and Solana lose in every setting tested. Settings were chosen from about 100 combinations on the same data, so treat as a lead, not proof.
