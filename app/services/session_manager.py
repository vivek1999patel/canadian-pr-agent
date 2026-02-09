import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4
from app.schemas.session_state import SessionState, ChatMessage
from app.services.redis_client import get_session_data, set_session_data, delete_session_data

# Config
SESSION_TTL_SECONDS = 12 * 3600 # 12 Hours
MAX_TURNS = 10  # Max messages ( including initial assistant message )

# Exceptions
class SessionError(Exception):
    """Base class for session-related errors."""

class SessionNotFound(SessionError):
    """Raised when a session_id does not exist or is expired"""

class InvalidSessionData(SessionError):
    """Raised when session data in Redis is malformed."""

# Session Manager
class SessionManager:
    """
    High-level API for managing chat sessions.

    Responsibilities:
    - Create new session (on /match-program)
    - Load existing session (on /chat)
    - Append messages, enforce turn limit, update timestamps
    - Persist to Redis via redis_client helpers
    """

    def __init__(self, ttl_seconds: int = SESSION_TTL_SECONDS, max_turns: int = MAX_TURNS):
        self.ttl_seconds = ttl_seconds
        self.max_turns = max_turns

    # Public API
    def create_session(
            self, 
            user_profile: Dict[str, Any],
            matched_programs: List[Dict[str, Any]],
            initial_llm_response: str,
    ) -> SessionState:
        """
        Create a new session with:
        - profile
        - matched programs
        - initial assistant message as first conversation turn
        """
        session_id = str(uuid4())
        now = datetime.now(timezone.utc)

        state = SessionState(
            session_id=session_id,
            user_profile=user_profile,
            matched_programs=matched_programs,
            conversation=[ChatMessage(role="assistant", content=initial_llm_response)],
            created_at=now,
            last_accessed=now,
        )

        self._save_state(state)
        return state
    
    def get_session(self, session_id: str) -> SessionState:
        """
        Load session from Redis, or raise SessionNotFound.
        """
        raw = get_session_data(session_id)
        if raw is None:
            raise SessionNotFound(f"Session {session_id} not found or expired")
        
        # Ensure session_id is present in stored data
        if "session_id" not in raw:
            raw["session_id"] = session_id

        try:
            state = SessionState.model_validate(raw)
        except Exception as e:
            raise InvalidSessionData(f"Malformed session data: {e}") from e
        
        state.last_accessed = datetime.now(timezone.utc)
        return state
    
    def append_user_message(self, state: SessionState, content: str) -> SessionState:
        """
        Add a user message to the conversation (in-memory only).
        """
        state.conversation.append(ChatMessage(role="user", content=content))
        state.last_accessed = datetime.now(timezone.utc)
        self._truncate_if_needed(state)
        return state
    
    def append_assistant_message(self, state: SessionState, content: str) -> SessionState:
        """
        Add an assistant message to the conversation and persist state.
        """
        state.conversation.append(ChatMessage(role="assistant", content=content))
        self._truncate_if_needed(state)
        state.last_accessed = datetime.now(timezone.utc)
        self._save_state(state)
        return state
    
    def delete_session(self, session_id: str) -> None:
        """
        Delete session from Redis (idempotent).
        """
        delete_session_data(session_id)
    
    # Internal Helper Functions
    def _truncate_if_needed(self, state: SessionState) -> None:
        """
        Enforce max_turns on conversation length.

        Policy:
        - If len(conversation) <= max_turns: no-op
        - If > max_turns: keep first message (initial recommendation)
          + last (max_turns - 1) messages.
        """
        conv = state.conversation
        if len(conv) <= self.max_turns:
            return
        
        # Keep first + last message
        keep_tail = self.max_turns - 1
        state.conversation = [conv[0]] + conv[-keep_tail:]
 
    def _save_state(self, state: SessionState) -> None:
        """
        Serialize and save session to Redis with TTL.
        """
        data = state.model_dump()
        set_session_data(state.session_id, data, ttl_seconds=self.ttl_seconds)