# Bilibili Source + Unified Video Pipeline Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add Bilibili single-video text extraction (subtitle-first, whisper fallback) while refactoring YouTube into a shared video extraction pipeline.

**Architecture:** Introduce a shared `VideoTextAdapterBase` for transcript-first + audio fallback orchestration and transcript persistence. Migrate `YouTubeAdapter` to inherit from this base without behavior changes, then add `BilibiliAdapter` and CLI/config wiring for `bilibili-text video` with optional cookie support.

**Tech Stack:** Python 3.11+, Typer, Pydantic, yt-dlp, faster-whisper, pytest

---

### Task 1: Shared video adapter base
- Create `src/cyberhermes/adapters/video/base.py`
- Move common flow from YouTube adapter: transcript -> fallback -> save transcript -> return RawContent

### Task 2: Migrate YouTube adapter to base
- Modify `src/cyberhermes/adapters/youtube/adapter.py`
- Keep existing external behavior and tests unchanged

### Task 3: Add Bilibili parser + subtitle fetch
- Create `src/cyberhermes/adapters/bilibili/parse.py`
- Create `src/cyberhermes/adapters/bilibili/subtitle.py`
- Create `src/cyberhermes/adapters/bilibili/adapter.py`

### Task 4: Config schema + CLI
- Modify `src/cyberhermes/config/schema.py` for optional `sources.bilibili`
- Modify `src/cyberhermes/cli.py` add `bilibili-text video`
- Update `README.md` and `config.example.yaml`

### Task 5: Tests
- Add tests for parse/adapter/cli/config compatibility
- Ensure existing tests pass

### Task 6: Real-link validation
- Run extraction for:
  - YouTube: https://www.youtube.com/watch?v=NkNqGo98ey0
  - Bilibili: https://www.bilibili.com/video/BV1wWPqzTEXg
- Confirm transcript files written to blob path

### Task 7: Commit series
- Small commits per milestone
- Final summary commit for docs
