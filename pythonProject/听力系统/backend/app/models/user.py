from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    avatar = Column(String(255), default="")
    bio = Column(Text, default="")
    
    # 学习统计
    total_words = Column(Integer, default=0)
    total_time = Column(Integer, default=0)  # 秒
    accuracy_rate = Column(Integer, default=0)  # 百分比
    streak_days = Column(Integer, default=0)
    last_study_date = Column(DateTime, nullable=True)
    
    # 等级系统
    level = Column(Integer, default=1)
    experience = Column(Integer, default=0)
    
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    wordbooks = relationship("WordBook", back_populates="owner")
    progress = relationship("LearningProgress", back_populates="user")
    sessions = relationship("LearningSession", back_populates="user")
    wrong_words = relationship("WrongWord", back_populates="user")
    group_memberships = relationship("GroupMember", back_populates="user")
