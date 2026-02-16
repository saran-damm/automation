import json
from litellm import completion
from pydantic import ValidationError

from app.core.config import settings
from app.core.logging import logger
from app.schemas.llm_schema import LLMAnalysisResponse
from app.core.test_catalog import SUPPORTED_TEST_TYPES


class LLMClient:
    """
    Model-agnostic LLM client using LiteLLM.
    LLM is ONLY responsible for generating summary.
    """

    def __init__(self):
        self._model = settings.llm_model
        self._provider = settings.llm_provider
        self._api_key = settings.groq_api_key

    def analyze_snapshot(self, snapshot_dict: dict) -> LLMAnalysisResponse:
        logger.info("Sending snapshot to LLM", model=self._model)

        system_prompt = """
You are an automation analysis engine.

Given a structured e-commerce page snapshot,
produce strictly valid JSON with:

{
  "site_summary": ["bullet1", "bullet2", ...]
}

Rules:
- site_summary must contain 5–8 concise bullet points
- Return ONLY JSON
"""

        user_prompt = f"""
Page Snapshot:
{json.dumps(snapshot_dict, indent=2)}
"""

        try:
            response = completion(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                api_key=self._api_key,
                custom_llm_provider=self._provider,
                temperature=0,
            )

            raw_content = response["choices"][0]["message"]["content"]
            parsed = json.loads(raw_content)

            # Validate only summary
            if "site_summary" not in parsed:
                raise RuntimeError("LLM did not return required field 'site_summary'")

            validated = LLMAnalysisResponse(
                site_summary=parsed["site_summary"],
                supported_test_types=SUPPORTED_TEST_TYPES,
            )

            logger.info("LLM summary validated successfully")

            return validated

        except ValidationError as ve:
            logger.error("LLM validation failed", error=str(ve))
            raise RuntimeError("Invalid LLM response schema")

        except Exception as exc:
            logger.error("LLM request failed", error=str(exc))
            raise RuntimeError("LLM processing failed")