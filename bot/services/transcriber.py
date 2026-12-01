import asyncio
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from faster_whisper import WhisperModel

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


def _format(segments) -> str:
    paragraphs: list[tuple[float, str]] = []
    current: list[str] = []
    start = 0.0
    prev_end: float | None = None
    length = 0

    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue
        gap = seg.start - prev_end if prev_end is not None else 0.0
        sentence_end = bool(current) and current[-1].endswith((".", "!", "?", "…"))
        if current and (gap > PAUSE_SEC or (length >= MAX_PARAGRAPH_CHARS and sentence_end)):
            paragraphs.append((start, " ".join(current)))
            current, length = [], 0
        if not current:
            start = seg.start
        current.append(text)
        length += len(text) + 1
        prev_end = seg.end

    if current:
        paragraphs.append((start, " ".join(current)))

    if TIMESTAMPS:
        return "\n\n".join(f"[{_clock(s)}] {t}" for s, t in paragraphs)
    return "\n\n".join(t for _, t in paragraphs)


def _run(path: str, lang: str | None) -> tuple[str, float]:
    segs, info = _get_model().transcribe(
        path, language=lang, beam_size=1, vad_filter=True
    )
    return _format(segs), info.duration


async def transcribe(src: Path, lang: str | None = "ru") -> tuple[str, float]:
    async with _sem:
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "a.wav"
            await asyncio.to_thread(_convert, src, wav)
            return await asyncio.to_thread(_run, str(wav), lang)
