import asyncio
from highrise.models import User


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "list"
        self.aliases = ["lista"]
        self.description = "Mostrar todos os emotes disponíveis"
        self.cooldown = 60
        self.sending = set()

    async def execute(self, user: User, args: list, message: str):
        if user.id in self.sending:
            return

        emote_command = (
            self.bot.command_handler.commands.get("emote")
        )

        if not emote_command:
            return

        emotes = list(emote_command.emotes)

        pages = []
        current_page = ""

        for number, emote in enumerate(emotes, start=1):
            entry = f"{number} - {emote['name']}"

            candidate = (
                f"{current_page}\n{entry}"
                if current_page else entry
            )

            if len(candidate) > 180:
                pages.append(current_page)
                current_page = entry
            else:
                current_page = candidate

        if current_page:
            pages.append(current_page)

        self.sending.add(user.id)

        try:
            for number, page in enumerate(pages, start=1):
                await self.bot.highrise.send_whisper(
                    user.id,
                    f"🎭 Emotes {number}/{len(pages)}\n{page}"
                )

                if number < len(pages):
                    await asyncio.sleep(1.5)

        except Exception as e:
            print(f"[LISTA] Erro: {e}")

        finally:
            self.sending.discard(user.id)
