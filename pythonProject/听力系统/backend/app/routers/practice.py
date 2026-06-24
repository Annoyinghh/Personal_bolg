from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import random

from ..database import get_db
from ..models.user import User
from ..models.word import Word, WordBook
from ..models.progress import LearningProgress, LearningSession, WrongWord, PracticeMode
from ..schemas.progress import SessionCreate, SessionResponse, ProgressResponse
from ..services.auth import get_current_user
from ..services.translate import translate_text
from ..services.audio import generate_audio, adjust_speed

router = APIRouter(prefix="/api/practice", tags=["练习"])

@router.post("/session/start", response_model=SessionResponse)
async def start_session(
    session_data: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """开始练习会话"""
    session = LearningSession(
        user_id=current_user.id,
        wordbook_id=session_data.wordbook_id,
        mode=session_data.mode
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

@router.post("/session/{session_id}/end", response_model=SessionResponse)
async def end_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """结束练习会话"""
    session = db.query(LearningSession).filter(
        LearningSession.id == session_id,
        LearningSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    session.ended_at = datetime.utcnow()
    session.duration = int((session.ended_at - session.started_at).total_seconds())
    
    if session.total_words > 0:
        session.accuracy = session.correct_words / session.total_words * 100
    
    # 更新用户统计
    current_user.total_words += session.correct_words
    current_user.total_time += session.duration
    
    # 更新连续学习天数
    today = datetime.utcnow().date()
    if current_user.last_study_date:
        last_date = current_user.last_study_date.date()
        if last_date == today - timedelta(days=1):
            current_user.streak_days += 1
        elif last_date != today:
            current_user.streak_days = 1
    else:
        current_user.streak_days = 1
    
    current_user.last_study_date = datetime.utcnow()
    
    # 增加经验值
    exp_gained = session.correct_words * 10 + session.duration // 60 * 5
    current_user.experience += exp_gained
    
    # 升级检查
    level_threshold = current_user.level * 100
    while current_user.experience >= level_threshold:
        current_user.level += 1
        level_threshold = current_user.level * 100
    
    db.commit()
    db.refresh(session)
    return session

@router.get("/words")
async def get_practice_words(
    wordbook_id: Optional[int] = None,
    count: int = 20,
    mode: PracticeMode = PracticeMode.LISTEN,
    speed: float = 1.0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取练习单词"""
    if wordbook_id:
        book = db.query(WordBook).filter(WordBook.id == wordbook_id).first()
        if not book:
            raise HTTPException(status_code=404, detail="词书不存在")
        words = book.words[:count]
    else:
        words = db.query(Word).order_by(Word.id).limit(count).all()
    
    # 随机打乱
    words = list(words)
    random.shuffle(words)
    
    result = []
    for word in words:
        word_data = {
            "id": word.id,
            "word": word.word,
            "translation": word.translation,
            "phonetic": word.phonetic,
            "audio_url": word.audio_url,
            "example_sentence": word.example_sentence
        }
        
        # 选择题模式：生成干扰选项
        if mode == PracticeMode.CHOICE:
            other_words = db.query(Word).filter(Word.id != word.id).order_by(db.func.random()).limit(3).all()
            options = [word.translation] + [w.translation for w in other_words]
            random.shuffle(options)
            word_data["options"] = options
            word_data["correct_index"] = options.index(word.translation)
        
        # 调整音频速度
        if speed != 1.0 and word.audio_url:
            word_data["audio_url"] = adjust_speed(word.audio_url, speed)
        
        result.append(word_data)
    
    return result

@router.post("/submit")
async def submit_answer(
    session_id: int,
    word_id: int,
    user_answer: str,
    mode: PracticeMode = PracticeMode.LISTEN,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交答案"""
    session = db.query(LearningSession).filter(
        LearningSession.id == session_id,
        LearningSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    word = db.query(Word).filter(Word.id == word_id).first()
    if not word:
        raise HTTPException(status_code=404, detail="单词不存在")
    
    # 判断答案是否正确
    is_correct = False
    if mode == PracticeMode.DICTATION or mode == PracticeMode.SPELLING:
        is_correct = user_answer.lower().strip() == word.word.lower().strip()
    elif mode == PracticeMode.CHOICE:
        is_correct = user_answer == word.translation
    else:
        is_correct = True  # 听力模式默认正确
    
    session.total_words += 1
    if is_correct:
        session.correct_words += 1
    else:
        session.wrong_words += 1
        # 记录错误
        wrong = WrongWord(
            user_id=current_user.id,
            word_id=word_id,
            session_id=session_id,
            user_input=user_answer,
            correct_answer=word.word,
            mode=mode
        )
        db.add(wrong)
    
    # 更新学习进度
    progress = db.query(LearningProgress).filter(
        LearningProgress.user_id == current_user.id,
        LearningProgress.word_id == word_id
    ).first()
    
    if not progress:
        progress = LearningProgress(user_id=current_user.id, word_id=word_id)
        db.add(progress)
    
    progress.review_count += 1
    if is_correct:
        progress.correct_count += 1
        progress.mastery_level = min(100, progress.mastery_level + 10)
    else:
        progress.wrong_count += 1
        progress.mastery_level = max(0, progress.mastery_level - 5)
    
    progress.last_review = datetime.utcnow()
    
    # 艾宾浩斯遗忘曲线计算下次复习时间
    intervals = [1, 2, 4, 7, 15, 30]  # 天数
    review_index = min(progress.correct_count, len(intervals) - 1)
    progress.next_review = datetime.utcnow() + timedelta(days=intervals[review_index])
    
    db.commit()
    
    return {
        "is_correct": is_correct,
        "correct_answer": word.word,
        "translation": word.translation,
        "mastery_level": progress.mastery_level
    }

@router.get("/wrong-words")
async def get_wrong_words(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取错误单词列表"""
    wrong_words = db.query(WrongWord).filter(
        WrongWord.user_id == current_user.id
    ).order_by(WrongWord.created_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for wrong in wrong_words:
        word = db.query(Word).filter(Word.id == wrong.word_id).first()
        if word:
            result.append({
                "id": wrong.id,
                "word": word.word,
                "translation": word.translation,
                "user_input": wrong.user_input,
                "mode": wrong.mode.value,
                "created_at": wrong.created_at
            })
    
    return result

@router.get("/review")
async def get_review_words(
    count: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取需要复习的单词（基于艾宾浩斯遗忘曲线）"""
    now = datetime.utcnow()
    
    progress_list = db.query(LearningProgress).filter(
        LearningProgress.user_id == current_user.id,
        LearningProgress.next_review <= now
    ).order_by(LearningProgress.next_review).limit(count).all()
    
    word_ids = [p.word_id for p in progress_list]
    words = db.query(Word).filter(Word.id.in_(word_ids)).all()
    
    return words
