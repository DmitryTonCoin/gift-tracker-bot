"""
Точка входа FastAPI-бэкенда.
Запуск: uvicorn backend.main:app --reload --port 8000
"""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.api.routes import router
from database.db import init_db

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# Путь к директории с HTML-шаблонами
TEMPLATES_DIR = Path(__file__).parent / "templates"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle-менеджер приложения.
    Код до yield — выполняется при старте.
    Код после yield — выполняется при остановке.
    """
    logger.info("🚀 Starting Gift Tracker Backend...")

    # Инициализируем базу данных при старте
    await init_db()

    logger.info("✅ Backend ready!")
    yield

    logger.info("👋 Shutting down...")


# Создаём приложение FastAPI
app = FastAPI(
    title="Telegram Gift Tracker API",
    description="API для трекера инвестиций в коллекционные подарки Telegram",
    version="1.0.0",
    lifespan=lifespan,
)

# Настройка CORS — разрешаем запросы из Telegram Mini App
# В продакшене замените "*" на конкретный домен
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роуты API
app.include_router(router)


# ─── Маршруты для Mini App ───────────────────────────────────────────────────

@app.get("/")
async def serve_mini_app():
    """
    Отдаёт главную страницу Mini App.
    Telegram открывает этот URL в WebView.
    """
    index_path = TEMPLATES_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"error": "index.html not found", "path": str(index_path)}


@app.get("/health")
async def health_check():
    """Эндпоинт для проверки работоспособности сервиса."""
    return {"status": "ok", "service": "Gift Tracker Backend"}
