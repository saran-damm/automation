from app.services.selenium.driver_factory import ChromeDriverFactory
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.testing.testcase_store import InMemoryTestCaseStore


# Singleton-style dependency container
_driver_factory = ChromeDriverFactory()
_session_manager = SeleniumSessionManager(_driver_factory)
_testcase_store = InMemoryTestCaseStore()


def get_session_manager() -> SeleniumSessionManager:
    return _session_manager


def get_testcase_store() -> InMemoryTestCaseStore:
    return _testcase_store