import logging
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from app.domain.model.tax_rule import CollectRulesRequest, TaxRuleResponse
from app.infrastructure.llm.anthropic_client import AnthropicClient
from app.infrastructure.llm.openai_client import OpenAIClient
from app.infrastructure.persistence.mongo_repository import MongoRepository
from app.application.usecases.collect_rules_usecase import CollectRulesUseCase

logger = logging.getLogger(__name__)
router = APIRouter()

# Singletons initialized at import time; overridden in tests via dependency injection
_openai_client = OpenAIClient()
_anthropic_client = AnthropicClient()
_repository = MongoRepository()
_usecase = CollectRulesUseCase(_openai_client, _anthropic_client, _repository)


def get_repository() -> MongoRepository:
    return _repository


def get_usecase() -> CollectRulesUseCase:
    return _usecase


@router.post("/collect-rules")
async def collect_rules(request: CollectRulesRequest) -> dict[str, Any]:
    """Trigger LLM-based collection of tax rules."""
    usecase = get_usecase()
    rules = await usecase.execute(request.country.upper(), request.user_category)
    return {
        "status": "ok",
        "country": request.country.upper(),
        "category": request.user_category,
        "rules_collected": len(rules),
        "rules": [r.model_dump() for r in rules],
    }


@router.get("/rules", response_model=list[TaxRuleResponse])
async def get_rules_by_country(
    country: str = Query(..., min_length=2, max_length=2),
) -> list[TaxRuleResponse]:
    repo = get_repository()
    rules = await repo.find_by_country(country.upper())
    if not rules:
        raise HTTPException(status_code=404, detail="No rules found for this country")
    return rules


@router.get("/rules/search", response_model=list[TaxRuleResponse])
async def search_rules_by_category(
    category: str = Query(..., min_length=1),
) -> list[TaxRuleResponse]:
    repo = get_repository()
    rules = await repo.search_by_category(category)
    if not rules:
        raise HTTPException(status_code=404, detail="No rules found for this category")
    return rules
