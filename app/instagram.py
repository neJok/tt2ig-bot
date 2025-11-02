from contextlib import suppress
from pathlib import Path
from typing import Optional
from instagrapi import Client as IGClient
from instagrapi.exceptions import LoginRequired, ClientLoginRequired


class Instagram:
    """
    Thin wrapper around instagrapi.Client:
      - optional settings persistence (cookies/device)
      - simple upload helpers
      - permalink builder for reels/posts
    """

    def __init__(
        self,
        username: str,
        password: str,
        settings_path: Optional[Path] = None,
        use_reels: bool = True,
        proxy: Optional[str] = None,
    ):
        """
        Args:
            username: Instagram username
            password: Instagram password
            settings_path: path to store/load session settings (JSON)
            use_reels: default upload type (True = Reels, False = feed video)
            proxy: optional HTTP proxy, e.g. "http://user:pass@host:port"
        """
        self.use_reels = use_reels
        self.settings_path = settings_path

        self.cl = IGClient(proxy=proxy) if proxy else IGClient()

        # Load existing session (if any) to reduce login challenges
        if settings_path and settings_path.exists():
            self.cl.load_settings(str(settings_path))

        # Perform login and persist fresh settings
        try:
            self.cl.login(username, password)
        except Exception as e:
            raise RuntimeError(f"Failed to login to Instagram: {e}") from e
        finally:
            if settings_path:
                # Best-effort save (avoid losing a good session)
                with suppress(Exception):
                    self.cl.dump_settings(str(settings_path))

    def ensure_logged_in(self) -> None:
        """Raise LoginRequired if session is no longer valid."""
        # media_info/me endpoints require auth; ping a cheap one
        try:
            _ = self.cl.user_id  # property uses stored state, triggers refresh internally
        except (LoginRequired, ClientLoginRequired) as e:
            raise LoginRequired("Instagram session expired. Re-login required.") from e

    def upload_video(self, video_path: Path, caption: str = "") -> str:
        """
        Upload a video as Reel or feed video depending on self.use_reels.

        Returns:
            media.pk as string
        """
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        self.ensure_logged_in()

        try:
            if self.use_reels:
                media = self.cl.clip_upload(str(video_path), caption)
            else:
                media = self.cl.video_upload(str(video_path), caption)
        except Exception as e:
            raise RuntimeError(f"Failed to upload video to Instagram: {e}") from e

        return str(media.pk)

    def get_permalink(self, media_pk: str) -> str:
        """
        Build a public permalink from media pk. Supports reels and feed posts.
        """
        self.ensure_logged_in()
        try:
            media = self.cl.media_info(media_pk)
            code = media.code
            product_type = getattr(media, "product_type", "")
        except Exception as e:
            raise RuntimeError(f"Failed to fetch media info for pk={media_pk}: {e}") from e

        if product_type == "clips":
            return f"https://www.instagram.com/reel/{code}/"
        return f"https://www.instagram.com/p/{code}/"
