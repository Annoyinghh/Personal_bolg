from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum, Table
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..database import Base

class Difficulty(enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class Category(enum.Enum):
    DAILY = "daily"
    BUSINESS = "business"
    ACADEMIC = "academic"
    TRAVEL = "travel"
    TECHNOLOGY = "technology"
    MEDICAL = "medical"
    LEGAL = "legal"
    OTHER = "other"

# 词书和单词的多对多关系
wordbook_words = Table(
    'wordbook_words',
    Base.metadata,
    Column('wordbook_id', Integer, ForeignKey('wordbooks.id')),
    Column('word_id', Integer, ForeignKey('words.id'))
)

class Word(Base):
    __tablename__ = "words"
    
    id = Column(Integer, primary_key=True, index=True)
    word = Column(String(100), index=True, nullable=False)
    translation = Column(String(255), default="")
    phonetic = Column(String(100), default="")  # 音标
    audio_url = Column(String(255), default="")  # 音频文件路径
    example_sentence = Column(Text, default="")
    example_translation = Column(Text, default="")
    
    difficulty = Column(Enum(Difficulty), default=Difficulty.BEGINNER)
    category = Column(Enum(Category), default=Category.OTHER)
    
    play_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    wordbooks = relationship("WordBook", secondary=wordbook_words, back_populates="words")

class WordBook(Base):
    __tablename__ = "wordbooks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, default="")
    cover_image = Column(String(255), default="")
    
    difficulty = Column(Enum(Difficulty), default=Difficulty.BEGINNER)
    category = Column(Enum(Category), default=Category.OTHER)
    
    owner_id = Column(Integer, ForeignKey("users.id"))
    is_public = Column(Boolean, default=False)
    download_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    owner = relationship("User", back_populates="wordbooks")
    words = relationship("Word", secondary=wordbook_words, back_populates="wordbooks")

from sqlalchemy import Boolean
