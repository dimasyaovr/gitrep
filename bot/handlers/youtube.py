import re

from aiogram import F, Router
from aiogram.types import CallbackQuery, FSInputFile, Message
from sqlalchemy.ext.asyncio import AsyncSession
from yt_dlp.utils import DownloadError

from bot.db import repo
from bot.keyboards.quality import QualityCb, quality_kb
from bot.services import links
from bot.services.downloader import MAX_BYTES, download, get_info

router = Router(name="youtube")

YT_RE = re.compile(
    r"(https?://)?(www\.|m\.)?(youtube\.com/(watch|shorts)|youtu\.be/)\S+"
)


@router.message(F.text.regexp(YT_RE))
async def on_link(message: Message, session: AsyncSession) -> None:
    user = message.from_user
    await repo.upsert_user(session, user.id, user.username, user.full_name)

    url = YT_RE.search(message.text).group(0)
    if not url.startswith("http"):
        url = "https://" + url

    status = await message.answer("Получаю список качеств…")
    try:
        info = await get_info(url)
    except DownloadError:
        await status.edit_text("Не удалось получить видео. Проверьте ссылку.")
        return

    token = links.put(url)
    await status.edit_text(
        f"<b>{info.title}</b>\nВыберите качество:",
        reply_markup=quality_kb(token, info),
    )


@router.callback_query(QualityCb.filter())
async def on_quality(
    callback: CallbackQuery, callback_data: QualityCb, session: AsyncSession
) -> None:
    url = links.get(callback_data.token)
    if not url:
        await callback.answer("Ссылка устарела, отправьте её заново.", show_alert=True)
        return

    await callback.answer()
    await callback.message.edit_text("Скачиваю…")

    uid = callback.from_user.id
    kind, height = callback_data.kind, callback_data.height
    result = "error"
    path = None
    try:
        path = await download(url, kind, height)
        if path.stat().st_size > MAX_BYTES:
            result = "too_large"
            await callback.message.edit_text(
                "Файл больше 50 МБ, Telegram его не примет. Выберите качество ниже."
            )
            return

        file = FSInputFile(path)
        if kind == "audio":
            await callback.message.answer_audio(file)
        else:
            await callback.message.answer_video(file)
        await callback.message.delete()
        result = "ok"
    except DownloadError:
        await callback.message.edit_text("Ошибка загрузки. Попробуйте другое качество.")
    finally:
        if path and path.exists():
            path.unlink()
        await repo.add_download(session, uid, url, kind, height, result)
