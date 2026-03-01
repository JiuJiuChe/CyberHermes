from __future__ import annotations

from datetime import datetime, timezone

import feedparser
from dateutil import parser as dtparser

from cyberhermes.adapters.base import SourceItem


YOUTUBE_FEED = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"


def list_recent_videos(channel_id: str, channel_name: str) -> list[SourceItem]:
    feed = feedparser.parse(YOUTUBE_FEED.format(channel_id=channel_id))
    items: list[SourceItem] = []
    for entry in getattr(feed, "entries", []):
        video_id = entry.get("yt_videoid") or entry.get("id", "").split(":")[-1]
        published = entry.get("published")
        published_at = (
            dtparser.parse(published).astimezone(timezone.utc)
            if published
            else datetime.now(timezone.utc)
        )
        items.append(
            SourceItem(
                source_type="youtube",
                source_id=channel_id,
                item_id=video_id,
                title=entry.get("title", video_id),
                published_at=published_at,
                url=entry.get("link", f"https://www.youtube.com/watch?v={video_id}"),
                metadata={"channel_name": channel_name},
            )
        )
    return items
