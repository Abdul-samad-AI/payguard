"""Small wallet service (system under test). BUG=<name> plants a defect."""
import sqlite3
import time

from flask import Flask, jsonify, request

SCHEMA = """
CREATE TABLE wallets(id INTEGER PRIMARY KEY, owner TEXT NOT NULL, balance INTEGER NOT NULL);
CREATE TABLE transfers(id INTEGER PRIMARY KEY, sender INTEGER, receiver INTEGER,
                       amount INTEGER, idem_key TEXT);
CREATE TABLE ledger(id INTEGER PRIMARY KEY, transfer_id INTEGER, wallet_id INTEGER, amount INTEGER);
"""

MAX_PAISE = 10**12  # upper limit; also keeps values inside SQLite's integer range

PAGE = """<!doctype html><meta charset="utf-8"><title>PayGuard</title>
<style>
body{font-family:system-ui,sans-serif;background:#eef2ff;color:#172033;max-width:360px;margin:40px auto;padding:24px}
input,button{width:100%;box-sizing:border-box;padding:12px;margin:6px 0;border-radius:8px;border:1px solid #c7d2fe;font-size:15px}
button{background:#4338ca;color:#fff;font-weight:600;cursor:pointer}
#result{font-weight:600;text-align:center}
</style>
<h1>PayGuard</h1><p>Send money between wallets</p>
<input id="sender" placeholder="From wallet ID"> <input id="receiver" placeholder="To wallet ID">
<input id="amount" placeholder="Amount in paise"> <button id="send">Send</button><p id="result"></p>
<script>
const field = id => document.getElementById(id);
field("send").onclick = async () => {
  const body = {};
  for (const k of ["sender", "receiver", "amount"]) body[k] = Number(field(k).value);
  const res = await fetch("/api/transfers", {method: "POST", body: JSON.stringify(body),
    headers: {"Content-Type": "application/json", "Idempotency-Key": String(Math.random())}});
  const data = await res.json();
  field("result").style.color = res.ok ? "#15803d" : "#b91c1c";
  field("result").textContent = res.ok ? "Transfer successful" : data.error;
};
</script>"""


def connect(path):
    return sqlite3.connect(path, timeout=10, isolation_level=None)


def error(message, status):
    return jsonify(error=message), status


def create_app(db_path, bug=None):
    app = Flask(__name__)
    db = connect(db_path)
    db.executescript(SCHEMA)
    db.close()

    @app.get("/")
    def home():
        return PAGE

    @app.post("/api/wallets")
    def create_wallet():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error("a JSON object is required", 400)
        owner, balance = data.get("owner"), data.get("balance")
        if not isinstance(owner, str) or not owner.strip():
            return error("owner is required", 400)
        if type(balance) is not int or not 0 <= balance <= MAX_PAISE:
            return error("balance must be a whole number from 0 to 10^12", 400)
        db = connect(db_path)
        wid = db.execute("INSERT INTO wallets(owner, balance) VALUES (?, ?)",
                         (owner, balance)).lastrowid
        db.execute("INSERT INTO ledger(wallet_id, amount) VALUES (?, ?)", (wid, balance))
        db.close()
        return jsonify(id=wid), 201

    @app.get("/api/wallets/<int:wid>")
    def get_wallet(wid):
        db = connect(db_path)
        row = db.execute("SELECT balance FROM wallets WHERE id = ?", (wid,)).fetchone()
        db.close()
        return jsonify(id=wid, balance=row[0]) if row else error("wallet not found", 404)

    @app.post("/api/transfers")
    def transfer():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}
        values = sender, receiver, amount = [data.get(k) for k in ("sender", "receiver", "amount")]
        key = request.headers.get("Idempotency-Key")
        if not key:
            return error("Idempotency-Key header required", 400)
        if any(type(v) is not int for v in values):
            return error("sender, receiver and amount must be integers", 400)
        if amount <= 0 and bug != "negative_amount":
            return error("amount must be positive", 400)
        if amount > MAX_PAISE:
            return error("amount is too large", 400)
        if sender == receiver and bug != "self_transfer":
            return error("cannot send to yourself", 400)

        db = connect(db_path)
        try:
            if bug != "race":
                db.execute("BEGIN IMMEDIATE")  # lock BEFORE reading the balance
            if bug != "no_idempotency":
                old = db.execute("SELECT id, sender, receiver, amount FROM transfers "
                                 "WHERE idem_key = ?", (key,)).fetchone()
                if old:
                    if list(old[1:]) != values:
                        return error("key reused with a different request", 422)
                    return jsonify(id=old[0]), 200
            balances = dict(db.execute("SELECT id, balance FROM wallets WHERE id IN (?, ?)",
                                       (sender, receiver)))
            if sender not in balances or receiver not in balances:
                return error("wallet not found", 404)
            if balances[sender] < amount and bug != "overdraft":
                return error("insufficient balance", 409)
            if bug == "race":
                time.sleep(0.2)
                db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE wallets SET balance = balance - ? WHERE id = ?", (amount, sender))
            db.execute("UPDATE wallets SET balance = balance + ? WHERE id = ?", (amount, receiver))
            tid = db.execute("INSERT INTO transfers(sender, receiver, amount, idem_key) "
                             "VALUES (?, ?, ?, ?)", (*values, key)).lastrowid
            entry = "INSERT INTO ledger(transfer_id, wallet_id, amount) VALUES (?, ?, ?)"
            db.execute(entry, (tid, sender, -amount))
            if bug != "lost_ledger_entry":
                db.execute(entry, (tid, receiver, amount))
            db.execute("COMMIT")
            return jsonify(id=tid), 201
        finally:
            db.close()  # rolls back anything not committed

    return app


if __name__ == "__main__":
    import os
    import tempfile
    path = os.path.join(tempfile.mkdtemp(), "wallet.db")
    app = create_app(path, os.getenv("BUG"))
    for owner in ("Demo A", "Demo B"):
        app.test_client().post("/api/wallets", json={"owner": owner, "balance": 100000})
    print("Demo wallets 1 and 2 are ready, with 100000 paise each")
    app.run(port=5000)
