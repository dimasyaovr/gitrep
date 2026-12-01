import asyncio
import logging
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from faster_whisper import WhisperModel

from bot.config import settings

log = logging.getLogger(__name__)

PAUSE_SEC = 1.5
MAX_PARAGRAPH_CHARS = 500
TIMESTAMPS = True

_model: WhisperModel | None = None
_sem = asyncio.Semaphore(1)


def _get_model() -> WhisperModel:
    global _model
    if _model is None:
        _model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
    return _model


def _convert(src: Path, dst: Path) -> None:
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-y",
            "-i",
            str(src),
            "-ar",
            "16000",
            "-ac",
            "1",
            str(dst),
        ],
        check=True,
        capture_output=True,
    )


def _clock(seconds: float) -> str:
    minutes, sec = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{sec:02d}"
    return f"{minutes:02d}:{sec:02d}"


def _speaker_of(seg, turns: list[tuple[float, float, int]]) -> int | None:
    overlap: dict[int, float] = {}
    for t_start, t_end, spk in turns:
        ov = min(seg.end, t_end) - max(seg.start, t_start)
        if ov > 0:
            overlap[spk] = overlap.get(spk, 0.0) + ov
    return max(overlap, key=overlap.get) if overlap else None


def _format(segments, turns: list[tuple[float, float, int]]) -> str:
    paragraphs: list[tuple[float, int | None, str]] = []
    current: list[str] = []
    start = 0.0
    cur_spk: int | None = None
    prev_end: float | None = None
    length = 0

    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue
        spk = _speaker_of(seg, turns) if turns else None
        if spk is None:
            spk = cur_spk
        gap = seg.start - prev_end if prev_end is not None else 0.0
        sentence_end = bool(current) and current[-1].endswith((".", "!", "?", "…"))
        speaker_changed = bool(current) and spk != cur_spk
        if current and (
            speaker_changed
            or gap > PAUSE_SEC
            or (length >= MAX_PARAGRAPH_CHARS and sentence_end)
        ):
            paragraphs.append((start, cur_spk, " ".join(current)))
            current, length = [], 0
        if not current:
            start = seg.start
            cur_spk = spk
        current.append(text)
        length += len(text) + 1
        prev_end = seg.end

    if current:
        paragraphs.append((start, cur_spk, " ".join(current)))

    order: dict[int, int] = {}
    lines = []
    for par_start, spk, text in paragraphs:
        label = ""
        if spk is not None:
            label = f"Спикер {order.setdefault(spk, len(order) + 1)}"
        stamp = f"[{_clock(par_start)}]" if TIMESTAMPS else ""
        head = " ".join(p for p in (label, stamp) if p)
        if head:
            lines.append(f"{head}{':' if label else ''} {text}")
        else:
            lines.append(text)
    return "\n\n".join(lines)


def _run(path: str, lang: str | None) -> tuple[str, float]:
    segs, info = _get_model().transcribe(
        path, language=lang, beam_size=1, vad_filter=True
    )
    segments = list(segs)

    turns: list[tuple[float, float, int]] = []
    if settings.diarization_enabled:
        try:
            from bot.services.diarizer import diarize

            turns = diarize(path)
        except Exception:
            log.exception("Диаризация не удалась, текст будет без разметки спикеров")

    return _format(segments, turns), info.duration


async def transcribe(src: Path, lang: str | None = "ru") -> tuple[str, float]:
    async with _sem:
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "a.wav"
            await asyncio.to_thread(_convert, src, wav)
            return await asyncio.to_thread(_run, str(wav), lang)
