from concurrent.futures import ThreadPoolExecutor

import pytest

pytestmark = pytest.mark.api


def balances(api, pair):
    return [api.balance(w) for w in pair]


@pytest.mark.smoke
def test_transfer_moves_money(api, pair):
    assert api.transfer(*pair, 300).status_code == 201
    assert balances(api, pair) == [700, 1300]


def test_exact_balance_is_allowed(api, pair):
    assert api.transfer(*pair, 1000).status_code == 201
    assert balances(api, pair) == [0, 2000]


def test_one_paisa_over_balance_is_rejected(api, pair):
    assert api.transfer(*pair, 1001).status_code == 409
    assert balances(api, pair) == [1000, 1000]


@pytest.mark.parametrize("amount", [0, -500, 10.5, "100", None, True])
def test_invalid_amount_is_rejected(api, pair, amount):
    assert api.transfer(*pair, amount).status_code == 400
    assert balances(api, pair) == [1000, 1000]


def test_self_transfer_is_rejected(api):
    wallet = api.wallet()
    assert api.transfer(wallet, wallet, 100).status_code == 400


def test_unknown_receiver_is_rejected(api):
    wallet = api.wallet()
    assert api.transfer(wallet, 9999, 100).status_code == 404
    assert api.balance(wallet) == 1000


def test_retry_with_same_key_charges_once(api, pair):
    first = api.transfer(*pair, 300, key="retry-1")
    second = api.transfer(*pair, 300, key="retry-1")
    assert second.json() == first.json()
    assert balances(api, pair) == [700, 1300]


def test_key_reuse_with_new_amount_is_rejected(api, pair):
    api.transfer(*pair, 300, key="retry-2")
    assert api.transfer(*pair, 400, key="retry-2").status_code == 422


def test_concurrent_requests_cannot_double_spend(api, pair):
    with ThreadPoolExecutor(max_workers=10) as pool:
        codes = list(pool.map(lambda _: api.transfer(*pair, 1000).status_code, range(10)))
    assert codes.count(201) == 1, codes
    assert balances(api, pair) == [0, 2000]
