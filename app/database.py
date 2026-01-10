import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base

load_dotenv()
# Настройки подключения к базе данных берём из окружения
SQLALCHEMY_DATABASE_URL = os.getenv("SQLALCHEMY_DATABASE_URL")

# Создание движка
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    echo=True,  # Включаем логирование SQL-запросов (отключить в production)
    pool_pre_ping=True,  # Проверка соединения перед использованием
    pool_recycle=3600,  # Переподключение каждые 60 минут
)

# Создание фабрики сессий
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Функция для получения сессии (используется в зависимостях FastAPI)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Функция для создания таблиц
def create_tables():
    Base.metadata.create_all(bind=engine)

# Функция для удаления таблиц (для тестирования)
def drop_tables():
    Base.metadata.drop_all(bind=engine)

# Функция для пересоздания таблиц
def recreate_tables():
    drop_tables()
    create_tables()