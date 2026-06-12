from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _parse_int(key: str) -> int | None:
    val = os.getenv(key, "")
    try:
        return int(val) if val else None
    except ValueError:
        return None


class Config:
    TOKEN: str = os.getenv("DISCORD_TOKEN", "")
    PREFIX: str = os.getenv("COMMAND_PREFIX", "$")
    WELCOME_CHANNEL_ID: int | None = _parse_int("WELCOME_CHANNEL_ID")
    LOG_CHANNEL_ID: int | None = _parse_int("LOG_CHANNEL_ID")
    TICKET_CATEGORY_ID: int | None = _parse_int("TICKET_CATEGORY_ID")
    DATABASE_PATH: Path = Path("database.db")
    LOG_DIR: Path = Path("logs")
