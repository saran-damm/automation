from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_session_manager, get_catalog_store
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.testing.catalog_store import InMemoryCatalogStore
from app.services.testing.config_builder import ExecutionConfigBuilder
from app.services.testing.runner import TestRunner

from app.schemas.selection_schema import SelectionRequest
from app.schemas.result_schema import ExecutionResponse

router = APIRouter()


@router.post("/session/{session_id}/execute-selected", response_model=ExecutionResponse)
def execute_selected(
    session_id: str,
    payload: SelectionRequest,
    session_manager: SeleniumSessionManager = Depends(get_session_manager),
    catalog_store: InMemoryCatalogStore = Depends(get_catalog_store),
):
    try:
        builder = ExecutionConfigBuilder(session_manager=session_manager, catalog_store=catalog_store)
        execution_request = builder.build(session_id=session_id, selected_test_ids=payload.test_ids)

        runner = TestRunner(session_manager)
        return runner.execute(session_id=session_id, request=execution_request)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))