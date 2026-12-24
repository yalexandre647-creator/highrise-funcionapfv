import importlib.util
import os
import json
import time
from highrise import User
from config.config import config


def get_user_permissions(user: User):
    with open("config/permissions.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    for permission in data["permissions"]:
        if permission.get("user_id") == user.id:
            return permission["permissions"]

    return []


class CommandHandler:
    def __init__(self, bot):
        self.bot = bot
        self.commands = {}
        self.cooldowns = {}
        self.load_commands()

    def load_commands(self):
        commands_dir = os.path.join(
            os.path.dirname(__file__), "..", "commands"
        )

        for category in os.listdir(commands_dir):
            category_dir = os.path.join(commands_dir, category)

            if os.path.isdir(category_dir):
                for command_file in os.listdir(category_dir):
                    if command_file.endswith(".py"):
                        command_name = os.path.splitext(command_file)[0]
                        command_module = f"src.commands.{category}.{command_name}"

                        spec = importlib.util.spec_from_file_location(
                            command_module,
                            os.path.join(category_dir, command_file)
                        )

                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)

                        command = getattr(module, "Command")(self.bot)
                        self.commands[command.name] = command

                        if hasattr(command, "aliases"):
                            for alias in command.aliases:
                                self.commands[alias] = command

    async def handle_command(self, user, message):
        parts = message.strip().split()

        if not parts:
            return

        if message.strip().startswith(config.prefix):
            command_name = parts[0][len(config.prefix):].lower()
            command = self.commands.get(command_name)
            args = parts[1:]
        else:
            command_name = "emote"
            command = self.commands.get("emote")
            args = parts

        if not command:
            return

        if hasattr(command, "permissions"):
            user_permissions = get_user_permissions(user)

            if not all(p in user_permissions for p in command.permissions):
                await self.bot.highrise.send_whisper(
                    user.id,
                    " You don't have permission to use this command."
                )
                return

        cooldown = getattr(command, "cooldown", 0)

        if cooldown > 0 and message.strip().lower() != "stop":
            now = time.monotonic()
            user_id = user.id
            cooldown_key = command.name

            records = self.cooldowns.setdefault(
                cooldown_key, {}
            )

            for player_id, expires in list(records.items()):
                if expires <= now:
                    records.pop(player_id, None)

            remaining_time = records.get(user_id, 0) - now

            if remaining_time > 0:
                await self.bot.highrise.send_whisper(
                    user.id,
                    f"Please wait {int(remaining_time) + 1} seconds."
                )
                return

            records[user_id] = now + cooldown

        await command.execute(user, args, message)

    def clear_user_cooldowns(self, user_id):
        for records in self.cooldowns.values():
            records.pop(user_id, None)
