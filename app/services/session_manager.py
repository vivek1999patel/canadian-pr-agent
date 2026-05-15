import json
from app.core.logging import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4
from app.schemas.session_state import SessionState, ChatMessage
from app.services.redis_client import (
    get_session_data,
    set_session_data,
    delete_session_data,
)

logger = logging.getLogger(__name__)

# Config
SESSION_TTL_SECONDS = 12 * 3600  # 12 Hours
MAX_TURNS = 10  # Max messages ( including initial assistant message )


# Exceptions
class SessionError(Exception):
    """Base class for session-related errors."""


class SessionNotFound(SessionError):
    """Raised when a session_id does not exist or is expired"""


class InvalidSessionData(SessionError):
    """Raised when session data in Redis is malformed."""


class RedisSessionStoreError(SessionError):
    """Raised when Redis operations fail for session storage."""


# Session Manager
class SessionManager:
    """
    Centralized session management for PR chat conversations.

    MANAGES:
    - Session lifecycle (create/load/append/delete)
    - Conversation truncation (max 10 turns)
    - Redis TTL enforcement (12hr)
    - Defensive data validation

    USAGE:
        manager = SessionManager()
        state = manager.create_session(profile, programs, initial_response)
        state = manager.append_user_message(state, "What's CRS?")
        state = manager.append_assistant_message(state, llm_answer)
    """

    def __init__(
        self, ttl_seconds: int = SESSION_TTL_SECONDS, max_turns: int = MAX_TURNS
    ):
        """Initialize with configurable TTL and conversation limits."""
        self.ttl_seconds = ttl_seconds
        self.max_turns = max_turns
        logger.debug(f"SessionManager init: TTL={ttl_seconds}s, max_turns={max_turns}")

    # Public API
    def create_session(
        self,
        user_profile: Dict[str, Any],
        matched_programs: List[Dict[str, Any]],
        initial_llm_response: str,
    ) -> SessionState:
        """Create new session with initial assistant message."""
        logger.info("Creating new chat session")

        if not initial_llm_response or not initial_llm_response.strip():
            raise SessionError("Initial LLM response cannot be empty")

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

        try:
            self._save_state(state)
            logger.info(f"Session created: {session_id}")
        except Exception as e:
            logger.error(f"Failed to save new session {session_id}: {e}")
            raise RedisSessionStoreError(f"Failed to create session: {e}") from e

        return state

    def get_session(self, session_id: str) -> SessionState:
        """Load session from Redis or raise SessionNotFound."""
        logger.debug(f"Loading session: {session_id}")

        if not session_id or not session_id.strip():
            raise SessionError("Session_id cannot be empty.")

        try:
            raw = get_session_data(session_id)
        except Exception as e:
            logger.error(f"Redis error while loading session {session_id}: {e}")
            raise RedisSessionStoreError(f"Error loading session {session_id}") from e

        if raw is None:
            logger.warning(f"Session expired/missing: {session_id}")
            raise SessionNotFound(f"Session {session_id} not found or expired")

        # Ensure session_id is present in stored data
        if "session_id" not in raw:
            raw["session_id"] = session_id

        try:
            state = SessionState.model_validate(raw)
        except Exception as e:
            logger.error(f"Invalid session data {session_id}: {e}", exc_info=True)
            raise InvalidSessionData(f"Malformed session data: {e}") from e

        state.last_accessed = datetime.now(timezone.utc)
        logger.debug(f"Session loaded: {session_id} (turns={len(state.conversation)})")
        return state

    def append_user_message(self, state: SessionState, content: str) -> SessionState:
        """Append user message (in-memory, truncates if needed)."""
        if not content or not content.strip():
            raise SessionError("User message cannot be empty.")

        state.conversation.append(ChatMessage(role="user", content=content))
        state.last_accessed = datetime.now(timezone.utc)
        self._truncate_if_needed(state)
        logger.info(
            f"Appended user message to session {state.session_id} (turns={state.turn_count})"
        )
        return state

    def append_assistant_message(
        self, state: SessionState, content: str
    ) -> SessionState:
        """
        Add an assistant message to the conversation and persist state.
        """
        logger.debug(f"Appending user message to {state.session_id}")

        if not content or not content.strip():
            raise SessionError("Assistant message cannot be empty.")

        state.conversation.append(ChatMessage(role="assistant", content=content))
        self._truncate_if_needed(state)
        state.last_accessed = datetime.now(timezone.utc)

        try:
            self._save_state(state)
            logger.info(
                f"Session persisted: {state.session_id} (turns={state.turn_count})"
            )
        except Exception as e:
            logger.error(f"Failed to persist {state.session_id}: {e}", exc_info=True)
            raise RedisSessionStoreError(
                f"Failed to persist session {state.session_id}"
            ) from e

        return state

    def delete_session(self, session_id: str) -> None:
        """Delete session (idempotent)."""
        logger.debug(f"Deleting session: {session_id}")

        if not session_id or not session_id.strip():
            raise SessionError("session_id cannot be empty.")

        try:
            delete_session_data(session_id)
            logger.info(f"Deleted session {session_id}")
        except Exception as e:
            logger.error(f"Failed to delete {session_id}: {e}", exc_info=True)
            raise RedisSessionStoreError(
                f"Failed to delete session {session_id}"
            ) from e

    # Internal Helper Functions
    def _truncate_if_needed(self, state: SessionState) -> None:
        """Keep first message + last (max_turns-1) messages."""

        conv = state.conversation
        if len(conv) <= self.max_turns:
            return

        # Keep first + last message
        keep_tail = self.max_turns - 1
        state.conversation = [conv[0]] + conv[-keep_tail:]
        logger.debug(f"Truncated {state.session_id} to {len(state.conversation)} turns")

    def _save_state(self, state: SessionState) -> None:
        """
        Serialize and save session to Redis with TTL.
        """
        data = state.model_dump()
        try:
            set_session_data(state.session_id, data, ttl_seconds=self.ttl_seconds)
            logger.debug(f"Saved session {state.session_id} to Redis")
        except Exception as e:
            logger.error(f"Redis save failed {state.session_id}: {e}", exc_info=True)
            raise RedisSessionStoreError(
                f"Error saving session {state.session_id}"
            ) from e
