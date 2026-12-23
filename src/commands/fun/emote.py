import asyncio
import json
from highrise import User


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "emote"
        self.description = "Execute emotes individually or in groups"
        self.cooldown = 0

        self.emotes = []
        self.emotes_by_name = {}
        self.load_emotes()

        self.active_loops = {}
        self.active_emotes = {}
        self.pending_restarts = {}
        self.movement_tasks = {}

        # Sistema de grupos
        self.active_groups = {}
        self.user_groups = {}
        self.group_counter = 0
        self.max_group_members = 10

        # Controle de movimentacao dos grupos
        self.group_paused = set()
        self.group_movement_tasks = {}

        # Prioridade das interacoes
        self.interaction_pauses = {}
        self.loop_sends = {}

        if not hasattr(self.bot, "emote_adjustments"):
            self.bot.emote_adjustments = {}

    def load_emotes(self):
        with open(
            "config/json/emotes.json",
            "r",
            encoding="utf-8"
        ) as f:
            emotes = json.load(f)

        self.emote_durations = {
            emote["id"]: float(emote["duration"])
            for emote in emotes
        }

        self.emotes = [
            emote for emote in emotes
            if not emote.get("disabled", False)
        ]

        self.emotes_by_name = {
            emote["name"].lower(): emote
            for emote in self.emotes
        }

    def find_emote(self, command):
        command = command.strip().lower()

        if command.isdecimal():
            index = int(command) - 1

            if 0 <= index < len(self.emotes):
                return self.emotes[index]

            return None

        return self.emotes_by_name.get(command)

    def pause_interaction(self, *user_ids):
        event = asyncio.Event()

        for user_id in user_ids:
            self.interaction_pauses[user_id] = event

        return event

    def finish_interaction(self, event, *user_ids):
        for user_id in user_ids:
            if self.interaction_pauses.get(user_id) is event:
                self.interaction_pauses.pop(user_id, None)

        event.set()

    async def wait_for_interaction(self, user_id):
        while user_id in self.interaction_pauses:
            event = self.interaction_pauses[user_id]
            await event.wait()

    async def wait_for_loop_sends(self, *user_ids):
        events = [
            event
            for user_id in user_ids
            for event in self.loop_sends.get(user_id, ())
        ]

        if events:
            await asyncio.gather(
                *(event.wait() for event in events)
            )

    async def send_loop_emote(self, emote_id, user_id):
        if user_id in self.interaction_pauses:
            return

        event = asyncio.Event()

        pending = self.loop_sends.setdefault(
            user_id, set()
        )

        pending.add(event)

        try:
            await self.bot.highrise.send_emote(
                emote_id, user_id
            )

        finally:
            pending.discard(event)

            if not pending:
                self.loop_sends.pop(user_id, None)

            event.set()

    async def stop_loop(self, user_id):
        await self.leave_group(user_id)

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

    async def leave_group(self, user_id):
        group_id = self.user_groups.pop(user_id, None)

        self.group_paused.discard(user_id)

        movement = self.group_movement_tasks.pop(
            user_id, None
        )

        if movement and movement is not asyncio.current_task():
            movement.cancel()

            try:
                await movement
            except asyncio.CancelledError:
                pass

        if group_id is None:
            return

        group = self.active_groups.get(group_id)

        if group is None:
            return

        group["members"].discard(user_id)

        if not group["members"]:
            self.active_groups.pop(group_id, None)

            task = group.get("task")

            if task and task is not asyncio.current_task():
                task.cancel()

                try:
                    await task
                except asyncio.CancelledError:
                    pass

    async def create_group(self, user_ids, emote_id, duration):
        members = list(dict.fromkeys(user_ids))

        if not members:
            return None

        if len(members) > self.max_group_members:
            return None

        for user_id in members:
            await self.stop_loop(user_id)

        self.group_counter += 1
        group_id = self.group_counter

        group = {
            "emote_id": emote_id,
            "duration": float(duration),
            "members": set(members),
            "task": None
        }

        self.active_groups[group_id] = group

        for user_id in members:
            self.user_groups[user_id] = group_id

        group["task"] = asyncio.create_task(
            self.group_loop(group_id)
        )

        return group_id

    async def join_group(self, user_id, group_id):
        group = self.active_groups.get(group_id)

        if group is None:
            return False

        if self.user_groups.get(user_id) == group_id:
            return True

        if len(group["members"]) >= self.max_group_members:
            return False

        await self.stop_loop(user_id)

        group = self.active_groups.get(group_id)

        if group is None:
            return False

        if len(group["members"]) >= self.max_group_members:
            return False

        group["members"].add(user_id)
        self.user_groups[user_id] = group_id

        return True

    async def send_group_emote(
        self, group_id, user_id, emote_id
    ):
        if self.user_groups.get(user_id) != group_id:
            return

        if user_id in self.group_paused:
            return

        try:
            await self.send_loop_emote(
                emote_id, user_id
            )

        except asyncio.CancelledError:
            raise

        except Exception as e:
            print(f"[GROUP] Erro no emote de {user_id}: {e}")

    async def group_loop(self, group_id):
        try:
            while True:
                group = self.active_groups.get(group_id)

                if group is None or not group["members"]:
                    return

                start_time = asyncio.get_running_loop().time()

                emote_id = group["emote_id"]
                duration = group["duration"]

                members = [
                    user_id
                    for user_id in group["members"]
                    if user_id not in self.group_paused
                    and user_id not in self.interaction_pauses
                ]

                if members:
                    await asyncio.gather(
                        *(
                            self.send_group_emote(
                                group_id,
                                user_id,
                                emote_id
                            )
                            for user_id in members
                        )
                    )

                elapsed = (
                    asyncio.get_running_loop().time()
                    - start_time
                )

                adjustment = self.bot.emote_adjustments.get(
                    emote_id, 0.0
                )

                wait_time = max(
                    duration + adjustment - elapsed,
                    0.10
                )

                await asyncio.sleep(wait_time)

        except asyncio.CancelledError:
            pass

        finally:
            group = self.active_groups.get(group_id)

            if group and group["task"] is asyncio.current_task():
                self.active_groups.pop(group_id, None)

                for user_id in group["members"]:
                    if self.user_groups.get(user_id) == group_id:
                        self.user_groups.pop(user_id, None)
                        self.group_paused.discard(user_id)

                        movement = self.group_movement_tasks.pop(
                            user_id, None
                        )

                        if movement:
                            movement.cancel()

    def restart_group_on_move(self, user_id):
        first_move = user_id not in self.group_paused

        self.group_paused.add(user_id)

        previous = self.group_movement_tasks.pop(
            user_id, None
        )

        if previous and not previous.done():
            previous.cancel()

        self.group_movement_tasks[user_id] = asyncio.create_task(
            self.resume_group_after_move(
                user_id, first_move
            )
        )

    async def resume_group_after_move(
        self, user_id, first_move
    ):
        try:
            if first_move:
                try:
                    await self.send_loop_emote(
                        "idle", user_id
                    )
                except Exception as e:
                    print(f"[GROUP MOVEMENT] Erro: {e}")

            await asyncio.sleep(2.0)

            if (
                self.group_movement_tasks.get(user_id)
                is asyncio.current_task()
            ):
                self.group_paused.discard(user_id)

        except asyncio.CancelledError:
            pass

        finally:
            if (
                self.group_movement_tasks.get(user_id)
                is asyncio.current_task()
            ):
                self.group_movement_tasks.pop(user_id, None)

    def restart_on_move(self, user_id):
        # Movimentacao de participante de grupo
        if user_id in self.user_groups:
            self.restart_group_on_move(user_id)
            return

        # Movimentacao de emote individual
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
                await self.send_loop_emote(
                    "idle", user_id
                )

        except asyncio.CancelledError:
            raise

        except Exception as e:
            print(f"[MOVEMENT] Erro no idle: {e}")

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
        failures = 0

        try:
            while True:
                await self.wait_for_interaction(user_id)

                start_time = asyncio.get_running_loop().time()

                try:
                    await self.send_loop_emote(
                        emote_id, user_id
                    )

                    failures = 0

                except asyncio.CancelledError:
                    raise

                except Exception as e:
                    failures += 1

                    print(
                        f"[EMOTE] Falha {failures}/3 "
                        f"| {user_id} | {emote_id} | {e}",
                        flush=True
                    )

                    if failures >= 3:
                        return

                    await asyncio.sleep(2.0)
                    continue

                elapsed = (
                    asyncio.get_running_loop().time()
                    - start_time
                )

                current_duration = self.active_emotes.get(
                    user_id, (emote_id, duration)
                )[1]

                adjustment = self.bot.emote_adjustments.get(
                    emote_id, 0.0
                )

                wait_time = max(
                    current_duration + adjustment - elapsed,
                    0.10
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

            await self.bot.highrise.send_emote(
                "idle", user.id
            )

            await self.bot.highrise.send_whisper(
                user.id, "Emote loop stopped."
            )

            return

        selected_emote = self.find_emote(command)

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
