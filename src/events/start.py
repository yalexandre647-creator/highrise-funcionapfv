from highrise.models import SessionMetadata, Position
from config.config import config, loggers


async def on_start(bot, session_metadata: SessionMetadata) -> None:
    bot.bot_user_id = session_metadata.user_id
    bot.follow_user_id = None
    bot.last_follow_move = 0

    if loggers.SessionMetadata:
        rate_limits = session_metadata.rate_limits
        formatted_rate_limits = ', '.join(
            str(value) for value in rate_limits.values()
        )

        print(
            f"Bot ID: {session_metadata.user_id}\n"
            f"Rate Limits: {formatted_rate_limits}\n"
            f"Connection ID: {session_metadata.connection_id}\n"
            f"SDK Version: {session_metadata.sdk_version}"
        )

    coords = config.coordinates

    await bot.highrise.teleport(
        bot.bot_user_id,
        Position(
            coords['x'],
            coords['y'],
            coords['z'],
            coords['facing']
        )
    )

    print(f"{config.botName} is now ready.")
