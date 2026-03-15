from app.infrastructure.llm.prompt_builder import build_user_prompt, SYSTEM_PROMPT


class TestPromptBuilder:
    def test_system_prompt_contains_key_instructions(self):
        assert "STRICT JSON" in SYSTEM_PROMPT
        assert "official government sources" in SYSTEM_PROMPT
        assert "rule_title" in SYSTEM_PROMPT

    def test_user_prompt_includes_country(self):
        prompt = build_user_prompt("FR", "student")
        assert "France" in prompt
        assert "FR" in prompt

    def test_user_prompt_includes_category(self):
        prompt = build_user_prompt("FR", "innovation_company")
        assert "innovative companies" in prompt

    def test_unknown_country_uses_code(self):
        prompt = build_user_prompt("ZZ", "student")
        assert "ZZ" in prompt

    def test_all_categories_have_labels(self):
        for cat in ["student", "low_income", "innovation_company", "real_estate_owner"]:
            prompt = build_user_prompt("FR", cat)
            assert len(prompt) > 50
