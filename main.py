import logging
import os
import time
import uuid

from fastapi import FastAPI, Request

from app.database import create_tables
from app.routers import (
    users,
    chats,
    channels,
    messages,
    files,
    chat_members,
    channel_subscribers,
    message_types,
    file_types,
)


# ----------------- ЛОГИРОВАНИЕ -----------------
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "api.log")

logger = logging.getLogger("api_logger")
logger.setLevel(logging.INFO)

if not logger.handlers:
    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s",
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)


app = FastAPI(
    title="CorpIS API",
    description="API для CRUD операций с базой данных мессенджера",
    version="1.0.0",
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware для ведения журнала всех HTTP‑запросов."""
    request_id = uuid.uuid4().hex[:8]
    start_time = time.time()

    client_host = request.client.host if request.client else "-"
    logger.info(
        f"[{request_id}] START {request.method} {request.url.path} "
        f"from {client_host}"
    )

    try:
        response = await call_next(request)
    except Exception:
        logger.exception(f"[{request_id}] ERROR while processing request")
        raise

    process_time_ms = (time.time() - start_time) * 1000
    logger.info(
        f"[{request_id}] END {request.method} {request.url.path} "
        f"status={response.status_code} time={process_time_ms:.2f}ms"
    )

    response.headers["X-Process-Time-ms"] = f"{process_time_ms:.2f}"
    response.headers["X-Request-ID"] = request_id
    return response


# Подключение роутеров
app.include_router(users.router)
app.include_router(chats.router)
app.include_router(channels.router)
app.include_router(messages.router)
app.include_router(files.router)
app.include_router(chat_members.router)
app.include_router(channel_subscribers.router)
app.include_router(message_types.router)
app.include_router(file_types.router)


@app.on_event("startup")
async def startup_event():
    """Создание таблиц при запуске приложения"""
    create_tables()


@app.get("/")
async def root():
    return {
        "message": "Telegram API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "users": "/users",
            "chats": "/chats",
            "channels": "/channels",
            "messages": "/messages",
            "files": "/files",
            "chat_members": "/chat-members",
            "channel_subscribers": "/channel-subscribers",
            "message_types": "/message-types",
            "file_types": "/file-types",
        },
    }
