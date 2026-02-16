from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Dict, List

from app.schemas.catalog_schema import CatalogTestItem


@dataclass(frozen=True)
class StoredCatalog:
    session_id: str
    tests: List[CatalogTestItem]


class CatalogNotFoundError(Exception):
    pass


class InMemoryCatalogStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._catalogs: Dict[str, StoredCatalog] = {}

    def put(self, session_id: str, tests: List[CatalogTestItem]) -> None:
        with self._lock:
            self._catalogs[session_id] = StoredCatalog(session_id=session_id, tests=tests)

    def get(self, session_id: str) -> StoredCatalog:
        with self._lock:
            catalog = self._catalogs.get(session_id)
        if not catalog:
            raise CatalogNotFoundError(f"Catalog not found for session_id={session_id}")
        return catalog