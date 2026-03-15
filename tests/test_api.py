import pytest
from unittest.mock import AsyncMock, patch
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.domain.model.tax_rule import TaxRuleDocument


@pytest.fixture
def sample_documents() -> list[TaxRuleDocument]:
    return [
        TaxRuleDocument(
            country="FR",
            category="student",
            rule_title="Bourse CROUS",
            description="Financial aid for students",
            eligibility_conditions="Enrolled in higher education",
            tax_reduction_type="grant",
            official_source_link="https://www.etudiant.gouv.fr",
            confidence_score=0.9,
            provider="openai",
        ),
    ]


@pytest.fixture
def async_client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


class TestHealthEndpoint:
    async def test_health(self, async_client):
        resp = await async_client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "healthy"


class TestCollectRulesEndpoint:
    async def test_collect_rules_success(self, async_client, sample_documents):
        mock_usecase = AsyncMock()
        mock_usecase.execute.return_value = sample_documents

        with patch("app.adapters.rest.api.get_usecase", return_value=mock_usecase):
            resp = await async_client.post(
                "/collect-rules",
                json={"country": "FR", "user_category": "student"},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["rules_collected"] == 1

    async def test_collect_rules_invalid_category(self, async_client):
        resp = await async_client.post(
            "/collect-rules",
            json={"country": "FR", "user_category": "invalid"},
        )
        assert resp.status_code == 422

    async def test_collect_rules_invalid_country(self, async_client):
        resp = await async_client.post(
            "/collect-rules",
            json={"country": "FRANCE", "user_category": "student"},
        )
        assert resp.status_code == 422


class TestGetRulesEndpoint:
    async def test_get_rules_not_found(self, async_client):
        mock_repo = AsyncMock()
        mock_repo.find_by_country.return_value = []

        with patch("app.adapters.rest.api.get_repository", return_value=mock_repo):
            resp = await async_client.get("/rules?country=ZZ")
        assert resp.status_code == 404


class TestSearchEndpoint:
    async def test_search_not_found(self, async_client):
        mock_repo = AsyncMock()
        mock_repo.search_by_category.return_value = []

        with patch("app.adapters.rest.api.get_repository", return_value=mock_repo):
            resp = await async_client.get("/rules/search?category=unknown")
        assert resp.status_code == 404
