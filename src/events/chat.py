import time
import re

from highrise.models import User
from config.config import loggers, config
from src.ai import ask_gemini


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
    if command == "stop":
        await bot.command_handler.handle_command(user, command)
        return

    # Comandos com prefixo
    if text.startswith(config.prefix):
        await bot.command_handler.handle_command(user, message)
        return

    # Ignorar comandos de emotes na IA
    emote_command = bot.command_handler.commands.get("emote")

    if emote_command and emote_command.find_emote(command):
        await bot.command_handler.handle_command(user, command)
        return

    # Controle de conversas
    now = time.monotonic()

    if not hasattr(bot, "ai_conversations"):
        bot.ai_conversations = {}

    conversations = bot.ai_conversations

    for player_id, expires in list(conversations.items()):
        if expires <= now:
            conversations.pop(player_id, None)

    forced = text.startswith("!")

    if forced:
        question = text[1:].strip()

    else:
        directed = bool(
            re.search(
                r"\b(?:xd_bot_|bot|rob[oô])\b",
                command
            )
        )

        active = user.id in conversations

        if not directed and not active:
            return

        # Atualizar posicoes somente quando necessario
        last_sync = getattr(bot, "ai_last_sync", -1000)

        if now - last_sync >= 20:
            bot.ai_last_sync = now
            await bot.proximity.sync()

        if not bot.proximity.is_nearby(user.id):
            conversations.pop(user.id, None)
            return

        question = text

    if not question:
        return

    try:
        answer = await ask_gemini(
            question, user.id, user.username
        )

        if answer:
            await bot.highrise.chat(answer)

            conversations[user.id] = (
                time.monotonic() + 45
            )

    except Exception as e:
        print(f"[AI] Erro: {e}")
