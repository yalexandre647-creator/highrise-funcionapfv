import asyncio
from highrise.models import User


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "help"
        self.description = "Mostrar comandos disponíveis"
        self.cooldown = 10

    async def execute(self, user: User, args: list, message: str):

        emote_command = self.bot.command_handler.commands.get(
            "emote"
        )

        total = len(emote_command.emotes) if emote_command else 0

        pages = [
            (
                "<#DDA0DD>🎭 EMOTES E DANÇAS\n"
                f"<#FFFFFF>Digite de 1 a {total} ou o nome do emote.\n"
                "/lista — Ver todos os emotes.\n"
                "/grupo — Dançar com alguém próximo.\n"
                "STOP — Parar a dança."
            ),
            (
                "<#DDA0DD>🤝 INTERAÇÕES\n"
                "<#FFFFFF>Use o comando seguido de @usuário.\n"
                "Exemplo: /tapa @nome\n"
                "Distância máxima: 5 blocos.\n"
                "/tapa /soco /chute /neve /susto\n"
                "/abraco /beijo /aperto\n"
                "/reverencia /zoar"
            ),
            (
                "<#DDA0DD>🤖 CONVERSE COMIGO\n"
                "<#FFFFFF>Use ! antes da mensagem.\n"
                "Exemplo: !Como você está?\n\n"
                "<#DDA0DD>📖 /help — Mostrar comandos."
            )
        ]

        for index, page in enumerate(pages):
            await self.bot.highrise.send_whisper(
                user.id, page
            )

            if index < len(pages) - 1:
                await asyncio.sleep(1.0)
