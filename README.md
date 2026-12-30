# ArBo AI Trader — Paper Trading Starter

This is a learning prototype. It does **not** place real orders and is not connected to a broker.

## Run on a computer or cloud server

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown by Streamlit. On an iPhone, use the same secure hosted URL after deploying to a cloud host.

## What it does

- Fetches recent 15-minute NSE candles through Yahoo Finance (`yfinance`).
- Calculates EMA 9, EMA 21 and RSI 14.
- Shows BUY / SELL / HOLD signals.
- Simulates one paper-trading cycle when you press the button.
- Stores the virtual account and trade history in SQLite.

## Important limitations

- Yahoo Finance data may be delayed, incomplete, rate-limited, or unavailable. It is not an execution-grade market feed.
- The newest candle is dropped to reduce the chance of using an unfinished candle.
- A signal is only evaluated when you press **Run one paper-trading cycle**. This starter is not an always-running autonomous bot.
- The initial prototype does not fully implement a daily loss lock, fees, slippage, corporate actions, or mark-to-market valuation. Add and test these before relying on results.
- EMA/RSI rules are experimental and do not predict profitable trades.
- Do not add broker credentials or enable live orders to this prototype.

## Suggested next upgrades

1. Add a reliable, broker-authorized market data feed.
2. Add automated candle scheduling and duplicate-signal protection.
3. Add complete daily loss controls, fees, slippage, audit logs and backtesting.
4. Paper-test for 30 days before considering any broker integration.
5. Review current SEBI, exchange and broker requirements before any live algo trading.
