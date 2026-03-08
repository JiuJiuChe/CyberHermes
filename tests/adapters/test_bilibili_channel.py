from datetime import datetime, timedelta, timezone

import pytest

from cyberhermes.adapters.base import SourceItem
from cyberhermes.adapters.bilibili.channel import parse_mid
from cyberhermes.adapters.bilibili.adapter import BilibiliAdapter


def test_parse_mid_from_mid():
    assert parse_mid("123456", None) == "123456"


def test_parse_mid_from_space_url():
    assert parse_mid(None, "https://space.bilibili.com/98765/video") == "98765"


def test_parse_mid_requires_exactly_one_input():
    with pytest.raises(ValueError):
        parse_mid(None, None)


@pytest.mark.asyncio
async def test_bilibili_list_channel_videos_in_window_filters(monkeypatch, tmp_path):
    class _Bilibili:
        cookie = None

        class Audio:
            delete_after_success = True

        audio = Audio()

    class _Sources:
        bilibili = _Bilibili()

    class _Cfg:
        sources = _Sources()

        class storage:
            blob_root = str(tmp_path / "blobs")

    adapter = BilibiliAdapter(_Cfg())
    now = datetime.now(timezone.utc)

    items = [
        SourceItem("bilibili", "1", "BVNEW", "new", now - timedelta(hours=2), "u1", {}),
        SourceItem("bilibili", "1", "BVOLD", "old", now - timedelta(hours=40), "u2", {}),
    ]

    async def fake_list(self, channel_id, channel_name):
        _ = (self, channel_id, channel_name)
        return items

    monkeypatch.setattr(
        "cyberhermes.adapters.bilibili.adapter.BilibiliAdapter.list_channel_videos",
        fake_list,
    )

    filtered = await adapter.list_channel_videos_in_window("1", "up", now, 24)
    assert [v.item_id for v in filtered] == ["BVNEW"]
