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
