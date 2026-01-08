from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import uuid

from app.database import get_db
from app.models import File, User, Message
from app.schemas import FileCreate, FileUpdate, File as FileSchema, FilesPaginated

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/", response_model=FileSchema, status_code=201)
def create_file(file: FileCreate, db: Session = Depends(get_db)):
    """Создать новую запись о файле"""
    # Проверка существования загрузчика
    uploader = db.query(User).filter(User.id == file.uploader_id).first()
    if not uploader:
        raise HTTPException(status_code=404, detail="Uploader not found")
    
    # Проверка существования сообщения
    message = db.query(Message).filter(Message.id == file.message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    db_file = File(
        id=file.id or str(uuid.uuid4()),
        uploader_id=file.uploader_id,
        message_id=file.message_id,
        file_url=file.file_url,
        file_type=file.file_type.value,
        file_size=file.file_size
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return db_file


@router.get("/", response_model=FilesPaginated)
def get_files(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    uploader_id: str = Query(None),
    message_id: str = Query(None),
    db: Session = Depends(get_db)
):
    """Получить список файлов с фильтрацией"""
    query = db.query(File)
    
    if uploader_id:
        query = query.filter(File.uploader_id == uploader_id)
    if message_id:
        query = query.filter(File.message_id == message_id)
    
    total = query.count()
    files = query.order_by(File.uploaded_at.desc()).offset(skip).limit(limit).all()
    
    return FilesPaginated(
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        items=files
    )


@router.get("/{file_id}", response_model=FileSchema)
def get_file(file_id: str, db: Session = Depends(get_db)):
    """Получить файл по ID"""
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    return file


@router.put("/{file_id}", response_model=FileSchema)
def update_file(file_id: str, file_update: FileUpdate, db: Session = Depends(get_db)):
    """Обновить информацию о файле"""
    db_file = db.query(File).filter(File.id == file_id).first()
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    update_data = file_update.model_dump(exclude_unset=True)
    if 'file_type' in update_data:
        update_data['file_type'] = update_data['file_type'].value
    
    for field, value in update_data.items():
        setattr(db_file, field, value)
    
    db.commit()
    db.refresh(db_file)
    return db_file


@router.delete("/{file_id}", status_code=204)
def delete_file(file_id: str, db: Session = Depends(get_db)):
    """Удалить файл"""
    db_file = db.query(File).filter(File.id == file_id).first()
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    db.delete(db_file)
    db.commit()
    return None


