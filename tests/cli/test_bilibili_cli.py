from typer.testing import CliRunner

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


def test_cli_bilibili_video_mode_prints_text(monkeypatch, tmp_path):
    config = tmp_path / "config.yaml"
    _write_config(config)

    async def fake_extract(self, video_id: str):
        assert video_id == "BV1wWPqzTEXg"
        return "bili text"

    monkeypatch.setattr("cyberhermes.adapters.bilibili.adapter.BilibiliAdapter.extract_text_by_video_id", fake_extract)

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["bilibili-text", "video", "--video-id", "BV1wWPqzTEXg", "--config", str(config)],
    )

    assert result.exit_code == 0
    assert result.output == "bili text\n"
