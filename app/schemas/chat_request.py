from pydantic import BaseModel
from typing import List, Optional
from .user_profile import UserProfile

class ChatRequest(BaseModel):
    profile: Optional[UserProfile] = None
    program_ids: List[str]
    question: str
    history: Optional[List[dict]] = None  # later for multi-turn
