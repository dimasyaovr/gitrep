from aiogram import F, Router
from aiogram.exceptions import TelegramForbiddenError
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.db import repo
from bot.keyboards.access import AccessCb

router = Router(name="admin")
router.message.filter(F.from_user.id.in_(settings.admin_id_set))
router.callback_query.filter(F.from_user.id.in_(settings.admin_id_set))


def _parse_id(command: CommandObject) -> int | None:
    if command.args and command.args.strip().lstrip("-").isdigit():
        return int(command.args.strip())
    return None


@router.message(Command("allow"))
async def cmd_allow(message: Message, command: CommandObject, session: AsyncSession) -> None:
    user_id = _parse_id(command)
    if user_id is None:
        await message.answer("Использование: /allow &lt;id&gt;")
        return
    await repo.allow_user(session, user_id, message.from_user.id)
    await message.answer(f"Доступ открыт: <code>{user_id}</code>")


@router.message(Command("deny"))
async def cmd_deny(message: Message, command: CommandObject, session: AsyncSession) -> None:
    user_id = _parse_id(command)
    if user_id is None:
        await message.answer("Использование: /deny &lt;id&gt;")
        return
    removed = await repo.deny_user(session, user_id)
    await message.answer("Доступ закрыт." if removed else "Такого пользователя нет в списке.")


@router.message(Command("users"))
async def cmd_users(message: Message, session: AsyncSession) -> None:
    ids = await repo.list_allowed(session)
    if not ids:
        await message.answer("Белый список пуст. Админы имеют доступ всегда.")
        return
    await message.answer("Разрешены:\n" + "\n".join(f"<code>{i}</code>" for i in ids))


@router.callback_query(AccessCb.filter())
async def on_access(
    callback: CallbackQuery, callback_data: AccessCb, session: AsyncSession
) -> None:
    uid = callback_data.user_id
    if callback_data.action == "allow":
        await repo.allow_user(session, uid, callback.from_user.id)
        result, notice = "Разрешено", "Доступ открыт. Отправьте ссылку на видео."
    else:
        await repo.deny_user(session, uid)
        result, notice = "Отклонено", "Администратор отклонил запрос."

    await callback.message.edit_text(f"{callback.message.html_text}\n\n<b>{result}</b>")
    await callback.answer()

    try:
        await callback.bot.send_message(uid, notice)
    except TelegramForbiddenError:
        pass
