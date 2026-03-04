"""
Парсер для маркетплейса Getgems (https://getgems.io/)
Статус: ЗАГЛУШКА — возвращает тестовые данные.

=== КАК БУДЕТ РАБОТАТЬ РЕАЛЬНЫЙ ПАРСЕР ===

Getgems — крупнейший NFT-маркет в экосистеме TON.
У него есть задокументированный GraphQL API!

Документация: https://getgems.io/api-docs (если доступна)

Алгоритм получения цены:

1. GraphQL endpoint: https://api.getgems.io/graphql

2. Пример запроса для получения минимальной цены коллекции:
   query {
     collection(address: "COLLECTION_ADDRESS") {
       floorPrice
       nftItems(first: 1, sort: PRICE_ASC, filter: {saleType: FIX_PRICE}) {
         items {
           sale {
             price { value }
           }
         }
       }
     }
   }

3. Для поиска конкретного NFT по идентификатору:
   - Нужно знать адрес контракта коллекции
   - Адрес можно получить через: https://api.getgems.io/nft/{nft_address}

4. Маппинг идентификатора → адрес:
   - "ToyBear-48792" → нужна таблица соответствий коллекций и адресов
   - Или поиск через API: search?query=ToyBear+48792

5. Парсинг цены:
   - Цена приходит в наноТОН (nanoTON)
   - Делим на 1_000_000_000 для получения TON

ВАЖНО: Getgems может требовать авторизацию для некоторых запросов.
Храните API-ключ в .env как GETGEMS_API_KEY
"""

import logging
import random
from typing import Optional

from parsers.base_parser import BaseParser

logger = logging.getLogger(__name__)

# GraphQL запрос для получения флор-цены коллекции
# Раскомментировать при реализации
FLOOR_PRICE_QUERY = """
query GetFloorPrice($collectionAddress: String!) {
  alphaNftItemConnection(
    first: 1
    filter: {
      collectionAddress: $collectionAddress
      saleType: FIX_PRICE
    }
    orderBy: PRICE_ASC
  ) {
    items {
      sale {
        ... on NftSaleFixPrice {
          fullPrice
        }
      }
    }
  }
}
"""


class GetgemsParser(BaseParser):
    """Парсер маркетплейса Getgems."""

    market_name = "getgems"
    base_url = "https://getgems.io"
    api_url = "https://api.getgems.io/graphql"

    async def get_current_price(self, gift_identifier: str) -> Optional[float]:
        """
        [ЗАГЛУШКА] Получить текущую цену на Getgems.

        Возвращает случайную цену в диапазоне 6-55 TON.
        """
        logger.info(f"[Getgems] Getting price for: {gift_identifier}")

        # === ЗАГЛУШКА ===
        return round(random.uniform(6.0, 55.0), 2)

        # === РЕАЛЬНЫЙ КОД (GraphQL) ===
        # collection_address = await self._resolve_collection_address(gift_identifier)
        # if not collection_address:
        #     return None
        #
        # session = await self.get_session()
        # payload = {
        #     "query": FLOOR_PRICE_QUERY,
        #     "variables": {"collectionAddress": collection_address}
        # }
        # async with session.post(self.api_url, json=payload) as resp:
        #     data = await resp.json()
        #     items = data.get("data", {}).get("alphaNftItemConnection", {}).get("items", [])
        #     if items:
        #         price_nano = items[0]["sale"]["fullPrice"]
        #         return float(price_nano) / 1_000_000_000
        # return None
