# Test cases

Each wallet starts with 1000 paise unless stated.

| ID | Scenario | Expected | Priority | Automated test |
|---|---|---|---|---|
| TC-01 | Transfer 300 | 201; balances 700 / 1300 | P0 | `test_transfer_moves_money` |
| TC-02 | Transfer the exact balance | 201; sender at 0 | P1 | `test_exact_balance_is_allowed` |
| TC-03 | Transfer balance + 1 | 409; unchanged | P0 | `test_one_paisa_over_balance_is_rejected` |
| TC-04 | Amount 0, negative, decimal, text, null, boolean | 400; unchanged | P0 | `test_invalid_amount_is_rejected` |
| TC-05 | Extremely large amount | 400 | P1 | `test_huge_amount_is_rejected` |
| TC-06 | Send to own wallet | 400 | P1 | `test_self_transfer_is_rejected` |
| TC-07 | Unknown receiver | 404; unchanged | P1 | `test_unknown_receiver_is_rejected` |
| TC-08 | No Idempotency-Key header | 400; unchanged | P0 | `test_missing_idempotency_key_is_rejected` |
| TC-09 | Retry with the same key | Charged once | P0 | `test_retry_with_same_key_charges_once` |
| TC-10 | Same key, different amount | 422 | P1 | `test_key_reuse_with_new_amount_is_rejected` |
| TC-11 | 10 parallel transfers of the full balance | Exactly one succeeds | P0 | `test_concurrent_requests_cannot_double_spend` |
| TC-12 | Create wallet with 0 balance | Created | P2 | `test_create_wallet_with_zero_balance` |
| TC-13 | Invalid opening balance | 400 | P1 | `test_invalid_opening_balance_is_rejected` |
| TC-14 | Blank or missing owner | 400 | P2 | `test_missing_owner_is_rejected` |
| TC-15 | Malformed request body | 400 | P1 | `test_malformed_body_is_rejected` |
| TC-16 | Look up unknown wallet | 404 | P2 | `test_unknown_wallet_returns_404` |
| TC-17 | Ledger after two transfers | Debits equal credits; matches balances | P0 | `test_ledger_reconciles` |
| TC-18 | Transfer from the screen: valid, then insufficient | Correct message | P1 | `test_transfer_from_screen` |
