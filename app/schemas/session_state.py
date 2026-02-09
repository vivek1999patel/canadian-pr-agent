from datetime import datetime, timezone
from typing import Any, Dict, List

from pydantic import BaseModel, Field

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class SessionState(BaseModel):
    session_id: str
    user_profile: Dict[str, Any]
    matched_programs: List[Dict[str, Any]]
    conversation: List[ChatMessage] = Field(default_factory=list)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    last_accessed: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def turn_count(self) -> int:
        return len(self.conversation)
