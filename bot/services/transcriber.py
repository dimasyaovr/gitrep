import asyncio
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from faster_whisper import WhisperModel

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


def _run(path: str, lang: str | None) -> tuple[str, float]:
    segs, info = _get_model().transcribe(
        path, language=lang, beam_size=1, vad_filter=True
    )
    return " ".join(s.text.strip() for s in segs), info.duration


async def transcribe(src: Path, lang: str | None = "ru") -> tuple[str, float]:
    async with _sem:
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "a.wav"
            await asyncio.to_thread(_convert, src, wav)
            return await asyncio.to_thread(_run, str(wav), lang)
