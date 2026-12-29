import asyncio


MESSAGE = (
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


class Announcements:

    def __init__(self, bot):
        self.bot = bot
        self.task = None

    def start(self):
        if self.task is None or self.task.done():
            self.task = asyncio.create_task(self.run())

    async def run(self):

        while True:

            await asyncio.sleep(120)

            try:

                if not any(
                    uid != self.bot.bot_user_id
                    for uid in self.bot.proximity.positions
                ):
                    continue

                await self.bot.highrise.chat(MESSAGE)

            except asyncio.CancelledError:
                raise

            except Exception as e:
                print(f"[ANUNCIO] Erro: {e}", flush=True)
