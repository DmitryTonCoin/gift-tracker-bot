"""
Обработчик команды /start и основные команды бота.
"""

import os

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)

router = Router()

# URL Mini App берём из переменной окружения
# Для локальной разработки используем ngrok или localhost
MINI_APP_URL = os.getenv("MINI_APP_URL", "http://localhost:8000")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """
    Обработчик команды /start.

    Отправляет приветственное сообщение и кнопку для открытия Mini App.
    WebAppInfo — специальный тип кнопки в Telegram, который открывает
    встроенный браузер с указанным URL.
    """
    user_name = message.from_user.first_name or "друг"

    # Формируем InlineKeyboard с кнопкой Web App
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎁 Открыть трекер подарков",
                    # WebAppInfo — открывает Mini App внутри Telegram
                    # URL должен быть HTTPS в продакшене!
                    # Для разработки используйте ngrok: ngrok http 8000
                    web_app=WebAppInfo(url=MINI_APP_URL),
                )
            ],
        ]
    )

    await message.answer(
        text=(
            f"👋 Привет, {user_name}!\n\n"
            "🎁 <b>Gift Tracker</b> — твой персональный трекер инвестиций "
            "в коллекционные подарки Telegram.\n\n"
            "📊 Что умеет приложение:\n"
            "• Добавлять купленные подарки\n"
            "• Отслеживать цены на 4 маркетах (Portal, Mrkt, Getgems, Tonnel)\n"
            "• Считать прибыль/убыток\n"
            "• Показывать графики изменения цен\n\n"
            "👇 Нажми кнопку ниже, чтобы открыть приложение:"
        ),
        reply_markup=keyboard,
        parse_mode="HTML",
    )
