from highrise.models import User
from config.config import loggers, config


async def on_chat(bot, user: User, message: str) -> None:
    if loggers.messages:
        print(f"{user.username}: {message}")

    text = message.strip()
    command = text.lower()

    if user.id == bot.bot_user_id:
        return

    # Teste de proximidade
    if command == "/distancia":
        if user.username.lower() != config.ownerName.lower():
            return

        await bot.proximity.sync()

        distance = bot.proximity.get_distance(user.id)
        nearby = bot.proximity.is_nearby(user.id)

        await bot.highrise.send_whisper(
            user.id,
            f"Distancia: {distance:.2f} | "
            f"Proximo: {'Sim' if nearby else 'Nao'}"
        )
        return

    # Parar emote
    if command in ("stop", "parar", "/stop", "/parar"):
        await bot.command_handler.handle_command(
            user, "stop"
        )
        return

    # Comandos com prefixo /
    if text.startswith(config.prefix):
        await bot.command_handler.handle_command(
            user, message
        )
        return

    # Emotes por numero ou nome
    emote_command = bot.command_handler.commands.get(
        "emote"
    )

    if emote_command and emote_command.find_emote(command):
        await bot.command_handler.handle_command(
            user, command
        )
