from __future__ import annotations

import hashlib
from typing import List

from app.core.test_catalog import SUPPORTED_TEST_TYPES
from app.schemas.testcase_schema import TestCaseItem
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.snapshot.extractor import SnapshotExtractor


class TestCaseGenerator:
    """
    Deterministically generates test cases for a given test_type based on snapshot.
    No LLM here.
    """

    def __init__(self, session_manager: SeleniumSessionManager) -> None:
        self._session_manager = session_manager

    def generate(self, session_id: str, test_type: str) -> List[TestCaseItem]:
        if test_type not in SUPPORTED_TEST_TYPES:
            raise ValueError(f"Unsupported test_type: {test_type}")

        snapshot = SnapshotExtractor(self._session_manager).extract(session_id=session_id)

        cases: List[TestCaseItem] = []

        if test_type == "product_interaction":
            for item in snapshot.inventory_items:
                case_name = f"Add '{item.name}' to cart and validate cart badge"
                cases.append(
                    TestCaseItem(
                        case_id=self._stable_id(session_id, test_type, case_name),
                        case_name=case_name,
                        test_type=test_type,
                    )
                )

        if test_type == "content_validation":
            for item in snapshot.inventory_items:
                case_name = f"Validate price for '{item.name}' is visible"
                cases.append(
                    TestCaseItem(
                        case_id=self._stable_id(session_id, test_type, case_name),
                        case_name=case_name,
                        test_type=test_type,
                    )
                )

        return cases

    @staticmethod
    def _stable_id(session_id: str, test_type: str, case_name: str) -> str:
        raw = f"{session_id}:{test_type}:{case_name}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()[:24]