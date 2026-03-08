from __future__ import annotations

import asyncio
from datetime import datetime
from urllib.parse import parse_qs, urlparse
from zoneinfo import ZoneInfo

import typer

from cyberhermes.adapters.base import SourceItem
from cyberhermes.adapters.bilibili.adapter import BilibiliAdapter
from cyberhermes.adapters.bilibili.channel import parse_mid
from cyberhermes.adapters.bilibili.parse import parse_bilibili_video_id
from cyberhermes.adapters.youtube.adapter import YouTubeAdapter
from cyberhermes.config.schema import AppConfig, load_config

app = typer.Typer(help="CyberHermes video text extractor")
youtube_app = typer.Typer(help="YouTube text extraction commands")
bilibili_app = typer.Typer(help="Bilibili text extraction commands")
app.add_typer(youtube_app, name="youtube-text")
app.add_typer(bilibili_app, name="bilibili-text")


@app.command("validate-config")
def validate_config(config: str = typer.Option(..., "--config")) -> None:
    load_config(config)
    typer.echo("Config is valid")


def parse_video_id(video_id: str | None, video_url: str | None) -> str:
    if bool(video_id) == bool(video_url):
        raise typer.BadParameter("Provide either --video-id or --video-url")
    if video_id:
        return video_id.strip()

    parsed = urlparse(video_url or "")
    if parsed.netloc.endswith("youtu.be"):
        vid = parsed.path.strip("/")
        if vid:
            return vid
    query_id = parse_qs(parsed.query).get("v", [""])[0].strip()
    if query_id:
        return query_id
    raise typer.BadParameter("Could not parse video id from --video-url")


def _youtube_adapter(cfg: AppConfig) -> YouTubeAdapter:
    youtube = cfg.sources.youtube
    if youtube is None:
        raise typer.BadParameter("youtube source not configured")
    return YouTubeAdapter(cfg, youtube.channels)


def _bilibili_adapter(cfg: AppConfig) -> BilibiliAdapter:
    if cfg.sources.bilibili is None:
        raise typer.BadParameter("bilibili source not configured")
    return BilibiliAdapter(cfg)


async def extract_text_by_video_id(cfg: AppConfig, video_id: str) -> str:
    return await _youtube_adapter(cfg).extract_text_by_video_id(video_id)


async def extract_text_for_item(cfg: AppConfig, item: SourceItem) -> str:
    return await _youtube_adapter(cfg).extract_text_for_item(item)


def _render_channel_output(adapter, items: list[SourceItem]) -> str:
    output_parts: list[str] = []
    for item in items:
        text = asyncio.run(adapter.extract_text_for_item(item))
        output_parts.append(f"===== VIDEO: {item.item_id} | {item.title} =====\n{text}\n")
    return "\n".join(output_parts).rstrip("\n")


@youtube_app.command("video")
def youtube_video(
    config: str = typer.Option(..., "--config"),
    video_id: str | None = typer.Option(None, "--video-id"),
    video_url: str | None = typer.Option(None, "--video-url"),
) -> None:
    cfg = load_config(config)
    resolved_video_id = parse_video_id(video_id, video_url)
    text = asyncio.run(extract_text_by_video_id(cfg, resolved_video_id))
    typer.echo(text)


@youtube_app.command("channel")
def youtube_channel(
    channel_id: str = typer.Option(..., "--channel-id"),
    channel_name: str = typer.Option(..., "--channel-name"),
    config: str = typer.Option(..., "--config"),
    window_hours: int = typer.Option(24, "--window-hours"),
) -> None:
    cfg = load_config(config)
    adapter = _youtube_adapter(cfg)
    now = datetime.now(ZoneInfo(cfg.service.timezone))
    videos = asyncio.run(
        adapter.list_channel_videos_in_window(
            channel_id=channel_id,
            channel_name=channel_name,
            now=now,
            window_hours=window_hours,
        )
    )
    typer.echo(_render_channel_output(adapter, videos))


@bilibili_app.command("video")
def bilibili_video(
    config: str = typer.Option(..., "--config"),
    video_id: str | None = typer.Option(None, "--video-id"),
    video_url: str | None = typer.Option(None, "--video-url"),
) -> None:
    cfg = load_config(config)
    try:
        resolved_video_id = parse_bilibili_video_id(video_id, video_url)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc

    text = asyncio.run(_bilibili_adapter(cfg).extract_text_by_video_id(resolved_video_id))
    typer.echo(text)


@bilibili_app.command("channel")
def bilibili_channel(
    config: str = typer.Option(..., "--config"),
    mid: str | None = typer.Option(None, "--mid"),
    space_url: str | None = typer.Option(None, "--space-url"),
    up_name: str = typer.Option("bilibili-up", "--up-name"),
    window_hours: int = typer.Option(24, "--window-hours"),
) -> None:
    cfg = load_config(config)
    adapter = _bilibili_adapter(cfg)
    try:
        resolved_mid = parse_mid(mid, space_url)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc

    now = datetime.now(ZoneInfo(cfg.service.timezone))
    videos = asyncio.run(
        adapter.list_channel_videos_in_window(
            channel_id=resolved_mid,
            channel_name=up_name,
            now=now,
            window_hours=window_hours,
        )
    )
    typer.echo(_render_channel_output(adapter, videos))


if __name__ == "__main__":
    app()
