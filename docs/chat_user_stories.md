# Chat Interaction Backend Implementation - User Stories

**Total Scope**: ~15 stories × 2 SP = 30 story points (~30 hours)  
**Estimated Timeline**: 1–2 weeks (depending on parallelization)

---

## EPIC 1: Infrastructure & Session Foundation (4 stories)

### US-1.1: Local Redis Setup & Docker Configuration
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Set up Redis locally on macOS using Docker, ensuring it's accessible from FastAPI.

**Acceptance Criteria**:
- [✔] Docker Redis container running on `localhost:6379`
- [✔] Container has volume mount for data persistence (optional but recommended)
- [✔] Can connect to Redis using `redis-cli` or Python client
- [✔] Health check confirms connection from FastAPI (e.g., `PING` command works)
- [ ] Document Redis Docker command in project README

**Dependencies**: None  
**Assigned to**: You (setup only)

**Technical Notes**:
```bash
# Example command
docker run -d --name redis-pr-advisor -p 6379:6379 \
  -v redis-data:/data \
  redis:7-alpine redis-server --appendonly yes
```

---

### US-1.2: Install & Configure Redis Python Client
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Add Redis client library to backend, configure connection parameters, and test connectivity.

**Acceptance Criteria**:
- [✔] `redis` or `redis-py` library installed (`pip install redis`)
- [✔] Redis connection config added to backend (e.g., env vars or hardcoded localhost for dev)
- [✔] Simple test script confirms connection to Redis (can PING, SET, GET)
- [✔] Environment variables documented (.env example file updated)
- [✔] No hardcoded credentials; localhost connection ready

**Dependencies**: US-1.1  
**Assigned to**: You

**Technical Notes**:
- Add to `requirements.txt`: `redis==5.0.1` (or latest stable)
- Create `.env.example` with `REDIS_URL=redis://localhost:6379/0`

---

### US-1.3: Create Session Manager Abstraction Layer (Backend)
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Build a reusable session manager class/module that abstracts Redis operations behind a clean API.

**Acceptance Criteria**:
- [✔] Session manager module created (e.g., `app/services/session_manager.py`)
- [✔] Methods implemented:
  - `create_session(user_profile, matched_programs, llm_response) → session_id`
  - `get_session(session_id) → session_dict | None`
  - `save_session(session_id, session_dict) → bool`
  - `delete_session(session_id) → bool`
  - `session_exists(session_id) → bool`
- [✔] All methods handle Redis connection errors gracefully (raise custom exception)
- [✔] TTL set to 12 hours on session creation
- [✔] Unit tests or manual testing confirms basic CRUD operations work

**Dependencies**: US-1.2  
**Assigned to**: You (Backend)

**Technical Notes**:
```python
# Pseudo-structure
class SessionManager:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.ttl = 12 * 3600  # 12 hours
    
    def create_session(self, profile, programs, llm_response):
        session_id = str(uuid4())
        session_data = {
            "user_profile": profile,
            "matched_programs": programs,
            "conversation": [{"role": "assistant", "content": llm_response}],
            "created_at": datetime.utcnow().isoformat(),
        }
        self.redis.setex(f"session:{session_id}", self.ttl, json.dumps(session_data))
        return session_id
    # ... etc
```

---

### US-1.4: Add Error Handling & Logging for Session Operations
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Implement robust error handling, logging, and fallback behavior for session manager.

**Acceptance Criteria**:
- [✔] Custom exception classes defined (e.g., `SessionNotFound`, `SessionExpired`, `RedisConnectionError`)
- [✔] All session manager methods catch and re-raise with meaningful errors
- [✔] Logging configured for session CRUD operations (debug level for create/read, warning for failures)
- [ ] FastAPI can gracefully return 404 or 500 when session lookup fails
- [ ] Test cases (manual or unit) verify error scenarios:
  - Session not found → 404
  - Redis unavailable → 500 with message
  - Malformed session data → 500

