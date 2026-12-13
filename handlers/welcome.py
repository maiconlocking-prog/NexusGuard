from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from database.db import get_group_settings, update_group_setting, ensure_group
from utils.admin import is_admin


async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.new_chat_members:
        return

    chat_id = update.effective_chat.id
    await ensure_group(chat_id)
    settings = await get_group_settings(chat_id)

    if not settings.get("welcome_enabled", 1):
        return

    for member in update.message.new_chat_members:
        if member.is_bot:
            continue

        text = settings.get("welcome_text") or "Bem-vindo(a) {mention} ao grupo!"
        mention = f"[{member.full_name}](tg://user?id={member.id})"
        text = text.replace("{mention}", mention).replace("{name}", member.full_name).replace("{id}", str(member.id))

        try:
            await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
        except Exception:
            await update.message.reply_text(text)


async def set_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores.")

    if not context.args and not update.message.reply_to_message:
        return await update.message.reply_text(
            "Use: `/setwelcome Sua mensagem aqui`\n\n"
            "Variáveis disponíveis:\n"
            "• `{mention}` - menção do usuário\n"
            "• `{name}` - nome do usuário\n"
            "• `{id}` - ID do usuário",
            parse_mode=ParseMode.MARKDOWN
        )

    text = " ".join(context.args) if context.args else update.message.reply_to_message.text
    await update_group_setting(update.effective_chat.id, "welcome_text", text)
    await update.message.reply_text("✅ Mensagem de boas-vindas atualizada!")


async def toggle_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores.")

    settings = await get_group_settings(update.effective_chat.id)
    current = settings.get("welcome_enabled", 1)
    new_value = 0 if current else 1
    await update_group_setting(update.effective_chat.id, "welcome_enabled", new_value)
    status = "ativada" if new_value else "desativada"
    await update.message.reply_text(f"Mensagem de boas-vindas {status}.")
