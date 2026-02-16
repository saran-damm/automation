import json
from litellm import completion

from app.core.config import settings
from app.core.logging import logger
from app.schemas.llm_selection_schema import LLMSelectionResponse


class LLMSelectionClient:
    """
    LLM maps user intent to catalog test IDs.
    It is NOT allowed to create new tests.
    """

    def __init__(self):
        self._model = settings.llm_model
        self._provider = settings.llm_provider
        self._api_key = settings.groq_api_key

    def select_tests(self, user_prompt: str, catalog: list[dict]) -> LLMSelectionResponse:
        system_prompt = """
You are an automation test selector.

You are given:
1. A list of available test cases with test_id and test_name.
2. A user instruction.

You must return STRICT JSON:

{
  "selected_test_ids": ["id1", "id2"]
}

Rules:
- Only select from given test_ids.
- Do not invent ids.
- Return JSON only.
"""

        payload = {
            "catalog": catalog,
            "user_instruction": user_prompt,
        }

        response = completion(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(payload)},
            ],
            api_key=self._api_key,
            custom_llm_provider=self._provider,
            temperature=0,
        )

        raw = response["choices"][0]["message"]["content"]
        parsed = json.loads(raw)

        validated = LLMSelectionResponse(**parsed)
        return validated