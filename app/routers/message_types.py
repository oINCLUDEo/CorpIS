from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import MessageType
from app.schemas import MessageTypeCreate, MessageType as MessageTypeSchema

router = APIRouter(prefix="/message-types", tags=["message-types"])


@router.post("/", response_model=MessageTypeSchema, status_code=201)
def create_message_type(message_type: MessageTypeCreate, db: Session = Depends(get_db)):
    """Создать новый тип сообщения"""
    # Проверка на существование
    existing = db.query(MessageType).filter(MessageType.key == message_type.key.value).first()
    if existing:
        raise HTTPException(status_code=400, detail="Message type already exists")
    
    db_message_type = MessageType(
        key=message_type.key.value,
        value=message_type.value
    )
    db.add(db_message_type)
    db.commit()
    db.refresh(db_message_type)
    return db_message_type


@router.get("/", response_model=List[MessageTypeSchema])
def get_message_types(db: Session = Depends(get_db)):
    """Получить список всех типов сообщений"""
    return db.query(MessageType).all()


@router.get("/{key}", response_model=MessageTypeSchema)
def get_message_type(key: str, db: Session = Depends(get_db)):
    """Получить тип сообщения по ключу"""
    message_type = db.query(MessageType).filter(MessageType.key == key).first()
    if not message_type:
        raise HTTPException(status_code=404, detail="Message type not found")
    return message_type


@router.put("/{key}", response_model=MessageTypeSchema)
def update_message_type(key: str, message_type: MessageTypeCreate, db: Session = Depends(get_db)):
    """Обновить тип сообщения"""
    db_message_type = db.query(MessageType).filter(MessageType.key == key).first()
    if not db_message_type:
        raise HTTPException(status_code=404, detail="Message type not found")
    
    db_message_type.value = message_type.value
    db.commit()
    db.refresh(db_message_type)
    return db_message_type


@router.delete("/{key}", status_code=204)
def delete_message_type(key: str, db: Session = Depends(get_db)):
    """Удалить тип сообщения"""
    db_message_type = db.query(MessageType).filter(MessageType.key == key).first()
    if not db_message_type:
        raise HTTPException(status_code=404, detail="Message type not found")
    
    db.delete(db_message_type)
    db.commit()
    return None

