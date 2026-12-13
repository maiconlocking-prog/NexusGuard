from collections import defaultdict
from time import time
from telegram import Update, ChatPermissions
from telegram.ext import ContextTypes
from datetime import datetime, timedelta, timezone
from database.db import get_group_settings
from utils.admin import is_admin

# chat_id -> user_id -> list of timestamps
flood_tracker = defaultdict(lambda: defaultdict(list))


async def check_flood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user:
        return

    # Ignora admins e bots
    if update.effective_user.is_bot:
        return
    if await is_admin(update, context):
        return

    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    settings = await get_group_settings(chat_id)
    if not settings.get("anti_flood", 1):
        return

    limit = settings.get("antiflood_limit", 5)
    window = settings.get("antiflood_time", 8)

    now = time()
    timestamps = flood_tracker[chat_id][user_id]

    # Remove timestamps antigos
    timestamps = [t for t in timestamps if now - t < window]
    timestamps.append(now)
    flood_tracker[chat_id][user_id] = timestamps

    if len(timestamps) >= limit:
        # Mute por 5 minutos
        try:
            permissions = ChatPermissions(can_send_messages=False)
            until = datetime.now(timezone.utc) + timedelta(minutes=5)
            await context.bot.restrict_chat_member(
                chat_id, user_id, permissions=permissions, until_date=until
            )
            await update.message.reply_text(
                f"🔇 {update.effective_user.mention_html()} silenciado por 5 minutos por flood.",
                parse_mode="HTML"
            )
            # Limpa o tracker
            flood_tracker[chat_id][user_id] = []
        except Exception:
            pass
