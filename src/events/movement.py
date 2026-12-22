import time
from src.greetings import check_greeting
from highrise.models import User, Position, AnchorPosition
from config.config import loggers


async def on_move(bot, user: User, destination: Position | AnchorPosition) -> None:
    if loggers.userMovement:
        print(f"{user.username} moved to {destination}")

    if isinstance(destination, Position):
        emote_command = bot.command_handler.commands.get("emote")

        if emote_command:
            emote_command.restart_on_move(user.id)

        await check_greeting(bot, user)

    if getattr(bot, "follow_user_id", None) != user.id:
        return

    if not isinstance(destination, Position):
        return

    now = time.monotonic()

    if now - getattr(bot, "last_follow_move", 0) < 0.5:
        return

    bot.last_follow_move = now

    try:
        await bot.highrise.walk_to(
            Position(
                destination.x + 1.0,
                destination.y,
                destination.z,
                destination.facing
            )
        )

    except Exception as e:
        print(f"[FOLLOW] Erro ao seguir jogador: {e}")
