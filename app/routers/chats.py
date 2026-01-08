from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.models import Chat
from app.schemas import ChatCreate, ChatUpdate, Chat as ChatSchema, ChatsPaginated

router = APIRouter(prefix="/chats", tags=["chats"])


@router.post("/", response_model=ChatSchema, status_code=201)
def create_chat(chat: ChatCreate, db: Session = Depends(get_db)):
    """Создать новый чат"""
    db_chat = Chat(
        id=chat.id or str(uuid.uuid4()),
        type=chat.type.value,
        title=chat.title
    )
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat


@router.get("/", response_model=ChatsPaginated)
def get_chats(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Получить список чатов с пагинацией"""
    total = db.query(Chat).count()
    chats = db.query(Chat).offset(skip).limit(limit).all()
    
    return ChatsPaginated(
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        items=chats
    )


@router.get("/{chat_id}", response_model=ChatSchema)
def get_chat(chat_id: str, db: Session = Depends(get_db)):
    """Получить чат по ID"""
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return chat


@router.put("/{chat_id}", response_model=ChatSchema)
def update_chat(chat_id: str, chat_update: ChatUpdate, db: Session = Depends(get_db)):
    """Обновить чат"""
    db_chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not db_chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    update_data = chat_update.model_dump(exclude_unset=True)
    if 'type' in update_data:
        update_data['type'] = update_data['type'].value
    
    for field, value in update_data.items():
        setattr(db_chat, field, value)
    
    db.commit()
    db.refresh(db_chat)
    return db_chat


@router.delete("/{chat_id}", status_code=204)
def delete_chat(chat_id: str, db: Session = Depends(get_db)):
    """Удалить чат"""
    db_chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not db_chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    db.delete(db_chat)
    db.commit()
    return None


