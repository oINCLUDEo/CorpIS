from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import FileType
from app.schemas import FileTypeCreate, FileType as FileTypeSchema

router = APIRouter(prefix="/file-types", tags=["file-types"])


@router.post("/", response_model=FileTypeSchema, status_code=201)
def create_file_type(file_type: FileTypeCreate, db: Session = Depends(get_db)):
    """Создать новый тип файла"""
    # Проверка на существование
    existing = db.query(FileType).filter(FileType.key == file_type.key.value).first()
    if existing:
        raise HTTPException(status_code=400, detail="File type already exists")
    
    db_file_type = FileType(
        key=file_type.key.value,
        value=file_type.value
    )
    db.add(db_file_type)
    db.commit()
    db.refresh(db_file_type)
    return db_file_type


@router.get("/", response_model=List[FileTypeSchema])
def get_file_types(db: Session = Depends(get_db)):
    """Получить список всех типов файлов"""
    return db.query(FileType).all()


@router.get("/{key}", response_model=FileTypeSchema)
def get_file_type(key: str, db: Session = Depends(get_db)):
    """Получить тип файла по ключу"""
    file_type = db.query(FileType).filter(FileType.key == key).first()
    if not file_type:
        raise HTTPException(status_code=404, detail="File type not found")
    return file_type


@router.put("/{key}", response_model=FileTypeSchema)
def update_file_type(key: str, file_type: FileTypeCreate, db: Session = Depends(get_db)):
    """Обновить тип файла"""
    db_file_type = db.query(FileType).filter(FileType.key == key).first()
    if not db_file_type:
        raise HTTPException(status_code=404, detail="File type not found")
    
    db_file_type.value = file_type.value
    db.commit()
    db.refresh(db_file_type)
    return db_file_type


@router.delete("/{key}", status_code=204)
def delete_file_type(key: str, db: Session = Depends(get_db)):
    """Удалить тип файла"""
    db_file_type = db.query(FileType).filter(FileType.key == key).first()
    if not db_file_type:
        raise HTTPException(status_code=404, detail="File type not found")
    
    db.delete(db_file_type)
    db.commit()
    return None

