from __future__ import annotations

from app.core.execution_contracts import ActionType, TestType
from app.schemas.execution_schema import ExecutionRequest, TestConfig, StepConfig
from app.schemas.llm_intent_schema import LLMIntentResponse


class IntentToExecutionBuilder:
    def build(self, snapshot_dict: dict, intents: LLMIntentResponse) -> ExecutionRequest:
        items = snapshot_dict["inventory_items"]
        name_to_button = {i["name"]: i["add_to_cart_button_id"] for i in items}
        name_to_price = {i["name"]: i["price"] for i in items}

        tests: list[TestConfig] = []

        for t in intents.tests:
            if t.test_type == "product_interaction":
                button_id = name_to_button[t.product_name]
                remove_button_id = button_id.replace("add-to-cart-", "remove-")

                tests.append(
                    TestConfig(
                        test_name=t.test_name,
                        test_type=TestType.WORKFLOW,
                        steps=[
                            # Step 0: Ensure clean state (if remove exists, click it)
                            StepConfig(
                                action=ActionType.CLICK_IF_PRESENT_BY_ID,
                                selector=remove_button_id,
                                timeout_seconds=2,
                            ),
                            # Step 1: Click add
                            StepConfig(
                                action=ActionType.CLICK_BY_ID,
                                selector=button_id,
                                timeout_seconds=10,
                            ),
                            # Step 2: Assert remove appears
                            StepConfig(
                                action=ActionType.ASSERT_ELEMENT_PRESENT_BY_CSS,
                                selector=f"#{remove_button_id}",
                                timeout_seconds=10,
                            ),
                        ],
                    )
                )

            if t.test_type == "content_validation":
                expected_price = name_to_price[t.product_name]
                tests.append(
                    TestConfig(
                        test_name=t.test_name,
                        test_type=TestType.CONTENT_VALIDATION,
                        steps=[
                            StepConfig(
                                action=ActionType.ASSERT_TEXT_PRESENT,
                                text=expected_price,
                                timeout_seconds=10,
                            )
                        ],
                    )
                )

        return ExecutionRequest(tests=tests)