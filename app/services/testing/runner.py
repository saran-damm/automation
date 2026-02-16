from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from app.core.config import settings
from app.core.execution_contracts import ActionType
from app.core.logging import logger
from app.schemas.execution_schema import ExecutionRequest, StepConfig, TestConfig
from app.schemas.result_schema import ExecutionResponse, TestResult, StepResult
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.testing.primitives import SeleniumPrimitives, ScreenshotContext


@dataclass(frozen=True)
class RunnerContext:
    session_id: str


class TestRunner:
    """
    Deterministic runner:
    - Accepts only schema-validated config
    - Executes only allowed primitives
    - Captures step-by-step results
    - Takes screenshot on failure (and optionally on explicit screenshot step)
    """

    def __init__(self, session_manager: SeleniumSessionManager):
        self._session_manager = session_manager
        self._screenshots_base = Path(settings.screenshots_dir)

    def execute(self, session_id: str, request: ExecutionRequest) -> ExecutionResponse:
        session = self._session_manager.get_session(session_id)
        primitives = SeleniumPrimitives(
            driver=session.driver,
            screenshot_ctx=ScreenshotContext(base_dir=self._screenshots_base, session_id=session_id),
        )

        results: list[TestResult] = []
        overall_failed = False

        logger.info("Starting test execution", session_id=session_id, tests=len(request.tests))

        for test in request.tests:
            test_result = self._run_test(primitives, test, session_id=session_id)
            results.append(test_result)
            if test_result.status == "failed":
                overall_failed = True

        overall_status = "failed" if overall_failed else "passed"
        logger.info("Finished test execution", session_id=session_id, overall_status=overall_status)

        return ExecutionResponse(
            overall_status=overall_status,
            results=results,
        )

    def _run_test(self, primitives: SeleniumPrimitives, test: TestConfig, session_id: str) -> TestResult:
        step_results: list[StepResult] = []
        failed = False

        logger.info(
            "Running test",
            session_id=session_id,
            test_name=test.test_name,
            test_type=test.test_type,
        )

        for idx, step in enumerate(test.steps, start=1):
            if failed:
                step_results.append(
                    StepResult(action=step.action, status="skipped", message="Skipped due to prior failure")
                )
                continue

            step_name = self._step_artifact_name(test_name=test.test_name, step_index=idx, action=step.action)

            try:
                self._execute_step(primitives, step, artifact_name=step_name)
                step_results.append(StepResult(action=step.action, status="passed"))
            except Exception as exc:
                failed = True
                screenshot_path = primitives.take_screenshot(name=f"FAIL_{step_name}")
                step_results.append(
                    StepResult(
                        action=step.action,
                        status="failed",
                        message=str(exc),
                        screenshot_path=screenshot_path,
                    )
                )
                logger.error(
                    "Step failed",
                    session_id=session_id,
                    test_name=test.test_name,
                    action=step.action,
                    error=str(exc),
                    screenshot_path=screenshot_path,
                )

        status = "failed" if failed else "passed"
        logger.info("Test complete", session_id=session_id, test_name=test.test_name, status=status)

        return TestResult(
            test_name=test.test_name,
            test_type=test.test_type,
            status=status,
            steps=step_results,
        )

    def _execute_step(self, primitives: SeleniumPrimitives, step: StepConfig, artifact_name: str) -> None:
        t = step.timeout_seconds

        if step.action == ActionType.REFRESH_PAGE:
            primitives.refresh_page()
            return

        if step.action == ActionType.TAKE_SCREENSHOT:
            primitives.take_screenshot(name=f"STEP_{artifact_name}")
            return
        
        if step.action == ActionType.ASSERT_ELEMENT_TEXT_BY_CSS:
            self._require(step.selector, "selector (css) required for assert_element_text_by_css")
            self._require(step.text, "text required for assert_element_text_by_css (expected text)")
            primitives.assert_element_text_by_css(step.selector, expected_text=step.text, timeout=t)
            return
        
        if step.action == ActionType.CLICK_IF_PRESENT_BY_ID:
            self._require(step.selector, "selector required for click_if_present_by_id")
            primitives.click_if_present_by_id(step.selector, t)
            return

        # click
        if step.action == ActionType.CLICK_BY_ID:
            self._require(step.selector, "selector (element id) required for click_by_id")
            primitives.click_by_id(step.selector, timeout=t)
            return

        if step.action == ActionType.CLICK_BY_CSS:
            self._require(step.selector, "selector (css) required for click_by_css")
            primitives.click_by_css(step.selector, timeout=t)
            return

        if step.action == ActionType.CLICK_BY_TEXT:
            self._require(step.text, "text required for click_by_text")
            primitives.click_by_text(step.text, timeout=t)
            return

        # fill
        if step.action == ActionType.FILL_INPUT_BY_ID:
            self._require(step.selector, "selector (element id) required for fill_input_by_id")
            self._require(step.text, "text required for fill_input_by_id")
            primitives.fill_input_by_id(step.selector, value=step.text, timeout=t)
            return

        if step.action == ActionType.FILL_INPUT_BY_NAME:
            self._require(step.selector, "selector (name) required for fill_input_by_name")
            self._require(step.text, "text required for fill_input_by_name")
            primitives.fill_input_by_name(step.selector, value=step.text, timeout=t)
            return

        # select / checkbox
        if step.action == ActionType.SELECT_DROPDOWN_BY_CSS:
            self._require(step.selector, "selector (css) required for select_dropdown_by_css")
            self._require(step.text, "text required for select_dropdown_by_css (option text)")
            primitives.select_dropdown_by_css(step.selector, option_text=step.text, timeout=t)
            return

        if step.action == ActionType.CHECK_CHECKBOX_BY_CSS:
            self._require(step.selector, "selector (css) required for check_checkbox_by_css")
            primitives.check_checkbox_by_css(step.selector, timeout=t)
            return

        if step.action == ActionType.UNCHECK_CHECKBOX_BY_CSS:
            self._require(step.selector, "selector (css) required for uncheck_checkbox_by_css")
            primitives.uncheck_checkbox_by_css(step.selector, timeout=t)
            return

        # asserts / waits
        if step.action == ActionType.ASSERT_TEXT_PRESENT:
            self._require(step.text, "text required for assert_text_present")
            primitives.assert_text_present(step.text, timeout=t)
            return

        if step.action == ActionType.ASSERT_ELEMENT_PRESENT_BY_CSS:
            self._require(step.selector, "selector (css) required for assert_element_present_by_css")
            primitives.assert_element_present_by_css(step.selector, timeout=t)
            return

        if step.action == ActionType.ASSERT_URL_CONTAINS:
            self._require(step.text, "text required for assert_url_contains (url fragment)")
            primitives.assert_url_contains(step.text, timeout=t)
            return

        if step.action == ActionType.WAIT_FOR_ELEMENT_BY_CSS:
            self._require(step.selector, "selector (css) required for wait_for_element_by_css")
            primitives.wait_for_element_by_css(step.selector, timeout=t)
            return

        raise ValueError(f"Unsupported action: {step.action.value}")

    @staticmethod
    def _require(value: object, msg: str) -> None:
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError(msg)

    @staticmethod
    def _step_artifact_name(test_name: str, step_index: int, action: str) -> str:
        safe_test = "".join(c if c.isalnum() else "_" for c in test_name).strip("_")
        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
        return f"{ts}_{safe_test}_step{step_index:02d}_{action}"