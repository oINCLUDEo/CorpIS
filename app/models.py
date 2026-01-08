from sqlalchemy import (
    Boolean, Column, ForeignKey, Integer, String, Text,
    DateTime, CheckConstraint, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class MessageType(Base):
    """Справочник типов сообщений (key-value)"""
    __tablename__ = 'message_types'

    key = Column(String(20), primary_key=True, nullable=False)
    value = Column(String(50), nullable=False)

    # Связи
    messages = relationship("Message", back_populates="message_type_ref", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<MessageType(key={self.key}, value={self.value})>"


class FileType(Base):
    """Справочник типов файлов (key-value)"""
    __tablename__ = 'file_types'

    key = Column(String(20), primary_key=True, nullable=False)
    value = Column(String(50), nullable=False)

    # Связи
    files = relationship("File", back_populates="file_type_ref", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<FileType(key={self.key}, value={self.value})>"


class User(Base):
    """Пользователи мессенджера"""
    __tablename__ = 'users'

    id = Column(String(50), primary_key=True, nullable=False)
    username = Column(String(50), unique=True, nullable=True)
    phone = Column(String(20), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)
    avatar_url = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_seen = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # Индексы
    __table_args__ = (
        Index('idx_users_phone', phone),
        Index('idx_users_email', email),
        Index('idx_users_last_seen', last_seen),
    )

    # Связи
    sent_messages = relationship("Message", back_populates="sender", foreign_keys="Message.sender_id")
    uploaded_files = relationship("File", back_populates="uploader", foreign_keys="File.uploader_id")
    chat_memberships = relationship("ChatMember", back_populates="user", cascade="all, delete-orphan")
    channel_subscriptions = relationship("ChannelSubscriber", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, phone={self.phone})>"


class Chat(Base):
    """Чаты (личные и групповые)"""
    __tablename__ = 'chats'

    id = Column(String(50), primary_key=True, nullable=False)
    type = Column(String(20), nullable=False)
    title = Column(String(200), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Ограничения
    __table_args__ = (
        CheckConstraint("type IN ('private', 'group')", name='chk_chat_type'),
    )

    # Связи
    messages = relationship("Message", back_populates="chat", cascade="all, delete-orphan")
    members = relationship("ChatMember", back_populates="chat", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Chat(id={self.id}, type={self.type}, title={self.title})>"


class Channel(Base):
    """Каналы для broadcast-рассылок"""
    __tablename__ = 'channels'

    id = Column(String(50), primary_key=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    is_public = Column(Boolean, default=True, nullable=False)

    # Связи
    messages = relationship("Message", back_populates="channel", cascade="all, delete-orphan")
    subscribers = relationship("ChannelSubscriber", back_populates="channel", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Channel(id={self.id}, title={self.title}, is_public={self.is_public})>"


class Message(Base):
    """Сообщения пользователей"""
    __tablename__ = 'messages'

    id = Column(String(50), primary_key=True, nullable=False)
    chat_id = Column(String(50), ForeignKey('chats.id', ondelete='CASCADE'), nullable=True)
    channel_id = Column(String(50), ForeignKey('channels.id', ondelete='CASCADE'), nullable=True)
    sender_id = Column(String(50), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    content = Column(Text, nullable=False)
    message_type = Column(String(20), ForeignKey('message_types.key', ondelete='RESTRICT'), nullable=False)
    sent_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    reply_to_id = Column(String(50), ForeignKey('messages.id', ondelete='SET NULL'), nullable=True)
    is_edited = Column(Boolean, default=False, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)

    # Ограничения
    __table_args__ = (
        CheckConstraint(
            "(chat_id IS NULL AND channel_id IS NOT NULL) OR (chat_id IS NOT NULL AND channel_id IS NULL)",
            name='chk_chat_channel'
        ),
        Index('idx_messages_chat_id', chat_id),
        Index('idx_messages_channel_id', channel_id),
        Index('idx_messages_sender_id', sender_id),
        Index('idx_messages_sent_at', sent_at),
    )

    # Связи
    sender = relationship("User", back_populates="sent_messages", foreign_keys=sender_id)
    chat = relationship("Chat", back_populates="messages", foreign_keys=chat_id)
    channel = relationship("Channel", back_populates="messages", foreign_keys=channel_id)
    message_type_ref = relationship("MessageType", back_populates="messages", foreign_keys=message_type)

    # Рекурсивная связь для ответов
    reply_to = relationship("Message", remote_side=id, backref="replies", foreign_keys=reply_to_id)

    # Файлы в сообщении
    files = relationship("File", back_populates="message", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Message(id={self.id}, sender={self.sender_id}, type={self.message_type})>"


class File(Base):
    """Загруженные файлы"""
    __tablename__ = 'files'

    id = Column(String(50), primary_key=True, nullable=False)
    uploader_id = Column(String(50), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    file_url = Column(Text, nullable=False)
    file_type = Column(String(20), ForeignKey('file_types.key', ondelete='RESTRICT'), nullable=False)
    file_size = Column(Integer, nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    message_id = Column(String(50), ForeignKey('messages.id', ondelete='CASCADE'), nullable=False)

    # Ограничения
    __table_args__ = (
        CheckConstraint("file_size >= 0", name='chk_file_size'),
        Index('idx_files_uploader_id', uploader_id),
        Index('idx_files_message_id', message_id),
    )

    # Связи
    uploader = relationship("User", back_populates="uploaded_files", foreign_keys=uploader_id)
    message = relationship("Message", back_populates="files", foreign_keys=message_id)
    file_type_ref = relationship("FileType", back_populates="files", foreign_keys=file_type)

    def __repr__(self):
        return f"<File(id={self.id}, type={self.file_type}, size={self.file_size})>"


class ChatMember(Base):
    """Участники чатов (связь многие-ко-многим)"""
    __tablename__ = 'chat_members'

    id = Column(String(50), primary_key=True, nullable=False)
    chat_id = Column(String(50), ForeignKey('chats.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(String(50), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    joined_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Ограничения
    __table_args__ = (
        UniqueConstraint('chat_id', 'user_id', name='uq_chat_members_chat_user'),
        Index('idx_chat_members_user_id', user_id),
    )

    # Связи
    chat = relationship("Chat", back_populates="members", foreign_keys=chat_id)
    user = relationship("User", back_populates="chat_memberships", foreign_keys=user_id)

    def __repr__(self):
        return f"<ChatMember(chat={self.chat_id}, user={self.user_id})>"


class ChannelSubscriber(Base):
    """Подписчики каналов (связь многие-ко-многим)"""
    __tablename__ = 'channel_subscribers'

    id = Column(String(50), primary_key=True, nullable=False)
    channel_id = Column(String(50), ForeignKey('channels.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(String(50), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    subscribed_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Ограничения
    __table_args__ = (
        UniqueConstraint('channel_id', 'user_id', name='uq_channel_subscribers_channel_user'),
        Index('idx_channel_subscribers_user_id', user_id),
    )

    # Связи
    channel = relationship("Channel", back_populates="subscribers", foreign_keys=channel_id)
    user = relationship("User", back_populates="channel_subscriptions", foreign_keys=user_id)

    def __repr__(self):
        return f"<ChannelSubscriber(channel={self.channel_id}, user={self.user_id})>"