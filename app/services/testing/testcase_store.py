from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Dict, List

from app.schemas.testcase_schema import TestCaseItem


@dataclass(frozen=True)
class StoredTestCases:
    session_id: str
    test_type: str
    cases: List[TestCaseItem]


class TestCasesNotFoundError(Exception):
    pass


class InMemoryTestCaseStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._store: Dict[str, Dict[str, StoredTestCases]] = {}

    def put(self, session_id: str, test_type: str, cases: List[TestCaseItem]) -> None:
        with self._lock:
            self._store.setdefault(session_id, {})
            self._store[session_id][test_type] = StoredTestCases(
                session_id=session_id,
                test_type=test_type,
                cases=cases,
            )

    def get(self, session_id: str, test_type: str) -> StoredTestCases:
        with self._lock:
            session_cases = self._store.get(session_id, {})
            stored = session_cases.get(test_type)

        if not stored:
            raise TestCasesNotFoundError(
                f"No test cases found for session_id={session_id}, test_type={test_type}. Call /test-cases first."
            )
        return stored