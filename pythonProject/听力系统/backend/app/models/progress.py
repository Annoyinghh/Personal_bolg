from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..database import Base

class PracticeMode(enum.Enum):
    LISTEN = "listen"           # 听力模式
    DICTATION = "dictation"     # 听写模式
    CHOICE = "choice"           # 选择题模式
    SPELLING = "spelling"       # 拼写模式

class LearningProgress(Base):
    __tablename__ = "learning_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False)
    
    # 学习状态
    mastery_level = Column(Integer, default=0)  # 0-100 掌握程度
    review_count = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    wrong_count = Column(Integer, default=0)
    
    last_review = Column(DateTime, nullable=True)
    next_review = Column(DateTime, nullable=True)  # 艾宾浩斯遗忘曲线
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="progress")

class LearningSession(Base):
    __tablename__ = "learning_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    wordbook_id = Column(Integer, ForeignKey("wordbooks.id"), nullable=True)
    
    mode = Column(Enum(PracticeMode), default=PracticeMode.LISTEN)
    
    # 会话统计
    total_words = Column(Integer, default=0)
    correct_words = Column(Integer, default=0)
    wrong_words = Column(Integer, default=0)
    accuracy = Column(Float, default=0.0)
    duration = Column(Integer, default=0)  # 秒
    
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    
    user = relationship("User", back_populates="sessions")

class WrongWord(Base):
    __tablename__ = "wrong_words"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False)
    session_id = Column(Integer, ForeignKey("learning_sessions.id"), nullable=True)
    
    user_input = Column(String(255), default="")  # 用户输入的错误答案
    correct_answer = Column(String(255), default="")
    mode = Column(Enum(PracticeMode), default=PracticeMode.LISTEN)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="wrong_words")
