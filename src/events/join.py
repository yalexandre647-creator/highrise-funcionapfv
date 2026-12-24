from highrise.models import User
from config.config import loggers


async def on_join(bot, user: User) -> None:
    if loggers.joins:
        print(f"User joined: {user.username}:{user.id}")

    emote_command = bot.command_handler.commands.get("emote")
    total = len(emote_command.emotes) if emote_command else 0

    await bot.highrise.chat(
        f"<#60A5FA>👋<b> Welcome, @{user.username}! 💙\n"
        f"<#FFFFFF>💃 {total} free emotes!\n"
        "<#60A5FA>📖 Type /help to see all commands."
    )
