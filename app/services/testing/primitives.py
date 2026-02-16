from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from app.core.logging import logger


@dataclass(frozen=True)
class ScreenshotContext:
    base_dir: Path
    session_id: str


class SeleniumPrimitives:
    """
    Deterministic primitive actions. No AI here. No dynamic code execution.
    """

    def __init__(self, driver: WebDriver, screenshot_ctx: ScreenshotContext):
        self._driver = driver
        self._screenshot_ctx = screenshot_ctx

    # ---------- helpers ----------

    def _wait_css(self, css: str, timeout: int) -> None:
        WebDriverWait(self._driver, timeout).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, css))
        )

    def _save_screenshot(self, name: str) -> str:
        out_dir = self._screenshot_ctx.base_dir / self._screenshot_ctx.session_id
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"{name}.png"
        self._driver.save_screenshot(str(path))
        return str(path)

    def take_screenshot(self, name: str) -> str:
        logger.info("Taking screenshot", name=name)
        return self._save_screenshot(name=name)

    # ---------- actions ----------

    def refresh_page(self) -> None:
        logger.info("Refreshing page")
        self._driver.refresh()

    def click_by_id(self, element_id: str, timeout: int) -> None:
        logger.info("Click by id", element_id=element_id)

        try:
            element = WebDriverWait(self._driver, timeout).until(
                EC.element_to_be_clickable((By.ID, element_id))
            )

            # Scroll into view (important in headless)
            self._driver.execute_script("arguments[0].scrollIntoView(true);", element)

            element.click()

        except TimeoutException as exc:
            raise AssertionError(f"Element not clickable: {element_id}") from exc

    def click_by_css(self, css: str, timeout: int) -> None:
        logger.info("Click by css", css=css)
        WebDriverWait(self._driver, timeout).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, css))
        ).click()

    def click_by_text(self, text: str, timeout: int) -> None:
        """
        Click a visible element by exact text. Works for links/buttons/spans etc.
        Uses XPath with normalized text.
        """
        logger.info("Click by text", text=text)
        xpath = f"//*[normalize-space(text())='{text}']"
        WebDriverWait(self._driver, timeout).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        ).click()

    def fill_input_by_id(self, element_id: str, value: str, timeout: int) -> None:
        logger.info("Fill input by id", element_id=element_id)
        el = WebDriverWait(self._driver, timeout).until(
            EC.presence_of_element_located((By.ID, element_id))
        )
        el.clear()
        el.send_keys(value)

    def fill_input_by_name(self, name: str, value: str, timeout: int) -> None:
        logger.info("Fill input by name", name=name)
        el = WebDriverWait(self._driver, timeout).until(
            EC.presence_of_element_located((By.NAME, name))
        )
        el.clear()
        el.send_keys(value)

    def select_dropdown_by_css(self, select_css: str, option_text: str, timeout: int) -> None:
        logger.info("Select dropdown by css", select_css=select_css, option_text=option_text)
        self._wait_css(select_css, timeout)
        select_el = self._driver.find_element(By.CSS_SELECTOR, select_css)
        Select(select_el).select_by_visible_text(option_text)

    def check_checkbox_by_css(self, css: str, timeout: int) -> None:
        logger.info("Check checkbox", css=css)
        el = WebDriverWait(self._driver, timeout).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, css))
        )
        if not el.is_selected():
            el.click()

    def uncheck_checkbox_by_css(self, css: str, timeout: int) -> None:
        logger.info("Uncheck checkbox", css=css)
        el = WebDriverWait(self._driver, timeout).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, css))
        )
        if el.is_selected():
            el.click()

    # ---------- assertions ----------

    def assert_text_present(self, text: str, timeout: int) -> None:
        logger.info("Assert text present", text=text)
        try:
            WebDriverWait(self._driver, timeout).until(
                lambda d: text in d.page_source
            )
        except TimeoutException as exc:
            raise AssertionError(f"Expected text not found: {text}") from exc

    def assert_element_present_by_css(self, css: str, timeout: int) -> None:
        logger.info("Assert element present by css", css=css)
        try:
            self._wait_css(css, timeout)
        except TimeoutException as exc:
            raise AssertionError(f"Expected element not found: {css}") from exc

    def assert_url_contains(self, fragment: str, timeout: int) -> None:
        logger.info("Assert url contains", fragment=fragment)
        try:
            WebDriverWait(self._driver, timeout).until(
                lambda d: fragment in d.current_url
            )
        except TimeoutException as exc:
            raise AssertionError(f"URL did not contain '{fragment}'. Current: {self._driver.current_url}") from exc

    def wait_for_element_by_css(self, css: str, timeout: int) -> None:
        logger.info("Wait for element by css", css=css)
        self._wait_css(css, timeout)

    def assert_element_text_by_css(self, css: str, expected_text: str, timeout: int) -> None:
        logger.info("Assert element text by css", css=css, expected_text=expected_text)
        try:
            WebDriverWait(self._driver, timeout).until(
                EC.text_to_be_present_in_element((By.CSS_SELECTOR, css), expected_text)
            )
        except TimeoutException as exc:
            try:
                actual = self._driver.find_element(By.CSS_SELECTOR, css).text
            except Exception:
                actual = "<unavailable>"
            raise AssertionError(
                f"Expected element '{css}' to contain text '{expected_text}', actual='{actual}'"
            ) from exc
        
    def click_if_present_by_id(self, element_id: str, timeout: int) -> None:
        try:
            element = WebDriverWait(self._driver, timeout).until(
                EC.presence_of_element_located((By.ID, element_id))
            )
            element.click()
        except TimeoutException:
            # Element not present → fine → clean state already
            return