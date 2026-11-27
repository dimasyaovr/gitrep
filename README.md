# YouTube Downloader Bot

Telegram-бот на **aiogram 3**. Принимает ссылку на YouTube, предлагает выбрать качество и присылает видео или аудио в чат. Сохраняет пользователей и историю загрузок в SQLite.

## Возможности

- Приём ссылок `youtube.com/watch`, `youtube.com/shorts` и `youtu.be`.
- Вы��ор качества и типа файла (видео или аудио) через inline-кнопки.
- Скачивание через `yt-dlp`.
- Удаление временных файлов после отправки.
- Хранение пользователей и истории загрузок (SQLAlchemy 2 async + SQLite).
- Команда `/stats` показывает число запросов и успешных загрузок.

## Ограничения

- Telegram Bot API принимает файлы **до 50 МБ**. Более тяжёлые файлы бот не отправит.
- Ссылка для выбора качества хранится временно. Если она устарела, отправьте её заново.
- Используйте бота только для материалов, которые вам разрешено скачивать. Соблюдайте условия использования YouTube и авторские права.

## Стек

- Python 3.12+
- [aiogram](https://docs.aiogram.dev/) 3.34+
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [SQLAlchemy](https://docs.sqlalchemy.org/) 2 (asyncio) и aiosqlite
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg)
- [uv](https://docs.astral.sh/uv/) для зависимостей
- pytest и ruff для разработки

## Быстрый старт

1. Получите токен у `@BotFather` командой `/newbot`.
2. Клонируйте репозиторий:

```bash
git clone https://github.com/dimasyaovr/gitrep.git
cd gitrep
```

3. Установите зависимости:

```bash
uv sync
uv add "sqlalchemy[asyncio]" aiosqlite
```

4. Создайте `.env` и папку для базы:

```bash
cp .env.example .env
mkdir -p data
```

Укажите токен в `.env`:

```dotenv
BOT_TOKEN=ваш_токен_от_BotFather
DATABASE_URL=sqlite+aiosqlite:///data/bot.db
```

5. Запустите бота:

```bash
uv run python -m bot
```

Отправьте боту `/start`, затем ссылку на видео.

## Структура проекта

```text
.
├── bot/
│   ├── __main__.py        # Запуск бота
│   ├── config.py          # Настройки из .env
│   ├── db/                # Модели и работа с базой данных
│   ├── handlers/          # /start, /stats, ссылки и выбор качества
│   ├── keyboards/         # Inline-клавиатуры
│   ├── middlewares/       # Передача сессии БД в обработчики
│   └── services/          # Загрузка и хранение ссылок
├── pyproject.toml
├── uv.lock
├── .env.example
└── README.md
```

## Настройки

| Переменная | Обязательна | Описание |
|---|---|---|
| `BOT_TOKEN` | Да | Токен бота от `@BotFather` |
| `DATABASE_URL` | Нет | Строка подключения, по умолчанию SQLite в `data/bot.db` |

## Разработка

```bash
uv run ruff check .
uv run ruff format .
uv run pytest
```

## Планы

- [ ] Ограничить число одновременных загрузок.
- [ ] Ограничить частоту запросов от одного пользователя.
- [ ] Оценивать размер файла до скачивания.
- [ ] Добавить миграции (Alembic), тесты и CI.
- [ ] Добавить Dockerfile.

## Лицензия

Лицензия пока не указана.
