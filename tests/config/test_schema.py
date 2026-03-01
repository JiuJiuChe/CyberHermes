from pathlib import Path

from cyberhermes.config.schema import load_config


def test_load_valid_minimal_config(tmp_path: Path) -> None:
    config = tmp_path / "config.yaml"
    config.write_text(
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

    cfg = load_config(config)
    assert cfg.service.timezone == "UTC"
    assert cfg.sources.youtube.transcript_languages == ["zh-Hans", "zh-CN", "zh", "en"]
    assert cfg.sources.youtube.audio.delete_after_success is True


def test_custom_transcript_languages_and_audio_policy(tmp_path: Path) -> None:
    config = tmp_path / "config.yaml"
    config.write_text(
        """
service:
  timezone: UTC
storage:
  blob_root: ./tmp/blobs
sources:
  youtube:
    transcript_languages: [zh-Hans, en]
    audio:
      delete_after_success: false
    channels:
      - channel_id: UC123
        name: ch
""",
        encoding="utf-8",
    )

    cfg = load_config(config)
    assert cfg.sources.youtube.transcript_languages == ["zh-Hans", "en"]
    assert cfg.sources.youtube.audio.delete_after_success is False
