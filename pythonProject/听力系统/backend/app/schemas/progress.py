from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from ..models.progress import PracticeMode

class ProgressResponse(BaseModel):
    id: int
    word_id: int
    mastery_level: int
    review_count: int
    correct_count: int
    wrong_count: int
    last_review: Optional[datetime]
    next_review: Optional[datetime]
    
    class Config:
        from_attributes = True

class SessionCreate(BaseModel):
    wordbook_id: Optional[int] = None
    mode: PracticeMode = PracticeMode.LISTEN
    word_ids: Optional[List[int]] = []
    speed: float = 1.0
    repeat_count: int = 1

class SessionResponse(BaseModel):
    id: int
    mode: PracticeMode
    total_words: int
    correct_words: int
    wrong_words: int
    accuracy: float
    duration: int
    started_at: datetime
    ended_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class StatsResponse(BaseModel):
    total_words: int
    total_time: int
    accuracy_rate: float
    streak_days: int
    level: int
    experience: int
    today_words: int
    today_time: int
    weekly_data: List[dict]
    monthly_data: List[dict]
    weak_words: List[dict]
    category_stats: List[dict]

class LeaderboardEntry(BaseModel):
    rank: int
    user_id: int
    username: str
    avatar: str
    total_words: int
    accuracy_rate: float
    streak_days: int
