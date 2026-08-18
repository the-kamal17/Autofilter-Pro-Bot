import os
import re

def env(name, default=""):
    return os.getenv(name, default).strip()

def int_env(name, default="0"):
    value = env(name, default)
    try:
        return int(value)
    except ValueError as exc:
        raise RuntimeError(f"{name} must be an integer, got {value!r}") from exc

def id_list(name):
    raw = env(name)
    if not raw:
        return []

    values = []
    for value in re.split(r"[\s,]+", raw):
        if not value:
            continue
        try:
            values.append(int(value))
        except ValueError as exc:
            raise RuntimeError(
                f"{name} contains an invalid numeric Telegram ID: {value!r}"
            ) from exc
    return values

class Config:
    API_ID = int_env("API_ID")
    API_HASH = env("API_HASH")
    BOT_TOKEN = env("BOT_TOKEN")
    SESSION_NAME = env("SESSION_NAME", "royal_autofilter")
    DATABASE_URI = env("DATABASE_URI")
    DATABASE_NAME = env("DATABASE_NAME", "royal_autofilter")

    ADMINS = id_list("ADMINS")
    INDEX_CHANNELS = id_list("INDEX_CHANNELS")

    PORT = int_env("PORT", "10000")

    PREMIUM_PRICE = int_env("PREMIUM_PRICE", "50")
    PREMIUM_DAYS = int_env("PREMIUM_DAYS", "30")

    FORCE_SUB_CHANNELS = id_list("FORCE_SUB_CHANNELS")
    LOG_CHANNEL = int_env("LOG_CHANNEL", "0")

    TMDB_API_KEY = env("TMDB_API_KEY")
    SHORTENER_API = env("SHORTENER_API")
    SHORTENER_URL = env("SHORTENER_URL")

cfg = Config()
