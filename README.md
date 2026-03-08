# CyberHermes

Video text extractor (subtitle-first, Whisper fallback).

## Commands

Validate config:

```bash
uv run cyberhermes validate-config --config config.yaml
```

Extract one YouTube video by ID:

```bash
uv run cyberhermes youtube-text video --video-id <VIDEO_ID> --config config.yaml
```

Extract one YouTube video by URL:

```bash
uv run cyberhermes youtube-text video --video-url "https://www.youtube.com/watch?v=<VIDEO_ID>" --config config.yaml
```

Extract all YouTube channel videos in the last 24 hours:

```bash
uv run cyberhermes youtube-text channel --channel-id <CHANNEL_ID> --channel-name "<CHANNEL_NAME>" --config config.yaml --window-hours 24
```

Extract one Bilibili video by ID (BV/av):

```bash
uv run cyberhermes bilibili-text video --video-id <BV_OR_AV_ID> --config config.yaml
```

Extract one Bilibili video by URL:

```bash
uv run cyberhermes bilibili-text video --video-url "https://www.bilibili.com/video/<BV_OR_AV_ID>" --config config.yaml
```

Extract recent Bilibili channel videos (last 24h by default):

```bash
uv run cyberhermes bilibili-text channel --mid <MID> --up-name "<UP_NAME>" --config config.yaml --window-hours 24
# or
uv run cyberhermes bilibili-text channel --space-url "https://space.bilibili.com/<MID>/video" --up-name "<UP_NAME>" --config config.yaml --window-hours 24
```


## Behavior

1. Try source subtitle first (language priority from config).
2. If subtitle is unavailable, download audio and transcribe with Whisper.
3. Return text as-is; no translation step.
4. Save transcript text to `{blob_root}/{source}/transcripts/<video_id>.txt`.
5. Delete downloaded audio after successful transcription when enabled.


Note: Some Bilibili channel APIs may trigger anti-bot checks. You can set either `sources.bilibili.cookie` (raw cookie string) or `sources.bilibili.cookie_file` (path to a local file containing that raw cookie string). `cookie_file` is recommended to avoid putting sensitive values directly in config.
