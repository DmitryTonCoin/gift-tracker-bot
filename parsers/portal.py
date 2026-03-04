"""
Парсер для маркетплейса Portal (https://portal.ton/)
Статус: ЗАГЛУШКА — возвращает тестовые данные.

=== КАК БУДЕТ РАБОТАТЬ РЕАЛЬНЫЙ ПАРСЕР ===

Portal предположительно имеет REST API для NFT/подарков.
Предполагаемый алгоритм получения цены:

1. Формируем URL запроса:
   - Возможный API endpoint: https://portal.ton/api/v1/nft/{gift_identifier}
   - Или поиск: https://portal.ton/api/v1/listings?collection={collection_name}&id={number}

2. Извлекаем идентификатор:
   - Из "ToyBear-48792" → collection="ToyBear", number=48792

3. Парсим ответ:
   - Ищем поле "floor_price" или "min_price" или "listing[0].price"
   - Конвертируем из наноТОН в ТОН (делим на 1_000_000_000)

4. Fallback через HTML:
   - URL: https://portal.ton/collection/ToyBear/48792
   - Селектор BeautifulSoup: soup.select_one(".price-tag .value")
   - или: soup.find("span", {"data-testid": "nft-price"})

Пример будущего кода (раскомментировать когда будет API):

    async def get_current_price(self, gift_identifier: str) -> Optional[float]:
        collection, number = self._parse_identifier(gift_identifier)
        url = f"https://portal.ton/api/v1/nft/{collection}/{number}"
        data = await self.fetch_json(url)
        if data and "price" in data:
            return float(data["price"]) / 1_000_000_000
        return None
"""

import logging
import random
from typing import Optional

from parsers.base_parser import BaseParser

logger = logging.getLogger(__name__)


class PortalParser(BaseParser):
    """Парсер маркетплейса Portal.ton."""

    market_name = "portal"
    base_url = "https://portal.ton"

    def _parse_identifier(self, gift_identifier: str) -> tuple[str, str]:
        """
        Разбивает идентификатор на коллекцию и номер.
        "ToyBear-48792" → ("ToyBear", "48792")
        """
        parts = gift_identifier.rsplit("-", 1)
        if len(parts) == 2:
            return parts[0], parts[1]
        return gift_identifier, ""

    async def get_current_price(self, gift_identifier: str) -> Optional[float]:
        """
        [ЗАГЛУШКА] Получить текущую цену на Portal.ton.

        В реальной версии здесь будет:
        1. Запрос к API Portal
        2. Парсинг HTML если API недоступен
        3. Кэширование результата

        Сейчас возвращает случайную цену в диапазоне 5-50 TON
        для демонстрации работы интерфейса.
        """
        logger.info(f"[Portal] Getting price for: {gift_identifier}")

        # === ЗАГЛУШКА ===
        # Имитируем задержку сети
        # await asyncio.sleep(0.5)

        # Возвращаем случайную цену для тестирования
        return round(random.uniform(5.0, 50.0), 2)

        # === РЕАЛЬНЫЙ КОД (раскомментировать позже) ===
        # collection, number = self._parse_identifier(gift_identifier)
        # url = f"{self.base_url}/api/v1/listings/{collection}/{number}"
        # data = await self.fetch_json(url)
        # if data:
        #     price_nano = data.get("min_price") or data.get("floor_price")
        #     if price_nano:
        #         return float(price_nano) / 1_000_000_000
        # return None
