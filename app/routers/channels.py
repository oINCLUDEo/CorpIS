from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.models import Channel
from app.schemas import ChannelCreate, ChannelUpdate, Channel as ChannelSchema

router = APIRouter(prefix="/channels", tags=["channels"])


@router.post("/", response_model=ChannelSchema, status_code=201)
def create_channel(channel: ChannelCreate, db: Session = Depends(get_db)):
    """Создать новый канал"""
    db_channel = Channel(
        id=channel.id or str(uuid.uuid4()),
        title=channel.title,
        description=channel.description,
        is_public=channel.is_public
    )
    db.add(db_channel)
    db.commit()
    db.refresh(db_channel)
    return db_channel


@router.get("/", response_model=List[ChannelSchema])
def get_channels(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Получить список каналов"""
    return db.query(Channel).offset(skip).limit(limit).all()


@router.get("/{channel_id}", response_model=ChannelSchema)
def get_channel(channel_id: str, db: Session = Depends(get_db)):
    """Получить канал по ID"""
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    return channel


@router.put("/{channel_id}", response_model=ChannelSchema)
def update_channel(channel_id: str, channel_update: ChannelUpdate, db: Session = Depends(get_db)):
    """Обновить канал"""
    db_channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not db_channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    
    update_data = channel_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_channel, field, value)
    
    db.commit()
    db.refresh(db_channel)
    return db_channel


@router.delete("/{channel_id}", status_code=204)
def delete_channel(channel_id: str, db: Session = Depends(get_db)):
    """Удалить канал"""
    db_channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not db_channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    
    db.delete(db_channel)
    db.commit()
    return None

