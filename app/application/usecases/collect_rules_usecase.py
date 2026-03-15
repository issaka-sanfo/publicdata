import asyncio
import logging

from app.domain.model.tax_rule import TaxRuleDocument, TaxRuleFromLLM
from app.domain.services.rule_normalizer import normalize_and_deduplicate
from app.infrastructure.llm.anthropic_client import AnthropicClient
from app.infrastructure.llm.openai_client import OpenAIClient
from app.infrastructure.persistence.mongo_repository import MongoRepository

logger = logging.getLogger(__name__)


class CollectRulesUseCase:
    def __init__(
        self,
        openai_client: OpenAIClient,
        anthropic_client: AnthropicClient,
        repository: MongoRepository,
    ) -> None:
        self._openai = openai_client
        self._anthropic = anthropic_client
        self._repo = repository

    async def execute(self, country: str, user_category: str) -> list[TaxRuleDocument]:
        """Call both LLMs in parallel, normalize, deduplicate, persist."""
        logger.info(
            "Collecting rules for country=%s category=%s", country, user_category
        )

        openai_task = asyncio.create_task(
            self._safe_fetch(self._openai, country, user_category, "openai")
        )
        anthropic_task = asyncio.create_task(
            self._safe_fetch(self._anthropic, country, user_category, "anthropic")
        )

        openai_rules, anthropic_rules = await asyncio.gather(
            openai_task, anthropic_task
        )

        all_documents: list[TaxRuleDocument] = []

        if openai_rules:
            docs = normalize_and_deduplicate(
                openai_rules, country, user_category, "openai"
            )
            all_documents.extend(docs)

        if anthropic_rules:
            docs = normalize_and_deduplicate(
                anthropic_rules, country, user_category, "anthropic"
            )
            all_documents.extend(docs)

        # Cross-provider deduplication by normalized title
        seen: set[str] = set()
        unique: list[TaxRuleDocument] = []
        for doc in all_documents:
            key = doc.rule_title.strip().lower()
            if key not in seen:
                seen.add(key)
                unique.append(doc)

        if unique:
            await self._repo.insert_rules(unique)

        logger.info("Total unique rules stored: %d", len(unique))
        return unique

    @staticmethod
    async def _safe_fetch(
        client: OpenAIClient | AnthropicClient,
        country: str,
        user_category: str,
        provider: str,
    ) -> list[TaxRuleFromLLM]:
        try:
            return await client.fetch_rules(country, user_category)
        except Exception:
            logger.exception("Error fetching from %s", provider)
            return []
