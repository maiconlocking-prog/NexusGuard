import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from config import BOT_TOKEN
from database.db import init_db

from handlers.start import start, help_command, ping
from handlers.moderation import (
    ban, unban, kick, mute, unmute,
    warn, unwarn, warns, delete_msg
)
from handlers.welcome import welcome_new_member, set_welcome, toggle_welcome
from handlers.group import (
    rules, set_rules, settings, settings_callback,
    admins_list, user_info
)
from handlers.antiflood import check_flood

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def post_init(application: Application):
    await init_db()
    logger.info("Banco de dados inicializado.")


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN não configurado. Crie um arquivo .env")

    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()

    # Start & Help
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("ping", ping))

    # Moderação
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("kick", kick))
    app.add_handler(CommandHandler("mute", mute))
    app.add_handler(CommandHandler("unmute", unmute))
    app.add_handler(CommandHandler("warn", warn))
    app.add_handler(CommandHandler("unwarn", unwarn))
    app.add_handler(CommandHandler("warns", warns))
    app.add_handler(CommandHandler("del", delete_msg))
    app.add_handler(CommandHandler("delete", delete_msg))

    # Welcome
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member))
    app.add_handler(CommandHandler("setwelcome", set_welcome))
    app.add_handler(CommandHandler("welcome", toggle_welcome))

    # Grupo
    app.add_handler(CommandHandler("rules", rules))
    app.add_handler(CommandHandler("setrules", set_rules))
    app.add_handler(CommandHandler("settings", settings))
    app.add_handler(CommandHandler("admins", admins_list))
    app.add_handler(CommandHandler("info", user_info))
    app.add_handler(CallbackQueryHandler(settings_callback, pattern="^set_"))

    # Anti-flood (deve ser um dos últimos)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_flood), group=1)

    logger.info("NexusGuard iniciado!")
    app.run_polling(allowed_updates=["message", "callback_query", "chat_member"])


if __name__ == "__main__":
    main()
