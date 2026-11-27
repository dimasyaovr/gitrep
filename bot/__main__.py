import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from bot.config import settings
from bot.db.repo import init_db, make_engine, make_session_pool
from bot.handlers import get_routers
from bot.middlewares.db import DbMiddleware


async def main() -> None:
    logging.basicConfig(level=logging.INFO)

    engine = make_engine(settings.database_url)
    await init_db(engine)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.update.middleware(DbMiddleware(make_session_pool(engine)))
    dp.include_routers(*get_routers())

    try:
        await dp.start_polling(bot)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
