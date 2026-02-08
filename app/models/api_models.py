from pydantic import BaseModel, HttpUrl
from enum import Enum

class UserProfile(BaseModel):
    age: int
    occupation: str
    years_experience: int
    language_clb: int
    target_province: str

class MessageRole(str, Enum):
    system = "system"
    user = "user"
    assistant = "assistant"

class ChatMessage(BaseModel):
    role: MessageRole
    content: str

# Not required at this point
# class PRProgram(BaseModel):
#     id: str
#     name: str
#     province: str
#     system: str
#     level: str
#     official_url: HttpUrl
#     description: str
#     score: float | None = None

# Not required at this point
# class AnalyzeProfileResponse(BaseModel):
#     profile: UserProfile
#     programs: list[PRProgram]
#     messages: list[ChatMessage]