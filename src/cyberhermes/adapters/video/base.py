from __future__ import annotations

from abc import abstractmethod
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from cyberhermes.adapters.base import RawContent, SourceAdapter, SourceItem


class VideoTextAdapterBase(SourceAdapter):
    """Shared transcript-first, audio-fallback flow for video sources."""

    def __init__(self, config: Any):
        self.config = config

    @property
    @abstractmethod
    def source_type(self) -> str:  # pragma: no cover - abstract
        raise NotImplementedError

    @abstractmethod
    def transcript_languages(self) -> list[str]:
        raise NotImplementedError

    @abstractmethod
    def delete_audio_after_success(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def fetch_transcript(self, video_id: str) -> tuple[str, str] | None:
        raise NotImplementedError

    @abstractmethod
    async def transcribe_audio(self, video_id: str) -> tuple[str, str, Path]:
        raise NotImplementedError

    @abstractmethod
    async def list_channel_videos(self, channel_id: str, channel_name: str) -> list[SourceItem]:
        raise NotImplementedError

    def blob_root(self) -> str:
        storage = getattr(self.config, "storage", None)
        if storage is not None and getattr(storage, "blob_root", None):
            return storage.blob_root
        blob_root = getattr(self.config, "blob_root", None)
        if blob_root:
            return blob_root
        return "./data/blobs"

    def transcript_output_dir(self) -> Path:
        return Path(self.blob_root()) / self.source_type / "transcripts"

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

    async def fetch_content(self, item: SourceItem) -> RawContent:
        transcript = await self.fetch_transcript(item.item_id)
        if transcript:
            text, language = transcript
        else:
            text, language, audio_file = await self.transcribe_audio(item.item_id)
            if self.delete_audio_after_success() and audio_file.exists():
                audio_file.unlink(missing_ok=True)

        transcripts_dir = self.transcript_output_dir()
        transcripts_dir.mkdir(parents=True, exist_ok=True)
        (transcripts_dir / f"{item.item_id}.txt").write_text(text, encoding="utf-8")

        return RawContent(item=item, text=text, language=language, metadata=item.metadata)
