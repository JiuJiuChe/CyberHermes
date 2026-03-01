# CyberHermes

YouTube text extractor (transcript-first, Whisper fallback).

## Commands

Validate config:

```bash
uv run cyberhermes validate-config --config config.yaml
```

Extract one video by ID:

```bash
uv run cyberhermes youtube-text video --video-id <VIDEO_ID> --config config.yaml
```

Extract one video by URL:

```bash
uv run cyberhermes youtube-text video --video-url "https://www.youtube.com/watch?v=<VIDEO_ID>" --config config.yaml
```

Extract all channel videos in the last 24 hours:

```bash
uv run cyberhermes youtube-text channel --channel-id <CHANNEL_ID> --channel-name "<CHANNEL_NAME>" --config config.yaml --window-hours 24
```

## Behavior

1. Try transcript first (language priority from config: default zh-Hans/zh-CN/zh/en).
2. If transcript is unavailable, download audio and transcribe with Whisper.
3. Return text as-is; no translation step.
4. Save transcript text to `{blob_root}/youtube/transcripts/<video_id>.txt`.
5. Delete downloaded audio after successful transcription when enabled.
