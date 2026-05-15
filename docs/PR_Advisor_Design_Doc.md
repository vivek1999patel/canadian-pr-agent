# Canada PR Advisor MVP – Design Document

## 1. Idea Statement

### Problem
Canadian permanent residents (PRs) and prospective immigrants often face significant challenges when navigating immigration programs. They struggle to:
- Understand which PR programs they qualify for based on their profile
- Know the specific eligibility requirements and supporting documents for each program
- Get clarity on gaps in their application and next steps
- Access accurate, up-to-date information without consulting expensive immigration consultants

### Solution
Build an **AI-powered PR Advisor chatbot** that:
- Matches users to the most suitable PR programs based on their profile (education, work experience, language proficiency, location preferences, etc.)
- Provides instant, accurate information about eligibility, required documents, and application processes
- Engages in multi-turn conversations to clarify gaps, explain requirements, and suggest next steps
- Learns and improves through iterative development

### MVP Scope (2 weeks)
- Single-user, local/cloud-hosted app
- Two core flows: program matching + interactive chat
- Focus on accuracy and responsiveness over advanced features
- Built on proven AI/ML stack (LangGraph, Weaviate, GPT-4o mini)

### Target Users
- PR applicants exploring suitable programs
- Individuals refining their PR strategy
- Tech portfolio builders (demonstrating RAG + agentic AI)

---

## 2. How to Build the App?

### High-Level Workflow

```
User Profile Input
    ↓
[Matching Flow]
    ├─ Extract profile text → Weaviate query
    ├─ Retrieve top 3–5 matching programs
    └─ Return programs with explanation
    ↓
[Chat Flow - Interactive]
    ├─ User sends question (gaps, docs, process, etc.)
    ├─ Retrieve relevant program context from Weaviate
    ├─ Include chat history + profile in prompt
    ├─ Call GPT-4o mini with RAG context
    └─ Return grounded answer
    ↓
Repeat chat until user leaves
```

### Development Sequence (Recommended)

1. **Week 1:**
   - Set up repo structure (FastAPI + LangGraph skeleton)
   - Build data layer: extract PR programs via Claude → `pr_programs.json`
   - Set up Weaviate (local or cloud) + ingest JSON
   - Implement matching LangGraph graph
   - Basic FastAPI endpoints for matching

2. **Week 2:**
   - Build chat LangGraph graph with RAG retrieval
   - Integrate GPT-4o mini for answer generation
   - Create Gradio UI (profile form + chat interface)
   - Test end-to-end flow
   - Deploy to cloud (Railway / Render / similar)

### Key Principles

- **Separation of concerns:** Data, model, orchestration, and UI are modular.
- **API-first backend:** All logic exposed via REST endpoints for easy frontend swapping later.
- **Graceful degradation:** Start minimal; add features incrementally.
- **Documentation:** Keep README, architecture diagram, and comments clear for future reference.

---

## 3. Core Layers – Locked Details

### Layer 1: Data Layer

**Goal:** Reliable PR program knowledge optimized for MVP freshness and speed.

**Components:**

- **Source of Truth:** `data/pr_programs.json`
  - Extracted from Claude API, IRCC, and trusted sources
  - Manually spot-checked for accuracy
  - Committed to git for version control
  - Updated ~monthly or as programs change

- **PR Program JSON Structure (per program):**
```json
{
  "id": "cec-2025",
  "name": "Canadian Experience Class",
  "category": "federal",
  "province": null,
  "is_active": true,
  "last_updated": "2025-01-15",
  "link": "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/eligibility/canadian-experience-class.html",
  "description": "Pathway for skilled workers with Canadian work experience",
  "eligibility_text": "1-3 years of skilled work experience in Canada, minimum CLB 7, must meet NOC criteria...",
  "documents_text": "Valid passport, language test results, work reference letters, education credentials (if applicable)...",
  "process_text": "Create Express Entry profile → Get ITA (if selected in draw) → Complete medical exam and security check → Get permanent resident status...",
  "min_clb": 7,
  "min_exp_years": 1,
  "requires_job_offer": false
}
```

- **Vector Database:** Weaviate
  - **Class:** `PRProgram` with properties: name, description, eligibilityText, documentsText, processText, province, isActive, link, minClb, minExpYears, requiresJobOffer
  - **Embeddings:** Weaviate's default embedding model or external provider
  - **Indexing:** Simple for MVP (<100 programs); use flat or dynamic index
  - **Import:** Script to load `pr_programs.json` into Weaviate on startup or manual import

- **Chat History:**
  - Stored **in memory per session** (Python dict or list)
  - Not persisted to DB for MVP
  - Passed to LLM as context each turn
  - Format: list of `{"role": "user"|"assistant", "content": "..."}`

