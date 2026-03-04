"""
Парсер для маркетплейса Tonnel (https://tonnel.network/ или аналог)
Статус: ЗАГЛУШКА — возвращает тестовые данные.

=== КАК БУДЕТ РАБОТАТЬ РЕАЛЬНЫЙ ПАРСЕР ===

Tonnel — децентрализованный маркет в TON экосистеме.

Алгоритм получения цены:

1. Исследование API (первый шаг при реализации):
   - Открыть DevTools в браузере на странице маркета
   - Перейти на вкладку Network → XHR/Fetch
   - Найти подарок и посмотреть какие запросы отправляются
   - Зафиксировать URL, метод (GET/POST), заголовки и формат ответа

2. Предполагаемый REST API:
   - GET https://api.tonnel.network/nft/listings?id={gift_identifier}
   - или GET https://tonnel.network/api/market/{collection}/{token_id}

3. Парсинг HTML (если нет API):
   URL страницы: https://tonnel.network/nft/{gift_identifier}

   Возможные CSS-селекторы:
   - .nft-price__value
   - [data-testid="current-price"]
   - .listing-item:first-child .price

   Код с BeautifulSoup:
   from bs4 import BeautifulSoup
   html = await self.fetch_html(url)
   if html:
       soup = BeautifulSoup(html, "html.parser")
       price_el = soup.select_one(".nft-price__value")
       if price_el:
           # Убираем символ валюты и пробелы: "12.5 TON" → 12.5
           price_text = price_el.get_text(strip=True)
           price = float(price_text.replace("TON", "").strip())
           return price

4. Защита от блокировок:
   - Добавить случайную задержку между запросами (1-3 секунды)
   - Ротация User-Agent
   - Возможно потребуется Playwright для JS-рендеринга
"""

import logging
import random
from typing import Optional

from parsers.base_parser import BaseParser

logger = logging.getLogger(__name__)


class TonnelParser(BaseParser):
    """Парсер маркетплейса Tonnel."""

    market_name = "tonnel"
    base_url = "https://tonnel.network"

    async def get_current_price(self, gift_identifier: str) -> Optional[float]:
        """
        [ЗАГЛУШКА] Получить текущую цену на Tonnel.

        Возвращает случайную цену в диапазоне 4.5-52 TON.
        """
        logger.info(f"[Tonnel] Getting price for: {gift_identifier}")

        # === ЗАГЛУШКА ===
        return round(random.uniform(4.5, 52.0), 2)

        # === РЕАЛЬНЫЙ КОД (HTML парсинг) ===
        # from bs4 import BeautifulSoup
        # url = f"{self.base_url}/nft/{gift_identifier}"
        # html = await self.fetch_html(url)
        # if not html:
        #     return None
        # soup = BeautifulSoup(html, "html.parser")
        # price_el = soup.select_one(".nft-price__value")
        # if price_el:
        #     try:
        #         price_text = price_el.get_text(strip=True)
        #         return float(price_text.replace("TON", "").strip())
        #     except ValueError:
        #         logger.error(f"[Tonnel] Cannot parse price: {price_el.text}")
        # return None
