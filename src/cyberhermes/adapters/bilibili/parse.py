from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse


_BV_RE = re.compile(r"(BV[0-9A-Za-z]+)")
_AV_RE = re.compile(r"(?:^|\D)(av\d+)(?:\D|$)", re.IGNORECASE)


def parse_bilibili_video_id(video_id: str | None, video_url: str | None) -> str:
    if bool(video_id) == bool(video_url):
        raise ValueError("Provide either --video-id or --video-url")

    if video_id:
        value = video_id.strip()
        if not value:
            raise ValueError("video id is empty")
        return value

    parsed = urlparse(video_url or "")
    path = parsed.path or ""

    bv_match = _BV_RE.search(path)
    if bv_match:
        return bv_match.group(1)

    av_match = _AV_RE.search(path)
    if av_match:
        return av_match.group(1).lower()

    # Rare URL forms may pass bvid in query
    bvid = parse_qs(parsed.query).get("bvid", [""])[0].strip()
    if bvid:
        return bvid

    raise ValueError("Could not parse bilibili video id from input")
