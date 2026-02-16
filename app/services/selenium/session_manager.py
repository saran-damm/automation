import uuid
import threading
from datetime import datetime
from typing import Dict

from selenium.webdriver.remote.webdriver import WebDriver

from app.models.session import SeleniumSession
from app.services.selenium.driver_factory import AbstractDriverFactory
from app.core.logging import logger


class SessionNotFoundError(Exception):
    pass


class SeleniumSessionManager:
    """
    Thread-safe in-memory Selenium session manager.
    Responsible for lifecycle management of WebDriver instances.
    """

    def __init__(self, driver_factory: AbstractDriverFactory):
        self._driver_factory = driver_factory
        self._sessions: Dict[str, SeleniumSession] = {}
        self._lock = threading.Lock()

    def create_session(self) -> SeleniumSession:
        logger.info("Creating new Selenium session")

        driver: WebDriver = self._driver_factory.create_driver()
        session_id = str(uuid.uuid4())

        session = SeleniumSession(
            session_id=session_id,
            driver=driver,
            created_at=datetime.utcnow(),
        )

        with self._lock:
            self._sessions[session_id] = session

        logger.info("Selenium session created", session_id=session_id)

        return session

    def get_session(self, session_id: str) -> SeleniumSession:
        with self._lock:
            session = self._sessions.get(session_id)

        if not session:
            logger.warning("Session not found", session_id=session_id)
            raise SessionNotFoundError(f"Session {session_id} not found")

        return session

    def close_session(self, session_id: str) -> None:
        logger.info("Closing Selenium session", session_id=session_id)

        with self._lock:
            session = self._sessions.pop(session_id, None)

        if session:
            try:
                session.driver.quit()
                logger.info("Selenium session closed", session_id=session_id)
            except Exception as exc:
                logger.error(
                    "Error while closing driver",
                    session_id=session_id,
                    error=str(exc),
                )
        else:
            logger.warning("Attempted to close non-existing session", session_id=session_id)

    def close_all(self) -> None:
        logger.info("Closing all Selenium sessions")

        with self._lock:
            sessions = list(self._sessions.values())
            self._sessions.clear()

        for session in sessions:
            try:
                session.driver.quit()
            except Exception as exc:
                logger.error(
                    "Error while closing driver during shutdown",
                    session_id=session.session_id,
                    error=str(exc),
                )