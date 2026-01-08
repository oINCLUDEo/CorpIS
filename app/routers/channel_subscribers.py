from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.models import ChannelSubscriber, Channel, User
from app.schemas import ChannelSubscriberCreate, ChannelSubscriber as ChannelSubscriberSchema

router = APIRouter(prefix="/channel-subscribers", tags=["channel-subscribers"])


@router.post("/", response_model=ChannelSubscriberSchema, status_code=201)
def create_channel_subscriber(subscriber: ChannelSubscriberCreate, db: Session = Depends(get_db)):
    """Подписать пользователя на канал"""
    # Проверка существования канала
    channel = db.query(Channel).filter(Channel.id == subscriber.channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    
    # Проверка существования пользователя
    user = db.query(User).filter(User.id == subscriber.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Проверка на дубликат
    existing = db.query(ChannelSubscriber).filter(
        ChannelSubscriber.channel_id == subscriber.channel_id,
        ChannelSubscriber.user_id == subscriber.user_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="User is already subscribed to this channel")
    
    db_subscriber = ChannelSubscriber(
        id=subscriber.id or str(uuid.uuid4()),
        channel_id=subscriber.channel_id,
        user_id=subscriber.user_id
    )
    db.add(db_subscriber)
    db.commit()
    db.refresh(db_subscriber)
    return db_subscriber


@router.get("/", response_model=List[ChannelSubscriberSchema])
def get_channel_subscribers(
    channel_id: str = Query(None),
    user_id: str = Query(None),
    db: Session = Depends(get_db)
):
    """Получить список подписчиков каналов"""
    query = db.query(ChannelSubscriber)
    
    if channel_id:
        query = query.filter(ChannelSubscriber.channel_id == channel_id)
    if user_id:
        query = query.filter(ChannelSubscriber.user_id == user_id)
    
    return query.all()


@router.get("/{subscriber_id}", response_model=ChannelSubscriberSchema)
def get_channel_subscriber(subscriber_id: str, db: Session = Depends(get_db)):
    """Получить подписчика канала по ID"""
    subscriber = db.query(ChannelSubscriber).filter(ChannelSubscriber.id == subscriber_id).first()
    if not subscriber:
        raise HTTPException(status_code=404, detail="Channel subscriber not found")
    return subscriber


@router.delete("/{subscriber_id}", status_code=204)
def delete_channel_subscriber(subscriber_id: str, db: Session = Depends(get_db)):
    """Отписать пользователя от канала"""
    db_subscriber = db.query(ChannelSubscriber).filter(ChannelSubscriber.id == subscriber_id).first()
    if not db_subscriber:
        raise HTTPException(status_code=404, detail="Channel subscriber not found")
    
    db.delete(db_subscriber)
    db.commit()
    return None

