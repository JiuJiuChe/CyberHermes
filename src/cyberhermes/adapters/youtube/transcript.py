from __future__ import annotations

from collections.abc import Iterable

from youtube_transcript_api import YouTubeTranscriptApi


DEFAULT_TRANSCRIPT_LANGUAGES = ["zh-Hans", "zh-CN", "zh", "en"]


def fetch_transcript(
    video_id: str,
    languages: Iterable[str] | None = None,
) -> tuple[str, str] | None:
    preferred_languages = list(languages or DEFAULT_TRANSCRIPT_LANGUAGES)
    api = YouTubeTranscriptApi()
    try:
        transcript = api.fetch(video_id, languages=preferred_languages)
    except Exception:
        try:
            transcript = (
                api.list(video_id)
                .find_generated_transcript(preferred_languages)
                .fetch(preserve_formatting=False)
            )
        except Exception:
            return None

    text = "\n".join(chunk.text for chunk in transcript if chunk.text)
    if not text:
        return None
    return text, transcript.language_code
