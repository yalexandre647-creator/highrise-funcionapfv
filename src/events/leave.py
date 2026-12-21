from highrise.models import User
from config.config import loggers


async def on_leave(bot, user: User) -> None:
    if loggers.leave:
        print(f"User Left: {user.username}:{user.id}")

    # Limpar cooldowns do jogador
    bot.command_handler.clear_user_cooldowns(user.id)

    # Encerrar emotes do jogador
    emote_command = bot.command_handler.commands.get("emote")

    if emote_command:
        await emote_command.stop_loop(user.id)

    # Encerrar sistema de seguir
    if getattr(bot, "follow_user_id", None) == user.id:
        bot.follow_user_id = None
        bot.last_follow_move = 0

        print(
            f"[FOLLOW] Parei de seguir {user.username}.",
            flush=True
        )

    await bot.highrise.chat(f"{user.username} Left the room!")
