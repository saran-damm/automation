from abc import ABC, abstractmethod
from dataclasses import dataclass
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import WebDriverException
from typing import Optional

from app.core.config import settings
from app.core.logging import logger


@dataclass(frozen=True)
class DriverConfig:
    headless: bool
    implicit_wait: int
    page_load_timeout: int
    script_timeout: int


class AbstractDriverFactory(ABC):
    @abstractmethod
    def create_driver(self) -> webdriver.Chrome:
        """Create and configure a Selenium WebDriver instance."""
        raise NotImplementedError


class ChromeDriverFactory(AbstractDriverFactory):
    def __init__(self, config: Optional[DriverConfig] = None):
        self._config = config or DriverConfig(
            headless=settings.selenium_headless,
            implicit_wait=settings.selenium_implicit_wait,
            page_load_timeout=settings.selenium_page_load_timeout,
            script_timeout=settings.selenium_script_timeout,
        )

    def create_driver(self) -> webdriver.Chrome:
        logger.info("Creating Chrome WebDriver", headless=self._config.headless)

        options = Options()

        if self._config.headless:
            options.add_argument("--headless=new")

        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")

        try:
            service = Service()  # uses system chromedriver
            driver = webdriver.Chrome(service=service, options=options)

            driver.implicitly_wait(self._config.implicit_wait)
            driver.set_page_load_timeout(self._config.page_load_timeout)
            driver.set_script_timeout(self._config.script_timeout)

            logger.info("Chrome WebDriver created successfully")

            return driver

        except WebDriverException as exc:
            logger.error("Failed to create Chrome WebDriver", error=str(exc))
            raise RuntimeError("Failed to initialize Chrome WebDriver") from exc