- **Update Story (MVP):**
  - Manual: Run Claude extraction script → validate JSON → run import script → test
  - Later: Scheduled job or webhook-triggered updates

**Validation Checklist:**
- [ ] All programs have required keys (id, name, description, eligibility_text, documents_text, link, is_active)
- [ ] Weaviate has same count of objects as JSON programs
- [ ] Sample queries work (test with real user profile)

---

### Layer 2: Model Layer

**Goal:** Low-cost, capable LLM for grounded reasoning with PR program context.

**Primary Model:** GPT-4o mini (OpenAI API)

**Why This Model:**
- **Pricing:** ~$0.15 per 1M input tokens, ~$0.60 per 1M output tokens → ~$0.01–0.03 per typical user session
- **Quality:** Strong instruction following and reasoning when grounded with Weaviate context
- **Context window:** 128K tokens → ample room for profile summary + retrieved program data + chat history
- **Availability:** Stable, widely used, well-documented

**Usage Patterns:**

1. **Matching Explanation**
   - Input: User profile + retrieved program data from Weaviate
   - Prompt: "Given the user's profile, explain in 1–2 sentences why they match this program"
   - Output: Natural-language reason for each of top 3–5 programs

2. **Chat Answer Generation**
   - Input: System prompt + profile summary + recent chat history + retrieved Weaviate chunks + latest user question
   - Prompt: "You are a Canadian PR advisor. Use only the provided program information and user profile to answer..."
   - Output: Grounded answer about gaps, documents, eligibility, next steps, etc.

**Environment Setup:**
```bash
export OPENAI_API_KEY=sk-...
```

**Cost Estimation (MVP):**
- Typical session: ~5 chat turns × ~4K tokens each = ~20K tokens total
- Cost: ~$0.02 per session
- For 100 test users: ~$2

**Future Model Considerations:**
- Can swap to Claude 3.5 Haiku ($0.25 / 1M input, $1.25 / 1M output) with minimal code changes
- If local inference needed: Ollama with Llama 2 or Mistral 7B (trade latency + quality for zero API cost)

---

### Layer 3: Orchestration / Agent Layer

**Goal:** Deterministic, reproducible workflows for matching and chat using state graphs.

**Framework:** LangGraph (Python)

**Architecture:**

No multi-agent or planner for MVP. Two simple graphs:

#### 3A. Matching Graph

**Purpose:** Input user profile → return top 3–5 matching PR programs with brief reasons.

**State:**
```python
{
  "profile": str,  # User profile text (e.g., "Age 28, CLB 8, 5 years IT experience in Canada, wants Ontario...")
  "matched_programs": List[Dict]  # Output: top programs with reasons
}
```

**Nodes:**

1. **`build_query_from_profile` (Python function)**
   - Convert profile into a semantic query string and optional filters
   - Example: "Canadian experience, IT skills, Ontario, CLB 8" → Weaviate query

2. **`search_weaviate_for_programs` (Tool / External)**
   - Query Weaviate with `nearText` or `nearVector`
   - Apply filters if needed (is_active=true, province=Ontario, etc.)
   - Retrieve top 3–5 programs with scores

**Edges:**
```
START → build_query_from_profile → search_weaviate_for_programs → END
```

**Output:** List of matched programs, ready to display or send to chat graph.

#### 3B. Chat Graph

**Purpose:** Interactive, multi-turn conversation about PR programs, grounded in user profile and Weaviate data.

**State:**
```python
{
  "profile": str,  # User profile (stays constant across turns)
  "matched_programs": List[Dict],  # Programs from matching flow
  "messages": List[Dict],  # Chat history: [{"role": "user", "content": "..."}, ...]
  "latest_response": str  # Output: LLM's answer for this turn
}
```

**Nodes:**

1. **`analyze_message` (Optional LLM or heuristic)**
   - Detect user intent: "asking about gaps", "requesting documents", "general info", etc.
   - Helps with conditional edge routing (future enhancement, not required for MVP)

2. **`retrieve_context` (Tool / Weaviate query)**
   - Query Weaviate to get relevant program chunks
   - Use latest user message + profile context to determine what to retrieve
   - Return top 3–5 relevant text chunks (eligibility, documents, etc.)

3. **`answer_with_llm` (GPT-4o mini call)**
   - Build prompt with:
     - System role: "You are a Canadian PR advisor..."
     - Profile summary: "User is age 28, CLB 8, 5 years IT experience..."
     - Retrieved context: Relevant program details from Weaviate
     - Chat history: Last 5–10 messages for context
     - Latest question: Current user message
   - Call GPT-4o mini API
   - Return response

**Edges:**
```
START → analyze_message → retrieve_context → answer_with_llm → END
```

**Repetition:** For each new user message, run the graph again (state updates with new message and response).

**Key Implementation Details:**
- State persistence per session (in memory or session store)
- Graceful error handling (Weaviate down, API rate limit, etc.)
- Logging for debugging

