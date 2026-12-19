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
        self.active_emotes = {}
        self.pending_restarts = {}
        self.movement_tasks = {}

        if not hasattr(self.bot, "emote_adjustments"):
            self.bot.emote_adjustments = {}

    async def stop_loop(self, user_id):
        self.active_emotes.pop(user_id, None)

        pending = self.pending_restarts.pop(user_id, None)
        movement = self.movement_tasks.pop(user_id, None)

        for task in (pending, movement):
            if task and task is not asyncio.current_task():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

        await self.cancel_loop(user_id)

    async def cancel_loop(self, user_id):
        task = self.active_loops.pop(user_id, None)

        if task and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    def restart_on_move(self, user_id):
        if user_id not in self.active_emotes:
            return

        pending = self.pending_restarts.pop(user_id, None)

        if pending and not pending.done():
            pending.cancel()

        if user_id not in self.movement_tasks:
            self.movement_tasks[user_id] = asyncio.create_task(
                self.prepare_movement(user_id)
            )

        self.pending_restarts[user_id] = asyncio.create_task(
            self.restart_after_move(user_id)
        )

    async def prepare_movement(self, user_id):
        try:
            await self.cancel_loop(user_id)

            if user_id in self.active_emotes:
                await self.bot.highrise.send_emote(
                    "idle-posh", user_id
                )

        except asyncio.CancelledError:
            raise

        except Exception as e:
            print(f"[MOVEMENT] Erro no Posh: {e}")

    async def restart_after_move(self, user_id):
        try:
            await asyncio.sleep(2.0)

            movement = self.movement_tasks.get(user_id)

            if movement:
                await asyncio.shield(movement)

            emote = self.active_emotes.get(user_id)

            if emote is None:
                return

            if self.pending_restarts.get(user_id) is not asyncio.current_task():
                return

            emote_id, duration = emote

            self.movement_tasks.pop(user_id, None)

            self.active_loops[user_id] = asyncio.create_task(
                self.emote_loop(user_id, emote_id, duration)
            )

        except asyncio.CancelledError:
            pass

        finally:
            if self.pending_restarts.get(user_id) is asyncio.current_task():
                self.pending_restarts.pop(user_id, None)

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
                self.active_emotes.pop(user_id, None)

    async def execute(self, user: User, args: list, message: str):
        if not args:
            return

        command = args[0].lower()

        if command == "stop":
            await self.stop_loop(user.id)

            try:
                await self.bot.highrise.send_emote(
                    "", user.id
                )
                print("[STOP] ID vazio aceito pelo servidor.")

            except Exception as e:
                print(f"[STOP] ID vazio recusado: {e}")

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

        self.active_emotes[user.id] = (emote_id, duration)

        task = asyncio.create_task(
            self.emote_loop(user.id, emote_id, duration)
        )

        self.active_loops[user.id] = task

        await self.bot.highrise.send_whisper(
            user.id,
            f"Emote {selected_emote['name']} started!"
        )
