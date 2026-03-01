from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class SourceItem:
    source_type: str
    source_id: str
    item_id: str
    title: str
    published_at: datetime
    url: str
    metadata: dict[str, Any]


@dataclass(slots=True)
class RawContent:
    item: SourceItem
    text: str
    language: str
    metadata: dict[str, Any]


@dataclass(slots=True)
class NormalizedDocument:
    source_type: str
    source_id: str
    item_id: str
    title: str
    published_at: datetime
    url: str
    text: str
    language: str
    metadata: dict[str, Any]


class SourceAdapter(ABC):
    source_type: str

    @abstractmethod
    async def list_new_items(self, state: Any) -> list[SourceItem]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_content(self, item: SourceItem) -> RawContent:
        raise NotImplementedError

    @abstractmethod
    async def normalize(self, raw: RawContent) -> NormalizedDocument:
        raise NotImplementedError
