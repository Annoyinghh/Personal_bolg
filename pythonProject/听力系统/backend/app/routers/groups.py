from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from ..database import get_db
from ..models.user import User
from ..models.group import StudyGroup, GroupMember, GroupMessage, MemberRole
from ..services.auth import get_current_user

router = APIRouter(prefix="/api/groups", tags=["学习小组"])

# Schemas
from pydantic import BaseModel

class GroupCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    is_public: bool = True
    max_members: int = 100

class GroupResponse(BaseModel):
    id: int
    name: str
    description: str
    avatar: str
    owner_id: int
    is_public: bool
    max_members: int
    member_count: int = 0
    created_at: datetime
    
    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    content: str
    message_type: str = "text"

class MessageResponse(BaseModel):
    id: int
    user_id: int
    username: str
    content: str
    message_type: str
    created_at: datetime

@router.get("", response_model=List[GroupResponse])
async def get_groups(
    search: Optional[str] = None,
    is_public: bool = True,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取学习小组列表"""
    query = db.query(StudyGroup).filter(StudyGroup.is_public == is_public)
    
    if search:
        query = query.filter(StudyGroup.name.ilike(f"%{search}%"))
    
    groups = query.offset(skip).limit(limit).all()
    
    result = []
    for group in groups:
        group_data = GroupResponse.model_validate(group)
        group_data.member_count = len(group.members)
        result.append(group_data)
    
    return result

@router.post("", response_model=GroupResponse)
async def create_group(
    group_data: GroupCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建学习小组"""
    group = StudyGroup(
        name=group_data.name,
        description=group_data.description,
        owner_id=current_user.id,
        is_public=group_data.is_public,
        max_members=group_data.max_members
    )
    db.add(group)
    db.commit()
    db.refresh(group)
    
    # 创建者自动成为管理员
    member = GroupMember(
        group_id=group.id,
        user_id=current_user.id,
        role=MemberRole.OWNER
    )
    db.add(member)
    db.commit()
    
    response = GroupResponse.model_validate(group)
    response.member_count = 1
    return response

@router.get("/{group_id}", response_model=GroupResponse)
async def get_group(group_id: int, db: Session = Depends(get_db)):
    """获取小组详情"""
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="小组不存在")
    
    response = GroupResponse.model_validate(group)
    response.member_count = len(group.members)
    return response

@router.post("/{group_id}/join")
async def join_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """加入小组"""
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="小组不存在")
    
    # 检查是否已加入
    existing = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="已经是小组成员")
    
    # 检查人数限制
    if len(group.members) >= group.max_members:
        raise HTTPException(status_code=400, detail="小组人数已满")
    
    member = GroupMember(
        group_id=group_id,
        user_id=current_user.id,
        role=MemberRole.MEMBER
    )
    db.add(member)
    db.commit()
    
    return {"message": "加入成功"}

@router.post("/{group_id}/leave")
async def leave_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """退出小组"""
    member = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ).first()
    
    if not member:
        raise HTTPException(status_code=400, detail="不是小组成员")
    
    if member.role == MemberRole.OWNER:
        raise HTTPException(status_code=400, detail="群主不能退出，请先转让群主")
    
    db.delete(member)
    db.commit()
    
    return {"message": "退出成功"}

@router.get("/{group_id}/members")
async def get_group_members(
    group_id: int,
    db: Session = Depends(get_db)
):
    """获取小组成员"""
    members = db.query(GroupMember).filter(GroupMember.group_id == group_id).all()
    
    result = []
    for member in members:
        user = db.query(User).filter(User.id == member.user_id).first()
        if user:
            result.append({
                "user_id": user.id,
                "username": user.username,
                "avatar": user.avatar,
                "role": member.role.value,
                "contribution_points": member.contribution_points,
                "words_learned": member.words_learned,
                "joined_at": member.joined_at
            })
    
    return result

@router.get("/{group_id}/leaderboard")
async def get_group_leaderboard(
    group_id: int,
    db: Session = Depends(get_db)
):
    """获取小组排行榜"""
    members = db.query(GroupMember).filter(
        GroupMember.group_id == group_id
    ).order_by(GroupMember.words_learned.desc()).all()
    
    result = []
    for rank, member in enumerate(members, 1):
        user = db.query(User).filter(User.id == member.user_id).first()
        if user:
            result.append({
                "rank": rank,
                "user_id": user.id,
                "username": user.username,
                "avatar": user.avatar,
                "words_learned": member.words_learned,
                "contribution_points": member.contribution_points
            })
    
    return result

@router.get("/{group_id}/messages", response_model=List[MessageResponse])
async def get_group_messages(
    group_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取小组消息"""
    messages = db.query(GroupMessage).filter(
        GroupMessage.group_id == group_id
    ).order_by(GroupMessage.created_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for msg in messages:
        user = db.query(User).filter(User.id == msg.user_id).first()
        result.append(MessageResponse(
            id=msg.id,
            user_id=msg.user_id,
            username=user.username if user else "未知用户",
            content=msg.content,
            message_type=msg.message_type,
            created_at=msg.created_at
        ))
    
    return result

@router.post("/{group_id}/messages")
async def send_message(
    group_id: int,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """发送消息"""
    # 检查是否是成员
    member = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ).first()
    
    if not member:
        raise HTTPException(status_code=403, detail="不是小组成员")
    
    message = GroupMessage(
        group_id=group_id,
        user_id=current_user.id,
        content=message_data.content,
        message_type=message_data.message_type
    )
    db.add(message)
    
    # 增加贡献点
    member.contribution_points += 1
    
    db.commit()
    db.refresh(message)
    
    return {
        "id": message.id,
        "content": message.content,
        "created_at": message.created_at
    }

@router.get("/my/groups")
async def get_my_groups(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我加入的小组"""
    memberships = db.query(GroupMember).filter(
        GroupMember.user_id == current_user.id
    ).all()
    
    result = []
    for membership in memberships:
        group = db.query(StudyGroup).filter(StudyGroup.id == membership.group_id).first()
        if group:
            result.append({
                "id": group.id,
                "name": group.name,
                "description": group.description,
                "avatar": group.avatar,
                "role": membership.role.value,
                "member_count": len(group.members)
            })
    
    return result
