from datetime import datetime, timedelta, timezone
from telegram import Update, ChatPermissions
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from utils.admin import is_admin, can_restrict, extract_user
from database.db import add_warn, get_warns, remove_warn, clear_warns, get_group_settings


async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores podem usar este comando.")
    if not await can_restrict(update, context):
        return await update.message.reply_text("Eu preciso de permissão para restringir membros.")

    user, reason = extract_user(update)
    if not user:
        return await update.message.reply_text("Responda a mensagem do usuário ou mencione-o.")

    if await is_admin(update, context, user.id):
        return await update.message.reply_text("Não posso banir um administrador.")

    try:
        await context.bot.ban_chat_member(update.effective_chat.id, user.id)
        text = f"🚫 **{user.full_name}** foi banido."
        if reason:
            text += f"\nMotivo: {reason}"
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text(f"Erro ao banir: {e}")


async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores podem usar este comando.")

    user, _ = extract_user(update)
    if not user and context.args:
        try:
            user_id = int(context.args[0])
            await context.bot.unban_chat_member(update.effective_chat.id, user_id)
            return await update.message.reply_text(f"Usuário `{user_id}` desbanido.", parse_mode=ParseMode.MARKDOWN)
        except Exception:
            return await update.message.reply_text("Informe o ID ou responda a uma mensagem.")

    if not user:
        return await update.message.reply_text("Responda a mensagem do usuário ou informe o ID.")

    try:
        await context.bot.unban_chat_member(update.effective_chat.id, user.id)
        await update.message.reply_text(f"✅ **{user.full_name}** foi desbanido.", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text(f"Erro: {e}")


async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores podem usar este comando.")
    if not await can_restrict(update, context):
        return await update.message.reply_text("Eu preciso de permissão para restringir membros.")

    user, reason = extract_user(update)
    if not user:
        return await update.message.reply_text("Responda a mensagem do usuário ou mencione-o.")

    if await is_admin(update, context, user.id):
        return await update.message.reply_text("Não posso expulsar um administrador.")

    try:
        await context.bot.ban_chat_member(update.effective_chat.id, user.id)
        await context.bot.unban_chat_member(update.effective_chat.id, user.id)
        text = f"👢 **{user.full_name}** foi removido do grupo."
        if reason:
            text += f"\nMotivo: {reason}"
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text(f"Erro: {e}")


async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores podem usar este comando.")
    if not await can_restrict(update, context):
        return await update.message.reply_text("Eu preciso de permissão para restringir membros.")

    user, reason = extract_user(update)
    if not user:
        return await update.message.reply_text("Responda a mensagem do usuário ou mencione-o.")

    if await is_admin(update, context, user.id):
        return await update.message.reply_text("Não posso silenciar um administrador.")

    duration = 3600
    if context.args:
        try:
            arg = context.args[0].lower()
            if arg.endswith("m"):
                duration = int(arg[:-1]) * 60
            elif arg.endswith("h"):
                duration = int(arg[:-1]) * 3600
            elif arg.endswith("d"):
                duration = int(arg[:-1]) * 86400
            else:
                duration = int(arg) * 60
        except Exception:
            pass

    until = datetime.now(timezone.utc) + timedelta(seconds=duration)
    permissions = ChatPermissions(can_send_messages=False)

    try:
        await context.bot.restrict_chat_member(
            update.effective_chat.id,
            user.id,
            permissions=permissions,
            until_date=until
        )
        hours = duration // 3600
        mins = (duration % 3600) // 60
        time_str = f"{hours}h{mins}m" if hours else f"{mins}m"
        text = f"🔇 **{user.full_name}** foi silenciado por {time_str}."
        if reason:
            text += f"\nMotivo: {reason}"
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text(f"Erro: {e}")


async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores podem usar este comando.")

    user, _ = extract_user(update)
    if not user:
        return await update.message.reply_text("Responda a mensagem do usuário.")

    permissions = ChatPermissions(
        can_send_messages=True,
        can_send_media_messages=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True
    )

    try:
        await context.bot.restrict_chat_member(
            update.effective_chat.id,
            user.id,
            permissions=permissions
        )
        await update.message.reply_text(f"🔊 **{user.full_name}** pode falar novamente.", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text(f"Erro: {e}")


async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores podem usar este comando.")

    user, reason = extract_user(update)
    if not user:
        return await update.message.reply_text("Responda a mensagem do usuário ou mencione-o.")

    if await is_admin(update, context, user.id):
        return await update.message.reply_text("Não posso dar warn em administrador.")

    reason = reason or "Sem motivo informado"
    count = await add_warn(update.effective_chat.id, user.id, reason, update.effective_user.id)
    settings = await get_group_settings(update.effective_chat.id)
    limit = settings.get("warn_limit", 3)

    text = f"⚠️ **{user.full_name}** recebeu um aviso ({count}/{limit}).\nMotivo: {reason}"

    if count >= limit:
        try:
            permissions = ChatPermissions(can_send_messages=False)
            until = datetime.now(timezone.utc) + timedelta(hours=1)
            await context.bot.restrict_chat_member(
                update.effective_chat.id, user.id, permissions=permissions, until_date=until
            )
            text += f"\n\n🔇 Limite atingido! Usuário silenciado por 1 hora."
            await clear_warns(update.effective_chat.id, user.id)
        except Exception:
            text += "\n\n⚠️ Limite atingido, mas não consegui silenciar automaticamente."

    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


async def unwarn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return await update.message.reply_text("Apenas administradores podem usar este comando.")

    user, _ = extract_user(update)
    if not user:
        return await update.message.reply_text("Responda a mensagem do usuário.")

    removed = await remove_warn(update.effective_chat.id, user.id)
    if removed:
        await update.message.reply_text(f"✅ Último aviso de **{user.full_name}** removido.", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text("Este usuário não possui avisos.")


async def warns(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user, _ = extract_user(update)
    if not user:
        user = update.effective_user

    warns_list = await get_warns(update.effective_chat.id, user.id)
    if not warns_list:
        return await update.message.reply_text(f"**{user.full_name}** não possui avisos.", parse_mode=ParseMode.MARKDOWN)

    text = f"⚠️ Avisos de **{user.full_name}** ({len(warns_list)}):\n\n"
    for i, w in enumerate(warns_list[:10], 1):
        text += f"{i}. {w['reason']} — {w['created_at']}\n"

    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


async def delete_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        return
    if update.message.reply_to_message:
        try:
            await update.message.reply_to_message.delete()
            await update.message.delete()
        except Exception:
            pass
