from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from cyberhermes.adapters.base import NormalizedDocument, SourceItem
from cyberhermes.adapters.bilibili.audio_fallback import transcribe_bilibili_audio
from cyberhermes.adapters.bilibili.channel import list_recent_videos
from cyberhermes.adapters.bilibili.subtitle import fetch_bilibili_subtitle
from cyberhermes.adapters.video.base import VideoTextAdapterBase


class BilibiliAdapter(VideoTextAdapterBase):
    source_type = "bilibili"

    def __init__(self, config: Any):
        super().__init__(config)

    def _bilibili_cfg(self) -> Any:
        sources = getattr(self.config, "sources", None)
        if sources is None:
            return None
        return getattr(sources, "bilibili", None)

    def transcript_languages(self) -> list[str]:
        cfg = self._bilibili_cfg()
        default = ["zh-CN", "zh", "en"]
        if cfg is None:
            return default
        langs = getattr(cfg, "transcript_languages", None)
        if isinstance(langs, list) and langs:
            return langs
        return default

    def delete_audio_after_success(self) -> bool:
        cfg = self._bilibili_cfg()
        if cfg is None:
            return True
        audio = getattr(cfg, "audio", None)
        if audio is None:
            return True
        return bool(getattr(audio, "delete_after_success", True))

    def _cookie(self) -> str | None:
        cfg = self._bilibili_cfg()
        if cfg is None:
            return None

        cookie = getattr(cfg, "cookie", None)
        if cookie:
            return str(cookie).strip() or None

        cookie_file = getattr(cfg, "cookie_file", None)
        if not cookie_file:
            return None

        path = Path(cookie_file).expanduser()
        if not path.exists():
            raise RuntimeError(f"bilibili cookie_file not found: {path}")

        content = path.read_text(encoding="utf-8").strip()
        if not content:
            return None

        # Netscape cookie format isn't supported here; expect raw Cookie header string.
        if "\t" in content and "# Netscape HTTP Cookie File" in content:
            raise RuntimeError("bilibili cookie_file should contain raw Cookie header string, not Netscape format")

        return content

    async def list_new_items(self, state: Any) -> list[SourceItem]:
        _ = state
        return []

    async def list_channel_videos(self, channel_id: str, channel_name: str) -> list[SourceItem]:
        return list_recent_videos(channel_id, up_name=channel_name, cookie=self._cookie())

    @staticmethod
    def make_source_item(video_id: str, url: str = "", title: str | None = None) -> SourceItem:
        return SourceItem(
            source_type="bilibili",
            source_id="manual",
            item_id=video_id,
            title=title or video_id,
            published_at=datetime.now().astimezone(),
            url=url or f"https://www.bilibili.com/video/{video_id}",
            metadata={},
        )

    async def fetch_transcript(self, video_id: str) -> tuple[str, str] | None:
        return fetch_bilibili_subtitle(video_id, cookie=self._cookie())

    async def transcribe_audio(self, video_id: str) -> tuple[str, str, Path]:
        return transcribe_bilibili_audio(video_id, self.blob_root(), cookie=self._cookie())

    async def extract_text_for_item(self, item: SourceItem) -> str:
        raw = await self.fetch_content(item)
        return raw.text

    async def extract_text_by_video_id(self, video_id: str) -> str:
        item = self.make_source_item(video_id=video_id)
        return await self.extract_text_for_item(item)

    async def normalize(self, raw) -> NormalizedDocument:
        return NormalizedDocument(
            source_type=raw.item.source_type,
            source_id=raw.item.source_id,
            item_id=raw.item.item_id,
            title=raw.item.title,
            published_at=raw.item.published_at,
            url=raw.item.url,
            text=raw.text,
            language=raw.language,
            metadata=raw.metadata,
        )
