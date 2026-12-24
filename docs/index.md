# X Video Telegram Bot: Implementation Plan

## Goal
A user sends an X (Twitter) post URL; the bot replies with the video(s) from that post.

## Stack
Python 3.14, aiogram 3 (long polling), yt-dlp (as a Python library), ffmpeg, Docker Compose.

## Out of scope
Database, webhook, job queue, Local Bot API Server, cookies/private posts, other sites. Do not add them.

## Structure
```
.
├── app/
│   ├── __init__.py
│   ├── main.py          # entry point, starts polling
│   ├── config.py        # reads BOT_TOKEN from env, fails fast if missing
│   ├── handlers.py      # /start, URL messages, fallback
│   ├── urls.py          # URL extraction and validation
│   └── downloader.py    # yt-dlp wrapper
├── tests/
│   ├── test_urls.py
│   └── test_downloader.py
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── compose.yaml
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

## Rules
- Pin the latest stable dependency versions at implementation time.
- Never log or commit `BOT_TOKEN`. Exclude `.env` from git and the Docker image.
- Pass only validated URLs to yt-dlp.

## Tasks
Do them in order. Run the check before moving on.

### 1. Scaffold
Create the structure, dependency files, ignore files and `config.py`.
**Check:** starting without `BOT_TOKEN` exits with a clear message.

### 2. URL validation (`urls.py`)
- Write tests first.
- `extract_post_url(text) -> str | None`
- Accept `x.com` and `twitter.com` (optional `www.` or `mobile.`), path `/<user>/status/<id>` or `/i/status/<id>`.
- Strip query parameters. Reject look-alike domains such as `x.com.evil.com` and `notx.com`.

**Check:** `pytest tests/test_urls.py` passes.

### 3. Downloader (`downloader.py`)
- `download(url, dest_dir) -> list[Path]`, synchronous.
- Output MP4, prefer H.264/AAC, max 720p. Set `socket_timeout`.
- A post may hold several videos: return all of them. Use unique filenames.
- Telegram limit is 50 MB per file. If a file is larger, retry at 480p; if still larger, raise `TooLargeError`.
- No video in the post: raise `NoVideoError`. Other yt-dlp failures: raise `DownloadError`.

**Check:** tests with a mocked `YoutubeDL` cover success, multiple videos, too large, no video.

### 4. Handlers and entry point
- `/start`: short usage text.
- Valid URL: send a "Downloading..." status, run `download` via `asyncio.to_thread` inside a `TemporaryDirectory`, send each file with `answer_video` (`supports_streaming=True`), delete the status.
- Limit concurrent downloads with `asyncio.Semaphore(2)`.
- Map each error to a short user message; log the traceback.
- Any other text: ask for an X post URL.

**Check:** with a real token, a public video post returns a playable video.

### 5. Docker
- `python:3.14-slim`, install `ffmpeg`, run as a non-root user.
- `compose.yaml`: `env_file: .env`, `restart: unless-stopped`, no published ports.

**Check:** `docker compose up -d --build` starts and the bot replies.

### 6. README
Setup (BotFather token, `.env`), run, update yt-dlp, known limits.

## Done when
- [ ] All tests pass
- [ ] Public video post: video received
- [ ] Post without video and invalid URL: clear message
- [ ] No temporary files left after any request
- [ ] Bot stays responsive during a download