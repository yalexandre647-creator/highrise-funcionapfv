from highrise.models import User
from config.config import loggers, config
from src.ai import ask_gemini
import json


async def on_chat(bot, user: User, message: str) -> None:
    if loggers.messages:
        print(f"{user.username}: {message}")

    command = message.strip().lower()

    # IA: responde somente mensagens que começam com !
    if message.strip().startswith("!"):
        question = message.strip()[1:].strip()

        if not question:
            return

        try:
            answer = await ask_gemini(question)

            if answer:
                await bot.highrise.chat(answer)

        except Exception as e:
            print(f"Erro ao responder com Gemini: {e}")

        return

    # Parar emote
    if command == "stop":
        await bot.command_handler.handle_command(user, command)
        return

    # Comandos com prefixo /
    if message.lstrip().startswith(config.prefix):
        await bot.command_handler.handle_command(user, message)
        return

    # Executar emotes
    try:
        with open("config/json/emotes.json", "r", encoding="utf-8") as f:
            emotes = json.load(f)

        if any(
            emote["name"].lower() == command
            for emote in emotes
        ) or (command.isdigit() and 1 <= int(command) <= len(emotes)):
            await bot.command_handler.handle_command(user, command)
            return

    except (FileNotFoundError, json.JSONDecodeError, KeyError, TypeError) as e:
        print(f"Error loading emotes: {e}")
