# 🎁 Telegram Gift Tracker

Персональный трекер инвестиций в коллекционные подарки Telegram.

Отслеживает цены на маркетах Portal, Mrkt, Getgems и Tonnel и показывает прибыль/убыток по вашим покупкам.

---

## 🚀 Быстрый старт (локальная разработка)

### 1. Клонируйте репозиторий и перейдите в папку

```bash
git clone <your-repo-url>
cd telegram_gift_tracker
```

### 2. Создайте виртуальное окружение и установите зависимости

```bash
python -m venv venv

# Linux / macOS:
source venv/bin/activate

# Windows:
venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Создайте файл .env

```bash
cp .env.example .env
```

Откройте `.env` и заполните:

```env
BOT_TOKEN=токен_от_BotFather
MINI_APP_URL=https://ваш-ngrok-url.ngrok.io
DATABASE_URL=sqlite+aiosqlite:///gifts.db
```

Получить токен бота: в Telegram найдите **@BotFather** → `/newbot` → скопируйте токен.

### 4. Настройте публичный URL через ngrok

Telegram требует **HTTPS**-ссылку для Mini App. Используйте ngrok для туннеля:

```bash
# Установите ngrok: https://ngrok.com/download
ngrok http 8000
```

Скопируйте URL вида `https://xxxx.ngrok.io` и вставьте в `.env` как `MINI_APP_URL`.

### 5. Запустите бэкенд

```bash
uvicorn backend.main:app --reload --port 8000
```

Проверьте что всё работает: откройте [http://localhost:8000/health](http://localhost:8000/health)

### 6. Запустите бота (в отдельном терминале)

```bash
python -m bot.main
```

### 7. Откройте Mini App в Telegram

Найдите вашего бота → нажмите `/start` → нажмите кнопку **"🎁 Открыть трекер подарков"**

---

## 📁 Структура проекта

```
telegram_gift_tracker/
├── bot/                    # Telegram-бот (aiogram)
│   ├── main.py             # Точка входа бота
│   └── handlers/
│       └── start.py        # Команда /start
├── backend/                # FastAPI бэкенд
│   ├── main.py             # Точка входа FastAPI
│   ├── api/
│   │   └── routes.py       # API-эндпоинты
│   └── templates/
│       └── index.html      # Mini App интерфейс
├── database/               # База данных
│   ├── models.py           # SQLAlchemy модели
│   └── db.py               # Подключение и сессии
├── parsers/                # Парсеры маркетов
│   ├── base_parser.py      # Базовый класс
│   ├── portal.py           # Portal.ton
│   ├── mrkt.py             # Mrkt
│   ├── getgems.py          # Getgems
│   └── tonnel.py           # Tonnel
├── services/
│   └── analytics.py        # Бизнес-логика аналитики
├── .env.example            # Шаблон переменных окружения
├── requirements.txt        # Зависимости
└── README.md               # Этот файл
```

---

## 🔌 API Endpoints

| Метод | URL | Описание |
|-------|-----|----------|
| `POST` | `/api/add_purchase` | Добавить покупку |
| `GET` | `/api/get_purchases` | Список покупок |
| `GET` | `/api/get_analytics/{identifier}` | Аналитика подарка |
| `DELETE` | `/api/delete_purchase/{id}` | Удалить покупку |

### Пример: добавить покупку

```bash
curl -X POST http://localhost:8000/api/add_purchase \
  -H "Content-Type: application/json" \
  -d '{
    "gift_name": "Toy Bear #48792",
    "gift_link": "t.me/nft/ToyBear-48792",
    "purchase_date": "2024-12-01",
    "purchase_price": 15.5,
    "user_id": 0
  }'
```

### Пример: получить аналитику

```bash
curl http://localhost:8000/api/get_analytics/ToyBear-48792
# Добавьте ?refresh=true для обновления цен с маркетов
curl http://localhost:8000/api/get_analytics/ToyBear-48792?refresh=true
```

---

## 🔧 Реализация реальных парсеров

Сейчас парсеры возвращают случайные данные (заглушки). Для реальных данных:

1. Откройте нужный файл в `parsers/` (например `parsers/portal.py`)
2. Прочитайте комментарии в файле — там описан алгоритм парсинга
3. Раскомментируйте блок `=== РЕАЛЬНЫЙ КОД ===`
4. Замените URLs и селекторы по результатам исследования DevTools

### Как исследовать API маркета (общий алгоритм):

1. Откройте маркет в браузере
2. DevTools → вкладка **Network** → отфильтруйте **XHR/Fetch**
3. Найдите любой NFT и кликните по нему
4. Смотрите какие запросы отправляются — ищите URL с ценой
5. Скопируйте этот URL в парсер

---

## 🗄️ Миграция на PostgreSQL

1. Установите зависимость: `pip install asyncpg`
2. Измените в `.env`:
   ```
   DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/gifts_db
   ```
3. Больше ничего менять не нужно — SQLAlchemy всё абстрагирует.

---

## 📋 Планы по развитию

- [ ] Реализовать реальные парсеры маркетплейсов
- [ ] Добавить периодическое обновление цен (APScheduler)
- [ ] Уведомления в бот при изменении цены
- [ ] Мультипользовательность (фильтр по user_id)
- [ ] Экспорт данных в CSV/Excel
- [ ] ML-модель для прогноза цен
- [ ] Поддержка нескольких валют (TON/USD)

---

## 🐛 Частые проблемы

**Mini App не открывается в Telegram:**
- Проверьте что `MINI_APP_URL` в `.env` — это HTTPS (не http)
- Убедитесь что ngrok запущен и URL актуален

**Ошибка "BOT_TOKEN не найден":**
- Убедитесь что файл `.env` существует (не только `.env.example`)
- Проверьте что токен скопирован без пробелов

**База данных не создаётся:**
- Убедитесь что `aiosqlite` установлен: `pip install aiosqlite`
- Запускайте бэкенд из корня проекта: `cd telegram_gift_tracker && uvicorn ...`