---

### Layer 4: Frontend / UI Layer

**Goal:** Ship an MVP UI quickly; enable easy migration to polished frontend later.

**MVP Frontend:** Gradio

**Why Gradio for MVP:**
- Extremely fast to prototype (profile form + chat UI in ~50–100 lines)
- Built-in streaming, chat history rendering, markdown support
- Python-native (no JavaScript required)
- Easy to integrate with FastAPI

**Gradio Components:**

1. **Profile Form Page**
   - Inputs: age, education level, CLB score, years of work experience, NOC code, desired province, etc.
   - Button: "Find Matching Programs"
   - Output: List of 3–5 matched programs in cards/table format
   - Link: "Chat with PR Advisor" button to go to chat page

2. **Chat Interface Page**
   - Display: Initial summary (profile + matched programs overview)
   - Chat history: Messages from user and assistant
   - Input box: Textbox for user questions
   - Streaming: Show assistant typing indicator while response is generated
   - Markdown rendering: For formatted answers with bullets, links, etc.

**Backend Integration:** FastAPI

- **Endpoints:**
```
POST /match-programs
  Input: { age, education, clb, exp_years, noc, province, ... }
  Output: { matched_programs: [{ name, reason, link }, ...] }

POST /chat/init
  Input: { profile_summary }
  Output: { session_id, initial_message }

POST /chat
  Input: { session_id, user_message }
  Output: { assistant_response, session_id }
```

- **Gradio calls these endpoints** (not LangGraph directly)

**Mounting Gradio on FastAPI:**
```python
from fastapi import FastAPI
from gradio_client import Client
from gradio.mount import mount_gradio_app

app = FastAPI()
demo = gr.Interface(...)  # or gr.Blocks(...)
mount_gradio_app(app, demo, path="/app")

# FastAPI routes also available at /match-programs, /chat, etc.
```

**Result:** User visits `http://localhost:8000/app` for Gradio UI, or calls endpoints directly at `http://localhost:8000/match-programs`, etc.

**Future Evolution:**
- Replace Gradio with **Next.js + React** frontend (calls same FastAPI endpoints)
- Deploy frontend on Vercel, backend on Railway / Render
- Enables portfolio-quality UX without rewriting backend

**User Experience Flow:**
1. User fills profile form → clicks "Find Programs"
2. Frontend calls `/match-programs` → shows top 3–5 matched programs
3. User clicks "Chat" → transitions to chat page
4. Gradio shows initial summary
5. User types question → frontend calls `/chat` → shows streaming response
6. Repeat chat until user closes app

---

### Layer 5: Deployment Layer (Conceptual for now, detailed later)

**Goal:** Run the app locally or on cloud with minimal setup.

**Components to Deploy:**
- FastAPI app (with LangGraph, Gradio, Weaviate client)
- Weaviate instance (embedded or containerized)
- Environment variables (OPENAI_API_KEY, etc.)

**Local Development:**
```bash
pip install -r requirements.txt
export OPENAI_API_KEY=sk-...
python main.py
# Visit http://localhost:8000/app
```

**Cloud Deployment (Later):**
- Docker image with FastAPI + LangGraph + Gradio
- Push to Railway / Render / Fly.io
- Weaviate as embedded service or external cloud instance

**Things to Keep in Mind While Developing:**
- Store secrets in `.env`, never commit to git
- Use environment variables for API keys and configuration
- Design Weaviate client initialization to happen once at startup (not per request)
- Add basic logging for debugging
- Keep `requirements.txt` minimal for faster builds

---

## 4. Architectural Diagram

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     FRONTEND LAYER (Gradio)                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Profile Form UI  │  Chat Interface  │  Results Display  │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬─────────────────────────────────────┘
                             │ Profile & Chat Requests
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│               API / ORCHESTRATION LAYER (FastAPI)               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  /match-programs endpoint  │  /chat endpoints            │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │   Matching Graph (LangGraph)   │   Chat Graph (LangGraph) │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────┬───────────────────────────────────┬──────────────────┘
           │ RAG Retrieval                     │ LLM Query
           ↓                                   ↓
┌─────────────────────────────────────────────────────────────────┐
│            MODEL & VECTOR DB LAYER                              │
│  ┌──────────────────────────┐      ┌──────────────────────────┐ │
│  │  Weaviate Vector DB      │      │  GPT-4o mini (OpenAI)    │ │
│  │  ├─ PRProgram Collection │      │  ├─ Profile Matching     │ │
│  │  ├─ Embeddings           │      │  ├─ Chat Answering       │ │
│  │  └─ Semantic Search      │      │  └─ Context Grounding    │ │
│  └──────────────────────────┘      └──────────────────────────┘ │
└────────────────────────┬────────────────────────────────────────┘
                         │ Retrieve Vectors & Program Data
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│                    DATA SOURCE LAYER                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  data/pr_programs.json (Git-controlled)                  │   │
│  │  ├─ CEC, FSWP, OINP, BC PNP Tech, ...                    │   │
│  │  ├─ Eligibility, Documents, Process Info                 │   │
│  │  └─ Updated ~monthly                                     │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

