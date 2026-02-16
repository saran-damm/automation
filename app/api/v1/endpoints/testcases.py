from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_session_manager, get_testcase_store
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.testing.testcase_store import InMemoryTestCaseStore
from app.services.testing.testcase_generator import TestCaseGenerator
from app.schemas.testcase_schema import TestCasesRequest, TestCasesResponse

router = APIRouter()


@router.post("/session/{session_id}/test-cases", response_model=TestCasesResponse)
def get_test_cases(
    session_id: str,
    payload: TestCasesRequest,
    session_manager: SeleniumSessionManager = Depends(get_session_manager),
    testcase_store: InMemoryTestCaseStore = Depends(get_testcase_store),
):
    try:
        generator = TestCaseGenerator(session_manager)
        cases = generator.generate(session_id=session_id, test_type=payload.test_type)
        testcase_store.put(session_id=session_id, test_type=payload.test_type, cases=cases)

        return TestCasesResponse(
            session_id=session_id,
            test_type=payload.test_type,
            cases=cases,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))