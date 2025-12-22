from pydantic import BaseModel

class UserProfile(BaseModel):
    age: int
    occupation: str
    years_experience: int
    language_clb: int
    target_province: str