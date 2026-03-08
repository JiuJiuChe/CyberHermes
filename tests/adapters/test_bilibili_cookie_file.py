from pathlib import Path

import pytest

from cyberhermes.adapters.bilibili.adapter import BilibiliAdapter
from cyberhermes.config.schema import load_config


def _write_config(path: Path, cookie_file: str | None = None, cookie: str | None = None):
    cookie_line = f"    cookie: {cookie}\n" if cookie is not None else "    cookie: null\n"
    cookie_file_line = f"    cookie_file: {cookie_file}\n" if cookie_file is not None else "    cookie_file: null\n"
    path.write_text(
        """
service:
  timezone: UTC
storage:
  blob_root: ./data/blobs
sources:
  bilibili:
    transcript_languages: [zh-CN, zh, en]
    audio:
      delete_after_success: true
"""
        + cookie_line
        + cookie_file_line,
        encoding="utf-8",
    )


def test_cookie_file_is_loaded(tmp_path):
    cookie_file = tmp_path / "bili.cookie"
    cookie_file.write_text("SESSDATA=abc; bili_jct=def", encoding="utf-8")

    config = tmp_path / "config.yaml"
    _write_config(config, cookie_file=str(cookie_file))
    cfg = load_config(config)

    adapter = BilibiliAdapter(cfg)
    assert adapter._cookie() == "SESSDATA=abc; bili_jct=def"


def test_cookie_string_overrides_cookie_file(tmp_path):
    cookie_file = tmp_path / "bili.cookie"
    cookie_file.write_text("SESSDATA=file", encoding="utf-8")

    config = tmp_path / "config.yaml"
    _write_config(config, cookie_file=str(cookie_file), cookie="SESSDATA=inline")
    cfg = load_config(config)

    adapter = BilibiliAdapter(cfg)
    assert adapter._cookie() == "SESSDATA=inline"


def test_missing_cookie_file_raises(tmp_path):
    config = tmp_path / "config.yaml"
    _write_config(config, cookie_file=str(tmp_path / "missing.cookie"))
    cfg = load_config(config)

    adapter = BilibiliAdapter(cfg)
    with pytest.raises(RuntimeError):
        adapter._cookie()
