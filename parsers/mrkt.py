"""
Парсер для маркетплейса Mrkt (https://mrkt.ton/ или аналог)
Статус: ЗАГЛУШКА — возвращает тестовые данные.

=== КАК БУДЕТ РАБОТАТЬ РЕАЛЬНЫЙ ПАРСЕР ===

Mrkt предположительно использует GraphQL или REST API.
Предполагаемый алгоритм:

1. Формируем запрос к API:
   - Возможный endpoint: https://api.mrkt.ton/v2/nft/price?id={gift_identifier}
   - Или GraphQL: POST https://api.mrkt.ton/graphql
     с телом: { "query": "{ nft(id: \"ToyBear-48792\") { floorPrice } }" }

2. Парсинг HTML (резервный):
   - URL: https://mrkt.ton/nft/{gift_identifier}
   - CSS-селекторы для поиска цены:
     * soup.select_one("[data-price]")
     * soup.find("div", class_="listing-price")
     * soup.select(".market-card .price span")

3. Обработка данных:
   - Некоторые маркеты отдают цену уже в TON, другие в нанотонах
   - Всегда проверяем тип данных и масштаб

Пример будущего GraphQL-запроса:

    PRICE_QUERY = '''
    query GetNFTPrice($identifier: String!) {
        nft(identifier: $identifier) {
            floorPrice
            lastSalePrice
            listings(first: 1, orderBy: PRICE_ASC) {
                price
                seller
            }
        }
    }
    '''
"""

import logging
import random
from typing import Optional

from parsers.base_parser import BaseParser

logger = logging.getLogger(__name__)


class MrktParser(BaseParser):
    """Парсер маркетплейса Mrkt."""

    market_name = "mrkt"
    base_url = "https://mrkt.ton"

    async def get_current_price(self, gift_identifier: str) -> Optional[float]:
        """
        [ЗАГЛУШКА] Получить текущую цену на Mrkt.

        Возвращает случайную цену в диапазоне 4-48 TON.
        """
        logger.info(f"[Mrkt] Getting price for: {gift_identifier}")

        # === ЗАГЛУШКА ===
        return round(random.uniform(4.0, 48.0), 2)

        # === РЕАЛЬНЫЙ КОД ===
        # url = f"{self.base_url}/api/v2/nft/{gift_identifier}/price"
        # data = await self.fetch_json(url)
        # if data and "floor_price" in data:
        #     return float(data["floor_price"])
        # return None
