from pathlib import Path
from typing import Any

import yt_dlp
from yt_dlp.utils import DownloadError as YtDlpDownloadError
from yt_dlp.utils import YoutubeDLError

MAX_FILE_SIZE = 50 * 1024 * 1024
MAX_HEIGHT = 720
FALLBACK_HEIGHT = 480
SOCKET_TIMEOUT = 30
PARTIAL_SUFFIXES = ('.part', '.ytdl')


class DownloadError(Exception):
    pass


class NoVideoError(DownloadError):
    pass


class TooLargeError(DownloadError):
    pass


def _format_selector(max_height: int) -> str:
    return '/'.join([
        f'best[ext=mp4][vcodec^=avc1][acodec^=mp4a][height<={max_height}]',
        f'best[ext=mp4][height<={max_height}]',
        f'bestvideo[vcodec^=avc1][height<={max_height}]'
        f'+bestaudio[acodec^=mp4a]',
        f'bestvideo[height<={max_height}]+bestaudio',
    ])


def _download_once(url: str, dest_dir: Path, max_height: int) -> list[Path]:
    options: dict[str, Any] = {
        'format': _format_selector(max_height),
        'merge_output_format': 'mp4',
        'outtmpl': str(dest_dir / '%(id)s-%(autonumber)s.%(ext)s'),
        'socket_timeout': SOCKET_TIMEOUT,
        'postprocessor_args': {'ffmpeg': ['-threads', '1']},
        'quiet': True,
        'no_warnings': True,
        'noprogress': True,
    }
    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            downloader.extract_info(url, download=True)
    except YtDlpDownloadError as error:
        if 'no video' in str(error).lower():
            raise NoVideoError(str(error)) from error
        raise DownloadError(str(error)) from error
    except YoutubeDLError as error:
        raise DownloadError(str(error)) from error
    paths = sorted(
        path
        for path in dest_dir.iterdir()
        if path.is_file() and not path.name.endswith(PARTIAL_SUFFIXES)
    )
    if not paths:
        raise NoVideoError('No video found in this post')
    return paths


def _within_limit(paths: list[Path]) -> bool:
    return all(path.stat().st_size <= MAX_FILE_SIZE for path in paths)


def _remove_paths(paths: list[Path]) -> None:
    for path in paths:
        path.unlink(missing_ok=True)


def download(url: str, dest_dir: Path) -> list[Path]:
    directory = Path(dest_dir)
    directory.mkdir(parents=True, exist_ok=True)
    paths = _download_once(url, directory, MAX_HEIGHT)
    if _within_limit(paths):
        return paths
    _remove_paths(paths)
    paths = _download_once(url, directory, FALLBACK_HEIGHT)
    if _within_limit(paths):
        return paths
    _remove_paths(paths)
    raise TooLargeError('Video is larger than 50 MB')
