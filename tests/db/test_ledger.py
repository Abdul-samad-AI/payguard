"""SQL reconciliation: check the database, not only what the API says."""
import pytest

pytestmark = pytest.mark.db


def test_ledger_reconciles(api, pair, db):
    a, b = pair
    api.transfer(a, b, 300)
    api.transfer(b, a, 100)

    unbalanced = db.execute(
        "SELECT transfer_id FROM ledger WHERE transfer_id IS NOT NULL "
        "GROUP BY transfer_id HAVING SUM(amount) != 0").fetchall()
    mismatched = db.execute(
        "SELECT w.id FROM wallets w JOIN ledger l ON l.wallet_id = w.id "
        "GROUP BY w.id HAVING w.balance != SUM(l.amount)").fetchall()

    assert unbalanced == [], "a transfer's debit and credit do not cancel out"
    assert mismatched == [], "wallet balance differs from its ledger"
