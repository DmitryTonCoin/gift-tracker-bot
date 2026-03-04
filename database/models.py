"""
Модели базы данных SQLAlchemy для трекера подарков.
Используем декларативный стиль с аннотациями типов (SQLAlchemy 2.0+).
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    BigInteger, DateTime, Float, Index, Integer,
    String, func
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Базовый класс для всех моделей."""
    pass


class Purchase(Base):
    """
    Таблица purchases — хранит информацию о покупках пользователя.
    Каждая строка = один купленный подарок.
    """
    __tablename__ = "purchases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Название подарка, как его видит пользователь (например, "Toy Bear #48792")
    gift_name: Mapped[str] = mapped_column(String(255), nullable=False)

    # Уникальный идентификатор подарка для поиска на маркетах.
    # Извлекается из ссылки вида t.me/nft/ToyBear-48792 → "ToyBear-48792"
    gift_identifier: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    # Дата и время покупки (указывает пользователь)
    purchase_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    # Цена покупки в TON
    purchase_price: Mapped[float] = mapped_column(Float, nullable=False)

    # Telegram ID пользователя (для будущей мультипользовательности)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)

    # Автоматическая метка времени создания записи
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    def to_dict(self) -> dict:
        """Сериализация в словарь для JSON-ответов API."""
        return {
            "id": self.id,
            "gift_name": self.gift_name,
            "gift_identifier": self.gift_identifier,
            "purchase_date": self.purchase_date.isoformat(),
            "purchase_price": self.purchase_price,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Purchase id={self.id} gift='{self.gift_name}' price={self.purchase_price}>"


class MarketPrice(Base):
    """
    Таблица market_prices — хранит исторические данные цен с маркетплейсов.
    Каждый раз, когда парсер получает цену — создаётся новая строка.
    Это позволяет строить графики истории цен.
    """
    __tablename__ = "market_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Идентификатор подарка (связь с purchases.gift_identifier)
    gift_identifier: Mapped[str] = mapped_column(String(255), nullable=False)

    # Название маркетплейса: "portal", "mrkt", "getgems", "tonnel"
    market_name: Mapped[str] = mapped_column(String(50), nullable=False)

    # Цена подарка на маркете в TON в момент получения
    price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Время, когда парсер получил эту цену
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)

    # Автоматическая метка времени создания записи в БД
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    def to_dict(self) -> dict:
        """Сериализация в словарь для JSON-ответов API."""
        return {
            "id": self.id,
            "gift_identifier": self.gift_identifier,
            "market_name": self.market_name,
            "price": self.price,
            "timestamp": self.timestamp.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"<MarketPrice gift='{self.gift_identifier}' "
            f"market='{self.market_name}' price={self.price}>"
        )


# Составные индексы для быстрого поиска последних цен по подарку и маркету
Index(
    "ix_market_prices_gift_market_timestamp",
    MarketPrice.gift_identifier,
    MarketPrice.market_name,
    MarketPrice.timestamp,
)
