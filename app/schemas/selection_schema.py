from pydantic import BaseModel, Field
from typing import List


class SelectionRequest(BaseModel):
    test_ids: List[str] = Field(min_length=1)