"""
API-роуты для Mini App.
Все эндпоинты возвращают JSON.
"""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.db import get_db
from database.models import Purchase
from services.analytics import (
    calculate_profit_loss,
    extract_identifier_from_link,
    fetch_and_save_prices,
    get_latest_prices,
    get_price_history,
)

router = APIRouter(prefix="/api")
logger = logging.getLogger(__name__)


# ─── Pydantic-схемы для валидации входящих данных ───────────────────────────

class AddPurchaseRequest(BaseModel):
    """Схема запроса для добавления новой покупки."""
    gift_name: str = Field(..., min_length=1, max_length=255, description="Название подарка")
    gift_link: str = Field(..., description="Ссылка на подарок (t.me/nft/...)")
    purchase_date: str = Field(..., description="Дата покупки в формате YYYY-MM-DD")
    purchase_price: float = Field(..., gt=0, description="Цена в TON")
    user_id: int = Field(default=0, description="Telegram ID пользователя")


# ─── Эндпоинты ───────────────────────────────────────────────────────────────

@router.post("/add_purchase")
async def add_purchase(
    body: AddPurchaseRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Добавить новую покупку подарка.

    Принимает данные о покупке, извлекает идентификатор из ссылки
    и сохраняет в базу данных.
    """
    try:
        # Извлекаем идентификатор из ссылки
        gift_identifier = extract_identifier_from_link(body.gift_link)

        # Парсим дату
        try:
            purchase_date = datetime.strptime(body.purchase_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Неверный формат даты. Используйте YYYY-MM-DD"
            )

        # Создаём запись в БД
        purchase = Purchase(
            gift_name=body.gift_name,
            gift_identifier=gift_identifier,
            purchase_date=purchase_date,
            purchase_price=body.purchase_price,
            user_id=body.user_id,
        )
        db.add(purchase)
        await db.commit()
        await db.refresh(purchase)

        logger.info(f"Added purchase: {gift_identifier} for {body.purchase_price} TON")

        return {
            "success": True,
            "message": "Покупка успешно добавлена",
            "purchase": purchase.to_dict()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding purchase: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/get_purchases")
async def get_purchases(
    user_id: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список всех покупок пользователя.

    Query param: user_id (int) — Telegram ID пользователя (0 = все)
    """
    query = select(Purchase).order_by(Purchase.created_at.desc())

    if user_id != 0:
        query = query.where(Purchase.user_id == user_id)

    result = await db.execute(query)
    purchases = result.scalars().all()

    return {
        "success": True,
        "count": len(purchases),
        "purchases": [p.to_dict() for p in purchases]
    }


@router.get("/get_analytics/{gift_identifier}")
async def get_analytics(
    gift_identifier: str,
    refresh: bool = False,
    db: AsyncSession = Depends(get_db)
):
    """
    Получить полную аналитику по конкретному подарку.

    Path param: gift_identifier — идентификатор подарка (например, ToyBear-48792)
    Query param: refresh (bool) — если True, запрашивает свежие цены с маркетов

    Возвращает:
    - Данные о покупке
    - Текущие цены со всех 4 маркетов
    - История цен за 7 дней (для графика)
    - Расчёт прибыли/убытка
    """
    # Находим покупку в БД
    query = (
        select(Purchase)
        .where(Purchase.gift_identifier == gift_identifier)
        .order_by(Purchase.created_at.desc())
        .limit(1)
    )
    purchase = (await db.execute(query)).scalar_one_or_none()

    if not purchase:
        raise HTTPException(
            status_code=404,
            detail=f"Покупка с идентификатором '{gift_identifier}' не найдена"
        )

    # Получаем цены с маркетов
    if refresh:
        # Запрашиваем свежие данные прямо сейчас
        current_prices = await fetch_and_save_prices(db, gift_identifier)
    else:
        # Берём последние сохранённые данные из БД
        current_prices = await get_latest_prices(db, gift_identifier)

        # Если данных нет вообще — загружаем впервые
        if all(v is None for v in current_prices.values()):
            current_prices = await fetch_and_save_prices(db, gift_identifier)

    # Считаем прибыль/убыток
    analytics = calculate_profit_loss(purchase.purchase_price, current_prices)

    # Получаем историю цен для графика (по всем маркетам)
    price_history = {}
    for market_name in ["portal", "mrkt", "getgems", "tonnel"]:
        price_history[market_name] = await get_price_history(
            db, gift_identifier, market_name, days=7
        )

    return {
        "success": True,
        "purchase": purchase.to_dict(),
        "current_prices": current_prices,
        "price_history": price_history,
        "analytics": analytics,
    }


@router.delete("/delete_purchase/{purchase_id}")
async def delete_purchase(
    purchase_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Удалить покупку по ID."""
    purchase = await db.get(Purchase, purchase_id)
    if not purchase:
        raise HTTPException(status_code=404, detail="Покупка не найдена")

    await db.delete(purchase)
    await db.commit()

    return {"success": True, "message": "Покупка удалена"}
