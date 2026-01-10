"""
Модуль загрузки данных в базу данных
"""

import pandas as pd
from typing import Dict, Any
from sqlalchemy.orm import Session
import logging

from app.models import User, Chat, Channel, Message

logger = logging.getLogger(__name__)


class DataLoader:
    """Загрузка данных в БД"""
    
    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.stats = {'created': 0, 'skipped': 0, 'errors': 0}
        self.errors = []
    
    def load_users(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Загрузка пользователей"""
        logger.info(f"Загрузка {len(df)} пользователей")
        
        for _, row in df.iterrows():
            try:
                # Проверка существования по телефону
                existing = self.db_session.query(User).filter(User.phone == row['phone']).first()
                if existing:
                    self.stats['skipped'] += 1
                    logger.debug(f"Пропущен пользователь (телефон существует): {row['phone']}")
                    continue
                
                # Проверка существования по email (если указан)
                if row.get('email'):
                    existing = self.db_session.query(User).filter(User.email == row['email']).first()
                    if existing:
                        self.stats['skipped'] += 1
                        logger.debug(f"Пропущен пользователь (email существует): {row['email']}")
                        continue
                
                # Проверка существования по username (если указан)
                if row.get('username'):
                    existing = self.db_session.query(User).filter(User.username == row['username']).first()
                    if existing:
                        self.stats['skipped'] += 1
                        logger.debug(f"Пропущен пользователь (username существует): {row['username']}")
                        continue
                
                # Создание нового пользователя
                user = User(**row.to_dict())
                self.db_session.add(user)
                # Коммит после каждой записи, чтобы не терять данные при ошибках
                self.db_session.commit()
                self.stats['created'] += 1
                
            except Exception as e:
                # Откат только текущей транзакции
                self.db_session.rollback()
                self.stats['errors'] += 1
                error_msg = str(e)
                self.errors.append({'entity': 'user', 'data': row.to_dict(), 'error': error_msg})
                logger.error(f"Ошибка загрузки пользователя {row.get('phone', 'unknown')}: {error_msg}")
                # Продолжаем обработку следующих записей
        
        logger.info(f"Загружено: создано {self.stats['created']}, пропущено {self.stats['skipped']}, ошибок {self.stats['errors']}")
        return self.stats
    
    def load_messages(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Загрузка сообщений"""
        logger.info(f"Загрузка {len(df)} сообщений")
        
        for _, row in df.iterrows():
            try:
                # Проверка отправителя
                sender = self.db_session.query(User).filter(User.id == row['sender_id']).first()
                if not sender:
                    self.stats['errors'] += 1
                    self.errors.append({'entity': 'message', 'data': row.to_dict(), 'error': 'Отправитель не найден'})
                    continue
                
                # Проверка чата или канала
                if row.get('chat_id'):
                    chat = self.db_session.query(Chat).filter(Chat.id == row['chat_id']).first()
                    if not chat:
                        self.stats['errors'] += 1
                        self.errors.append({'entity': 'message', 'data': row.to_dict(), 'error': 'Чат не найден'})
                        continue
                
                if row.get('channel_id'):
                    channel = self.db_session.query(Channel).filter(Channel.id == row['channel_id']).first()
                    if not channel:
                        self.stats['errors'] += 1
                        self.errors.append({'entity': 'message', 'data': row.to_dict(), 'error': 'Канал не найден'})
                        continue
                
                # Создание сообщения
                message = Message(**row.to_dict())
                self.db_session.add(message)
                self.db_session.commit()
                self.stats['created'] += 1
            except Exception as e:
                self.db_session.rollback()
                self.stats['errors'] += 1
                self.errors.append({'entity': 'message', 'data': row.to_dict(), 'error': str(e)})
                logger.error(f"Ошибка загрузки сообщения: {e}")
        
        logger.info(f"Загружено: создано {self.stats['created']}, ошибок {self.stats['errors']}")
        return self.stats
    
    def load_chats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Загрузка чатов"""
        logger.info(f"Загрузка {len(df)} чатов")
        
        for _, row in df.iterrows():
            try:
                existing = self.db_session.query(Chat).filter(Chat.id == row['id']).first()
                if existing:
                    self.stats['skipped'] += 1
                    continue
                
                chat = Chat(**row.to_dict())
                self.db_session.add(chat)
                self.db_session.commit()
                self.stats['created'] += 1
            except Exception as e:
                self.db_session.rollback()
                self.stats['errors'] += 1
                self.errors.append({'entity': 'chat', 'data': row.to_dict(), 'error': str(e)})
                logger.error(f"Ошибка загрузки чата: {e}")
        
        logger.info(f"Загружено: создано {self.stats['created']}, пропущено {self.stats['skipped']}, ошибок {self.stats['errors']}")
        return self.stats
    
    def load_channels(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Загрузка каналов"""
        logger.info(f"Загрузка {len(df)} каналов")
        
        for _, row in df.iterrows():
            try:
                existing = self.db_session.query(Channel).filter(Channel.id == row['id']).first()
                if existing:
                    self.stats['skipped'] += 1
                    continue
                
                channel = Channel(**row.to_dict())
                self.db_session.add(channel)
                self.db_session.commit()
                self.stats['created'] += 1
            except Exception as e:
                self.db_session.rollback()
                self.stats['errors'] += 1
                self.errors.append({'entity': 'channel', 'data': row.to_dict(), 'error': str(e)})
                logger.error(f"Ошибка загрузки канала: {e}")
        
        logger.info(f"Загружено: создано {self.stats['created']}, пропущено {self.stats['skipped']}, ошибок {self.stats['errors']}")
        return self.stats
    
    def get_stats(self):
        return self.stats
    
    def get_errors(self):
        return self.errors
