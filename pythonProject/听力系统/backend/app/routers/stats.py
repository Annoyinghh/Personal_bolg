from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List

from ..database import get_db
from ..models.user import User
from ..models.progress import LearningSession, LearningProgress, WrongWord
from ..models.word import Word, Category
from ..schemas.progress import StatsResponse, LeaderboardEntry
from ..services.auth import get_current_user

router = APIRouter(prefix="/api/stats", tags=["统计"])

@router.get("/overview", response_model=StatsResponse)
async def get_stats_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学习统计概览"""
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # 今日统计
    today_sessions = db.query(LearningSession).filter(
        LearningSession.user_id == current_user.id,
        func.date(LearningSession.started_at) == today
    ).all()
    
    today_words = sum(s.correct_words for s in today_sessions)
    today_time = sum(s.duration for s in today_sessions)
    
    # 周统计
    weekly_data = []
    for i in range(7):
        day = today - timedelta(days=6-i)
        day_sessions = db.query(LearningSession).filter(
            LearningSession.user_id == current_user.id,
            func.date(LearningSession.started_at) == day
        ).all()
        weekly_data.append({
            "date": day.isoformat(),
            "words": sum(s.correct_words for s in day_sessions),
            "time": sum(s.duration for s in day_sessions)
        })
    
    # 月统计
    monthly_data = []
    for i in range(30):
        day = today - timedelta(days=29-i)
        day_sessions = db.query(LearningSession).filter(
            LearningSession.user_id == current_user.id,
            func.date(LearningSession.started_at) == day
        ).all()
        monthly_data.append({
            "date": day.isoformat(),
            "words": sum(s.correct_words for s in day_sessions),
            "time": sum(s.duration for s in day_sessions)
        })
    
    # 薄弱单词
    weak_progress = db.query(LearningProgress).filter(
        LearningProgress.user_id == current_user.id,
        LearningProgress.mastery_level < 50
    ).order_by(LearningProgress.mastery_level).limit(10).all()
    
    weak_words = []
    for p in weak_progress:
        word = db.query(Word).filter(Word.id == p.word_id).first()
        if word:
            weak_words.append({
                "word": word.word,
                "translation": word.translation,
                "mastery_level": p.mastery_level,
                "wrong_count": p.wrong_count
            })
    
    # 分类统计
    category_stats = []
    for category in Category:
        count = db.query(LearningProgress).join(Word).filter(
            LearningProgress.user_id == current_user.id,
            Word.category == category
        ).count()
        if count > 0:
            category_stats.append({
                "category": category.value,
                "count": count
            })
    
    # 计算准确率
    total_sessions = db.query(LearningSession).filter(
        LearningSession.user_id == current_user.id
    ).all()
    
    total_correct = sum(s.correct_words for s in total_sessions)
    total_attempts = sum(s.total_words for s in total_sessions)
    accuracy_rate = (total_correct / total_attempts * 100) if total_attempts > 0 else 0
    
    return StatsResponse(
        total_words=current_user.total_words,
        total_time=current_user.total_time,
        accuracy_rate=accuracy_rate,
        streak_days=current_user.streak_days,
        level=current_user.level,
        experience=current_user.experience,
        today_words=today_words,
        today_time=today_time,
        weekly_data=weekly_data,
        monthly_data=monthly_data,
        weak_words=weak_words,
        category_stats=category_stats
    )

@router.get("/leaderboard", response_model=List[LeaderboardEntry])
async def get_leaderboard(
    period: str = "all",  # all, week, month
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取排行榜"""
    query = db.query(User).filter(User.is_active == True)
    
    if period == "week":
        week_ago = datetime.utcnow() - timedelta(days=7)
        # 基于本周学习量排序
        users = query.order_by(User.total_words.desc()).limit(limit).all()
    elif period == "month":
        month_ago = datetime.utcnow() - timedelta(days=30)
        users = query.order_by(User.total_words.desc()).limit(limit).all()
    else:
        users = query.order_by(User.total_words.desc()).limit(limit).all()
    
    result = []
    for rank, user in enumerate(users, 1):
        # 计算准确率
        sessions = db.query(LearningSession).filter(
            LearningSession.user_id == user.id
        ).all()
        total_correct = sum(s.correct_words for s in sessions)
        total_attempts = sum(s.total_words for s in sessions)
        accuracy = (total_correct / total_attempts * 100) if total_attempts > 0 else 0
        
        result.append(LeaderboardEntry(
            rank=rank,
            user_id=user.id,
            username=user.username,
            avatar=user.avatar,
            total_words=user.total_words,
            accuracy_rate=accuracy,
            streak_days=user.streak_days
        ))
    
    return result

@router.get("/heatmap")
async def get_heatmap(
    year: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学习热力图数据"""
    if year is None:
        year = datetime.utcnow().year
    
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 12, 31)
    
    sessions = db.query(LearningSession).filter(
        LearningSession.user_id == current_user.id,
        LearningSession.started_at >= start_date,
        LearningSession.started_at <= end_date
    ).all()
    
    # 按日期聚合
    heatmap_data = {}
    for session in sessions:
        date_str = session.started_at.strftime("%Y-%m-%d")
        if date_str not in heatmap_data:
            heatmap_data[date_str] = {"words": 0, "time": 0}
        heatmap_data[date_str]["words"] += session.correct_words
        heatmap_data[date_str]["time"] += session.duration
    
    return heatmap_data

@router.get("/report")
async def get_learning_report(
    period: str = "week",  # week, month
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """生成学习报告"""
    if period == "week":
        start_date = datetime.utcnow() - timedelta(days=7)
    else:
        start_date = datetime.utcnow() - timedelta(days=30)
    
    sessions = db.query(LearningSession).filter(
        LearningSession.user_id == current_user.id,
        LearningSession.started_at >= start_date
    ).all()
    
    total_words = sum(s.correct_words for s in sessions)
    total_time = sum(s.duration for s in sessions)
    total_sessions = len(sessions)
    
    # 最常出错的单词
    wrong_words = db.query(
        WrongWord.word_id,
        func.count(WrongWord.id).label('count')
    ).filter(
        WrongWord.user_id == current_user.id,
        WrongWord.created_at >= start_date
    ).group_by(WrongWord.word_id).order_by(func.count(WrongWord.id).desc()).limit(5).all()
    
    most_wrong = []
    for word_id, count in wrong_words:
        word = db.query(Word).filter(Word.id == word_id).first()
        if word:
            most_wrong.append({
                "word": word.word,
                "translation": word.translation,
                "wrong_count": count
            })
    
    return {
        "period": period,
        "total_words": total_words,
        "total_time": total_time,
        "total_sessions": total_sessions,
        "avg_words_per_session": total_words / total_sessions if total_sessions > 0 else 0,
        "avg_time_per_session": total_time / total_sessions if total_sessions > 0 else 0,
        "most_wrong_words": most_wrong,
        "improvement_suggestions": generate_suggestions(total_words, total_time, most_wrong)
    }

def generate_suggestions(total_words: int, total_time: int, most_wrong: list) -> list:
    """生成学习建议"""
    suggestions = []
    
    if total_words < 50:
        suggestions.append("建议每天至少学习10个新单词")
    
    if total_time < 1800:  # 30分钟
        suggestions.append("建议每天至少学习30分钟")
    
    if most_wrong:
        suggestions.append(f"重点复习这些单词: {', '.join([w['word'] for w in most_wrong[:3]])}")
    
    if not suggestions:
        suggestions.append("继续保持，你的学习状态很好！")
    
    return suggestions
