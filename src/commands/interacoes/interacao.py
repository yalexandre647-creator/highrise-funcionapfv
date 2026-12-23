import asyncio
import math
import time

from highrise.models import User, Position
from config.config import config


INTERACTIONS = {
    "tapa": ("emote-slap", "emote-fail1", 0.5),
    "soco": ("emote-superpunch", "emote-death2", 0.7),
    "chute": ("emote-kicking", "emote-deathdrop", 0.7),
    "neve": ("emote-snowball", "emoji-dizzy", 0.7),
    "susto": ("emote-jumpscared2", "emote-jumpscared1", 0.3),
    "zumbi": ("emote-zombierun", "emoji-scared", 0.5),
    "abraco": ("emote-hug", "emote-hug", 0),
    "beijo": ("emote-kiss", "emote-shy", 0.5),
    "aperto": ("emote-secrethandshake", "emote-secrethandshake", 0),
    "amor": ("emote-heartshape", "emote-hearteyes", 0.5),
    "duelo": ("emote-swordfight", "emote-swordfight", 0),
    "reverencia": ("emote-bow", "emoji-clapping", 0.5),
    "cotovelo": ("emote-elbowbump", "emote-elbowbump", 0),
    "oi": ("emote-wave", "emote-wave", 0),
    "zoar": ("emote-laughing", "emote-exasperatedb", 0.5)
}


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "interacao"
        self.aliases = list(INTERACTIONS)
        self.description = "Interacoes entre jogadores"
        self.cooldown = 0

        self.distance = 5.0
        self.interaction_cooldown = 5.0
        self.cooldowns = {}
        self.busy = set()

    def is_nearby(self, first_id, second_id):
        positions = self.bot.proximity.positions

        first = positions.get(first_id)
        second = positions.get(second_id)

        if not first or not second:
            return False

        p1 = first[1]
        p2 = second[1]

        if not isinstance(p1, Position):
            return False

        if not isinstance(p2, Position):
            return False

        distance = math.dist(
            (p1.x, p1.y, p1.z),
            (p2.x, p2.y, p2.z)
        )

        return distance <= self.distance

    async def execute(
        self, user: User, args: list, message: str
    ):
        command = message.strip().split()[0]
        command = command[len(config.prefix):].lower()

        interaction = INTERACTIONS.get(command)

        if not interaction or not args:
            return

        target_name = args[0].lstrip("@").lower()
        target = None

        positions = self.bot.proximity.positions

        for player, position in positions.values():
            if player.username.lower() == target_name:
                target = player
                break

        if not target:
            return

        if target.id in (user.id, self.bot.bot_user_id):
            return

        if not self.is_nearby(user.id, target.id):
            return

        now = time.monotonic()

        for player_id, expires in list(
            self.cooldowns.items()
        ):
            if expires <= now:
                self.cooldowns.pop(player_id, None)

        if any(
            player_id in self.busy
            or self.cooldowns.get(player_id, 0) > now
            for player_id in (user.id, target.id)
        ):
            return

        expires = now + self.interaction_cooldown

        self.cooldowns[user.id] = expires
        self.cooldowns[target.id] = expires

        self.busy.update((user.id, target.id))

        first_emote, second_emote, delay = interaction

        try:
            if delay == 0:
                await asyncio.gather(
                    self.bot.highrise.send_emote(
                        first_emote, user.id
                    ),
                    self.bot.highrise.send_emote(
                        second_emote, target.id
                    )
                )
            else:
                started = time.monotonic()

                await self.bot.highrise.send_emote(
                    first_emote, user.id
                )

                elapsed = time.monotonic() - started

                await asyncio.sleep(
                    max(delay - elapsed, 0)
                )

                if self.is_nearby(user.id, target.id):
                    await self.bot.highrise.send_emote(
                        second_emote, target.id
                    )

        except Exception as e:
            print(f"[INTERACAO] Erro: {e}")

        finally:
            self.busy.discard(user.id)
            self.busy.discard(target.id)
