import json
import re
from litellm import completion
from pydantic import ValidationError

from app.core.config import settings
from app.core.logging import logger
from app.schemas.llm_intent_schema import LLMIntentResponse


class LLMConfigClient:
    def __init__(self) -> None:
        self._model = settings.llm_model
        self._provider = settings.llm_provider
        self._api_key = settings.groq_api_key

    def generate_intents(
        self,
        test_type: str,
        selected_case_names: list[str],
    ) -> LLMIntentResponse:
        system_prompt = f"""
You are a test-intent generator.

Return ONLY valid JSON:

{{
  "tests": [
    {{
      "test_name": "...",
      "test_type": "{test_type}",
      "product_name": "..."
    }}
  ]
}}

Rules:
- test_type must be exactly "{test_type}" for every test.
- product_name MUST match one of the product names present in the selected_case_names.
- Do not output Selenium actions or selectors.
- Return JSON only.
"""

        payload = {
            "test_type": test_type,
            "selected_case_names": selected_case_names,
        }

        logger.info("Requesting LLM intent config", model=self._model, test_type=test_type)

        resp = completion(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(payload)},
            ],
            api_key=self._api_key,
            custom_llm_provider=self._provider,
            temperature=0,
        )

        raw = resp["choices"][0]["message"]["content"]
        obj = self._extract_json(raw)

        try:
            return LLMIntentResponse(**obj)
        except ValidationError as ve:
            logger.error("LLM intent validation failed", error=str(ve))
            raise RuntimeError("LLM returned invalid intent JSON") from ve

    @staticmethod
    def _extract_json(text: str) -> dict:
        cleaned = text.strip()
        cleaned = re.sub(r"^```json\s*", "", cleaned, flags=re.IGNORECASE).strip()
        cleaned = re.sub(r"^```\s*", "", cleaned).strip()
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()
        return json.loads(cleaned)