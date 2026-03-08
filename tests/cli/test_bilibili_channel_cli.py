from datetime import datetime, timezone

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
  bilibili: {}
""",
        encoding="utf-8",
    )


def test_cli_bilibili_channel_mode_formats(monkeypatch, tmp_path):
    config = tmp_path / "config.yaml"
    _write_config(config)

    items = [
        SourceItem(
            source_type="bilibili",
            source_id="123",
            item_id="BV1wWPqzTEXg",
            title="demo",
            published_at=datetime.now(timezone.utc),
            url="https://www.bilibili.com/video/BV1wWPqzTEXg",
            metadata={},
        )
    ]

    async def fake_list_in_window(self, channel_id, channel_name, now, window_hours=24):
        _ = (self, channel_id, channel_name, now, window_hours)
        return items

    async def fake_extract_item(self, item):
        _ = self
        return f"text-{item.item_id}"

    monkeypatch.setattr(
        "cyberhermes.adapters.bilibili.adapter.BilibiliAdapter.list_channel_videos_in_window",
        fake_list_in_window,
    )
    monkeypatch.setattr(
        "cyberhermes.adapters.bilibili.adapter.BilibiliAdapter.extract_text_for_item",
        fake_extract_item,
    )

    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "bilibili-text",
            "channel",
            "--mid",
            "123",
            "--up-name",
            "up",
            "--config",
            str(config),
            "--window-hours",
            "24",
        ],
    )

    assert result.exit_code == 0
    assert "===== VIDEO: BV1wWPqzTEXg | demo =====" in result.output
    assert "text-BV1wWPqzTEXg" in result.output
