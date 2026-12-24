import os
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent.parent / '.env'


class ConfigError(Exception):
    pass


def _load_dotenv() -> None:
    if not ENV_PATH.is_file():
        return
    for line in ENV_PATH.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip().strip('"\'')
        if key:
            os.environ.setdefault(key, value)


def get_bot_token() -> str:
    _load_dotenv()
    token = os.getenv('BOT_TOKEN', '').strip()
    if not token:
        raise ConfigError(
            'BOT_TOKEN is not set. Add it to .env or the environment.'
        )
    return token
