from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class ServiceConfig(BaseModel):
    timezone: str


class StorageConfig(BaseModel):
    blob_root: str


class YouTubeAudioConfig(BaseModel):
    delete_after_success: bool = True


class YouTubeChannel(BaseModel):
    channel_id: str
    name: str


class YouTubeSourceConfig(BaseModel):
    channels: list[YouTubeChannel] = Field(default_factory=list)
    transcript_languages: list[str] = Field(
        default_factory=lambda: ["zh-Hans", "zh-CN", "zh", "en"]
    )
    audio: YouTubeAudioConfig = Field(default_factory=YouTubeAudioConfig)


class SourcesConfig(BaseModel):
    youtube: YouTubeSourceConfig


class AppConfig(BaseModel):
    service: ServiceConfig
    storage: StorageConfig
    sources: SourcesConfig


def load_config(path: str | Path) -> AppConfig:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return AppConfig.model_validate(raw)
