"""
Базовый класс для всех парсеров маркетплейсов.
Каждый конкретный парсер наследуется от BaseParser и реализует
методы получения цен для своего маркета.
"""

import logging
from abc import ABC, abstractmethod
from typing import Optional

import aiohttp

logger = logging.getLogger(__name__)


class BaseParser(ABC):
    """
    Абстрактный базовый класс парсера.

    Архитектура:
    - Каждый маркетплейс имеет свой класс-парсер
    - Все парсеры реализуют единый интерфейс (get_current_price)
    - Это позволяет легко добавлять новые маркеты, не меняя остальной код
    """

    # Название маркета — переопределить в каждом подклассе
    market_name: str = "base"

    # Базовый URL маркетплейса
    base_url: str = ""

    def __init__(self):
        # Общий HTTP-сессия для всех запросов парсера
        # Создаётся при первом использовании
        self._session: Optional[aiohttp.ClientSession] = None

    async def get_session(self) -> aiohttp.ClientSession:
        """Возвращает HTTP-сессию, создавая её при необходимости."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers={
                    # Имитируем браузер, чтобы не получить бан
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 Safari/537.36"
                    ),
                    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
                },
                timeout=aiohttp.ClientTimeout(total=30),
            )
        return self._session

    async def close(self) -> None:
        """Закрывает HTTP-сессию. Вызывать при завершении работы."""
        if self._session and not self._session.closed:
            await self._session.close()

    @abstractmethod
    async def get_current_price(self, gift_identifier: str) -> Optional[float]:
        """
        Получить текущую цену подарка на маркетплейсе.

        Args:
            gift_identifier: Уникальный идентификатор подарка,
                             например "ToyBear-48792"

        Returns:
            Цена в TON или None, если не удалось получить
        """
        pass

    async def fetch_html(self, url: str) -> Optional[str]:
        """
        Вспомогательный метод для получения HTML-страницы.

        Args:
            url: URL страницы

        Returns:
            HTML-текст или None при ошибке
        """
        session = await self.get_session()
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.text()
                else:
                    logger.warning(
                        f"[{self.market_name}] HTTP {response.status} for {url}"
                    )
                    return None
        except aiohttp.ClientError as e:
            logger.error(f"[{self.market_name}] Request failed: {e}")
            return None

    async def fetch_json(self, url: str, params: dict = None) -> Optional[dict]:
        """
        Вспомогательный метод для получения JSON-ответа от API.

        Args:
            url: URL API-эндпоинта
            params: Query-параметры запроса

        Returns:
            Словарь с данными или None при ошибке
        """
        session = await self.get_session()
        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.warning(
                        f"[{self.market_name}] HTTP {response.status} for {url}"
                    )
                    return None
        except (aiohttp.ClientError, Exception) as e:
            logger.error(f"[{self.market_name}] JSON request failed: {e}")
            return None
