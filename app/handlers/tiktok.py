import asyncio
from contextlib import suppress
import re
import tempfile
from pathlib import Path

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile

from instagrapi.exceptions import LoginRequired

from app.config import settings
from app.instagram import Instagram
from app.downloader import download_tiktok, ensure_max_duration

router = Router()

# TikTok URL matcher: full + short links
TIKTOK_RE = re.compile(
    r"https?://(?:www\.)?tiktok\.com/[^\s]+|https?://vm\.tiktok\.com/[^\s]+",
    re.IGNORECASE,
)

# Single Instagram client per process
ig = Instagram(
    settings.IG_USERNAME,
    settings.IG_PASSWORD,
    settings.ig_settings_path,
    use_reels=settings.USE_REELS,
)


def is_tiktok_url(text: str) -> bool:
    return bool(TIKTOK_RE.search(text or ""))


@router.message(CommandStart())
async def start(m: Message):
    await m.answer("Send me a TikTok link. You can add a caption after the URL.")


@router.message(F.text.func(is_tiktok_url))
async def handle_tiktok(m: Message):
    text = (m.text or "").strip()
    match = TIKTOK_RE.search(text)
    if not match:
        await m.answer("No TikTok link found in your message.")
        return

    url = match.group(0)
    caption = text.replace(url, "").strip()

    # 1) download
    download_msg = await m.answer("Downloading the video...")
    with tempfile.TemporaryDirectory() as td:
        tmpdir = Path(td)
        try:
            video_path: Path = await asyncio.to_thread(download_tiktok, url, tmpdir)
        except Exception:
            await m.answer("Failed to download the video. Please check the link.")
            return

        # 2) enforce duration (90s for Reels)
        max_seconds = 90 if settings.USE_REELS else 600
        try:
            video_path_final: Path = await asyncio.to_thread(
                ensure_max_duration, video_path, max_seconds
            )
        except Exception:
            await m.answer("Could not process the video.")
            return

        # 3) send back to user
        try:
            status_msg = await m.answer_video(
                video=FSInputFile(str(video_path_final)),
                caption="Video received. Uploading to Instagram...",
            )
            with suppress(Exception):
                await download_msg.delete()
        except Exception:
            await m.answer("Failed to send the video back. Please try again.")
            return

        # 4) upload to Instagram and edit caption with permalink
        try:
            media_pk = await asyncio.to_thread(
                ig.upload_video, video_path_final, caption
            )
            permalink = ig.get_permalink(media_pk)
        except LoginRequired:
            await status_msg.edit_caption(
                caption="Instagram login required. Please try again."
            )
            return
        except Exception:
            await status_msg.edit_caption(
                caption="Failed to upload to Instagram."
            )
            return

        await status_msg.edit_caption(caption=f"Done: {permalink}")