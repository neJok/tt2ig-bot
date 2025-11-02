import os
from pathlib import Path
from typing import Optional
import yt_dlp
from moviepy.editor import VideoFileClip


def download_tiktok(url: str, tmpdir: Path) -> Path:
    """
    Download a TikTok video to tmpdir using yt-dlp and return the resulting .mp4 path.

    Notes:
      - yt-dlp may still return a watermarked video depending on region/content.
      - Caller is responsible for removing the file afterwards.

    Raises:
      ValueError: if url is empty or tmpdir doesn't exist.
      RuntimeError: if the download fails or the file cannot be prepared.
    """
    if not url:
        raise ValueError("TikTok URL is empty.")
    if not tmpdir.exists():
        raise ValueError(f"Temporary directory does not exist: {tmpdir}")

    out_tmpl = str(tmpdir / "%(_id)s.%(ext)s")
    ydl_opts = {
        "outtmpl": out_tmpl,
        "format": "mp4/best",
        "quiet": True,
        "noprogress": True,
        "merge_output_format": "mp4",
        # Sometimes helps to get a no-watermark variant
        "extractor_args": {"tiktok": {"app_info": ["web:1"]}},
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
    except Exception as e:
        raise RuntimeError(f"Failed to download TikTok video: {e}") from e

    # Ensure .mp4 extension if yt-dlp wrote a different one
    try:
        if not file_path.endswith(".mp4") and os.path.exists(file_path):
            new_path = str(Path(file_path).with_suffix(".mp4"))
            os.rename(file_path, new_path)
            file_path = new_path
        result = Path(file_path)
        if not result.exists():
            raise RuntimeError(f"Downloaded file not found: {result}")
        return result
    except Exception as e:
        raise RuntimeError(f"Failed to finalize downloaded file: {e}") from e


def ensure_max_duration(src_path: Path, max_seconds: int) -> Path:
    """
    Trim the video to `max_seconds` if it is longer. Returns the path to the (possibly new) file.

    Behavior:
      - If duration <= max_seconds: returns the original src_path unchanged.
      - If longer: writes a new file alongside the source with suffix `_trim{max_seconds}`.

    Raises:
      FileNotFoundError: if src_path does not exist.
      RuntimeError: if trimming fails.
    """
    if not src_path.exists():
        raise FileNotFoundError(f"Source video not found: {src_path}")
    if max_seconds <= 0:
        raise ValueError("max_seconds must be a positive integer.")

    clip: Optional[VideoFileClip] = None
    sub: Optional[VideoFileClip] = None
    try:
        clip = VideoFileClip(str(src_path))
        duration = float(clip.duration or 0.0)

        if duration <= max_seconds + 0.01:
            return src_path

        out_path = src_path.with_name(f"{src_path.stem}_trim{max_seconds}{src_path.suffix}")
        sub = clip.subclip(0, max_seconds)
        # Write with reasonable defaults; avoid verbose logging in production
        sub.write_videofile(
            str(out_path),
            codec="libx264",
            audio_codec="aac",
            temp_audiofile=str(out_path.with_suffix(".m4a")),
            remove_temp=True,
            threads=2,
            logger=None,
        )
        if not out_path.exists():
            raise RuntimeError("Trimming completed but output file is missing.")
        return out_path
    except Exception as e:
        raise RuntimeError(f"Failed to trim video to {max_seconds}s: {e}") from e
    finally:
        # Ensure resources are released
        if sub is not None:
            try:
                sub.close()
            except Exception:
                pass
        if clip is not None:
            try:
                clip.close()
            except Exception:
                pass