**Data Flow Examples:**

**Flow 1: Profile Matching**
```
User → Gradio Profile Form
  → POST /match-programs
  → Matching Graph (build_query_from_profile)
  → Weaviate nearText Query
  → Retrieve top 3–5 PRPrograms
  → Gradio displays matched programs with explanations
```

**Flow 2: Interactive Chat**
```
User → Gradio Chat Input
  → POST /chat
  → Chat Graph (analyze_message)
  → Retrieve_context (query Weaviate for relevant chunks)
  → answer_with_llm (call GPT-4o mini with context + history)
  → Gradio displays response with streaming indicator
  → Chat history updated in memory for next turn
```

---

## 5. Development Checklist

### Pre-Implementation
- [ ] Confirm all layers locked (this document)
- [ ] Set up git repo with initial folder structure
- [ ] Create virtual environment and `requirements.txt` skeleton
- [ ] Review architectural diagram for clarity

### Week 1
- [ ] Extract PR program data via Claude → `pr_programs.json` (manually validate)
- [ ] Set up FastAPI skeleton with environment variable handling
- [ ] Set up Weaviate (local or cloud) and ingest `pr_programs.json`
- [ ] Build matching LangGraph graph
- [ ] Create `/match-programs` FastAPI endpoint
- [ ] Test matching with sample profiles

### Week 2
- [ ] Build chat LangGraph graph with Weaviate retrieval
- [ ] Integrate GPT-4o mini for answer generation
- [ ] Create `/chat` and `/chat/init` FastAPI endpoints
- [ ] Build Gradio UI (profile form + chat interface)
- [ ] Mount Gradio on FastAPI
- [ ] End-to-end testing (profile → match → chat)
- [ ] Deploy to cloud
- [ ] Documentation (README, comments, architecture diagram)

### Quality Gates
- [ ] Matching returns top 3–5 programs consistently
- [ ] Chat answers are grounded (cite from retrieved context)
- [ ] No API key or secrets in code
- [ ] Graceful error handling for API failures
- [ ] Response latency <5s per chat turn (acceptable for MVP)

---

## 6. Success Metrics (MVP)

- **Matching Accuracy:** Top 3–5 programs match user profile > 80% of the time (manual review)
- **Chat Grounding:** Responses cite retrieved PR program info (no hallucinations)
- **Latency:** Profile matching: <2s; Chat response: <5s
- **Uptime:** App deployable and runnable end-to-end without manual intervention
- **Code Quality:** Modular, documented, easy to refactor for Next.js frontend later

---

## 7. Known Constraints & Assumptions

### Constraints
- **Data freshness:** PR programs updated ~monthly (not real-time)
- **Single user:** No multi-user profile persistence for MVP
- **Chat history:** Not persisted; lost on session end
- **Legal disclaimer:** App is educational; not a substitute for professional immigration advice

### Assumptions
- User has a basic understanding of their profile (CLB score, work experience, etc.)
- PR program eligibility rules are stable during MVP development
- GPT-4o mini provides sufficient accuracy for PR advisor task
- Weaviate embedding model is adequate for semantic matching

---

## 8. Future Enhancements (Post-MVP)

1. **Data automation:** Scheduled scraper for live program updates
2. **User profiles:** Persistent storage (Postgres) + multi-user support
3. **Advanced chat:** Multi-turn refinement, follow-up clarifications
4. **Portfolio app:** Replace Gradio with Next.js for polished UX
5. **Analytics:** Track which programs users inquire about, feedback mechanism
6. **Evaluation agent:** Add secondary agent to double-check answers for accuracy
7. **Multi-language support:** French language queries and responses
8. **Integration:** Embed as chatbot widget on external websites

---

## References

[1] Weaviate Documentation - Best Practices. https://docs.weaviate.io/weaviate/best-practices

[2] OpenAI GPT-4o Mini Pricing. https://openai.com/pricing/

[3] LangGraph Documentation. https://langchain-ai.github.io/langgraph/

[4] FastAPI Official Documentation. https://fastapi.tiangolo.com/

[5] Gradio Documentation. https://www.gradio.app/docs/

[6] Canada Immigration, Refugees and Citizenship (IRCC) Official Website. https://www.canada.ca/en/immigration-refugees-citizenship.html

---

**Document Version:** 1.0  
**Last Updated:** January 17, 2026  
**Status:** MVP Design Locked  
**Owner:** [Your Name]
