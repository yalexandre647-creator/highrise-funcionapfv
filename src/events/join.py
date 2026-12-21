from highrise.models import User
from config.config import loggers


async def on_join(bot, user: User) -> None:
    if loggers.joins:
        print(f"User joined: {user.username}:{user.id}")

    emote_command = bot.command_handler.commands.get("emote")
    total = len(emote_command.emotes)

    await bot.highrise.chat(
        f"""<#DDA0DD>👋 Bem-vindo(a), @{user.username}! 💜
<#FFFFFF>💃 Emotes: 1 a {total} ou pelo nome.
📋 /lista — Ver todos os emotes.
<#DDA0DD>👥 /grupo — Dançar junto.
<#FFFFFF>🛑 STOP — Parar o emote.
🤖 Use ! para conversar comigo."""
    )
