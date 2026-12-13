from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from database.db import get_group_settings, update_group_setting, ensure_group
from utils.admin import is_admin


async def rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ensure_group(update.effective_chat.id)
    settings = await get_group_settings(update.effective_chat.id)
    rules_text = settings.get("rules") or "Regras ainda não definidas."
    await update.message.reply_text(f"📜 **Regras do Grupo**\n\n{rules_text}", parse_mode=ParseMode.MARKDOWN)


async def set_rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores.")

    if not context.args and not update.message.reply_to_message:
        return await update.message.reply_text("Use: `/setrules Texto das regras`", parse_mode=ParseMode.MARKDOWN)

    text = " ".join(context.args) if context.args else update.message.reply_to_message.text
    await update_group_setting(update.effective_chat.id, "rules", text)
    await update.message.reply_text("✅ Regras atualizadas!")


async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores.")

    await ensure_group(update.effective_chat.id)
    s = await get_group_settings(update.effective_chat.id)

    text = (
        f"⚙️ **Configurações do Grupo**\n\n"
        f"• Welcome: {'✅ Ativado' if s.get('welcome_enabled') else '❌ Desativado'}\n"
        f"• Anti-Flood: {'✅ Ativado' if s.get('anti_flood') else '❌ Desativado'}\n"
        f"• Limite de Warns: {s.get('warn_limit', 3)}\n"
        f"• Anti-Flood: {s.get('antiflood_limit', 5)} msgs / {s.get('antiflood_time', 8)}s\n"
    )

    keyboard = [
        [
            InlineKeyboardButton("Toggle Welcome", callback_data="set_welcome_toggle"),
            InlineKeyboardButton("Toggle AntiFlood", callback_data="set_antiflood_toggle"),
        ],
        [
            InlineKeyboardButton("Warn Limit: 3", callback_data="set_warnlimit_3"),
            InlineKeyboardButton("Warn Limit: 5", callback_data="set_warnlimit_5"),
        ]
    ]

    await update.message.reply_text(
        text,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def settings_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not await is_admin(update, context):
        return await query.edit_message_text("Apenas administradores.")

    chat_id = update.effective_chat.id
    data = query.data

    if data == "set_welcome_toggle":
        s = await get_group_settings(chat_id)
        new = 0 if s.get("welcome_enabled") else 1
        await update_group_setting(chat_id, "welcome_enabled", new)
        await query.edit_message_text(f"Welcome {'ativado' if new else 'desativado'}.")
    elif data == "set_antiflood_toggle":
        s = await get_group_settings(chat_id)
        new = 0 if s.get("anti_flood") else 1
        await update_group_setting(chat_id, "anti_flood", new)
        await query.edit_message_text(f"Anti-Flood {'ativado' if new else 'desativado'}.")
    elif data.startswith("set_warnlimit_"):
        limit = int(data.split("_")[-1])
        await update_group_setting(chat_id, "warn_limit", limit)
        await query.edit_message_text(f"Limite de warns definido para {limit}.")


async def admins_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admins = await context.bot.get_chat_administrators(update.effective_chat.id)
    text = "👑 **Administradores:**\n\n"
    for admin in admins:
        user = admin.user
        status = "Criador" if admin.status == "creator" else "Admin"
        text += f"• {user.full_name} ({status})\n"
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


async def user_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if update.message.reply_to_message:
        user = update.message.reply_to_message.from_user

    from database.db import get_warns
    warns = await get_warns(update.effective_chat.id, user.id)

    text = (
        f"👤 **Informações**\n\n"
        f"Nome: {user.full_name}\n"
        f"Username: @{user.username or 'nenhum'}\n"
        f"ID: `{user.id}`\n"
        f"Avisos: {len(warns)}"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
