from pydantic import BaseModel
from typing import List


class CatalogTestItem(BaseModel):
    test_id: str
    test_name: str
    test_type: str


class CatalogResponse(BaseModel):
    session_id: str
    available_tests: List[CatalogTestItem]