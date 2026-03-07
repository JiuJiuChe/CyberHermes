import pytest

from cyberhermes.adapters.bilibili.parse import parse_bilibili_video_id


def test_parse_bv_from_url():
    assert parse_bilibili_video_id(None, "https://www.bilibili.com/video/BV1wWPqzTEXg") == "BV1wWPqzTEXg"


def test_parse_av_from_url():
    assert parse_bilibili_video_id(None, "https://www.bilibili.com/video/av170001") == "av170001"


def test_parse_from_video_id():
    assert parse_bilibili_video_id("BV1xx411c7mD", None) == "BV1xx411c7mD"


def test_parse_invalid_input():
    with pytest.raises(ValueError):
        parse_bilibili_video_id(None, None)
