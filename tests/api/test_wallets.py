import pytest
import requests

pytestmark = pytest.mark.api


def create(url, **kwargs):
    return requests.post(f"{url}/api/wallets", timeout=5, **kwargs)


@pytest.mark.smoke
def test_create_wallet_with_zero_balance(api):
    assert api.balance(api.wallet(0)) == 0


@pytest.mark.parametrize("balance", [-1, 10.5, "100", None, 10**30])
def test_invalid_opening_balance_is_rejected(url, balance):
    assert create(url, json={"owner": "test", "balance": balance}).status_code == 400


@pytest.mark.parametrize("owner", ["", "   ", None])
def test_missing_owner_is_rejected(url, owner):
    assert create(url, json={"owner": owner, "balance": 100}).status_code == 400


@pytest.mark.parametrize("body", ["not json", "[1, 2]"])
def test_malformed_body_is_rejected(url, body):
    headers = {"Content-Type": "application/json"}
    assert create(url, data=body, headers=headers).status_code == 400


def test_unknown_wallet_returns_404(url):
    assert requests.get(f"{url}/api/wallets/999", timeout=5).status_code == 404


def test_missing_idempotency_key_is_rejected(url, api, pair):
    body = {"sender": pair[0], "receiver": pair[1], "amount": 100}
    response = requests.post(f"{url}/api/transfers", json=body, timeout=5)
    assert response.status_code == 400
    assert api.balance(pair[0]) == 1000


def test_huge_amount_is_rejected(api, pair):
    assert api.transfer(*pair, 10**30).status_code == 400
