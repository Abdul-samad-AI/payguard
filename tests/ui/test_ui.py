import pytest

from pages.transfer_page import TransferPage

pytestmark = pytest.mark.ui


@pytest.mark.parametrize("amount, message", [
    (300, "Transfer successful"),
    (5000, "insufficient balance"),
])
def test_transfer_from_screen(driver, url, pair, amount, message):
    page = TransferPage(driver, url)
    page.send(*pair, amount)
    assert page.result() == message
