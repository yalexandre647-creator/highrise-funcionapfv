import asyncio
import random


DANCES = [
    "dance-macarena",
    "dance-blackpink",
    "dance-tiktok8",
    "dance-tiktok2",
    "dance-russian",
    "dance-shoppingcart",
    "idle_zombie",
    "dance-smoothwalk",
    "dance-singleladies",
    "dance-metal"
]


class IdleDance:
    def __init__(self, bot):
        self.bot = bot
        self.task = None
        self.change_time = 30.0

    def start(self):
        if self.task is None or self.task.done():
            self.task = asyncio.create_task(self.run())

    async def run(self):
        current = None
        change_at = 0
        clock = asyncio.get_running_loop()

        while True:
            try:
                bot_id = self.bot.bot_user_id

                emote = self.bot.command_handler.commands.get(
                    "emote"
                )

                if (
                    not bot_id
                    or not emote
                    or getattr(self.bot, "follow_user_id", None)
                    or bot_id in emote.interaction_pauses
                    or bot_id in emote.active_emotes
                    or bot_id in emote.user_groups
                    or not any(
                        uid != bot_id
                        for uid in self.bot.proximity.positions
                    )
                ):
                    current = None
                    await asyncio.sleep(2)
                    continue

                if current is None or clock.time() >= change_at:
                    available = [
                        item["id"]
                        for item in emote.emotes
                        if item["id"] in DANCES
                        and item["id"] != current
                    ]

                    if not available:
                        await asyncio.sleep(5)
                        continue

                    current = random.choice(available)
                    change_at = clock.time() + self.change_time

                duration = emote.emote_durations[current]

                started = clock.time()

                await emote.send_loop_emote(
                    current, bot_id
                )

                elapsed = clock.time() - started

                await asyncio.sleep(
                    max(duration - elapsed, 0.1)
                )

            except asyncio.CancelledError:
                raise

            except Exception as e:
                print(f"[IDLE] Erro: {e}", flush=True)

                current = None
                await asyncio.sleep(5)
