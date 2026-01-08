from __future__ import annotations
from pydantic import BaseModel, EmailStr, ConfigDict, Field, field_validator
from datetime import datetime
from typing import Optional, List, Union
from enum import Enum


# Enums для проверки значений
class ChatType(str, Enum):
    PRIVATE = "private"
    GROUP = "group"


class MessageTypeKey(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    DOCUMENT = "document"
    AUDIO = "audio"
    STICKER = "sticker"
    VOICE = "voice"


class FileTypeKey(str, Enum):
    JPG = "jpg"
    PNG = "png"
    MP4 = "mp4"
    PDF = "pdf"
    DOCX = "docx"
    MP3 = "mp3"
    ZIP = "zip"


# Базовые схемы (без ID и служебных полей)
class MessageTypeBase(BaseModel):
    key: MessageTypeKey
    value: str = Field(..., max_length=50)

    model_config = ConfigDict(from_attributes=True)


class FileTypeBase(BaseModel):
    key: FileTypeKey
    value: str = Field(..., max_length=50)

    model_config = ConfigDict(from_attributes=True)


class UserBase(BaseModel):
    username: Optional[str] = Field(None, max_length=50)
    phone: str = Field(..., max_length=20)
    email: Optional[EmailStr] = Field(None, max_length=100)
    display_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool = True

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        if not v.startswith('+'):
            raise ValueError('Phone number must start with +')
        if not v[1:].isdigit():
            raise ValueError('Phone number must contain only digits after +')
        return v

    model_config = ConfigDict(from_attributes=True)


class ChatBase(BaseModel):
    type: ChatType
    title: Optional[str] = Field(None, max_length=200)

    model_config = ConfigDict(from_attributes=True)


class ChannelBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: Optional[str] = None
    is_public: bool = True

    model_config = ConfigDict(from_attributes=True)


class MessageBase(BaseModel):
    content: str = Field(..., min_length=1)
    message_type: MessageTypeKey
    is_edited: bool = False
    is_deleted: bool = False

    model_config = ConfigDict(from_attributes=True)


class FileBase(BaseModel):
    file_url: str
    file_type: FileTypeKey
    file_size: int = Field(..., ge=0)

    model_config = ConfigDict(from_attributes=True)


class ChatMemberBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ChannelSubscriberBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# Схемы для создания (Create)
class MessageTypeCreate(MessageTypeBase):
    pass


class FileTypeCreate(FileTypeBase):
    pass


class UserCreate(UserBase):
    password_hash: str = Field(..., min_length=8, max_length=255)
    id: Optional[str] = Field(None, max_length=50)


class ChatCreate(ChatBase):
    id: Optional[str] = Field(None, max_length=50)


class ChannelCreate(ChannelBase):
    id: Optional[str] = Field(None, max_length=50)


class MessageCreate(MessageBase):
    chat_id: Optional[str] = Field(None, max_length=50)
    channel_id: Optional[str] = Field(None, max_length=50)
    sender_id: str = Field(..., max_length=50)
    reply_to_id: Optional[str] = Field(None, max_length=50)

    @field_validator('chat_id', 'channel_id')
    @classmethod
    def validate_chat_or_channel(cls, v, info):
        values = info.data
        if not values.get('chat_id') and not values.get('channel_id'):
            raise ValueError('Either chat_id or channel_id must be provided')
        if values.get('chat_id') and values.get('channel_id'):
            raise ValueError('Only one of chat_id or channel_id can be provided')
        return v


class FileCreate(FileBase):
    uploader_id: str = Field(..., max_length=50)
    message_id: str = Field(..., max_length=50)
    id: Optional[str] = Field(None, max_length=50)


class ChatMemberCreate(ChatMemberBase):
    chat_id: str = Field(..., max_length=50)
    user_id: str = Field(..., max_length=50)
    id: Optional[str] = Field(None, max_length=50)


class ChannelSubscriberCreate(ChannelSubscriberBase):
    channel_id: str = Field(..., max_length=50)
    user_id: str = Field(..., max_length=50)
    id: Optional[str] = Field(None, max_length=50)


# Схемы для обновления (Update)
class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = Field(None, max_length=100)
    display_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: Optional[bool] = None

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        if v and not v.startswith('+'):
            raise ValueError('Phone number must start with +')
        if v and not v[1:].isdigit():
            raise ValueError('Phone number must contain only digits after +')
        return v

    model_config = ConfigDict(from_attributes=True)


class ChatUpdate(BaseModel):
    type: Optional[ChatType] = None
    title: Optional[str] = Field(None, max_length=200)

    model_config = ConfigDict(from_attributes=True)


class ChannelUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    is_public: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)


class MessageUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1)
    message_type: Optional[MessageTypeKey] = None
    is_edited: Optional[bool] = None
    is_deleted: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)


class FileUpdate(BaseModel):
    file_url: Optional[str] = None
    file_type: Optional[FileTypeKey] = None
    file_size: Optional[int] = Field(None, ge=0)

    model_config = ConfigDict(from_attributes=True)


# Полные схемы с ID и временными метками (Response)
class MessageType(MessageTypeBase):
    pass  # Все поля уже в базе


class FileType(FileTypeBase):
    pass  # Все поля уже в базе


class User(UserBase):
    id: str
    created_at: datetime
    last_seen: datetime


class Chat(ChatBase):
    id: str
    created_at: datetime


class Channel(ChannelBase):
    id: str
    created_at: datetime


class Message(MessageBase):
    id: str
    chat_id: Optional[str]
    channel_id: Optional[str]
    sender_id: str
    sent_at: datetime
    reply_to_id: Optional[str]


class File(FileBase):
    id: str
    uploader_id: str
    message_id: str
    uploaded_at: datetime


class ChatMember(ChatMemberBase):
    id: str
    chat_id: str
    user_id: str
    joined_at: datetime


class ChannelSubscriber(ChannelSubscriberBase):
    id: str
    channel_id: str
    user_id: str
    subscribed_at: datetime


# Схемы с вложенными объектами (для детального просмотра)
class UserWithDetails(User):
    sent_messages: List[Message] = []
    uploaded_files: List[File] = []
    chat_memberships: List[ChatMember] = []
    channel_subscriptions: List[ChannelSubscriber] = []


class ChatWithDetails(Chat):
    messages: List[Message] = []
    members: List[ChatMember] = []


class ChannelWithDetails(Channel):
    messages: List[Message] = []
    subscribers: List[ChannelSubscriber] = []


class MessageWithDetails(Message):
    sender: Optional[User] = None
    chat: Optional[Chat] = None
    channel: Optional[Channel] = None
    message_type_ref: Optional[MessageType] = None
    reply_to: Optional[Message] = None
    files: List[File] = []


class FileWithDetails(File):
    uploader: Optional[User] = None
    message: Optional[Message] = None
    file_type_ref: Optional[FileType] = None


class ChatMemberWithDetails(ChatMember):
    chat: Optional[Chat] = None
    user: Optional[User] = None


class ChannelSubscriberWithDetails(ChannelSubscriber):
    channel: Optional[Channel] = None
    user: Optional[User] = None 


# Схемы для списков с пагинацией
class PaginatedResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List

    model_config = ConfigDict(from_attributes=True)


class UsersPaginated(PaginatedResponse):
    items: List[User]


class ChatsPaginated(PaginatedResponse):
    items: List[Chat]


class MessagesPaginated(PaginatedResponse):
    items: List[Message]


class FilesPaginated(PaginatedResponse):
    items: List[File]


# Схемы для авторизации
class Token(BaseModel):
    access_token: str
    token_type: str

    model_config = ConfigDict(from_attributes=True)


class TokenData(BaseModel):
    user_id: Optional[str] = None
    username: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    phone: str
    password: str

    model_config = ConfigDict(from_attributes=True)


class RegisterRequest(UserCreate):
    password: str = Field(..., min_length=6, max_length=100)

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters long')
        return v


# Схемы для статистики
class Statistics(BaseModel):
    total_users: int
    total_chats: int
    total_channels: int
    total_messages: int
    total_files: int
    active_users_last_24h: int
    messages_last_24h: int

    model_config = ConfigDict(from_attributes=True)


class UserStatistics(BaseModel):
    user_id: str
    messages_sent: int
    files_uploaded: int
    chats_count: int
    channels_subscribed: int
    last_activity: datetime

    model_config = ConfigDict(from_attributes=True)
