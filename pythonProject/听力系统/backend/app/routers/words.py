from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from ..database import get_db
from ..models.user import User
from ..models.word import Word, WordBook, Difficulty, Category
from ..schemas.word import WordCreate, WordResponse, WordBookCreate, WordBookResponse
from ..services.auth import get_current_user
from ..services.translate import translate_text
from ..services.audio import generate_audio

router = APIRouter(prefix="/api/words", tags=["单词管理"])

@router.get("", response_model=List[WordResponse])
async def get_words(
    difficulty: Optional[Difficulty] = None,
    category: Optional[Category] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取单词列表"""
    query = db.query(Word)
    
    if difficulty:
        query = query.filter(Word.difficulty == difficulty)
    if category:
        query = query.filter(Word.category == category)
    if search:
        query = query.filter(Word.word.ilike(f"%{search}%"))
    
    return query.offset(skip).limit(limit).all()

@router.post("", response_model=WordResponse)
async def create_word(
    word_data: WordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建单词"""
    # 自动翻译
    if not word_data.translation:
        word_data.translation = await translate_text(word_data.word)
    
    # 生成音频
    audio_url = generate_audio(word_data.word)
    
    word = Word(
        word=word_data.word,
        translation=word_data.translation,
        phonetic=word_data.phonetic,
        example_sentence=word_data.example_sentence,
        example_translation=word_data.example_translation,
        difficulty=word_data.difficulty,
        category=word_data.category,
        audio_url=audio_url
    )
    db.add(word)
    db.commit()
    db.refresh(word)
    return word

@router.post("/batch", response_model=List[WordResponse])
async def batch_create_words(
    words: List[str],
    difficulty: Difficulty = Difficulty.BEGINNER,
    category: Category = Category.OTHER,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """批量创建单词"""
    created_words = []
    for word_text in words:
        word_text = word_text.strip()
        if not word_text:
            continue
        
        # 检查是否已存在
        existing = db.query(Word).filter(Word.word == word_text).first()
        if existing:
            created_words.append(existing)
            continue
        
        translation = await translate_text(word_text)
        audio_url = generate_audio(word_text)
        
        word = Word(
            word=word_text,
            translation=translation,
            difficulty=difficulty,
            category=category,
            audio_url=audio_url
        )
        db.add(word)
        created_words.append(word)
    
    db.commit()
    return created_words

# 词书相关
@router.get("/books", response_model=List[WordBookResponse])
async def get_wordbooks(
    difficulty: Optional[Difficulty] = None,
    category: Optional[Category] = None,
    is_public: bool = True,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取词书列表"""
    query = db.query(WordBook).filter(WordBook.is_public == is_public)
    
    if difficulty:
        query = query.filter(WordBook.difficulty == difficulty)
    if category:
        query = query.filter(WordBook.category == category)
    
    books = query.offset(skip).limit(limit).all()
    
    # 添加单词数量
    result = []
    for book in books:
        book_dict = WordBookResponse.model_validate(book)
        book_dict.word_count = len(book.words)
        result.append(book_dict)
    
    return result

@router.post("/books", response_model=WordBookResponse)
async def create_wordbook(
    book_data: WordBookCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建词书"""
    book = WordBook(
        name=book_data.name,
        description=book_data.description,
        difficulty=book_data.difficulty,
        category=book_data.category,
        is_public=book_data.is_public,
        owner_id=current_user.id
    )
    
    # 添加单词
    if book_data.word_ids:
        words = db.query(Word).filter(Word.id.in_(book_data.word_ids)).all()
        book.words = words
    
    db.add(book)
    db.commit()
    db.refresh(book)
    
    response = WordBookResponse.model_validate(book)
    response.word_count = len(book.words)
    return response

@router.get("/books/{book_id}/words", response_model=List[WordResponse])
async def get_wordbook_words(book_id: int, db: Session = Depends(get_db)):
    """获取词书中的单词"""
    book = db.query(WordBook).filter(WordBook.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="词书不存在")
    return book.words

@router.post("/import")
async def import_words(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从JSON文件导入单词"""
    content = await file.read()
    try:
        words_data = json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="无效的JSON文件")
    
    created_count = 0
    for word_text in words_data:
        if isinstance(word_text, str):
            word_text = word_text.strip()
            if not word_text:
                continue
            
            existing = db.query(Word).filter(Word.word == word_text).first()
            if not existing:
                translation = await translate_text(word_text)
                word = Word(word=word_text, translation=translation)
                db.add(word)
                created_count += 1
    
    db.commit()
    return {"message": f"成功导入 {created_count} 个单词"}
