from pydantic import BaseModel
from typing import List


class LLMSelectionResponse(BaseModel):
    selected_test_ids: List[str]