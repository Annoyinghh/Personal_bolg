from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserUpdate(BaseModel):
    avatar: Optional[str] = None
    bio: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    avatar: str
    bio: str
    total_words: int
    total_time: int
    accuracy_rate: int
    streak_days: int
    level: int
    experience: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
