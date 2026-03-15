import pytest
from pydantic import ValidationError

from app.domain.model.tax_rule import (
    CollectRulesRequest,
    TaxRuleDocument,
    TaxRuleFromLLM,
)


class TestTaxRuleFromLLM:
    def test_valid_rule(self):
        rule = TaxRuleFromLLM(
            rule_title="Test Rule",
            description="A test rule description",
            eligibility_conditions="Must be a student",
            tax_reduction_type="tax credit",
            official_source_link="https://example.gov",
            confidence_score=0.85,
        )
        assert rule.rule_title == "Test Rule"
        assert rule.confidence_score == 0.85

    def test_confidence_score_out_of_range(self):
        with pytest.raises(ValidationError):
            TaxRuleFromLLM(
                rule_title="Test",
                description="desc",
                eligibility_conditions="cond",
                tax_reduction_type="credit",
                confidence_score=1.5,
            )

    def test_empty_title_rejected(self):
        with pytest.raises(ValidationError):
            TaxRuleFromLLM(
                rule_title="",
                description="desc",
                eligibility_conditions="cond",
                tax_reduction_type="credit",
            )

    def test_default_confidence_score(self):
        rule = TaxRuleFromLLM(
            rule_title="Rule",
            description="desc",
            eligibility_conditions="cond",
            tax_reduction_type="credit",
        )
        assert rule.confidence_score == 0.0
        assert rule.official_source_link == ""


class TestTaxRuleDocument:
    def test_country_normalization(self):
        doc = TaxRuleDocument(
            country="  fr  ",
            category="student",
            rule_title="Title",
            description="desc",
            eligibility_conditions="cond",
            tax_reduction_type="credit",
            official_source_link="",
            confidence_score=0.5,
            provider="openai",
        )
        assert doc.country == "FR"

    def test_created_at_auto_set(self):
        doc = TaxRuleDocument(
            country="DE",
            category="student",
            rule_title="Title",
            description="desc",
            eligibility_conditions="cond",
            tax_reduction_type="credit",
            official_source_link="",
            confidence_score=0.5,
            provider="anthropic",
        )
        assert doc.created_at is not None


class TestCollectRulesRequest:
    def test_valid_request(self):
        req = CollectRulesRequest(country="FR", user_category="student")
        assert req.country == "FR"

    def test_invalid_country_length(self):
        with pytest.raises(ValidationError):
            CollectRulesRequest(country="FRA", user_category="student")

    def test_invalid_category(self):
        with pytest.raises(ValidationError):
            CollectRulesRequest(country="FR", user_category="invalid")

    @pytest.mark.parametrize(
        "category",
        ["student", "low_income", "innovation_company", "real_estate_owner"],
    )
    def test_all_valid_categories(self, category: str):
        req = CollectRulesRequest(country="FR", user_category=category)
        assert req.user_category == category
