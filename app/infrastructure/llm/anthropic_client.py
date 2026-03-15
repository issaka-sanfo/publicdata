import json
import logging
from typing import Any

import anthropic
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.config import settings
from app.domain.model.tax_rule import TaxRuleFromLLM
from app.infrastructure.llm.prompt_builder import SYSTEM_PROMPT, build_user_prompt

logger = logging.getLogger(__name__)


class AnthropicClient:
    def __init__(self) -> None:
        self._client = anthropic.AsyncAnthropic(
            api_key=settings.anthropic_api_key,
            timeout=settings.llm_timeout_seconds,
        )

    @retry(
        stop=stop_after_attempt(settings.llm_max_retries),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((TimeoutError, ConnectionError, json.JSONDecodeError)),
        reraise=True,
    )
    async def fetch_rules(
        self, country: str, user_category: str
    ) -> list[TaxRuleFromLLM]:
        logger.info("Calling Anthropic for country=%s category=%s", country, user_category)

        response = await self._client.messages.create(
            model=settings.anthropic_model,
            max_tokens=4096,
            temperature=settings.anthropic_temperature,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": build_user_prompt(country, user_category)},
            ],
        )

        raw = response.content[0].text
        raw = _strip_markdown_fences(raw)
        data: list[dict[str, Any]] = json.loads(raw)
        rules = [TaxRuleFromLLM.model_validate(item) for item in data]
        logger.info("Anthropic returned %d rules", len(rules))
        return rules


def _strip_markdown_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        first_newline = text.index("\n")
        text = text[first_newline + 1 :]
    if text.endswith("```"):
        text = text[: -3]
    return text.strip()
