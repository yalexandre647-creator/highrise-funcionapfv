from highrise.models import User
from config.config import loggers


async def on_join(bot, user: User) -> None:
    if loggers.joins:
        print(f"User joined: {user.username}:{user.id}")

    emote_command = bot.command_handler.commands.get("emote")
    total = len(emote_command.emotes) if emote_command else 0

    await bot.highrise.chat(
        f"<#DDA0DD>👋<b> Bem-vindo(a), @{user.username}! 💜\n"
        f"<#FFFFFF>💃 {total} emotes grátis!\n"
        "<#DDA0DD>📖 Digite /help para conhecer os comandos."
    )
