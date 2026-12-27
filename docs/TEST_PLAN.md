# Test plan

**Scope:** wallet creation, transfers, ledger, transfer screen.
**Out of scope:** authentication, load testing, mobile.

| Risk | Priority | Covered by |
|---|---|---|
| Money spent twice (parallel requests) | P0 | concurrency test |
| Retry charges twice | P0 | idempotency tests |
| Ledger and balance disagree | P0 | SQL reconciliation |
| Overdraft | P0 | boundary tests (balance, balance + 1) |
| Invalid input accepted | P1 | parametrized amounts, self and unknown wallet |
| User sees wrong outcome | P2 | Selenium tests |

**Entry:** app starts, dependencies installed.
**Exit:** all tests pass and all planted defects are caught.
