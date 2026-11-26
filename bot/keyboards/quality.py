from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.services.downloader import MAX_BYTES, VideoInfo


class QualityCb(CallbackData, prefix="q"):
    token: str
    kind: str  # video | audio
    height: int


def _mb(size: int | None) -> str:
    return f"~{size / 1024 / 1024:.0f} МБ" if size else "? МБ"


def quality_kb(token: str, info: VideoInfo) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    for height, size in info.options.items():
        warn = "⚠️ " if size and size > MAX_BYTES else ""
        kb.button(
            text=f"{warn}{height}p · {_mb(size)}",
            callback_data=QualityCb(token=token, kind="video", height=height),
        )

    kb.button(
        text=f"🎵 MP3 · {_mb(info.audio_size)}",
        callback_data=QualityCb(token=token, kind="audio", height=0),
    )
    kb.adjust(2)
    return kb.as_markup()