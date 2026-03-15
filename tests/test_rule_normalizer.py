from app.domain.model.tax_rule import TaxRuleFromLLM
from app.domain.services.rule_normalizer import normalize_and_deduplicate


def _make_rule(title: str = "Rule A", score: float = 0.8) -> TaxRuleFromLLM:
    return TaxRuleFromLLM(
        rule_title=title,
        description="description",
        eligibility_conditions="conditions",
        tax_reduction_type="tax credit",
        official_source_link="https://example.gov",
        confidence_score=score,
    )


class TestNormalizeAndDeduplicate:
    def test_basic_normalization(self):
        rules = [_make_rule("Rule A")]
        docs = normalize_and_deduplicate(rules, "fr", "student", "openai")
        assert len(docs) == 1
        assert docs[0].country == "FR"
        assert docs[0].provider == "openai"

    def test_deduplication_by_title(self):
        rules = [_make_rule("Rule A"), _make_rule("rule a"), _make_rule("Rule B")]
        docs = normalize_and_deduplicate(rules, "FR", "student", "openai")
        assert len(docs) == 2
        titles = {d.rule_title for d in docs}
        assert "Rule A" in titles
        assert "Rule B" in titles

    def test_empty_input(self):
        docs = normalize_and_deduplicate([], "FR", "student", "openai")
        assert docs == []

    def test_confidence_rounding(self):
        rules = [_make_rule("Rule", score=0.8567)]
        docs = normalize_and_deduplicate(rules, "FR", "student", "anthropic")
        assert docs[0].confidence_score == 0.86

    def test_whitespace_stripping(self):
        rule = TaxRuleFromLLM(
            rule_title="  Spaced Rule  ",
            description="  desc  ",
            eligibility_conditions="  cond  ",
            tax_reduction_type="  credit  ",
            official_source_link="  https://example.gov  ",
            confidence_score=0.5,
        )
        docs = normalize_and_deduplicate([rule], "FR", "student", "openai")
        assert docs[0].rule_title == "Spaced Rule"
        assert docs[0].description == "desc"
