from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from app.services.selenium.session_manager import SeleniumSessionManager
from app.models.session import SeleniumSession
from app.core.logging import logger


class LoginService:
    """
    Handles authentication logic for target websites.
    """

    def __init__(self, session_manager: SeleniumSessionManager):
        self._session_manager = session_manager

    def login(
        self,
        url: str,
        username: str,
        password: str,
    ) -> SeleniumSession:

        session = self._session_manager.create_session()
        driver = session.driver

        logger.info("Navigating to login page", url=url)

        driver.get(url)

        try:
            # SauceDemo specific selectors
            username_input = driver.find_element(By.ID, "user-name")
            password_input = driver.find_element(By.ID, "password")
            login_button = driver.find_element(By.ID, "login-button")

            username_input.clear()
            username_input.send_keys(username)

            password_input.clear()
            password_input.send_keys(password)

            login_button.click()

            # Wait for successful redirect (inventory page)
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "inventory_list"))
            )

            logger.info("Login successful", session_id=session.session_id)

            return session

        except TimeoutException:
            logger.warning("Login failed - inventory page not loaded")

            self._session_manager.close_session(session.session_id)
            raise RuntimeError("Login failed. Please check credentials.")

        except Exception as exc:
            logger.error("Unexpected login error", error=str(exc))

            self._session_manager.close_session(session.session_id)
            raise