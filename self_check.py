"""Offline configuration/static sanity check. Does not call Telegram or MongoDB."""

import os

os.environ.setdefault("API_ID", "12345")
os.environ.setdefault("API_HASH", "dummy")
os.environ.setdefault("BOT_TOKEN", "123456:dummy")
os.environ.setdefault("DATABASE_URI", "mongodb://localhost:27017")
os.environ.setdefault("ADMINS", "123456789")
os.environ.setdefault("INDEX_CHANNELS", "-1001234567890")
os.environ.setdefault("PORT", "10000")

from config import cfg

assert cfg.API_ID == 12345
assert cfg.ADMINS == [123456789]
assert cfg.INDEX_CHANNELS == [-1001234567890]
assert cfg.PORT == 10000
assert -100 not in cfg.INDEX_CHANNELS
print("OFFLINE CONFIG CHECK: PASS")
