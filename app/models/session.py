from dataclasses import dataclass
from selenium.webdriver.remote.webdriver import WebDriver
from datetime import datetime


@dataclass
class SeleniumSession:
    session_id: str
    driver: WebDriver
    created_at: datetime