**Dependencies**: US-1.3  
**Assigned to**: You (Backend)

---

## EPIC 2: Backend - Update `/api/v1/match-program` Endpoint (2 stories)

### US-2.1: Refactor `/api/v1/match-program` to Create Session
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Update the existing `/api/v1/match-program` endpoint to call `run_pr_agent()`, then create a Redis session with the response.

**Acceptance Criteria**:
- [✔] Endpoint still accepts user profile (same request structure)
- [✔] After calling `run_pr_agent()`, extracts:
  - `llm_response` (markdown)
  - `matched_programs` (list)
- [✔] Calls `session_manager.create_session(profile, matched_programs, llm_response)`
- [✔] Returns response with:
  ```json
  {
    "status": "success",
    "llm_response": "...",
    "matched_programs": [...],
    "session_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
  }
  ```
- [✔] Tested via FastAPI docs or Postman with valid profile

**Dependencies**: US-1.3, existing `/match-program` endpoint  
**Assigned to**: You (Backend)

**Technical Notes**:
- No change to request body format
- Response now includes `session_id`
- Session is stored in Redis immediately

---

### US-2.2: Add Validation & Error Handling to `/api/v1/match-program`
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Add proper error handling, input validation, and user-facing error messages to the match-program endpoint.

**Acceptance Criteria**:
- [✔] UserProfile validation happens before calling `run_pr_agent()`
- [✔] If profile invalid → return 400 with validation error details
- [✔] If `run_pr_agent()` fails → return 500 with error message
- [✔] If session creation fails → return 500 with error message
- [✔] All error responses have consistent format: `{"status": "error", "message": "..."}`
- [✔] Tested with invalid profiles and confirm 400 responses
- [✔] Tested with backend failure scenarios

**Dependencies**: US-2.1  
**Assigned to**: You (Backend)

---

## EPIC 3: Backend - Implement `/api/v1/chat` Endpoint (4 stories)

### US-3.1: Create Chat Request/Response Pydantic Models
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Define Pydantic models for the new chat request/response format.

**Acceptance Criteria**:
- [ ] `ChatRequest` model defined:
  ```python
  class ChatRequest(BaseModel):
      session_id: str
      user_message: str
  ```
- [ ] `ChatResponse` model defined:
  ```python
  class ChatResponse(BaseModel):
      status: str  # "success" or "error"
      assistant_response: str  # markdown
      turn_count: int
      session_active: bool
  ```
- [ ] Validation rules applied (e.g., `session_id` non-empty, `user_message` non-empty)
- [ ] Models added to `app/schemas/chat_schemas.py` (or similar)

**Dependencies**: None (independent)  
**Assigned to**: You (Backend)

---

### US-3.2: Implement Conversation Truncation Logic
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Create utility function to truncate conversation history to keep recent context while managing token size.

**Acceptance Criteria**:
- [ ] Function `truncate_conversation(conversation: List[Dict], max_turns: int) → List[Dict]` created
- [ ] Logic:
  - If conversation <= max_turns: return as-is
  - If > max_turns: keep first message (initial recommendation) + last N messages
  - Example: 12 messages → keep msg[0] (initial) + msg[5:] (last 7) = 8 total
- [ ] Unit tests confirm behavior:
  - Input: 15 messages, max=10 → output: ~11 messages (1 initial + last 10)
  - Input: 5 messages, max=10 → output: 5 messages (no change)
- [ ] Function handles empty conversation gracefully

**Dependencies**: None  
**Assigned to**: You (Backend)

**Technical Notes**:
```python
def truncate_conversation(conversation, max_turns=10):
    if len(conversation) <= max_turns:
        return conversation
    # Keep first (initial rec) + last N
    return [conversation[0]] + conversation[-(max_turns-1):]
```

---

