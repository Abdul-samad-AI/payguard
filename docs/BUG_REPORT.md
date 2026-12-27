# BUG-001: Parallel transfers spend the same balance repeatedly

**Severity:** Critical  **Priority:** P0  **Build:** `BUG=race` (planted defect)

**Precondition:** sender and receiver each hold 1000 paise.

**Steps:** send 10 transfers of 1000 paise at the same time, each with a unique Idempotency-Key.

**Expected:** one request returns 201, nine return 409; sender balance is 0.

**Actual:** all 10 return 201; the sender is overdrawn.

**Root cause:** the balance is read before the write lock is taken (check-then-act).

**Fix:** start `BEGIN IMMEDIATE` before reading the balance.

**Regression test:** `test_concurrent_requests_cannot_double_spend`
