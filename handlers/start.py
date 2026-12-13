from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = (
        f"Olá, {user.first_name}!\n\n"
        "Eu sou o **NexusGuard**, um bot de moderação completo para grupos do Telegram.\n\n"
        "Adicione-me em um grupo como **administrador** e use /help para ver todos os comandos."
    )
    keyboard = [
        [InlineKeyboardButton("Adicionar ao Grupo", url=f"https://t.me/{context.bot.username}?startgroup=true")],
        [InlineKeyboardButton("Comandos", callback_data="help_commands")]
    ]
    await update.message.reply_text(
        text,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
**NexusGuard - Comandos**

**Moderação**
• `/ban` - Bane um usuário (reply ou menção)
• `/unban` - Remove ban de um usuário
• `/kick` - Remove o usuário do grupo
• `/mute` - Silencia um usuário
• `/unmute` - Remove o silêncio
• `/warn` - Dá um aviso
• `/unwarn` - Remove o último aviso
• `/warns` - Mostra os avisos de um usuário
• `/del` - Deleta a mensagem respondida

**Grupo**
• `/rules` - Mostra as regras do grupo
• `/setrules` - Define as regras (admin)
• `/welcome` - Ativa/desativa mensagem de boas-vindas
• `/setwelcome` - Define a mensagem de boas-vindas
• `/settings` - Configurações do grupo

**Extras**
• `/info` - Informações do usuário
• `/admins` - Lista os administradores
• `/ping` - Testa se o bot está online
"""
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Pong! 🛡️ NexusGuard online.")
