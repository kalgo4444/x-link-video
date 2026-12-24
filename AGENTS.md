# AGENTS.md

## Project

Telegram bot in Python 3.14 that replies with the video(s) from a public X
(Twitter) post. It runs with aiogram 3 long polling and downloads with
yt-dlp + ffmpeg.

## Commands

- Local run: `pip install -r requirements.txt` then `python -m app.main`
  (requires Python 3.14 and `ffmpeg` on PATH).
- Docker: `docker compose up -d --build`.
- No tests, test framework, or dev requirements exist; they were removed on
  purpose. Do not add tests unless asked.
- `docs/index.md` is the original plan; its test tasks and pytest references
  are stale. Treat `app/` and `README.md` as the source of truth.

## Architecture

- `app/main.py`: entrypoint, configures logging, creates `Bot`/`Dispatcher`,
  starts polling.
- `app/config.py`: loads `BOT_TOKEN` from the environment, falling back to
  `.env` at the repo root (custom parser, no `python-dotenv`). Existing env
  vars take precedence.
- `app/handlers.py`: `/start`, text messages. Valid URL -> send status,
  download via `asyncio.to_thread` inside `TemporaryDirectory` (so files are
  cleaned up), send each file with `answer_video(supports_streaming=True)`,
  delete status. Downloads are limited by an `asyncio.Semaphore(1)` to keep
  CPU/RAM low. Maps `NoVideoError`, `TooLargeError`, `DownloadError` to short
  messages and logs tracebacks.
- `app/urls.py`: `extract_post_url` only accepts `x.com` / `twitter.com`
  post status URLs and returns an `https://x.com/...` URL. Pass only these
  validated URLs to yt-dlp.
- `app/downloader.py`: synchronous `download(url, dest_dir)`. Prefers a
  single combined H.264/AAC MP4 at max 720p to avoid ffmpeg; falls back to
  merging separate streams with ffmpeg limited to 1 thread. If any file
  exceeds 50 MB, deletes it and retries at 480p; still too large raises
  `TooLargeError`. No media raises `NoVideoError`; other yt-dlp failures
  become `DownloadError`.

## Constraints

- Out of scope: database, webhook, job queue, Local Bot API Server,
  cookies/private posts, other sites. Do not add them.
- Never log or commit `BOT_TOKEN`. `.env` is excluded from git and Docker.
- Dependencies are pinned in `requirements.txt`. X changes can break
  downloads until the `yt-dlp` pin is bumped.
- Docker image uses `python:3.14-slim`, installs `ffmpeg`, runs as non-root
  `bot` user; `compose.yaml` uses `env_file: .env`, `restart: unless-stopped`,
  `mem_limit: 512m`, `cpus: 1.0`, and publishes no ports.
