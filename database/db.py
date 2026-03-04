"""
Подключение к базе данных и управление сессиями.
Используем асинхронный движок SQLAlchemy + aiosqlite.
"""

import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from database.models import Base

# Загружаем переменные окружения из файла .env
load_dotenv()

# URL базы данных берём из .env, с fallback на локальный SQLite
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///gifts.db"
)

# Создаём асинхронный движок
# echo=True выводит все SQL-запросы в консоль (удобно при разработке)
engine = create_async_engine(
    DATABASE_URL,
    echo=False,       # Поставьте True для отладки SQL
    future=True,
)

# Фабрика асинхронных сессий
# expire_on_commit=False — объекты остаются доступны после коммита
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db() -> None:
    """
    Создаёт все таблицы в базе данных.
    Вызывается при старте приложения.
    При повторном вызове уже существующие таблицы не пересоздаются.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("[DB] Database initialized successfully")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency для FastAPI — возвращает сессию БД.

    Использование в роутере:
        async def my_endpoint(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    Контекстный менеджер для использования сессии вне FastAPI
    (например, в боте или парсерах).

    Использование:
        async with get_db_context() as db:
            result = await db.execute(...)
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
