import re
from urllib.parse import urlsplit

CANDIDATE = re.compile(
    r'https?://[^\s<>"]+|'
    r'(?<![\w@./-])(?:www\.|mobile\.)?(?:x|twitter)\.com/[^\s<>"]+',
    re.IGNORECASE,
)
ALLOWED_HOSTS = frozenset({
    'x.com',
    'www.x.com',
    'mobile.x.com',
    'twitter.com',
    'www.twitter.com',
    'mobile.twitter.com',
})
POST_PATH = re.compile(r'^/[A-Za-z0-9_]+/status/\d+$')
TRAILING = '.,;:!?)]}\'"'


def _normalize(candidate: str) -> str | None:
    if '://' not in candidate:
        candidate = f'https://{candidate}'
    try:
        parts = urlsplit(candidate)
    except ValueError:
        return None
    if parts.scheme.lower() not in {'http', 'https'}:
        return None
    host = parts.netloc.lower()
    if host not in ALLOWED_HOSTS:
        return None
    path = parts.path.rstrip('/')
    if POST_PATH.match(path) is None:
        return None
    return f'https://x.com{path}'


def extract_post_url(text: str) -> str | None:
    for match in CANDIDATE.finditer(text):
        candidate = match.group(0).rstrip(TRAILING)
        url = _normalize(candidate)
        if url is not None:
            return url
    return None
