from telegram import Update, ChatMember
from telegram.ext import ContextTypes
from telegram.constants import ChatMemberStatus


async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int = None) -> bool:
    """Verifica se o usuário é admin do grupo."""
    if not update.effective_chat or update.effective_chat.type == "private":
        return False

    user_id = user_id or update.effective_user.id
    try:
        member = await context.bot.get_chat_member(update.effective_chat.id, user_id)
        return member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except Exception:
        return False


async def is_bot_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Verifica se o bot é admin do grupo."""
    try:
        bot_member = await context.bot.get_chat_member(
            update.effective_chat.id, context.bot.id
        )
        return bot_member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except Exception:
        return False


async def can_restrict(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Verifica se o bot pode restringir membros."""
    try:
        bot_member = await context.bot.get_chat_member(
            update.effective_chat.id, context.bot.id
        )
        return bot_member.status == ChatMemberStatus.ADMINISTRATOR and bot_member.can_restrict_members
    except Exception:
        return False


def extract_user(update: Update):
    """Extrai usuário de reply ou menção."""
    message = update.effective_message
    user = None
    reason = ""

    if message.reply_to_message:
        user = message.reply_to_message.from_user
        args = message.text.split(maxsplit=1)
        if len(args) > 1:
            reason = args[1]
    elif message.entities:
        for entity in message.entities:
            if entity.type == "text_mention":
                user = entity.user
                break
            elif entity.type == "mention":
                # Username mention - precisa resolver depois
                pass

    return user, reason
