from datetime import datetime, timezone
from typing import Annotated

from pydantic import BaseModel, Field, field_validator


class TaxRuleFromLLM(BaseModel):
    """Schema expected from LLM responses."""

    rule_title: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    eligibility_conditions: str = Field(..., min_length=1)
    tax_reduction_type: str = Field(..., min_length=1)
    official_source_link: str = Field(default="")
    confidence_score: Annotated[float, Field(ge=0.0, le=1.0)] = 0.0


class TaxRuleDocument(BaseModel):
    """Document stored in MongoDB."""

    country: str
    category: str
    rule_title: str
    description: str
    eligibility_conditions: str
    tax_reduction_type: str
    official_source_link: str
    confidence_score: float
    provider: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @field_validator("country", mode="before")
    @classmethod
    def normalize_country(cls, v: str) -> str:
        return v.strip().upper()[:2]


class CollectRulesRequest(BaseModel):
    country: str = Field(..., min_length=2, max_length=2, pattern=r"^[A-Z]{2}$")
    user_category: str = Field(
        ...,
        pattern=r"^(student|low_income|innovation_company|real_estate_owner)$",
    )


class TaxRuleResponse(BaseModel):
    id: str
    country: str
    category: str
    rule_title: str
    description: str
    eligibility_conditions: str
    tax_reduction_type: str
    official_source_link: str
    confidence_score: float
    provider: str
    created_at: datetime
