from pydantic import BaseModel, Field
from typing import List, Literal, Optional

from app.core.execution_contracts import ActionType


AllowedAction = Literal[
    "click_by_id",
    "click_by_text",
    "click_by_css",
    "fill_input_by_id",
    "fill_input_by_name",
    "select_dropdown_by_text",
    "check_checkbox",
    "uncheck_checkbox",
    "assert_text_present",
    "assert_element_present",
    "assert_url_contains",
    "wait_for_element",
    "get_element_text",
    "take_screenshot",
    "refresh_page",
]


class StepConfig(BaseModel):
    action: ActionType
    selector: Optional[str] = None
    text: Optional[str] = None
    timeout_seconds: int = Field(default=10, ge=1, le=60)

    model_config = {
        "use_enum_values": True
    }


class TestConfig(BaseModel):
    test_name: str
    test_type: str
    steps: List[StepConfig]

    model_config = {
        "use_enum_values": True
    }


class ExecutionRequest(BaseModel):
    tests: List[TestConfig]

    model_config = {
        "use_enum_values": True
    }