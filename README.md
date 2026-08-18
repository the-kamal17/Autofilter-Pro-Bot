# Royal AutoFilter — Verified Foundation

This is a fresh Pyrogram + MongoDB project focused on a stable Render deployment.

## What is actually implemented
- Pyrogram bot
- Channel post auto-indexing for document/video/audio
- MongoDB storage and text search
- Inline search results
- File delivery using `copy_message`
- `/start`, `/help`, `/id`, `/stats`, `/premium`, `/admin`, `/addpremium`
- Premium expiry storage
- Render health endpoint
- Startup validation for configuration and channel IDs
- No fake `-100` placeholder IDs
- Blocking MongoDB calls moved off the asyncio event loop

## Critical Render configuration

Set these:
- `API_ID`
- `API_HASH`
- `BOT_TOKEN`
- `DATABASE_URI`
- `ADMINS`
- `INDEX_CHANNELS`

`INDEX_CHANNELS` must contain the real Telegram channel ID, for example:
`-1001234567890`

Do NOT use `-100` alone.

The bot must have access to the source channel. For reliable indexing, add the bot to the channel and grant the permissions required by your Telegram setup.

## Render port

The HTTP health server binds to `0.0.0.0` and the `PORT` environment variable. Render's current documentation requires web services to bind to `0.0.0.0` and recommends the `PORT` environment variable; the default is 10000.

## Testing

Run:
`python -m compileall -q .`
`python self_check.py`
`python tests/test_static.py`

A real Telegram/MongoDB integration test requires your actual credentials and a reachable environment, so it is not faked here.

## Not claimed as implemented yet

Actual payment processing, full force-sub enforcement, verification/shortener flow, TMDB poster fetching, broadcast to large user sets, batch links, streaming, and advanced analytics require separate integrations and production testing. They should not be represented as "working" until those external dependencies are configured and tested.
