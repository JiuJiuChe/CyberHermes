from __future__ import annotations

import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def _json_get(url: str, headers: dict[str, str] | None = None) -> dict:
    req = Request(url, headers=headers or {})
    with urlopen(req, timeout=20) as resp:  # nosec B310
        return json.loads(resp.read().decode("utf-8"))


def fetch_bilibili_subtitle(video_id: str, cookie: str | None = None) -> tuple[str, str] | None:
    params = urlencode({"bvid": video_id}) if video_id.upper().startswith("BV") else urlencode({"aid": video_id.lower().replace("av", "")})
    headers = {"User-Agent": "Mozilla/5.0"}
    if cookie:
        headers["Cookie"] = cookie

    view = _json_get(f"https://api.bilibili.com/x/web-interface/view?{params}", headers=headers)
    data = view.get("data") or {}
    subtitle = (data.get("subtitle") or {})
    subtitle_list = subtitle.get("list") or []
    if not subtitle_list:
        return None

    subtitle_url = subtitle_list[0].get("subtitle_url")
    if not subtitle_url:
        return None
    if subtitle_url.startswith("//"):
        subtitle_url = f"https:{subtitle_url}"

    sub_json = _json_get(subtitle_url, headers=headers)
    body = sub_json.get("body") or []
    text = "\n".join(line.get("content", "").strip() for line in body if line.get("content"))
    if not text:
        return None

    lang = subtitle_list[0].get("lan") or sub_json.get("lan") or "zh-CN"
    return text, lang
