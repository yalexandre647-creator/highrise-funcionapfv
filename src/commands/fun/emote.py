import asyncio
import json
from highrise import User


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "emote"
        self.description = "Execute emotes by name or number in a loop"
        self.cooldown = 0
        self.active_loops = {}

        if not hasattr(self.bot, "emote_adjustments"):
            self.bot.emote_adjustments = {}

    async def stop_loop(self, user_id):
        task = self.active_loops.pop(user_id, None)

        if task and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    async def emote_loop(self, user_id, emote_id, duration):
        try:
            while True:
                start_time = asyncio.get_running_loop().time()

                await self.bot.highrise.send_emote(emote_id, user_id)

                elapsed = asyncio.get_running_loop().time() - start_time

                adjustment = self.bot.emote_adjustments.get(
                    emote_id, 0.0
                )

                wait_time = max(
                    duration + adjustment - elapsed, 0.10
                )

                await asyncio.sleep(wait_time)

        except asyncio.CancelledError:
            pass
        finally:
            if self.active_loops.get(user_id) is asyncio.current_task():
                self.active_loops.pop(user_id, None)

    async def execute(self, user: User, args: list, message: str):
        if not args:
            return

        command = args[0].lower()

        if command == "stop":
            await self.stop_loop(user.id)

            await self.bot.highrise.send_emote(
                "idle-posh", user.id
            )

            await self.bot.highrise.send_whisper(
                user.id, "Emote loop stopped."
            )
            return

        emotes_file = "config/json/emotes.json"

        with open(emotes_file, "r", encoding="utf-8") as f:
            emotes = json.load(f)

        selected_emote = None

        if command.isdigit():
            index = int(command) - 1

            if 0 <= index < len(emotes):
                selected_emote = emotes[index]
        else:
            selected_emote = next(
                (
                    emote for emote in emotes
                    if emote["name"].lower() == command
                ),
                None
            )

        if selected_emote is None:
            await self.bot.highrise.send_whisper(
                user.id, "Emote not found. Check the name or number."
            )
            return

        emote_id = selected_emote["id"]
        duration = float(selected_emote["duration"])

        await self.stop_loop(user.id)

        task = asyncio.create_task(
            self.emote_loop(user.id, emote_id, duration)
        )

        self.active_loops[user.id] = task

        await self.bot.highrise.send_whisper(
            user.id,
            f"Emote {selected_emote['name']} started!"
        )
