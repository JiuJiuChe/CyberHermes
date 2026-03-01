from datetime import datetime, timezone
from pathlib import Path

import pytest

from cyberhermes.adapters.base import SourceItem
from cyberhermes.adapters.youtube.adapter import YouTubeAdapter


@pytest.mark.asyncio
async def test_youtube_fallback_when_transcript_missing(monkeypatch, tmp_path):
    class DummyConfig:
        class Storage:
            blob_root = str(tmp_path / "blobs")

        class Sources:
            class Youtube:
                transcript_languages = ["zh-Hans", "en"]

                class Audio:
                    delete_after_success = True

                audio = Audio()

            youtube = Youtube()

        storage = Storage()
        sources = Sources()

    adapter = YouTubeAdapter(DummyConfig(), [])
    item = SourceItem(
        source_type="youtube",
        source_id="UC123",
        item_id="video123",
        title="title",
        published_at=datetime.now(timezone.utc),
        url="https://youtube.com/watch?v=video123",
        metadata={"channel_name": "ch"},
    )

    async def fake_transcript(_video_id):
        return None

    async def fake_audio(_video_id):
        audio = tmp_path / "blobs" / "youtube" / "audio" / "video123.m4a"
        audio.parent.mkdir(parents=True, exist_ok=True)
        audio.write_text("dummy", encoding="utf-8")
        return "audio transcript", "en", audio

    monkeypatch.setattr(adapter, "fetch_transcript", fake_transcript)
    monkeypatch.setattr(adapter, "transcribe_audio", fake_audio)

    raw = await adapter.fetch_content(item)
    assert raw.text == "audio transcript"
    assert raw.language == "en"
    assert not (tmp_path / "blobs" / "youtube" / "audio" / "video123.m4a").exists()


@pytest.mark.asyncio
async def test_youtube_adapter_uses_configured_transcript_language_order(monkeypatch, tmp_path):
    class _YouTube:
        transcript_languages = ["zh-Hans", "en"]

        class Audio:
            delete_after_success = True

        audio = Audio()

    class _Sources:
        youtube = _YouTube()

    class DummyConfig:
        blob_root = str(tmp_path / "blobs")
        sources = _Sources()

    adapter = YouTubeAdapter(DummyConfig(), [])
    called = {}

    def fake_fetch(video_id: str, languages: list[str]):
        called["video_id"] = video_id
        called["languages"] = languages
        return "ok", "zh-Hans"

    monkeypatch.setattr("cyberhermes.adapters.youtube.adapter.fetch_transcript", fake_fetch)

    out = await adapter.fetch_transcript("video123")
    assert out == ("ok", "zh-Hans")
    assert called["video_id"] == "video123"
    assert called["languages"] == ["zh-Hans", "en"]


@pytest.mark.asyncio
async def test_youtube_adapter_keeps_audio_on_failure(monkeypatch, tmp_path):
    class DummyConfig:
        class Storage:
            blob_root = str(tmp_path / "blobs")

        class Sources:
            class Youtube:
                transcript_languages = ["zh-Hans", "en"]

                class Audio:
                    delete_after_success = True

                audio = Audio()

            youtube = Youtube()

        storage = Storage()
        sources = Sources()

    adapter = YouTubeAdapter(DummyConfig(), [])
    item = SourceItem(
        source_type="youtube",
        source_id="UC123",
        item_id="video123",
        title="title",
        published_at=datetime.now(timezone.utc),
        url="https://youtube.com/watch?v=video123",
        metadata={},
    )

    async def fake_transcript(_video_id):
        return None

    async def fake_audio(_video_id):
        audio = tmp_path / "blobs" / "youtube" / "audio" / "video123.m4a"
        audio.parent.mkdir(parents=True, exist_ok=True)
        audio.write_text("dummy", encoding="utf-8")
        raise RuntimeError("transcribe failed")

    monkeypatch.setattr(adapter, "fetch_transcript", fake_transcript)
    monkeypatch.setattr(adapter, "transcribe_audio", fake_audio)

    with pytest.raises(RuntimeError):
        await adapter.fetch_content(item)
    assert (tmp_path / "blobs" / "youtube" / "audio" / "video123.m4a").exists()
