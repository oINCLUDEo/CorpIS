from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import uuid

from app.database import get_db
from app.models import Message, User, Chat, Channel
from app.schemas import MessageCreate, MessageUpdate, Message as MessageSchema, MessagesPaginated

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("/", response_model=MessageSchema, status_code=201)
def create_message(message: MessageCreate, db: Session = Depends(get_db)):
    """Создать новое сообщение"""
    # Проверка существования отправителя
    sender = db.query(User).filter(User.id == message.sender_id).first()
    if not sender:
        raise HTTPException(status_code=404, detail="Sender not found")
    
    # Проверка существования чата или канала
    if message.chat_id:
        chat = db.query(Chat).filter(Chat.id == message.chat_id).first()
        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")
    
    if message.channel_id:
        channel = db.query(Channel).filter(Channel.id == message.channel_id).first()
        if not channel:
            raise HTTPException(status_code=404, detail="Channel not found")
    
    # Проверка reply_to_id, если указан
    if message.reply_to_id:
        reply_to = db.query(Message).filter(Message.id == message.reply_to_id).first()
        if not reply_to:
            raise HTTPException(status_code=404, detail="Reply to message not found")
    
    db_message = Message(
        id=str(uuid.uuid4()),
        chat_id=message.chat_id,
        channel_id=message.channel_id,
        sender_id=message.sender_id,
        content=message.content,
        message_type=message.message_type.value,
        reply_to_id=message.reply_to_id,
        is_edited=message.is_edited,
        is_deleted=message.is_deleted
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message


@router.get("/", response_model=MessagesPaginated)
def get_messages(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    chat_id: Optional[str] = Query(None),
    channel_id: Optional[str] = Query(None),
    sender_id: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Получить список сообщений с фильтрацией"""
    query = db.query(Message)
    
    if chat_id:
        query = query.filter(Message.chat_id == chat_id)
    if channel_id:
        query = query.filter(Message.channel_id == channel_id)
    if sender_id:
        query = query.filter(Message.sender_id == sender_id)
    
    total = query.count()
    messages = query.order_by(Message.sent_at.desc()).offset(skip).limit(limit).all()
    
    return MessagesPaginated(
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        items=messages
    )


@router.get("/{message_id}", response_model=MessageSchema)
def get_message(message_id: str, db: Session = Depends(get_db)):
    """Получить сообщение по ID"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    return message


@router.put("/{message_id}", response_model=MessageSchema)
def update_message(message_id: str, message_update: MessageUpdate, db: Session = Depends(get_db)):
    """Обновить сообщение"""
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if not db_message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    update_data = message_update.model_dump(exclude_unset=True)
    if 'message_type' in update_data:
        update_data['message_type'] = update_data['message_type'].value
    
    # Если обновляется контент, помечаем как отредактированное
    if 'content' in update_data:
        update_data['is_edited'] = True
    
    for field, value in update_data.items():
        setattr(db_message, field, value)
    
    db.commit()
    db.refresh(db_message)
    return db_message


@router.delete("/{message_id}", status_code=204)
def delete_message(message_id: str, db: Session = Depends(get_db)):
    """Удалить сообщение (мягкое удаление)"""
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if not db_message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    # Мягкое удаление
    db_message.is_deleted = True
    db.commit()
    return None


@router.delete("/{message_id}/hard", status_code=204)
def hard_delete_message(message_id: str, db: Session = Depends(get_db)):
    """Полностью удалить сообщение из базы данных"""
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if not db_message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    db.delete(db_message)
    db.commit()
    return None


