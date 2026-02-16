from app.services.selenium.driver_factory import ChromeDriverFactory
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.testing.catalog_store import InMemoryCatalogStore

# Singleton-style dependency container
_driver_factory = ChromeDriverFactory()
_session_manager = SeleniumSessionManager(_driver_factory)
_catalog_store = InMemoryCatalogStore()


def get_session_manager() -> SeleniumSessionManager:
    return _session_manager


def get_catalog_store() -> InMemoryCatalogStore:
    return _catalog_store