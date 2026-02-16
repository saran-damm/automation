from typing import List
from uuid import uuid4

from app.services.snapshot.extractor import SnapshotExtractor
from app.services.selenium.session_manager import SeleniumSessionManager
from app.schemas.catalog_schema import CatalogTestItem


class TestCatalogGenerator:
    """
    Generates deterministic test candidates based on page snapshot.
    """

    def __init__(self, session_manager: SeleniumSessionManager):
        self._session_manager = session_manager

    def generate(self, session_id: str) -> List[CatalogTestItem]:
        extractor = SnapshotExtractor(self._session_manager)
        snapshot = extractor.extract(session_id)

        tests: List[CatalogTestItem] = []

        # 1️⃣ Add-to-cart tests for each inventory item
        for item in snapshot.inventory_items:
            tests.append(
                CatalogTestItem(
                    test_id=str(uuid4()),
                    test_name=f"Add '{item.name}' To Cart",
                    test_type="workflow",
                )
            )

        # 2️⃣ Price validation tests
        for item in snapshot.inventory_items:
            tests.append(
                CatalogTestItem(
                    test_id=str(uuid4()),
                    test_name=f"Validate Price For '{item.name}'",
                    test_type="content_validation",
                )
            )

        # 3️⃣ Navigation presence test
        if snapshot.navigation_present:
            tests.append(
                CatalogTestItem(
                    test_id=str(uuid4()),
                    test_name="Validate Navigation Menu Presence",
                    test_type="element_visibility",
                )
            )

        # 4️⃣ Cart presence test
        if snapshot.cart_present:
            tests.append(
                CatalogTestItem(
                    test_id=str(uuid4()),
                    test_name="Validate Cart Icon Presence",
                    test_type="element_visibility",
                )
            )

        return tests