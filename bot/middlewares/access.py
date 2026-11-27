import html
import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject, User

from bot.db import repo
from bot.keyboards.access import access_kb

log = logging.getLogger(__name__)


class AccessMiddleware(BaseMiddleware):
    def __init__(self, admin_ids: set[int]) -> None:
        self.admin_ids = admin_ids
        self._notified: set[int] = set()

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("event_from_user")
        if user is None or user.id in self.admin_ids:
            return await handler(event, data)

        if await repo.is_allowed(data["session"], user.id):
            return await handler(event, data)

        if isinstance(event, CallbackQuery):
            await event.answer("Нет доступа.", show_alert=True)
        elif isinstance(event, Message):
            await event.answer(
                "Доступ закрыт. Запрос отправлен администратору.\n"
                f"Ваш ID: <code>{user.id}</code>"
            )
            await self._notify_admins(data["bot"], user)
        return None

    async def _notify_admins(self, bot: Any, user: User) -> None:
        if user.id in self._notified:
            return
        self._notified.add(user.id)

        name = html.escape(user.full_name)
        username = f"@{html.escape(user.username)}" if user.username else "—"
        text = (
            "Запрос доступа:\n"
            f"Имя: {name}\nUsername: {username}\nID: <code>{user.id}</code>"
        )
        for admin_id in self.admin_ids:
            try:
                await bot.send_message(admin_id, text, reply_markup=access_kb(user.id))
            except Exception:
                log.exception("Не удалось уведомить админа %s", admin_id)
