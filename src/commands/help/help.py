import asyncio
from highrise.models import User


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "help"
        self.description = "Show available commands"
        self.cooldown = 10

    async def execute(self, user: User, args: list, message: str):

        emote_command = self.bot.command_handler.commands.get(
            "emote"
        )

        total = len(emote_command.emotes) if emote_command else 0

        pages = [
            (
                "<#60A5FA><b>🎭 EMOTES & DANCES\n"
                f"<#FFFFFF>Type 1 to {total} or the emote name.\n"
                "/list — View all emotes.\n"
                "/group — Join a nearby dance.\n"
                "STOP — Stop dancing."
            ),
            (
                "<#60A5FA><b>🤝 INTERACTIONS\n"
                "<#FFFFFF>Use a command followed by @username.\n"
                "Example: /hug @name\n"
                "Max distance: 5 blocks.\n\n"
                "/slap /punch /kick /snowball /scare\n"
                "/hug /kiss /handshake /bow /tease"
            )
        ]

        for index, page in enumerate(pages):
            await self.bot.highrise.send_whisper(
                user.id, page
            )

            if index < len(pages) - 1:
                await asyncio.sleep(1.0)
