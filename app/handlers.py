import asyncio
import logging
from contextlib import suppress
from pathlib import Path
from tempfile import TemporaryDirectory

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile, Message

from app.downloader import (
    DownloadError,
    NoVideoError,
    TooLargeError,
    download,
)
from app.urls import extract_post_url

USAGE_TEXT = (
    'Send me a link to a public X (Twitter) post and I will reply with its '
    'video.'
)
DOWNLOADING_TEXT = 'Downloading...'
INVALID_URL_TEXT = 'Please send a link to an X (Twitter) post.'
NO_VIDEO_TEXT = 'No video was found in this post.'
TOO_LARGE_TEXT = 'This video is larger than 50 MB and cannot be sent.'
DOWNLOAD_ERROR_TEXT = 'Could not download this video. Please try again.'
UNEXPECTED_ERROR_TEXT = 'Something went wrong. Please try again.'

DOWNLOAD_SEMAPHORE = asyncio.Semaphore(2)
logger = logging.getLogger(__name__)
router = Router()


@router.message(CommandStart())
async def handle_start(message: Message) -> None:
    await message.answer(USAGE_TEXT)


@router.message(F.text)
async def handle_text(message: Message) -> None:
    url = extract_post_url(message.text or '')
    if url is None:
        await message.answer(INVALID_URL_TEXT)
        return
    status = await message.answer(DOWNLOADING_TEXT)
    try:
        with TemporaryDirectory() as directory:
            async with DOWNLOAD_SEMAPHORE:
                paths = await asyncio.to_thread(
                    download, url, Path(directory)
                )
            for path in paths:
                await message.answer_video(
                    FSInputFile(path), supports_streaming=True
                )
    except NoVideoError:
        logger.exception('No video found for %s', url)
        await message.answer(NO_VIDEO_TEXT)
    except TooLargeError:
        logger.exception('Video too large for %s', url)
        await message.answer(TOO_LARGE_TEXT)
    except DownloadError:
        logger.exception('Download failed for %s', url)
        await message.answer(DOWNLOAD_ERROR_TEXT)
    except Exception:
        logger.exception('Unexpected error for %s', url)
        await message.answer(UNEXPECTED_ERROR_TEXT)
    finally:
        with suppress(TelegramAPIError):
            await status.delete()
