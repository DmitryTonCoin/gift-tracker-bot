import os
import logging
import asyncio
from threading import Thread
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
import uvicorn

# Импортируем функции запуска бота из твоих папок
from bot.main import main as start_bot

# Настраиваем логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создаем FastAPI приложение
app = FastAPI()
LANDING_PATH = Path(__file__).parent / "backend" / "templates" / "index.html"

# Простой эндпоинт для проверки здоровья
@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/")
async def root():
    return FileResponse(LANDING_PATH)

# Функция для запуска бота в отдельном потоке
def run_bot():
    asyncio.run(start_bot())

@app.on_event("startup")
async def startup_event():
    # Запускаем бота в фоновом потоке при старте FastAPI
    thread = Thread(target=run_bot, daemon=True)
    thread.start()
    logger.info("Bot thread started")

# Точка входа, если файл запускают напрямую
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)