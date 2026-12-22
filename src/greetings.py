import asyncio
import random
import time


async def check_greeting(bot, user):

    if user.id == bot.bot_user_id:
        return

    if getattr(bot, "follow_user_id", None):
        return

    now = time.monotonic()

    if not hasattr(bot, "greeted_nearby"):
        bot.greeted_nearby = set()
        bot.greeting_history = {}

    # Limpar cumprimentos antigos
    for uid, timestamp in list(bot.greeting_history.items()):
        if now - timestamp >= 300:
            bot.greeting_history.pop(uid, None)

    # Atualizar posicoes quando necessario
    if now - getattr(bot, "ai_last_sync", -1000) >= 20:
        bot.ai_last_sync = now
        await bot.proximity.sync()

    if not bot.proximity.is_nearby(user.id):
        bot.greeted_nearby.discard(user.id)
        return

    if user.id in bot.greeted_nearby:
        return

    if user.id in bot.greeting_history:
        return

    conversations = getattr(bot, "ai_conversations", {})

    if any(expires > now for expires in conversations.values()):
        return

    if now - getattr(bot, "last_greeting", -1000) < 30:
        return

    task = getattr(bot, "greeting_task", None)

    if task and not task.done():
        return

    bot.greeting_task = asyncio.create_task(
        greet_player(bot, user)
    )


async def greet_player(bot, user):

    try:
        await asyncio.sleep(5)

        if not bot.proximity.is_nearby(user.id):
            return

        if getattr(bot, "follow_user_id", None):
            return

        now = time.monotonic()

        if not hasattr(bot, "ai_conversations"):
            bot.ai_conversations = {}

        if any(
            expires > now
            for expires in bot.ai_conversations.values()
        ):
            return

        greetings = [
            f"Oi, @{user.username}! Tudo bem? 😊",
            f"E aí, @{user.username}! Como você tá?",
            f"Opa, @{user.username}! 💜",
            f"Olá, @{user.username}! Como vai?"
        ]

        await bot.highrise.chat(
            random.choice(greetings)
        )

        bot.greeted_nearby.add(user.id)
        bot.greeting_history[user.id] = now
        bot.last_greeting = now

        # Aguardar uma resposta do jogador
        bot.ai_conversations[user.id] = now + 20

    except Exception as e:
        print(f"[GREETING] Erro: {e}")
