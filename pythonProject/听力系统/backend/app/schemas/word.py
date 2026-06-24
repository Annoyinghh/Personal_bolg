from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from ..models.word import Difficulty, Category

class WordCreate(BaseModel):
    word: str
    translation: Optional[str] = ""
    phonetic: Optional[str] = ""
    example_sentence: Optional[str] = ""
    example_translation: Optional[str] = ""
    difficulty: Optional[Difficulty] = Difficulty.BEGINNER
    category: Optional[Category] = Category.OTHER

class WordResponse(BaseModel):
    id: int
    word: str
    translation: str
    phonetic: str
    audio_url: str
    example_sentence: str
    example_translation: str
    difficulty: Difficulty
    category: Category
    play_count: int
    
    class Config:
        from_attributes = True

class WordBookCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    difficulty: Optional[Difficulty] = Difficulty.BEGINNER
    category: Optional[Category] = Category.OTHER
    is_public: Optional[bool] = False
    word_ids: Optional[List[int]] = []

class WordBookResponse(BaseModel):
    id: int
    name: str
    description: str
    cover_image: str
    difficulty: Difficulty
    category: Category
    owner_id: int
    is_public: bool
    download_count: int
    word_count: int = 0
    created_at: datetime
    
    class Config:
        from_attributes = True
