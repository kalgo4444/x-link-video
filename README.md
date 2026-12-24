# X Video Telegram Bot

Send the bot a link to a public X (Twitter) post and it replies with the
video(s) from that post.

## Setup

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token.
2. Copy `.env.example` to `.env` and set `BOT_TOKEN`.
3. Install Python 3.14 and ffmpeg.

## Run locally

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

## Run with Docker

```sh
docker compose up -d --build
```

The bot uses long polling and publishes no ports.

## Update yt-dlp

X changes can break downloads until yt-dlp is updated:

```sh
pip install -U yt-dlp
```

Also bump the pinned version in `requirements.txt`, or rebuild the Docker
image after updating it.

## Known limits

- Public posts only; cookies and private posts are not supported.
- Only `x.com` and `twitter.com` post URLs are accepted.
- Telegram allows up to 50 MB per file. The bot tries up to 720p, retries at
  480p if too large, and refuses the file if it is still over 50 MB.
