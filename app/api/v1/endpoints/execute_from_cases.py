from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_session_manager, get_testcase_store
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.testing.testcase_store import InMemoryTestCaseStore
from app.services.snapshot.extractor import SnapshotExtractor
from app.services.testing.runner import TestRunner
from app.services.llm.config_client import LLMConfigClient
from app.services.testing.intent_to_execution import IntentToExecutionBuilder

from app.schemas.testcase_schema import ExecuteFromCasesRequest
from app.schemas.result_schema import ExecutionResponse

router = APIRouter()


@router.post("/session/{session_id}/execute-from-cases", response_model=ExecutionResponse)
def execute_from_cases(
    session_id: str,
    payload: ExecuteFromCasesRequest,
    test_type: str,  # query param: ?test_type=product_interaction
    session_manager: SeleniumSessionManager = Depends(get_session_manager),
    testcase_store: InMemoryTestCaseStore = Depends(get_testcase_store),
):
    try:
        stored = testcase_store.get(session_id=session_id, test_type=test_type)
        case_by_id = {c.case_id: c for c in stored.cases}

        selected_cases = []
        for cid in payload.case_ids:
            if cid not in case_by_id:
                raise ValueError(f"Unknown case_id: {cid}. Call /test-cases again.")
            selected_cases.append(case_by_id[cid])

        snapshot = SnapshotExtractor(session_manager).extract(session_id=session_id)

        snapshot_dict = {
            "page_title": snapshot.page_title,
            "current_url": snapshot.current_url,
            "inventory_items": [
                {
                    "name": i.name,
                    "price": i.price,
                    "description": i.description,
                    "add_to_cart_button_id": i.add_to_cart_button_id,
                }
                for i in snapshot.inventory_items
            ],
            "navigation_present": snapshot.navigation_present,
            "cart_present": snapshot.cart_present,
        }

        llm = LLMConfigClient()
        intents = llm.generate_intents(
            test_type=test_type,
            selected_case_names=[c.case_name for c in selected_cases],
        )

        builder = IntentToExecutionBuilder()
        execution_request = builder.build(snapshot_dict=snapshot_dict, intents=intents)

        runner = TestRunner(session_manager)
        return runner.execute(session_id=session_id, request=execution_request)

    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))