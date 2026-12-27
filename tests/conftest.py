import os
import sqlite3
import threading
import uuid
from pathlib import Path

import pytest
import requests
from selenium import webdriver
from werkzeug.serving import make_server

from app.wallet import create_app


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "wallet.db")


@pytest.fixture
def url(db_path):
    """A fresh server and database for every test, so tests never share state."""
    server = make_server("127.0.0.1", 0, create_app(db_path, os.getenv("BUG")), threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()


class Api:
    def __init__(self, url):
        self.url = url

    def wallet(self, balance=1000):
        body = {"owner": "test", "balance": balance}
        return requests.post(f"{self.url}/api/wallets", json=body, timeout=5).json()["id"]

    def balance(self, wid):
        return requests.get(f"{self.url}/api/wallets/{wid}", timeout=5).json()["balance"]

    def transfer(self, sender, receiver, amount, key=None):
        return requests.post(
            f"{self.url}/api/transfers", timeout=15,
            json={"sender": sender, "receiver": receiver, "amount": amount},
            headers={"Idempotency-Key": key or str(uuid.uuid4())})


@pytest.fixture
def api(url):
    return Api(url)


@pytest.fixture
def pair(api):
    return api.wallet(1000), api.wallet(1000)


@pytest.fixture
def db(db_path):
    connection = sqlite3.connect(db_path)
    yield connection
    connection.close()


@pytest.fixture
def driver():
    if os.getenv("BROWSER") == "firefox":
        options = webdriver.FirefoxOptions()
        options.add_argument("-headless")
        drv = webdriver.Firefox(options=options)
    else:
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot when a browser test fails."""
    report = (yield).get_result()
    drv = item.funcargs.get("driver")
    if drv and report.when == "call" and report.failed:
        folder = Path("reports/screenshots")
        folder.mkdir(parents=True, exist_ok=True)
        name = "".join(c if c.isalnum() else "_" for c in item.name)
        drv.save_screenshot(str(folder / f"{name}.png"))
