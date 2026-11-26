import asyncio
from dataclasses import dataclass
from pathlib import Path

import yt_dlp

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

MAX_BYTES = 50 * 1024 * 1024
HEIGHTS = (144, 240, 360, 480, 720, 1080)


@dataclass
class VideoInfo:
    title: str
    options: dict[int, int | None]  # высота -> примерный размер в байтах
    audio_size: int | None


def _size(fmt: dict) -> int | None:
    return fmt.get("filesize") or fmt.get("filesize_approx")


def _get_info(url: str) -> VideoInfo:
    opts = {"quiet": True, "ffmpeg_location": FFMPEG, "noplaylist": True, "skip_download": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)

    formats = info.get("formats", [])
    audios = [
        f for f in formats
        if f.get("vcodec") == "none" and f.get("acodec") not in (None, "none")
    ]
    audio_size = max((_size(f) or 0 for f in audios), default=0) or None

    options: dict[int, int | None] = {}
    for f in formats:
        h = f.get("height")
        if not h or f.get("vcodec") in (None, "none"):
            continue
        key = min(HEIGHTS, key=lambda x: abs(x - h))
        if abs(key - h) > 40:
            continue
        size = _size(f)
        if key not in options or (size and (options[key] or 0) < size):
            options[key] = size

    for h, size in options.items():
        if size and audio_size:
            options[h] = size + audio_size

    return VideoInfo(
        title=info.get("title", "Видео"),
        options=dict(sorted(options.items())),
        audio_size=audio_size,
    )


def _download(url: str, kind: str, height: int) -> Path:
    base = {
        "outtmpl": str(DOWNLOAD_DIR / "%(id)s_%(format_id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "retries": 3,
        "ffmpeg_location": FFMPEG,
        "socket_timeout": 30,
    }
    if kind == "audio":
        opts = {
            **base,
            "format": "bestaudio/best",
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],
        }
        suffix = ".mp3"
    else:
        opts = {
            **base,
            "format": (
                f"bv*[height<={height}][ext=mp4]+ba[ext=m4a]/"
                f"b[height<={height}][ext=mp4]/b[height<={height}]"
            ),
            "merge_output_format": "mp4",
        }
        suffix = ".mp4"

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return Path(ydl.prepare_filename(info)).with_suffix(suffix)


async def get_info(url: str) -> VideoInfo:
    return await asyncio.to_thread(_get_info, url)


async def download(url: str, kind: str, height: int = 0) -> Path:
    return await asyncio.to_thread(_download, url, kind, height)