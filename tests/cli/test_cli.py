from datetime import datetime, timedelta, timezone

from typer.testing import CliRunner

from cyberhermes.adapters.base import SourceItem
from cyberhermes.cli import app


def _write_config(path):
    path.write_text(
        """
service:
  timezone: UTC
storage:
  blob_root: ./data/blobs
sources:
  youtube:
    channels: []
""",
        encoding="utf-8",
    )


def test_cli_video_mode_prints_text(monkeypatch, tmp_path):
    config = tmp_path / "config.yaml"
    _write_config(config)

    async def fake_extract_by_video(_cfg, video_id: str):
        assert video_id == "abc123"
        return "hello text"

    monkeypatch.setattr("cyberhermes.cli.extract_text_by_video_id", fake_extract_by_video)

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["youtube-text", "video", "--video-id", "abc123", "--config", str(config)],
    )

    assert result.exit_code == 0
    assert result.output == "hello text\n"


def test_cli_channel_mode_filters_24h_and_formats(monkeypatch, tmp_path):
    config = tmp_path / "config.yaml"
    _write_config(config)
    now = datetime.now(timezone.utc)

    videos = [
        SourceItem(
            source_type="youtube",
            source_id="UC1",
            item_id="new1",
            title="new-title",
            published_at=now - timedelta(hours=2),
            url="u1",
            metadata={},
        ),
        SourceItem(
            source_type="youtube",
            source_id="UC1",
            item_id="old1",
            title="old-title",
            published_at=now - timedelta(hours=30),
            url="u2",
            metadata={},
        ),
    ]

    async def fake_list_in_window(self, channel_id, channel_name, now, window_hours=24):
        _ = (self, channel_id, channel_name, now, window_hours)
        return [videos[0]]

    async def fake_extract_item(self, item):
        _ = self
        return f"text-{item.item_id}"

    monkeypatch.setattr(
        "cyberhermes.adapters.youtube.adapter.YouTubeAdapter.list_channel_videos_in_window",
        fake_list_in_window,
    )
    monkeypatch.setattr(
        "cyberhermes.adapters.youtube.adapter.YouTubeAdapter.extract_text_for_item",
        fake_extract_item,
    )

    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "youtube-text",
            "channel",
            "--channel-id",
            "UC1",
            "--channel-name",
            "test",
            "--config",
            str(config),
            "--window-hours",
            "24",
        ],
    )

    assert result.exit_code == 0
    assert "===== VIDEO: new1 | new-title =====" in result.output
    assert "text-new1" in result.output
    assert "old1" not in result.output


def test_cli_video_mode_rejects_missing_input(tmp_path):
    config = tmp_path / "config.yaml"
    _write_config(config)

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["youtube-text", "video", "--config", str(config)],
    )

    assert result.exit_code != 0
    assert "Provide either --video-id or --video-url" in result.output
