from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.models import ChatMember, Chat, User
from app.schemas import ChatMemberCreate, ChatMember as ChatMemberSchema

router = APIRouter(prefix="/chat-members", tags=["chat-members"])


@router.post("/", response_model=ChatMemberSchema, status_code=201)
def create_chat_member(chat_member: ChatMemberCreate, db: Session = Depends(get_db)):
    """Добавить участника в чат"""
    # Проверка существования чата
    chat = db.query(Chat).filter(Chat.id == chat_member.chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    # Проверка существования пользователя
    user = db.query(User).filter(User.id == chat_member.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Проверка на дубликат
    existing = db.query(ChatMember).filter(
        ChatMember.chat_id == chat_member.chat_id,
        ChatMember.user_id == chat_member.user_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="User is already a member of this chat")
    
    db_chat_member = ChatMember(
        id=chat_member.id or str(uuid.uuid4()),
        chat_id=chat_member.chat_id,
        user_id=chat_member.user_id
    )
    db.add(db_chat_member)
    db.commit()
    db.refresh(db_chat_member)
    return db_chat_member


@router.get("/", response_model=List[ChatMemberSchema])
def get_chat_members(
    chat_id: str = Query(None),
    user_id: str = Query(None),
    db: Session = Depends(get_db)
):
    """Получить список участников чатов"""
    query = db.query(ChatMember)
    
    if chat_id:
        query = query.filter(ChatMember.chat_id == chat_id)
    if user_id:
        query = query.filter(ChatMember.user_id == user_id)
    
    return query.all()


@router.get("/{member_id}", response_model=ChatMemberSchema)
def get_chat_member(member_id: str, db: Session = Depends(get_db)):
    """Получить участника чата по ID"""
    chat_member = db.query(ChatMember).filter(ChatMember.id == member_id).first()
    if not chat_member:
        raise HTTPException(status_code=404, detail="Chat member not found")
    return chat_member


@router.delete("/{member_id}", status_code=204)
def delete_chat_member(member_id: str, db: Session = Depends(get_db)):
    """Удалить участника из чата"""
    db_chat_member = db.query(ChatMember).filter(ChatMember.id == member_id).first()
    if not db_chat_member:
        raise HTTPException(status_code=404, detail="Chat member not found")
    
    db.delete(db_chat_member)
    db.commit()
    return None

