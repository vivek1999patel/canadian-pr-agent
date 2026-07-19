# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

**Prerequisites:** Weaviate Cloud instance, Redis instance, and valid `.env` (see below).

```bash
# Terminal 1 — FastAPI backend (port 8000)
uvicorn app.main:app --reload --port 8000

# Terminal 2 — Gradio frontend (port 7860)
python app/frontend/frontend.py
```

**Required `.env` variables:**
```
OPENAI_API_KEY=
WEAVIATE_URL=        # Weaviate Cloud cluster URL
WEAVIATE_API_KEY=
REDIS_URL=redis://localhost:6379
APP_ENV=development
APP_PORT=8000
```

## Data Pipelines (run once / on demand)

These are standalone scripts run from the repo root:

```bash
# Full pipeline: scrape → extract → ingest into Weaviate
python -m app.pipelines.data_scraping_pipeline
python -m app.pipelines.data_extraction_pipeline
python -m app.pipelines.data_ingestion_pipeline   # reads data/extracted_program_json_data/pr_programs_data.json
```

## Tests

```bash
# Manual session manager integration test (requires Redis)
python tests/manual_test_session_manager.py
```

There is no automated test suite beyond this manual script.

## Architecture

### Two-Phase User Flow

1. **Profile form** (`app/frontend/frontend.py`) — user fills out 7 fields (country, province, education, experience, occupation). On submit, calls `POST /api/v1/match-program`.
2. **Chat view** — displays LLM response and matched programs; follow-up messages go to `POST /api/v1/chat` using the `session_id` returned from step 1.

### Request Flow: `/match-program`

```
Gradio → POST /api/v1/match-program
  → run_pr_agent(profile)                    # app/agents/graphs/match_relevant_program.py
      → LangGraph: build_search_query
      → LangGraph: search_program_node       # embeds query, near_vector search in Weaviate
      → LangGraph: generate_llm_response_node  # GPT-4o-mini
  → SessionManager.create_session()          # persists to Redis, returns session_id
  → returns: {llm_response, matched_programs, session_id}
```

### Request Flow: `/chat`

```
Gradio → POST /api/v1/chat {session_id, user_message}
  → SessionManager.get_session()             # load from Redis
  → generate_chat_response(profile, programs, history, message)  # app/agents/graphs/chat_interaction.py
      → generate_llm_answer()                # app/agents/tools/generate_llm_answer.py
  → SessionManager.append_assistant_message()  # persist updated session
  → returns: {assistant_response, turn_count, session_active}
```

### Key Components

**LangGraph agent** (`app/agents/graphs/match_relevant_program.py`): Linear graph — no branching or retries. `MatchState` carries `profile`, `query_text`, `candidate_programs`, `agent_message`.

**Weaviate search** (`app/agents/tools/program_vector_search.py`): Uses `near_vector` on the `Pr_programs` collection. Filters by jurisdiction (Federal + current province for Canada residents), work experience threshold, and excludes Family Sponsorship category. Returns top-10 with `certainty` score.

**Embeddings** (`app/utils/data_utils/data_utils.py`): SentenceTransformer embeds the profile query string for vector search.

**Session management** (`app/services/session_manager.py`): Redis-backed, 12-hour TTL, max 10 conversation turns. Truncation keeps the first message (initial assistant recommendation) plus the 9 most recent turns. Raises typed exceptions (`SessionNotFound`, `InvalidSessionData`, `RedisSessionStoreError`).

**LLM** (`app/agents/tools/generate_llm_response.py`, `generate_llm_answer.py`): Both use OpenAI `gpt-4o-mini`. The initial match uses a structured ranking prompt; follow-up chat passes conversation history and matched programs as context.

### Module Map

| Path | Purpose |
|------|---------|
| `app/main.py` | FastAPI app entrypoint; mounts `/api/v1` router |
| `app/api/v1/routes_profile.py` | `/match-program`, `/chat`, `/health` endpoints |
| `app/agents/graphs/` | LangGraph graph definitions and state (`MatchState`, `ChatState`) |
| `app/agents/tools/` | LLM call wrappers and Weaviate search |
| `app/services/session_manager.py` | Redis session lifecycle |
| `app/services/redis_client.py` | Low-level Redis get/set/delete |
| `app/schemas/` | Pydantic models: `UserProfile`, `SessionState`, `ChatMessage`, `ChatRequest/Response` |
| `app/components/` | Weaviate collection creation and ingestion helpers |
| `app/pipelines/` | One-shot ETL scripts (scrape → extract → ingest) |
| `app/utils/data_utils/` | `embed_text()` (SentenceTransformer) and `instantiate_weaviate_client()` |
| `app/frontend/frontend.py` | Gradio UI — standalone process, calls FastAPI over HTTP |
| `data/` | Scraped and extracted PR program JSON |
