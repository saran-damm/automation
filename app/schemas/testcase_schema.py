from pydantic import BaseModel, Field
from typing import List


class TestCasesRequest(BaseModel):
    test_type: str = Field(min_length=3)


class TestCaseItem(BaseModel):
    case_id: str
    case_name: str
    test_type: str


class TestCasesResponse(BaseModel):
    session_id: str
    test_type: str
    cases: List[TestCaseItem]


class ExecuteFromCasesRequest(BaseModel):
    case_ids: List[str] = Field(min_length=1)