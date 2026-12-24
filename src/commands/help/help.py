import asyncio
from highrise.models import User


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "help"
        self.aliases = ["ayuda"]
        self.description = "Mostrar comandos disponibles"
        self.cooldown = 10

    async def execute(self, user: User, args: list, message: str):

        emote_command = self.bot.command_handler.commands.get(
            "emote"
        )

        total = len(emote_command.emotes) if emote_command else 0

        pages = [
            (
                "<#60A5FA><b>🎭 EMOTES Y BAILES\n"
                f"<#FFFFFF>Escribe del 1 al {total} o el nombre del emote.\n"
                "/lista — Ver todos los emotes.\n"
                "/grupo — Bailar con alguien cercano.\n"
                "PARAR — Detener el baile."
            ),
            (
                "<#60A5FA><b>🤝 INTERACCIONES\n"
                "<#FFFFFF>Usa el comando seguido de @usuario.\n"
                "Ejemplo: /abrazo @nombre\n"
                "Distancia máxima: 5 bloques.\n\n"
                "/cachetada /golpe /patada /nieve /susto\n"
                "/abrazo /beso /apreton\n"
                "/reverencia /broma"
            )
        ]

        for index, page in enumerate(pages):
            await self.bot.highrise.send_whisper(
                user.id, page
            )

            if index < len(pages) - 1:
                await asyncio.sleep(1.0)
