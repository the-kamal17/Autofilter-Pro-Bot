from config import cfg

def premium_text():
    return (
        "💎 **Premium Membership**\n\n"
        f"Price: `{cfg.PREMIUM_PRICE}`\n"
        f"Duration: `{cfg.PREMIUM_DAYS}` days\n\n"
        "Payment processing is intentionally not hard-coded. "
        "Connect your preferred payment provider before taking real payments."
    )

def admin_text():
    return (
        "🛠️ **Admin Commands**\n\n"
        "/stats — statistics\n"
        "/addpremium USER_ID [DAYS] — grant premium\n"
        "/admin — admin help"
    )

def help_text():
    return (
        "📚 **How to use**\n\n"
        "Send a movie/file name and the bot searches indexed files.\n"
        "/start — start\n"
        "/id — current/replied chat ID\n"
        "/premium — premium info\n"
        "/help — help"
    )
