"""
Сервис аналитики — расчёт прибыли/убытков и агрегация данных с маркетов.
Здесь живёт вся бизнес-логика, отдельно от HTTP-слоя.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import MarketPrice, Purchase
from parsers.getgems import GetgemsParser
from parsers.mrkt import MrktParser
from parsers.portal import PortalParser
from parsers.tonnel import TonnelParser

logger = logging.getLogger(__name__)

# Реестр всех парсеров. Добавлять новые маркеты сюда.
PARSERS = {
    "portal": PortalParser(),
    "mrkt": MrktParser(),
    "getgems": GetgemsParser(),
    "tonnel": TonnelParser(),
}


def extract_identifier_from_link(link: str) -> str:
    """
    Извлекает идентификатор подарка из ссылки.

    Примеры:
    - "t.me/nft/ToyBear-48792"     → "ToyBear-48792"
    - "https://t.me/nft/ToyBear-48792" → "ToyBear-48792"
    - "ToyBear-48792"              → "ToyBear-48792" (уже идентификатор)
    """
    link = link.strip()

    # Убираем протокол
    for prefix in ("https://", "http://"):
        if link.startswith(prefix):
            link = link[len(prefix):]

    # Разбиваем по "/" и берём последний непустой сегмент
    parts = [p for p in link.split("/") if p]
    return parts[-1] if parts else link


async def fetch_and_save_prices(
    db: AsyncSession,
    gift_identifier: str
) -> dict[str, Optional[float]]:
    """
    Запрашивает цены со всех маркетов параллельно и сохраняет в БД.

    Args:
        db: Асинхронная сессия БД
        gift_identifier: Идентификатор подарка

    Returns:
        Словарь {market_name: price}
    """
    # Запускаем все парсеры параллельно
    tasks = {
        name: asyncio.create_task(parser.get_current_price(gift_identifier))
        for name, parser in PARSERS.items()
    }

    results = {}
    now = datetime.utcnow()

    for market_name, task in tasks.items():
        try:
            price = await task
            results[market_name] = price

            # Сохраняем в БД (даже если price = None — это тоже данные)
            market_price = MarketPrice(
                gift_identifier=gift_identifier,
                market_name=market_name,
                price=price,
                timestamp=now,
            )
            db.add(market_price)

        except Exception as e:
            logger.error(f"Error fetching price from {market_name}: {e}")
            results[market_name] = None

    await db.commit()
    return results


async def get_latest_prices(
    db: AsyncSession,
    gift_identifier: str
) -> dict[str, Optional[float]]:
    """
    Получает самые свежие цены из БД (без запросов к маркетам).

    Если в БД нет данных — возвращает None для каждого маркета.
    """
    result = {}

    for market_name in PARSERS.keys():
        # Берём последнюю запись для этого подарка и маркета
        query = (
            select(MarketPrice)
            .where(
                MarketPrice.gift_identifier == gift_identifier,
                MarketPrice.market_name == market_name,
            )
            .order_by(desc(MarketPrice.timestamp))
            .limit(1)
        )
        row = (await db.execute(query)).scalar_one_or_none()
        result[market_name] = row.price if row else None

    return result


async def get_price_history(
    db: AsyncSession,
    gift_identifier: str,
    market_name: str,
    days: int = 7
) -> list[dict]:
    """
    Возвращает историю цен за последние N дней для графика.

    Args:
        db: Сессия БД
        gift_identifier: Идентификатор подарка
        market_name: Название маркета
        days: Количество дней истории

    Returns:
        Список словарей [{"timestamp": "...", "price": 12.5}, ...]
    """
    since = datetime.utcnow() - timedelta(days=days)

    query = (
        select(MarketPrice)
        .where(
            MarketPrice.gift_identifier == gift_identifier,
            MarketPrice.market_name == market_name,
            MarketPrice.timestamp >= since,
        )
        .order_by(MarketPrice.timestamp)
    )
    rows = (await db.execute(query)).scalars().all()

    return [
        {"timestamp": row.timestamp.isoformat(), "price": row.price}
        for row in rows
        if row.price is not None
    ]


def calculate_profit_loss(
    purchase_price: float,
    current_prices: dict[str, Optional[float]]
) -> dict:
    """
    Рассчитывает прибыль/убыток относительно текущих рыночных цен.

    Args:
        purchase_price: Цена покупки в TON
        current_prices: Словарь {market_name: price}

    Returns:
        Словарь с аналитикой
    """
    valid_prices = [p for p in current_prices.values() if p is not None]

    if not valid_prices:
        return {
            "purchase_price": purchase_price,
            "avg_market_price": None,
            "min_market_price": None,
            "max_market_price": None,
            "profit_loss_avg": None,
            "profit_loss_pct_avg": None,
            "status": "no_data",
        }

    avg_price = sum(valid_prices) / len(valid_prices)
    min_price = min(valid_prices)
    max_price = max(valid_prices)

    profit_loss = avg_price - purchase_price
    profit_pct = (profit_loss / purchase_price) * 100 if purchase_price > 0 else 0

    return {
        "purchase_price": purchase_price,
        "avg_market_price": round(avg_price, 4),
        "min_market_price": round(min_price, 4),
        "max_market_price": round(max_price, 4),
        "profit_loss_avg": round(profit_loss, 4),
        "profit_loss_pct_avg": round(profit_pct, 2),
        # "profit" — в плюсе, "loss" — в минусе, "breakeven" — в ноль
        "status": "profit" if profit_loss > 0.01 else ("loss" if profit_loss < -0.01 else "breakeven"),
    }
