from __future__ import annotations

from pathlib import Path


class AudioFallbackError(RuntimeError):
    pass


def transcribe_video_audio(video_id: str, blob_root: str) -> tuple[str, str, Path]:
    try:
        from yt_dlp import YoutubeDL
    except Exception as exc:  # pragma: no cover
        raise AudioFallbackError("yt-dlp not installed") from exc

    try:
        from faster_whisper import WhisperModel
    except Exception as exc:  # pragma: no cover
        raise AudioFallbackError("faster-whisper not installed") from exc

    audio_dir = Path(blob_root) / "youtube" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    outtmpl = str(audio_dir / f"{video_id}.%(ext)s")

    with YoutubeDL(
        {
            "format": "bestaudio/best",
            "outtmpl": outtmpl,
            "quiet": True,
            "noplaylist": True,
        }
    ) as ydl:
        ydl.download([f"https://www.youtube.com/watch?v={video_id}"])

    audio_file = next(audio_dir.glob(f"{video_id}.*"), None)
    if audio_file is None:
        raise AudioFallbackError("audio file not found")

    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(audio_file))
    text = "\n".join(segment.text.strip() for segment in segments if segment.text.strip())
    language = getattr(info, "language", "unknown")
    if not text:
        raise AudioFallbackError("transcription is empty")
    return text, language, audio_file
