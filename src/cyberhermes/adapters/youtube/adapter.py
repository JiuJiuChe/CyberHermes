from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from cyberhermes.adapters.base import NormalizedDocument, SourceItem
from cyberhermes.adapters.video.base import VideoTextAdapterBase
from cyberhermes.adapters.youtube.audio_fallback import transcribe_video_audio
from cyberhermes.adapters.youtube.rss import list_recent_videos
from cyberhermes.adapters.youtube.transcript import fetch_transcript


class YouTubeAdapter(VideoTextAdapterBase):
    source_type = "youtube"

    def __init__(self, config: Any, channels: list[Any]):
        super().__init__(config)
        self.channels = channels

    def transcript_languages(self) -> list[str]:
        default_languages = ["zh-Hans", "zh-CN", "zh", "en"]
        sources = getattr(self.config, "sources", None)
        if sources is None:
            return default_languages
        youtube = getattr(sources, "youtube", None)
        if youtube is None:
            return default_languages
        languages = getattr(youtube, "transcript_languages", None)
        if isinstance(languages, list) and languages:
            return languages
        return default_languages

    def delete_audio_after_success(self) -> bool:
        sources = getattr(self.config, "sources", None)
        if sources is None:
            return True
        youtube = getattr(sources, "youtube", None)
        if youtube is None:
            return True
        audio = getattr(youtube, "audio", None)
        if audio is None:
            return True
        return bool(getattr(audio, "delete_after_success", True))

    async def list_new_items(self, state: Any) -> list[SourceItem]:
        items: list[SourceItem] = []
        for channel in self.channels:
            items.extend(list_recent_videos(channel.channel_id, channel.name))
        return items

    async def list_channel_videos(self, channel_id: str, channel_name: str) -> list[SourceItem]:
        return list_recent_videos(channel_id, channel_name)

    async def list_channel_videos_in_window(
        self,
        channel_id: str,
        channel_name: str,
        now: datetime,
        window_hours: int = 24,
    ) -> list[SourceItem]:
        cutoff = now - timedelta(hours=window_hours)
        videos = await self.list_channel_videos(channel_id, channel_name)
        filtered = [video for video in videos if video.published_at >= cutoff]
        return sorted(filtered, key=lambda item: item.published_at, reverse=True)

    @staticmethod
    def make_source_item(video_id: str, url: str = "", title: str | None = None) -> SourceItem:
        return SourceItem(
            source_type="youtube",
            source_id="manual",
            item_id=video_id,
            title=title or video_id,
            published_at=datetime.now().astimezone(),
            url=url or f"https://www.youtube.com/watch?v={video_id}",
            metadata={},
        )

    async def fetch_transcript(self, video_id: str) -> tuple[str, str] | None:
        return fetch_transcript(video_id, self.transcript_languages())

    async def transcribe_audio(self, video_id: str) -> tuple[str, str, Path]:
        return transcribe_video_audio(video_id, self.blob_root())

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
