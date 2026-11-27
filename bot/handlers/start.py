from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.db import repo

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession) -> None:
    user = message.from_user
    await repo.upsert_user(session, user.id, user.username, user.full_name)
    await message.answer(f"Привет, {user.full_name}! Пришли ссылку на YouTube.")


@router.message(Command("stats"))
async def cmd_stats(message: Message, session: AsyncSession) -> None:
    total, ok = await repo.user_stats(session, message.from_user.id)
    await message.answer(f"Запросов: {total}\nУспешных: {ok}")
