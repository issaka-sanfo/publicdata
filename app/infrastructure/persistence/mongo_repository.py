import logging
from typing import Any

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import settings
from app.domain.model.tax_rule import TaxRuleDocument, TaxRuleResponse

logger = logging.getLogger(__name__)

COLLECTION = "tax_rules"


class MongoRepository:
    def __init__(self, db: AsyncIOMotorDatabase | None = None) -> None:
        if db is not None:
            self._db = db
        else:
            self._client: AsyncIOMotorClient = AsyncIOMotorClient(settings.mongo_uri)
            self._db = self._client[settings.mongo_db]

    @property
    def collection(self):
        return self._db[COLLECTION]

    async def insert_rules(self, rules: list[TaxRuleDocument]) -> int:
        if not rules:
            return 0
        docs = [rule.model_dump() for rule in rules]
        result = await self.collection.insert_many(docs)
        count = len(result.inserted_ids)
        logger.info("Inserted %d rules into MongoDB", count)
        return count

    async def find_by_country(self, country: str) -> list[TaxRuleResponse]:
        cursor = self.collection.find({"country": country.upper()}).sort(
            "created_at", -1
        )
        return [_doc_to_response(doc) async for doc in cursor]

    async def search_by_category(self, category: str) -> list[TaxRuleResponse]:
        cursor = self.collection.find({"category": category}).sort("created_at", -1)
        return [_doc_to_response(doc) async for doc in cursor]


def _doc_to_response(doc: dict[str, Any]) -> TaxRuleResponse:
    return TaxRuleResponse(
        id=str(doc["_id"]),
        country=doc["country"],
        category=doc["category"],
        rule_title=doc["rule_title"],
        description=doc["description"],
        eligibility_conditions=doc["eligibility_conditions"],
        tax_reduction_type=doc["tax_reduction_type"],
        official_source_link=doc["official_source_link"],
        confidence_score=doc["confidence_score"],
        provider=doc["provider"],
        created_at=doc["created_at"],
    )
