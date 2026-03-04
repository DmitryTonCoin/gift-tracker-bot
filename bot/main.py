"""
Точка входа для Telegram-бота.
Запуск: python -m bot.main
"""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

from bot.handlers import start

# Загружаем .env файл
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    """Главная функция запуска бота."""

    # Получаем токен из переменной окружения
    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        raise ValueError(
            "BOT_TOKEN не найден! Создайте файл .env с токеном бота.\n"
            "Получить токен: @BotFather → /newbot"
        )

    # Создаём экземпляр бота
    # DefaultBotProperties позволяет задать дефолтный parse_mode для всех сообщений
    bot = Bot(
        token=bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    # Диспетчер управляет маршрутизацией обновлений
    dp = Dispatcher()

    # Регистрируем роутеры с обработчиками
    dp.include_router(start.router)

    logger.info("🤖 Bot starting...")

    try:
        # Запускаем polling — бот начинает получать обновления от Telegram
        # skip_updates=True — пропускаем накопившиеся обновления при старте
        await dp.start_polling(bot, skip_updates=True)
    finally:
        # Корректно закрываем сессию при остановке
        await bot.session.close()
        logger.info("👋 Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())
