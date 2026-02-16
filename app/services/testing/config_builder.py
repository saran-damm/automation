from __future__ import annotations

import re
from typing import List

from app.core.execution_contracts import ActionType, TestType
from app.schemas.execution_schema import ExecutionRequest, TestConfig, StepConfig
from app.schemas.catalog_schema import CatalogTestItem
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.snapshot.extractor import SnapshotExtractor
from app.services.testing.catalog_store import InMemoryCatalogStore, CatalogNotFoundError


class UnknownTestIdError(Exception):
    pass


class ExecutionConfigBuilder:
    """
    Deterministically converts selected catalog test IDs into an ExecutionRequest
    using snapshot-grounded data (e.g., button ids, expected prices).
    """

    def __init__(
        self,
        session_manager: SeleniumSessionManager,
        catalog_store: InMemoryCatalogStore,
    ) -> None:
        self._session_manager = session_manager
        self._catalog_store = catalog_store

    def build(self, session_id: str, selected_test_ids: List[str]) -> ExecutionRequest:
        catalog = self._catalog_store.get(session_id=session_id)

        # Build a lookup
        test_by_id = {t.test_id: t for t in catalog.tests}

        selected: list[CatalogTestItem] = []
        for tid in selected_test_ids:
            item = test_by_id.get(tid)
            if not item:
                raise UnknownTestIdError(f"Unknown test_id: {tid}. Call /catalog again for fresh ids.")
            selected.append(item)

        snapshot = SnapshotExtractor(self._session_manager).extract(session_id=session_id)

        # Helpful maps derived from snapshot
        name_to_button_id = {i.name: i.add_to_cart_button_id for i in snapshot.inventory_items}
        name_to_price = {i.name: i.price for i in snapshot.inventory_items}

        tests: list[TestConfig] = []
        for item in selected:
            tests.append(
                self._map_catalog_item_to_test(
                    item=item,
                    name_to_button_id=name_to_button_id,
                    name_to_price=name_to_price,
                )
            )

        return ExecutionRequest(tests=tests)

    def _map_catalog_item_to_test(
        self,
        item: CatalogTestItem,
        name_to_button_id: dict[str, str],
        name_to_price: dict[str, str],
    ) -> TestConfig:
        # Pattern: Add 'X' To Cart
        m_add = re.match(r"^Add '(.+)' To Cart$", item.test_name)
        if m_add:
            product = m_add.group(1)
            button_id = name_to_button_id.get(product)
            if not button_id:
                raise ValueError(f"Could not resolve add-to-cart button id for product: {product}")

            return TestConfig(
                test_name=item.test_name,
                test_type=TestType.WORKFLOW,
                steps=[
                    StepConfig(
                        action=ActionType.CLICK_BY_ID,
                        selector=button_id,
                        timeout_seconds=10,
                    ),
                    StepConfig(
                        action=ActionType.ASSERT_ELEMENT_PRESENT_BY_CSS,
                        selector=".shopping_cart_badge",
                        timeout_seconds=10,
                    ),
                ],
            )

        # Pattern: Validate Price For 'X'
        m_price = re.match(r"^Validate Price For '(.+)'$", item.test_name)
        if m_price:
            product = m_price.group(1)
            price = name_to_price.get(product)
            if not price:
                raise ValueError(f"Could not resolve price for product: {product}")

            # Use robust assertion: price text appears on page.
            return TestConfig(
                test_name=item.test_name,
                test_type=TestType.CONTENT_VALIDATION,
                steps=[
                    StepConfig(
                        action=ActionType.ASSERT_TEXT_PRESENT,
                        text=price,
                        timeout_seconds=10,
                    )
                ],
            )

        if item.test_name == "Validate Navigation Menu Presence":
            return TestConfig(
                test_name=item.test_name,
                test_type=TestType.ELEMENT_VISIBILITY,
                steps=[
                    StepConfig(
                        action=ActionType.ASSERT_ELEMENT_PRESENT_BY_CSS,
                        selector="#react-burger-menu-btn",
                        timeout_seconds=10,
                    )
                ],
            )

        if item.test_name == "Validate Cart Icon Presence":
            return TestConfig(
                test_name=item.test_name,
                test_type=TestType.ELEMENT_VISIBILITY,
                steps=[
                    StepConfig(
                        action=ActionType.ASSERT_ELEMENT_PRESENT_BY_CSS,
                        selector=".shopping_cart_link",
                        timeout_seconds=10,
                    )
                ],
            )

        raise ValueError(f"Unsupported catalog test mapping: {item.test_name}")