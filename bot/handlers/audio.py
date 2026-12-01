import logging
import subprocess
import tempfile
import time
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.types import BufferedInputFile, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.db import repo
from bot.db.models import Transcription
from bot.services.transcriber import transcribe

log = logging.getLogger(__name__)

router = Router(name="audio")
TG_DOWNLOAD_LIMIT = 20 * 1024 * 1024


def _is_audio_doc(m: Message) -> bool:
    d = m.document
    return bool(d and d.mime_type and d.mime_type.startswith(("audio/", "video/")))


def _fmt_clock(seconds: float) -> str:
    minutes, sec = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{sec:02d}"
    return f"{minutes}:{sec:02d}"


@router.message(F.voice | F.audio | F.video_note | F.video | F.func(_is_audio_doc))
async def on_audio(message: Message, bot: Bot, session: AsyncSession) -> None:
    user = message.from_user
    await repo.upsert_user(session, user.id, user.username, user.full_name)

    media = (
        message.voice
        or message.audio
        or message.video_note
        or message.video
        or message.document
    )
    if media.file_size and media.file_size > TG_DOWNLOAD_LIMIT:
        await message.answer("Файл больше 20 МБ, Telegram не даст его скачать.")
        return

    status = await message.answer("Распознаю…")
    started = time.monotonic()
    seconds, result = 0.0, "error"
    try:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.bin"
            await bot.download(media, destination=src)
            text, seconds = await transcribe(src)
        elapsed = time.monotonic() - started

        if not text:
            result = "empty"
            await status.edit_text(f"Речь не найдена. Обработка: {elapsed:.1f} с.")
            return

        result = "ok"
        caption = (
            f"Готово за {elapsed:.1f} с · длительность записи {_fmt_clock(seconds)}"
        )
        await message.answer_document(
            BufferedInputFile(text.encode("utf-8"), filename="transcript.txt"),
            caption=caption,
        )
        await status.delete()
    except Exception as exc:
        log.exception("Ошибка распознавания (user=%s)", user.id)
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            log.error("ffmpeg stderr: %s", exc.stderr[-1000:].decode(errors="replace"))
        await status.edit_text("Не удалось обработать файл.")
    finally:
        session.add(Transcription(user_id=user.id, seconds=int(seconds), status=result))
        await session.commit()
