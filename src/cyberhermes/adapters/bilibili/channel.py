from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import datetime, timezone
from urllib.parse import quote, urlencode, urlparse
from urllib.request import Request, urlopen

from cyberhermes.adapters.base import SourceItem

_MIXIN_KEY_ENC_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35,
    27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13,
    37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4,
    22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36, 20, 34, 44, 52,
]


def _json_get(url: str, headers: dict[str, str] | None = None) -> dict:
    req = Request(url, headers=headers or {})
    with urlopen(req, timeout=20) as resp:  # nosec B310
        return json.loads(resp.read().decode("utf-8"))


def _mixin_key(img_key: str, sub_key: str) -> str:
    raw = img_key + sub_key
    mixed = "".join(raw[i] for i in _MIXIN_KEY_ENC_TAB)
    return mixed[:32]


def _signed_wbi_params(base_params: dict[str, str]) -> dict[str, str]:
    headers = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.bilibili.com/"}
    nav = _json_get("https://api.bilibili.com/x/web-interface/nav", headers=headers)
    data = nav.get("data") or {}
    wbi_img = data.get("wbi_img") or {}

    img_key = (wbi_img.get("img_url", "").rsplit("/", 1)[-1].split(".")[0])
    sub_key = (wbi_img.get("sub_url", "").rsplit("/", 1)[-1].split(".")[0])
    if not img_key or not sub_key:
        raise RuntimeError("failed to obtain bilibili wbi keys")

    mixin = _mixin_key(img_key, sub_key)

    params = dict(base_params)
    params["wts"] = str(int(time.time()))
    params = {
        k: "".join(ch for ch in str(v) if ch not in "!'()*")
        for k, v in params.items()
    }

    query = "&".join(f"{quote(k)}={quote(str(params[k]))}" for k in sorted(params))
    params["w_rid"] = hashlib.md5((query + mixin).encode("utf-8")).hexdigest()
    return params


def parse_mid(mid: str | None, space_url: str | None) -> str:
    if bool(mid) == bool(space_url):
        raise ValueError("Provide either --mid or --space-url")
    if mid:
        value = mid.strip()
        if not value.isdigit():
            raise ValueError("--mid must be numeric")
        return value

    parsed = urlparse(space_url or "")
    match = re.search(r"/([0-9]+)", parsed.path or "")
    if not match:
        raise ValueError("Could not parse mid from --space-url")
    return match.group(1)


def list_recent_videos(mid: str, up_name: str | None = None, cookie: str | None = None, page_size: int = 30) -> list[SourceItem]:
    headers = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.bilibili.com/"}
    if cookie:
        headers["Cookie"] = cookie

    params = _signed_wbi_params(
        {
            "mid": mid,
            "pn": "1",
            "ps": str(page_size),
            "order": "pubdate",
        }
    )
    url = f"https://api.bilibili.com/x/space/wbi/arc/search?{urlencode(params)}"
    payload = _json_get(url, headers=headers)

    if payload.get("code") != 0:
        raise RuntimeError(f"bilibili list API failed: code={payload.get('code')} message={payload.get('message')}")

    data = payload.get("data") or {}
    vlist = ((data.get("list") or {}).get("vlist") or [])

    source_name = up_name or (data.get("name") or mid)
    items: list[SourceItem] = []
    for entry in vlist:
        bvid = (entry.get("bvid") or "").strip()
        if not bvid:
            continue
        pub_ts = int(entry.get("created") or 0)
        published_at = datetime.fromtimestamp(pub_ts, tz=timezone.utc) if pub_ts > 0 else datetime.now(timezone.utc)
        title = entry.get("title") or bvid
        items.append(
            SourceItem(
                source_type="bilibili",
                source_id=mid,
                item_id=bvid,
                title=title,
                published_at=published_at,
                url=f"https://www.bilibili.com/video/{bvid}",
                metadata={"up_name": source_name},
            )
        )

    return items