### US-3.3: Create LLM Prompt Assembly Function
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Build the context assembly logic that formats profile, programs, and conversation history into a structured prompt for GPT-4o-mini.

**Acceptance Criteria**:
- [ ] Function `assemble_chat_prompt(user_profile, matched_programs, conversation) → str` created
- [ ] Prompt structure:
  ```
  === USER PROFILE ===
  [formatted profile details]
  
  === MATCHED PROGRAMS ===
  [formatted programs list]
  
  === CONVERSATION HISTORY ===
  [formatted recent messages]
  ```
- [ ] Handles markdown escaping and JSON serialization
- [ ] Returns a single string suitable for LLM `user` message
- [ ] Unit tests confirm output is well-formed and includes all parts
- [ ] Example test: pass sample data, verify output contains all sections

**Dependencies**: None  
**Assigned to**: You (Backend)

---

### US-3.4: Implement Chat Endpoint Logic & LLM Integration
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Wire together the `/api/v1/chat` endpoint: retrieve session, truncate conversation, call LLM, save updated session.

**Acceptance Criteria**:
- [ ] `POST /api/v1/chat` endpoint created
- [ ] Request parsing: extract `session_id` + `user_message`
- [ ] Session retrieval: call `session_manager.get_session(session_id)`
  - If not found → return 404 with "Session expired" message
- [ ] Append user message to conversation
- [ ] Truncate conversation (if > 10 turns)
- [ ] Call `assemble_chat_prompt()` to build context
- [ ] Call GPT-4o-mini with system prompt + assembled context
- [ ] Append assistant response to conversation
- [ ] Save updated session: `session_manager.save_session(session_id, updated_session)`
- [ ] Return response:
  ```json
  {
    "status": "success",
    "assistant_response": "...",
    "turn_count": 5,
    "session_active": true
  }
  ```
- [ ] Tested via Postman with valid session_id and user_message

**Dependencies**: US-1.3, US-1.4, US-3.1, US-3.2, US-3.3  
**Assigned to**: You (Backend)

**Technical Notes**:
- System prompt: "You are a Canada PR advisor. Refer to user as 'you'. Use only provided data. Answer in markdown."
- Error handling for LLM timeouts, invalid responses

---

## EPIC 4: Backend - Error Handling & Edge Cases (2 stories)

### US-4.1: Add Comprehensive Error Handling to `/api/v1/chat`
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Add robust error handling for all failure scenarios in the chat endpoint.

