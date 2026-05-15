from pydantic import BaseModel
from .user_profile import UserProfile


class MatchRequest(BaseModel):
    profile: UserProfile
    max_results: int = 5
