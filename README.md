# YouTube Downloader Bot

Telegram-бот на **aiogram 3**. Принимает ссылку на YouTube, предлагает выбрать качество и присылает видео или аудио прямо в чат.

## Возможности

- Приём ссылок `youtube.com/watch`, `youtube.com/shorts` и `youtu.be`.
- Выбор качества и типа файла (видео или аудио) через inline-кнопки.
- Скачивание через `yt-dlp`.
- Удаление временных файлов после отправки.
- Сообщения об ошибках, если ссылка неверна или загрузка не удалась.

## Ограничения

- Telegram Bot API принимает файлы размером **до 50 МБ**. Более тяжёлые файлы бот не отправит.
- Ссылка для выбора качества хранится временно. Если она устарела, отправьте её заново.
- Используйте бота только для материалов, которые вам разрешено скачивать. Соблюдайте условия использования YouTube и авторские права.

## Стек

- Python 3.12+
- [aiogram](https://docs.aiogram.dev/) 3.34+
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg)
- [uv](https://docs.astral.sh/uv/) для зависимостей
- pytest и ruff для разработки

## Быстрый старт

### 1. Получите токен

В Telegram откройте `@BotFather`, выполните `/newbot` и сохраните токен.

### 2. Клонируйте репозиторий

```bash
git clone [https://github.com/dimasyaovr/gitrep.git](https://github.com/dimasyaovr/gitrep.git)
cd gitrep
```

### 3. Установите зависимости

```bash
uv sync
```

### 4. Настройте окружение

```bash
cp .env.example .env
```

Откройте `.env` и укажите токен:

```dotenv
BOT_TOKEN=ваш_токен_от_BotFather
```

Файл `.env` добавлен в `.gitignore`. Не публикуйте токен.

### 5. Запустите бота

```bash
uv run python -m bot
```

Откройте бота в Telegram, отправьте `/start`, затем ссылку на видео.

## Как пользоваться

1. Отправьте боту ссылку на YouTube.
2. Дождитесь списка доступных вариантов качества.
3. Нажмите нужную кнопку.
4. Получите файл в чате.

## Структура проекта

```text
.
├── bot/
│   ├── __main__.py        # Запуск бота
│   ├── config.py          # Настройки из .env
│   ├── handlers/          # Обработчики команд и сообщений
│   │   ├── start.py       # /start
│   │   └── youtube.py     # Ссылки и выбор качества
│   ├── keyboards/         # Inline-клавиатуры
│   ├── middlewares/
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

## Разработка

Проверка стиля и форматирования:

```bash
uv run ruff check .
uv run ruff format .
```

Тесты:

```bash
uv run pytest
```

## Планы

- [ ] Ограничить число одновременных загрузок.
- [ ] Ограничить частоту запросов от одного пользователя.
- [ ] Оценивать размер файла до скачивания.
- [ ] Добавить тесты и CI.
- [ ] Добавить Dockerfile.

## Лицензия

Лицензия пока не указана.
