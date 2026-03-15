# Public Data Collector Service

Microservice that retrieves public financial tax reduction rules and financial aids by querying LLMs (OpenAI and Anthropic), validates, normalizes, and stores them in MongoDB.

## Architecture

Hexagonal architecture:

```
app/
├── domain/
│   ├── model/tax_rule.py          # Pydantic models
│   └── services/rule_normalizer.py # Validation, dedup, normalization
├── application/
│   └── usecases/collect_rules_usecase.py  # Orchestrates LLM calls + storage
├── infrastructure/
│   ├── llm/
│   │   ├── prompt_builder.py      # Dynamic prompt templates
│   │   ├── openai_client.py       # OpenAI async client with retry
│   │   └── anthropic_client.py    # Anthropic async client with retry
│   └── persistence/
│       └── mongo_repository.py    # MongoDB async repository
└── adapters/
    └── rest/api.py                # FastAPI endpoints
```

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `MONGO_URI` | MongoDB connection string | `mongodb://localhost:27017` |
| `MONGO_DB` | Database name | `fiscal_benefit` |
| `OPENAI_API_KEY` | OpenAI API key | (required) |
| `OPENAI_MODEL` | OpenAI model | `gpt-4o` |
| `OPENAI_TEMPERATURE` | OpenAI temperature | `0.2` |
| `ANTHROPIC_API_KEY` | Anthropic API key | (required) |
| `ANTHROPIC_MODEL` | Anthropic model | `claude-sonnet-4-20250514` |
| `ANTHROPIC_TEMPERATURE` | Anthropic temperature | `0.2` |
| `LLM_TIMEOUT_SECONDS` | Timeout per LLM call | `60` |
| `LLM_MAX_RETRIES` | Max retries on failure | `3` |

## Quick Start

```bash
# 1. Copy env file and set your API keys
cp .env.example .env

# 2. Run with Docker Compose
docker compose up --build

# 3. Or run locally
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## API Usage

### Collect Rules

```bash
curl -X POST http://localhost:8000/collect-rules \
  -H "Content-Type: application/json" \
  -d '{"country": "FR", "user_category": "student"}'
```

### Get Rules by Country

```bash
curl http://localhost:8000/rules?country=FR
```

### Search Rules by Category

```bash
curl http://localhost:8000/rules/search?category=student
```

### Health Check

```bash
curl http://localhost:8000/health
```

## Categories

- `student` — students and young people in education
- `low_income` — low-income individuals and families
- `innovation_company` — innovative companies, startups, R&D
- `real_estate_owner` — real estate owners and property investors

## Running Tests

```bash
pip install -e ".[dev]"
pytest -v
```
