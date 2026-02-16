from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_session_manager
from app.services.selenium.session_manager import SeleniumSessionManager
from app.schemas.execution_schema import ExecutionRequest
from app.schemas.result_schema import ExecutionResponse
from app.services.testing.runner import TestRunner

router = APIRouter()


@router.post("/session/{session_id}/execute", response_model=ExecutionResponse)
def execute_tests(
    session_id: str,
    payload: ExecutionRequest,
    session_manager: SeleniumSessionManager = Depends(get_session_manager),
):
    try:
        runner = TestRunner(session_manager)
        return runner.execute(session_id=session_id, request=payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))