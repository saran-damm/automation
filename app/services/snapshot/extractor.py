from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from typing import List

from app.models.snapshot import PageSnapshot, InventoryItem
from app.services.selenium.session_manager import SeleniumSessionManager
from app.core.logging import logger


class SnapshotExtractor:
    """
    Extracts structured page information from a Selenium session.
    """

    def __init__(self, session_manager: SeleniumSessionManager):
        self._session_manager = session_manager

    def extract(self, session_id: str) -> PageSnapshot:
        session = self._session_manager.get_session(session_id)
        driver = session.driver

        logger.info("Extracting page snapshot", session_id=session_id)

        page_title = driver.title
        current_url = driver.current_url

        inventory_items = self._extract_inventory_items(driver)
        visible_buttons = self._extract_visible_buttons(driver)
        navigation_present = self._check_navigation(driver)
        cart_present = self._check_cart(driver)

        return PageSnapshot(
            session_id=session_id,
            page_title=page_title,
            current_url=current_url,
            inventory_items=inventory_items,
            visible_buttons=visible_buttons,
            navigation_present=navigation_present,
            cart_present=cart_present,
        )

    def _extract_inventory_items(self, driver) -> List[InventoryItem]:
        items = []

        inventory_elements = driver.find_elements(By.CLASS_NAME, "inventory_item")

        for element in inventory_elements:
            name = element.find_element(By.CLASS_NAME, "inventory_item_name").text
            description = element.find_element(
                By.CLASS_NAME, "inventory_item_desc"
            ).text
            price = element.find_element(By.CLASS_NAME, "inventory_item_price").text
            button = element.find_element(By.TAG_NAME, "button")

            items.append(
                InventoryItem(
                    name=name,
                    description=description,
                    price=price,
                    add_to_cart_button_id=button.get_attribute("id"),
                )
            )

        return items

    def _extract_visible_buttons(self, driver) -> List[str]:
        buttons = driver.find_elements(By.TAG_NAME, "button")
        return [btn.text for btn in buttons if btn.text.strip()]

    def _check_navigation(self, driver) -> bool:
        try:
            driver.find_element(By.ID, "react-burger-menu-btn")
            return True
        except NoSuchElementException:
            return False

    def _check_cart(self, driver) -> bool:
        try:
            driver.find_element(By.CLASS_NAME, "shopping_cart_link")
            return True
        except NoSuchElementException:
            return False