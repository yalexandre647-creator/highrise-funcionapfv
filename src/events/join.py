from highrise.models import User
from config.config import loggers


async def on_join(bot, user: User) -> None:
    if loggers.joins:
        print(f"User joined: {user.username}:{user.id}")

    await bot.highrise.chat(
        "💖✨ FREE GRAB KYN ✨💖\n\n"
        "🌸 SKIPS NORMAIS 💕\n"
        "୨୧ 15G — 1 FREE ITEM 🤍\n"
        "୨୧ 25G — 2 FREE ITEMS ✨\n\n"
        "💜🎉 SKIPS EPICS 🎉💜\n"
        "୨୧ 50G — SKIP + 1 EPIC ITEM 💜\n"
        "୨୧ 100G — SKIP + 2 EPIC ITEMS 💜💜\n\n"
        "✨ Aproveite nossas ofertas e garanta já seus itens! 💕🎀\n"
        "Comandos na bio."
    )
