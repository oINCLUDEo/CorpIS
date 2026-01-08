-- Создание справочников (key-value таблицы)
CREATE TABLE IF NOT EXISTS message_types (
    key VARCHAR(20) PRIMARY KEY,
    value VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS file_types (
    key VARCHAR(20) PRIMARY KEY,
    value VARCHAR(50) NOT NULL
);

-- Основные таблицы
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(50) PRIMARY KEY,
    username VARCHAR(50) UNIQUE,
    phone VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    display_name VARCHAR(100),
    bio TEXT,
    avatar_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS chats (
    id VARCHAR(50) PRIMARY KEY,
    type VARCHAR(20) NOT NULL CHECK (type IN ('private', 'group')),
    title VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS channels (
    id VARCHAR(50) PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_public BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS messages (
    id VARCHAR(50) PRIMARY KEY,
    chat_id VARCHAR(50),
    channel_id VARCHAR(50),
    sender_id VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    message_type VARCHAR(20) NOT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reply_to_id VARCHAR(50),
    is_edited BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,

    -- Ограничения для обеспечения либо chat_id, либо channel_id
    CONSTRAINT chk_chat_channel CHECK (
        (chat_id IS NULL AND channel_id IS NOT NULL) OR
        (chat_id IS NOT NULL AND channel_id IS NULL)
    )
);

CREATE TABLE IF NOT EXISTS files (
    id VARCHAR(50) PRIMARY KEY,
    uploader_id VARCHAR(50) NOT NULL,
    file_url TEXT NOT NULL,
    file_type VARCHAR(20) NOT NULL,
    file_size INTEGER NOT NULL CHECK (file_size >= 0),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    message_id VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS chat_members (
    id VARCHAR(50) PRIMARY KEY,
    chat_id VARCHAR(50) NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(chat_id, user_id)
);

CREATE TABLE IF NOT EXISTS channel_subscribers (
    id VARCHAR(50) PRIMARY KEY,
    channel_id VARCHAR(50) NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(channel_id, user_id)
);

-- Создание индексов для ускорения запросов
CREATE INDEX idx_messages_chat_id ON messages(chat_id);
CREATE INDEX idx_messages_channel_id ON messages(channel_id);
CREATE INDEX idx_messages_sender_id ON messages(sender_id);
CREATE INDEX idx_messages_sent_at ON messages(sent_at);
CREATE INDEX idx_files_uploader_id ON files(uploader_id);
CREATE INDEX idx_files_message_id ON files(message_id);
CREATE INDEX idx_chat_members_user_id ON chat_members(user_id);
CREATE INDEX idx_channel_subscribers_user_id ON channel_subscribers(user_id);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_last_seen ON users(last_seen);

-- Создание внешних ключей
ALTER TABLE messages ADD CONSTRAINT fk_messages_chat
    FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE;

ALTER TABLE messages ADD CONSTRAINT fk_messages_channel
    FOREIGN KEY (channel_id) REFERENCES channels(id) ON DELETE CASCADE;

ALTER TABLE messages ADD CONSTRAINT fk_messages_sender
    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE;

ALTER TABLE messages ADD CONSTRAINT fk_messages_reply
    FOREIGN KEY (reply_to_id) REFERENCES messages(id) ON DELETE SET NULL;

ALTER TABLE messages ADD CONSTRAINT fk_messages_message_type
    FOREIGN KEY (message_type) REFERENCES message_types(key) ON DELETE RESTRICT;

ALTER TABLE files ADD CONSTRAINT fk_files_uploader
    FOREIGN KEY (uploader_id) REFERENCES users(id) ON DELETE CASCADE;

ALTER TABLE files ADD CONSTRAINT fk_files_message
    FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE;

ALTER TABLE files ADD CONSTRAINT fk_files_file_type
    FOREIGN KEY (file_type) REFERENCES file_types(key) ON DELETE RESTRICT;

ALTER TABLE chat_members ADD CONSTRAINT fk_chat_members_chat
    FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE;

ALTER TABLE chat_members ADD CONSTRAINT fk_chat_members_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;

ALTER TABLE channel_subscribers ADD CONSTRAINT fk_channel_subscribers_channel
    FOREIGN KEY (channel_id) REFERENCES channels(id) ON DELETE CASCADE;

ALTER TABLE channel_subscribers ADD CONSTRAINT fk_channel_subscribers_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;

-- Комментарии к таблицам
COMMENT ON TABLE users IS 'Пользователи мессенджера';
COMMENT ON TABLE chats IS 'Чаты (личные и групповые)';
COMMENT ON TABLE channels IS 'Каналы для broadcast-рассылок';
COMMENT ON TABLE messages IS 'Сообщения пользователей';
COMMENT ON TABLE files IS 'Загруженные файлы';
COMMENT ON TABLE chat_members IS 'Участники чатов (связь многие-ко-многим)';
COMMENT ON TABLE channel_subscribers IS 'Подписчики каналов (связь многие-ко-многим)';
COMMENT ON TABLE message_types IS 'Справочник типов сообщений (key-value)';
COMMENT ON TABLE file_types IS 'Справочник типов файлов (key-value)';