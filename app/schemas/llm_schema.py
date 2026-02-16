from pydantic import BaseModel
from typing import List


class LLMAnalysisResponse(BaseModel):
    site_summary: List[str]
    supported_test_types: List[str]