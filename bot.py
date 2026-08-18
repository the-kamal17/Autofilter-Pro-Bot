import asyncio
import logging
from pyrogram import Client, filters, idle
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import cfg
from database import Database
from web import start_web
from features import premium_text, admin_text, help_text

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("royal-autofilter")

db = Database(cfg.DATABASE_URI, cfg.DATABASE_NAME)

app = Client(
    cfg.SESSION_NAME,
    api_id=cfg.API_ID,
    api_hash=cfg.API_HASH,
    bot_token=cfg.BOT_TOKEN,
)

def main_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔎 Search Help", callback_data="help"),
            InlineKeyboardButton("💎 Premium", callback_data="premium"),
        ],
    ])

async def validate_config():
    required = {
        "API_ID": cfg.API_ID,
        "API_HASH": cfg.API_HASH,
        "BOT_TOKEN": cfg.BOT_TOKEN,
        "DATABASE_URI": cfg.DATABASE_URI,
        "ADMINS": cfg.ADMINS,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        raise RuntimeError("Missing required environment variables: " + ", ".join(missing))

    if not cfg.INDEX_CHANNELS:
        log.warning("INDEX_CHANNELS is empty: auto-indexing is disabled.")

    for chat_id in cfg.INDEX_CHANNELS:
        try:
            chat = await app.get_chat(chat_id)
            log.info("Index channel OK: id=%s title=%r", chat.id, chat.title or chat.username)
        except Exception as exc:
            raise RuntimeError(
                f"Invalid or inaccessible INDEX_CHANNELS value: {chat_id}. "
                "Use the real Telegram chat ID (normally -100...), and make sure the bot "
                "can access the channel."
            ) from exc

@app.on_message(filters.command("start"))
async def start_cmd(_, message):
    await db.add_user(message.from_user.id)
    await message.reply_text(
        "👋 **Welcome to Royal AutoFilter!**\n\n"
        "Send a movie/file name to search the indexed database.",
        reply_markup=main_menu(),
    )

@app.on_message(filters.command("help"))
async def help_cmd(_, message):
    await message.reply_text(help_text())

@app.on_message(filters.command("id"))
async def id_cmd(_, message):
    target = message.reply_to_message or message
    await message.reply_text(f"🆔 Chat ID: `{target.chat.id}`")

@app.on_message(filters.command("stats") & filters.user(cfg.ADMINS))
async def stats_cmd(_, message):
    await message.reply_text(
        "📊 **Bot Statistics**\n\n"
        f"Users: `{await db.user_count()}`\n"
        f"Indexed files: `{await db.file_count()}`\n"
        f"Active premium users: `{await db.premium_count()}`"
    )

@app.on_message(filters.command("premium"))
async def premium_cmd(_, message):
    await message.reply_text(premium_text())

@app.on_message(filters.command("admin") & filters.user(cfg.ADMINS))
async def admin_cmd(_, message):
    await message.reply_text(admin_text())

@app.on_message(filters.command("addpremium") & filters.user(cfg.ADMINS))
async def addpremium_cmd(_, message):
    parts = message.text.split()
    if len(parts) not in (2, 3):
        return await message.reply_text("Usage: `/addpremium USER_ID [DAYS]`")
    try:
        user_id = int(parts[1])
        days = int(parts[2]) if len(parts) == 3 else cfg.PREMIUM_DAYS
        if days <= 0:
            raise ValueError
    except ValueError:
        return await message.reply_text("❌ USER_ID and DAYS must be positive integers.")
    await db.set_premium(user_id, days)
    await message.reply_text(f"✅ Premium granted to `{user_id}` for `{days}` days.")

@app.on_message(filters.text & ~filters.command([
    "start", "help", "id", "stats", "premium", "admin", "addpremium"
]))
async def search_cmd(_, message):
    query = message.text.strip()
    if len(query) < 2:
        return
    await db.add_user(message.from_user.id)
    results = await db.search_files(query, limit=10)
    if not results:
        return await message.reply_text("❌ No matching files found.")

    buttons = [
        [InlineKeyboardButton(
            str(item.get("file_name", "Unnamed"))[:60],
            callback_data=f"file:{item['_id']}"
        )]
        for item in results
    ]
    await message.reply_text(
        f"🔎 **Results for:** `{query}`",
        reply_markup=InlineKeyboardMarkup(buttons),
    )

@app.on_callback_query(filters.regex(r"^file:"))
async def file_callback(_, query):
    from bson import ObjectId, errors as bson_errors
    raw_id = query.data.split(":", 1)[1]
    try:
        oid = ObjectId(raw_id)
    except bson_errors.InvalidId:
        return await query.answer("Invalid file reference.", show_alert=True)

    item = await db.get_file(oid)
    if not item:
        return await query.answer("File not found.", show_alert=True)

    try:
        await app.copy_message(
            chat_id=query.from_user.id,
            from_chat_id=item["chat_id"],
            message_id=item["message_id"],
        )
        await query.answer("✅ Sent to your PM.")
    except Exception:
        await query.answer(
            "⚠️ I couldn't send this file. Check bot access to the source channel.",
            show_alert=True,
        )

@app.on_callback_query()
async def generic_callback(_, query):
    if query.data == "help":
        await query.message.edit_text(help_text(), reply_markup=main_menu())
    elif query.data == "premium":
        await query.message.edit_text(premium_text(), reply_markup=main_menu())
    else:
        return
    await query.answer()

@app.on_channel_post()
async def index_channel_post(_, message):
    if message.chat.id not in cfg.INDEX_CHANNELS:
        return

    media = message.document or message.video or message.audio
    if not media:
        return

    file_name = (
        getattr(media, "file_name", None)
        or getattr(media, "file_unique_id", None)
        or "file"
    )

    await db.add_file({
        "chat_id": message.chat.id,
        "message_id": message.id,
        "file_id": media.file_id,
        "file_unique_id": media.file_unique_id,
        "file_name": file_name,
        "caption": message.caption or "",
    })
    log.info("Indexed: %s", file_name)

async def main():
    # Start the HTTP health server before Telegram validation.
    # Render requires a web service to bind 0.0.0.0:$PORT.
    start_web(cfg.PORT)

    await app.start()
    try:
        await validate_config()
        log.info("Royal AutoFilter started successfully.")
        await idle()
    except Exception:
        log.exception("Fatal startup error.")
        raise
    finally:
        await app.stop()

if __name__ == "__main__":
    asyncio.run(main())
