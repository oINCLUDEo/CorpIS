"""
Модуль трансформации и валидации данных
"""

import pandas as pd
import re
import uuid
from typing import Any
import logging

logger = logging.getLogger(__name__)


class DataTransformer:
    """Трансформация и валидация данных"""
    
    # Маппинги для нормализации
    MESSAGE_TYPES = {
        'текст': 'text', 'text': 'text',
        'изображение': 'image', 'image': 'image', 'картинка': 'image', 'фото': 'image',
        'видео': 'video', 'video': 'video',
        'документ': 'document', 'document': 'document',
        'аудио': 'audio', 'audio': 'audio',
        'стикер': 'sticker', 'sticker': 'sticker',
        'голосовое': 'voice', 'voice': 'voice', 'голос': 'voice',
    }
    
    CHAT_TYPES = {
        'личный': 'private', 'private': 'private', 'приватный': 'private',
        'группа': 'group', 'group': 'group', 'групповой': 'group',
    }
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def normalize_phone(self, phone: Any) -> str:
        """Нормализация телефона"""
        if pd.isna(phone):
            return None
        
        phone = str(phone).strip()
        phone = re.sub(r'[^\d+]', '', phone)  # Оставляем только цифры и +
        
        if not phone.startswith('+'):
            if phone.startswith('8') and len(phone) == 11:
                phone = '+7' + phone[1:]
            elif phone.startswith('7') and len(phone) == 11:
                phone = '+' + phone
            else:
                phone = '+7' + phone
        
        return phone if re.match(r'^\+\d{10,15}$', phone) else None
    
    def normalize_email(self, email: Any) -> str:
        """Валидация email"""
        if pd.isna(email):
            return None
        
        email = str(email).strip().lower()
        if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            return email
        return None
    
    def normalize_message_type(self, msg_type: Any) -> str:
        """Нормализация типа сообщения"""
        if pd.isna(msg_type):
            return None
        
        msg_type = str(msg_type).strip().lower()
        return self.MESSAGE_TYPES.get(msg_type)
    
    def normalize_chat_type(self, chat_type: Any) -> str:
        """Нормализация типа чата"""
        if pd.isna(chat_type):
            return None
        
        chat_type = str(chat_type).strip().lower()
        return self.CHAT_TYPES.get(chat_type)
    
    def parse_bool(self, value: Any) -> bool:
        """Парсинг булевого значения"""
        if pd.isna(value):
            return False
        
        if isinstance(value, bool):
            return value
        
        value_str = str(value).strip().lower()
        return value_str in ['true', '1', 'yes', 'да', 'y']
    
    def transform_users(self, df: pd.DataFrame) -> tuple:
        """Трансформация пользователей"""
        errors = []
        result = []
        
        # Проверка обязательных колонок
        if 'phone' not in df.columns or 'password_hash' not in df.columns:
            errors.append({'row': None, 'field': 'columns', 'error': 'Отсутствуют обязательные колонки'})
            return pd.DataFrame(), errors
        
        df.columns = df.columns.str.strip().str.lower()
        
        for idx, row in df.iterrows():
            # Валидация телефона
            phone = self.normalize_phone(row.get('phone'))
            if not phone:
                errors.append({'row': idx + 2, 'field': 'phone', 'error': f'Некорректный телефон: {row.get("phone")}'})
                continue
            
            # Валидация email
            email = self.normalize_email(row.get('email'))
            if 'email' in row and not pd.isna(row.get('email')) and not email:
                self.warnings.append({'row': idx + 2, 'field': 'email', 'warning': f'Некорректный email: {row.get("email")}'})
            
            # Проверка password_hash
            password_hash = str(row.get('password_hash', '')).strip()
            if not password_hash or password_hash.lower() == 'nan' or password_hash == '':
                errors.append({'row': idx + 2, 'field': 'password_hash', 'error': 'Пустой password_hash'})
                continue
            
            # Генерация ID
            user_id = str(row.get('id', '')).strip() if not pd.isna(row.get('id')) else f"user-{uuid.uuid4().hex[:12]}"
            
            result.append({
                'id': user_id,
                'phone': phone,
                'password_hash': password_hash,
                'username': str(row.get('username', '')).strip() if not pd.isna(row.get('username')) else None,
                'email': email,
                'display_name': str(row.get('display_name', '')).strip() if not pd.isna(row.get('display_name')) else None,
                'bio': str(row.get('bio', '')).strip() if not pd.isna(row.get('bio')) else None,
                'avatar_url': str(row.get('avatar_url', '')).strip() if not pd.isna(row.get('avatar_url')) else None,
                'is_active': self.parse_bool(row.get('is_active', True)),
            })
        
        return pd.DataFrame(result), errors + self.warnings
    
    def transform_messages(self, df: pd.DataFrame) -> tuple:
        """Трансформация сообщений"""
        errors = []
        result = []
        
        if 'sender_id' not in df.columns or 'content' not in df.columns or 'message_type' not in df.columns:
            errors.append({'row': None, 'field': 'columns', 'error': 'Отсутствуют обязательные колонки'})
            return pd.DataFrame(), errors
        
        df.columns = df.columns.str.strip().str.lower()
        
        for idx, row in df.iterrows():
            sender_id = str(row.get('sender_id', '')).strip()
            if not sender_id:
                errors.append({'row': idx + 2, 'field': 'sender_id', 'error': 'Отсутствует sender_id'})
                continue
            
            content = str(row.get('content', '')).strip()
            if not content:
                errors.append({'row': idx + 2, 'field': 'content', 'error': 'Пустое содержимое'})
                continue
            
            msg_type = self.normalize_message_type(row.get('message_type'))
            if not msg_type:
                errors.append({'row': idx + 2, 'field': 'message_type', 'error': f'Некорректный тип: {row.get("message_type")}'})
                continue
            
            chat_id = str(row.get('chat_id', '')).strip() if not pd.isna(row.get('chat_id')) else None
            channel_id = str(row.get('channel_id', '')).strip() if not pd.isna(row.get('channel_id')) else None
            
            if not chat_id and not channel_id:
                errors.append({'row': idx + 2, 'field': 'chat_id/channel_id', 'error': 'Нужен chat_id или channel_id'})
                continue
            
            if chat_id and channel_id:
                errors.append({'row': idx + 2, 'field': 'chat_id/channel_id', 'error': 'Нельзя указывать оба ID'})
                continue
            
            result.append({
                'id': f"msg-{uuid.uuid4().hex[:12]}",
                'sender_id': sender_id,
                'content': content,
                'message_type': msg_type,
                'chat_id': chat_id,
                'channel_id': channel_id,
                'reply_to_id': str(row.get('reply_to_id', '')).strip() if not pd.isna(row.get('reply_to_id')) else None,
                'is_edited': self.parse_bool(row.get('is_edited', False)),
                'is_deleted': self.parse_bool(row.get('is_deleted', False)),
            })
        
        return pd.DataFrame(result), errors
    
    def transform_chats(self, df: pd.DataFrame) -> tuple:
        """Трансформация чатов"""
        errors = []
        result = []
        
        if 'type' not in df.columns:
            errors.append({'row': None, 'field': 'columns', 'error': 'Отсутствует колонка type'})
            return pd.DataFrame(), errors
        
        df.columns = df.columns.str.strip().str.lower()
        
        for idx, row in df.iterrows():
            chat_type = self.normalize_chat_type(row.get('type'))
            if not chat_type:
                errors.append({'row': idx + 2, 'field': 'type', 'error': f'Некорректный тип: {row.get("type")}'})
                continue
            
            result.append({
                'id': str(row.get('id', '')).strip() if not pd.isna(row.get('id')) else f"chat-{uuid.uuid4().hex[:12]}",
                'type': chat_type,
                'title': str(row.get('title', '')).strip() if not pd.isna(row.get('title')) else None,
            })
        
        return pd.DataFrame(result), errors
    
    def transform_channels(self, df: pd.DataFrame) -> tuple:
        """Трансформация каналов"""
        errors = []
        result = []
        
        if 'title' not in df.columns:
            errors.append({'row': None, 'field': 'columns', 'error': 'Отсутствует колонка title'})
            return pd.DataFrame(), errors
        
        df.columns = df.columns.str.strip().str.lower()
        
        for idx, row in df.iterrows():
            title = str(row.get('title', '')).strip()
            if not title:
                errors.append({'row': idx + 2, 'field': 'title', 'error': 'Пустой title'})
                continue
            
            result.append({
                'id': str(row.get('id', '')).strip() if not pd.isna(row.get('id')) else f"channel-{uuid.uuid4().hex[:12]}",
                'title': title,
                'description': str(row.get('description', '')).strip() if not pd.isna(row.get('description')) else None,
                'is_public': self.parse_bool(row.get('is_public', True)),
            })
        
        return pd.DataFrame(result), errors
