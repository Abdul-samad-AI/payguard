from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class TransferPage:
    def __init__(self, driver, url):
        self.driver = driver
        driver.get(url)

    def send(self, sender, receiver, amount):
        for field, value in (("sender", sender), ("receiver", receiver), ("amount", amount)):
            self.driver.find_element(By.ID, field).send_keys(str(value))
        self.driver.find_element(By.ID, "send").click()

    def result(self):
        return WebDriverWait(self.driver, 10).until(
            lambda d: d.find_element(By.ID, "result").text)
