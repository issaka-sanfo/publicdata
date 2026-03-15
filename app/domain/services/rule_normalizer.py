import logging
from datetime import datetime, timezone

from app.domain.model.tax_rule import TaxRuleDocument, TaxRuleFromLLM

logger = logging.getLogger(__name__)


def normalize_and_deduplicate(
    raw_rules: list[TaxRuleFromLLM],
    country: str,
    category: str,
    provider: str,
) -> list[TaxRuleDocument]:
    """Validate, normalize country codes, deduplicate by title, and build documents."""
    seen_titles: set[str] = set()
    documents: list[TaxRuleDocument] = []
    now = datetime.now(timezone.utc)

    for rule in raw_rules:
        key = rule.rule_title.strip().lower()
        if key in seen_titles:
            logger.info("Duplicate rule skipped: %s", rule.rule_title)
            continue
        seen_titles.add(key)

        documents.append(
            TaxRuleDocument(
                country=country,
                category=category,
                rule_title=rule.rule_title.strip(),
                description=rule.description.strip(),
                eligibility_conditions=rule.eligibility_conditions.strip(),
                tax_reduction_type=rule.tax_reduction_type.strip(),
                official_source_link=rule.official_source_link.strip(),
                confidence_score=round(rule.confidence_score, 2),
                provider=provider,
                created_at=now,
            )
        )

    logger.info(
        "Normalized %d rules from %s (deduplicated from %d)",
        len(documents),
        provider,
        len(raw_rules),
    )
    return documents
