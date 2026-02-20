from typing import List, Optional
from pydantic import BaseModel
from app.schemas.user_profile import UserProfile


class MatchState(BaseModel):
    profile: UserProfile
    query_text: str = ""
    candidate_programs: List[dict] = []
    agent_message: str = ""


class ChatState(BaseModel):
    profile: Optional[UserProfile] = None
    program_ids: List[str]
    question: str
    retrieved_programs: List[dict] = []
    answer: Optional[str] = None
