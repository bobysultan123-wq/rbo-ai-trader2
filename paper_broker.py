import sqlite3
from datetime import date
import pandas as pd

class PaperBroker:
    STARTING_CASH = 1000.0
    RISK_PER_TRADE = 10.0
    DAILY_LOSS_LIMIT = 20.0
    STOP_PCT = 0.01
    TARGET_PCT = 0.02

    def __init__(self, db_path="arbo_paper.db"):
        self.db_path = db_path
        with self._conn() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS account
                (id INTEGER PRIMARY KEY CHECK(id=1), cash REAL NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS positions
                (symbol TEXT PRIMARY KEY, qty INTEGER, entry REAL, stop REAL, target REAL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS trades
                (id INTEGER PRIMARY KEY AUTOINCREMENT, time TEXT, symbol TEXT,
                 side TEXT, qty INTEGER, price REAL, note TEXT)""")
            con.execute("INSERT OR IGNORE INTO account(id,cash) VALUES(1,?)",
                        (self.STARTING_CASH,))

    def _conn(self):
        return sqlite3.connect(self.db_path)

    def process_signal(self, symbol, price, signal):
        if price <= 0:
            return "Invalid price; no trade."
        with self._conn() as con:
            pos = con.execute("SELECT qty,entry,stop,target FROM positions WHERE symbol=?",
                              (symbol,)).fetchone()
            cash = con.execute("SELECT cash FROM account WHERE id=1").fetchone()[0]
            if pos:
                qty, entry, stop, target = pos
                exit_reason = None
                if price <= stop: exit_reason = "Stop loss"
                elif price >= target: exit_reason = "Target"
                elif signal == "SELL": exit_reason = "EMA sell signal"
                if exit_reason:
                    cash += qty * price
                    con.execute("UPDATE account SET cash=? WHERE id=1", (cash,))
                    con.execute("DELETE FROM positions WHERE symbol=?", (symbol,))
                    con.execute("INSERT INTO trades(time,symbol,side,qty,price,note) VALUES(?,?,?,?,?,?)",
                                (str(date.today()), symbol, "SELL", qty, price, exit_reason))
                    return f"Closed {qty} share(s) at ₹{price:.2f}: {exit_reason}."
                return "Position is already open; no additional order."
            if signal != "BUY":
                return f"Signal is {signal}; no order placed."
            # Position size is capped by both planned risk and available cash.
            qty_by_risk = int(self.RISK_PER_TRADE / (price * self.STOP_PCT))
            qty_by_cash = int(cash // price)
            qty = min(qty_by_risk, qty_by_cash)
            if qty < 1:
                return "No trade: one share exceeds available cash or risk budget."
            cost = qty * price
            if cost > cash:
                return "No trade: insufficient paper cash."
            stop = price * (1 - self.STOP_PCT)
            target = price * (1 + self.TARGET_PCT)
            con.execute("UPDATE account SET cash=? WHERE id=1", (cash-cost,))
            con.execute("INSERT INTO positions(symbol,qty,entry,stop,target) VALUES(?,?,?,?,?)",
                        (symbol, qty, price, stop, target))
            con.execute("INSERT INTO trades(time,symbol,side,qty,price,note) VALUES(?,?,?,?,?,?)",
                        (str(date.today()), symbol, "BUY", qty, price, "EMA/RSI paper signal"))
            return f"Paper BUY: {qty} share(s) at ₹{price:.2f}; stop ₹{stop:.2f}; target ₹{target:.2f}."

    def summary(self):
        with self._conn() as con:
            cash = con.execute("SELECT cash FROM account WHERE id=1").fetchone()[0]
            positions = con.execute("SELECT qty,entry FROM positions").fetchall()
            invested = sum(q*e for q,e in positions)
            # Mark-to-market is not included until live quote is supplied.
            return {"cash": cash, "equity": cash + invested, "pnl": cash + invested - self.STARTING_CASH}

    def trades(self):
        with self._conn() as con:
            return pd.read_sql_query("SELECT time,symbol,side,qty,price,note FROM trades ORDER BY id DESC", con)

    def reset(self):
        with self._conn() as con:
            con.execute("DELETE FROM positions")
            con.execute("DELETE FROM trades")
            con.execute("UPDATE account SET cash=? WHERE id=1", (self.STARTING_CASH,))