**Acceptance Criteria**:
- [ ] Invalid `session_id` format → 400 with "Invalid session ID"
- [ ] Session not found/expired → 404 with "Session expired. Start a new conversation."
- [ ] Empty/invalid `user_message` → 400 with "Message cannot be empty"
- [ ] LLM timeout (>30s) → 500 with "Response taking longer than expected. Please try again."
- [ ] LLM API error (quota, auth, etc.) → 500 with generic message (don't expose API keys)
- [ ] Redis write failure → 500 with "Failed to save conversation"
- [ ] All errors logged with debug info (but not exposed to user)
- [ ] Manual tests confirm error responses are clear and helpful

**Dependencies**: US-3.4  
**Assigned to**: You (Backend)

---

### US-4.2: Implement Session Expiry & Cleanup Mechanism
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Ensure sessions expire after 12 hours and handle cleanup gracefully.

**Acceptance Criteria**:
- [ ] Redis TTL set to 12 hours when session created (US-1.3 already does this)
- [ ] When expired session accessed → return 404 with clear message
- [ ] Optional: implement manual cleanup endpoint (for testing/admin) that deletes all expired sessions
  - `/api/admin/cleanup-sessions` (DELETE) → returns count of deleted sessions
- [ ] Test scenario: create session, simulate 12+ hour wait (or manually expire), confirm 404 on next access
- [ ] Documented behavior in API docs

**Dependencies**: US-1.3, US-3.4  
**Assigned to**: You (Backend)

---

## EPIC 5: Frontend - Session ID Management (3 stories)

### US-5.1: Modify Frontend to Extract & Store Session ID
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Update the Gradio frontend to capture `session_id` from `/match-program` response and store in Gradio state.

**Acceptance Criteria**:
- [ ] `call_search_api()` function now also returns `session_id`
- [ ] Response parsing extracts `session_id` from response JSON
- [ ] Gradio state updated to include `session_id` field
- [ ] Initial state structure:
  ```python
  {
      "session_id": None,
      "user_profile": None,
      "matched_programs": [],
      "chat_history": [],
  }
  ```
- [ ] After successful search, `session_id` populated in state
- [ ] State persists across chat messages
- [ ] Manual test: click "Find Programs", verify session_id stored (can print to console for verification)

**Dependencies**: Existing frontend code  
**Assigned to**: You (Frontend)

---

### US-5.2: Update Chat Submit Handler to Use Session ID
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Modify `call_chat_api()` and `on_chat_submit()` to pass `session_id` instead of `user_profile` + `matched_programs`.

**Acceptance Criteria**:
- [ ] `call_chat_api()` signature changes:
  ```python
  def call_chat_api(user_message: str, session_id: str) -> Tuple[str, str]:
  ```
- [ ] Request payload now only sends:
  ```json
  {
    "session_id": "...",
    "user_message": "..."
  }
  ```
- [ ] `on_chat_submit()` handler updated to extract `session_id` from Gradio state
- [ ] Tested via UI: type message, click send, confirm request sent to backend with correct session_id
- [ ] Can verify in browser DevTools Network tab or Postman

**Dependencies**: US-5.1  
**Assigned to**: You (Frontend)

---

### US-5.3: Add Session Expiry Feedback to Frontend
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Handle 404 responses from `/chat` endpoint when session expires, and show user-friendly message.

**Acceptance Criteria**:
- [ ] When chat response is 404 (session expired):
  ```python
  if response.status_code == 404:
      error_msg = "Your session has expired. Please start a new conversation."
  ```
- [ ] Display error message in `chat_error_md` component
- [ ] Disable send button until user clicks "Back to Edit Profile"
- [ ] Optionally clear chat history when session expires
- [ ] Manual test: manually expire Redis key, try sending message, confirm error message appears

**Dependencies**: US-5.2  
**Assigned to**: You (Frontend)

---

## EPIC 6: Integration & Testing (2 stories)

### US-6.1: End-to-End Integration Testing (Manual)
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Perform full integration testing of the complete flow: form → search → chat → chat → chat.

**Test Scenarios**:
- [ ] **Scenario 1: Happy Path**
  - Fill form with valid profile
  - Click "Find Programs" → initial response appears with session_id
  - Type chat question → response appears
  - Type another question → response appears
  - Verify turn count increases

- [ ] **Scenario 2: Session Expiry**
  - Complete Scenario 1
  - Manually delete session key from Redis (using `redis-cli`)
  - Try sending another message → "Session expired" error

- [ ] **Scenario 3: Page Refresh**
  - Complete Scenario 1 (2–3 turns)
  - Refresh browser
  - Gradio state is lost (Gradio default behavior)
  - Chat clears (expected, since session_id lost)
  - User can start fresh

- [ ] **Scenario 4: Invalid Input**
  - Send empty message → error/validation
  - Invalid session_id in direct API call → 404

**Acceptance Criteria**:
- [ ] All scenarios pass
- [ ] No backend errors in logs
- [ ] Responses are timely (<5s for chat, ~15s for initial match-program with LLM)
- [ ] Chat history accumulates correctly (no duplicates, correct turn count)

**Dependencies**: US-3.4, US-5.3  
**Assigned to**: You (Full Stack)

---

### US-6.2: Documentation & Deployment Readiness
**Story Points**: 2  
**Effort**: ~1 hour  
**Description**:
Document the new chat flow, API changes, and provide deployment checklist.

**Acceptance Criteria**:
- [ ] **API Documentation Updated**:
  - `POST /api/v1/match-program` now returns `session_id`
  - `POST /api/v1/chat` request/response format documented
  - Error codes (400, 404, 500) documented with examples

- [ ] **Architecture Documentation**:
  - High-level flow diagram (form → search → session creation → chat loop)
  - Session data structure in Redis documented
  - Context assembly logic explained

- [ ] **Deployment Checklist**:
  - [ ] Redis instance running
  - [ ] Environment variables set (REDIS_URL, OPENAI_API_KEY)
  - [ ] Backend started (`uvicorn main:app`)
  - [ ] Frontend started (`python frontend.py`)
  - [ ] `/health` endpoint returns `{"status": "ok"}`

- [ ] **Known Limitations & Future Work**:
  - Sessions expire after 12 hours (users must restart)
  - No persistent chat history across sessions
  - No conversation summarization yet (truncation only)
  - Future: localStorage for session_id persistence, summarization for very long chats

- [ ] README updated with Redis setup instructions

**Dependencies**: All previous stories  
**Assigned to**: You (Documentation)

---

## Summary Table

| Epic | US ID | Title | SP | Depends On |
|------|-------|-------|----|----|
| **1** | 1.1 | Redis Docker Setup | 2 | — |
| | 1.2 | Redis Python Client | 2 | 1.1 |
| | 1.3 | Session Manager Abstraction | 2 | 1.2 |
| | 1.4 | Error Handling & Logging | 2 | 1.3 |
| **2** | 2.1 | Update /match-program Endpoint | 2 | 1.3 |
| | 2.2 | Validation & Error Handling | 2 | 2.1 |
| **3** | 3.1 | Chat Request/Response Models | 2 | — |
| | 3.2 | Conversation Truncation Logic | 2 | — |
| | 3.3 | LLM Prompt Assembly | 2 | — |
| | 3.4 | Chat Endpoint Logic | 2 | 1.3, 1.4, 3.1, 3.2, 3.3 |
| **4** | 4.1 | Chat Error Handling | 2 | 3.4 |
| | 4.2 | Session Expiry & Cleanup | 2 | 1.3, 3.4 |
| **5** | 5.1 | Extract & Store Session ID (FE) | 2 | — |
| | 5.2 | Chat Handler with Session ID (FE) | 2 | 5.1 |
| | 5.3 | Session Expiry Feedback (FE) | 2 | 5.2 |
| **6** | 6.1 | End-to-End Integration Testing | 2 | 3.4, 5.3 |
| | 6.2 | Documentation & Deployment | 2 | All |

**Total**: 15 stories × 2 SP = **30 story points** (~30 hours)

---

## Recommended Execution Order

### Phase 1 (Infrastructure) — ~4 hours
1. US-1.1 → US-1.2 → US-1.3 → US-1.4

### Phase 2 (Backend - Match Program) — ~4 hours
5. US-2.1 → US-2.2

### Phase 3 (Backend - Chat) — ~8 hours
6. US-3.1 → US-3.2 → US-3.3 → US-3.4 → US-4.1 → US-4.2

### Phase 4 (Frontend) — ~6 hours
12. US-5.1 → US-5.2 → US-5.3

### Phase 5 (Integration & Docs) — ~4 hours
15. US-6.1 → US-6.2

**Parallelizable**: US-3.1, US-3.2, US-3.3 can be done in parallel while waiting for backend foundation.

---

## Notes for You

- Each story is scoped to **~1 hour** of focused work.
- Dependencies show logical order; some can be done in parallel.
- Testing is embedded in each story (manual via Postman/FastAPI docs).
- Stories are written for **easy handoff** but assuming you're the implementer.
- If a story takes >1.5 hours, it should be split into two smaller stories.
- Adjust SP if your experience differs (this is ~1 hour per 2 SP).

