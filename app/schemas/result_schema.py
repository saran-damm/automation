from __future__ import annotations

from pydantic import BaseModel
from typing import List, Optional


class StepResult(BaseModel):
    action: str
    status: str  # "passed" | "failed" | "skipped"
    message: Optional[str] = None
    screenshot_path: Optional[str] = None


class TestResult(BaseModel):
    test_name: str
    test_type: str
    status: str  # "passed" | "failed"
    steps: List[StepResult]


class ExecutionResponse(BaseModel):
    overall_status: str  # "passed" | "failed"
    results: List[TestResult]