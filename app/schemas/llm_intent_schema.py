from pydantic import BaseModel, Field
from typing import List, Literal


class ProductInteractionIntent(BaseModel):
    test_name: str
    test_type: Literal["product_interaction"]
    product_name: str


class ContentValidationIntent(BaseModel):
    test_name: str
    test_type: Literal["content_validation"]
    product_name: str


class LLMIntentResponse(BaseModel):
    tests: List[ProductInteractionIntent | ContentValidationIntent] = Field(min_length=1)