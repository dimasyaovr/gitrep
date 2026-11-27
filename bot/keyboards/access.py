from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


class AccessCb(CallbackData, prefix="acc"):
    action: str
    user_id: int


def access_kb(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Разрешить",
                    callback_data=AccessCb(action="allow", user_id=user_id).pack(),
                ),
                InlineKeyboardButton(
                    text="Отклонить",
                    callback_data=AccessCb(action="deny", user_id=user_id).pack(),
                ),
            ]
        ]
    )
