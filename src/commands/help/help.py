import asyncio
from highrise.models import User


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "ajuda"
        self.aliases = ["help"]
        self.description = "Mostra os comandos disponíveis"
        self.cooldown = 10

    async def execute(self, user: User, args: list, message: str):

        emote_command = self.bot.command_handler.commands.get(
            "emote"
        )

        total = len(emote_command.emotes) if emote_command else 0

        pages = [
            (
                "<#60A5FA><b>🎭 EMOTES E DANÇAS\n"
                f"<#FFFFFF>Digite de 1 a {total} ou o nome do emote.\n"
                "/lista — Lista de emotes.\n"
                "/group — Participar de uma dança em grupo.\n"
                "STOP — Parar de dançar."
            ),
            (
                "<#60A5FA><b>🤝 INTERAÇÕES\n"
                "<#FFFFFF>Exemplo: /abraco @usuario\n"
                "Distância máxima: 5 blocos.\n\n"
                "/tapa /soco /chute /boladeneve /susto\n"
                "/abraco /beijo /apertodemao\n"
                "/reverencia /provocar"
            )
        ]

        for index, page in enumerate(pages):
            await self.bot.highrise.send_whisper(
                user.id, page
            )

            if index < len(pages) - 1:
                await asyncio.sleep(1.0)
