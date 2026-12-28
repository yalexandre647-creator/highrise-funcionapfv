import asyncio
import math
import time

from highrise.models import User, Position
from config.config import config


# Emote 1, emote 2, atraso, repeticoes, intervalo
INTERACTIONS = {
    "slap": ("emote-slap", "emote-death", 1.5, 1, 0),
    "punch": ("emote-judochop", "emote-death2", 1.5, 1, 0),
    "kick": ("emote-kicking", "emote-deathdrop", 1.5, 1, 0),
    "snowball": ("emote-snowball", "emoji-dizzy", 3.70, 1, 0),
    "scare": ("emote-jumpscared2", "emote-jumpscared1", 1.5, 1, 0),
    "hug": ("emote-hug", "emote-hug", 0, 3, 3.5),
    "kiss": ("emote-kissing", "emote-kissing", 0.0, 2, 0),
    "handshake": ("emote-secrethandshake", "emote-secrethandshake", 0, 2, 4.0),
    "bow": ("emote-bow", "emoji-clapping", 0.5, 3, 3.3),
    "tease": ("emote-laughing", "emote-exasperatedb", 1.0, 3, 3.6)
}

INTERACTIONS.update({
    "tapa": INTERACTIONS["slap"],
    "soco": INTERACTIONS["punch"],
    "chute": INTERACTIONS["kick"],
    "boladeneve": INTERACTIONS["snowball"],
    "susto": INTERACTIONS["scare"],
    "abraco": INTERACTIONS["hug"],
    "beijo": INTERACTIONS["kiss"],
    "apertodemao": INTERACTIONS["handshake"],
    "reverencia": INTERACTIONS["bow"],
    "provocar": INTERACTIONS["tease"]
})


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

        # Margem para finalizar a animacao
        self.finish_margin = 0.5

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

        if target.id == user.id:
            return

        if not self.is_nearby(user.id, target.id):
            return

        emote_command = (
            self.bot.command_handler.commands.get("emote")
        )

        if not emote_command:
            return

        now = time.monotonic()

        for player_id, expires in list(
            self.cooldowns.items()
        ):
            if expires <= now:
                self.cooldowns.pop(player_id, None)

        players = (user.id, target.id)

        if any(
            player_id in self.busy
            or self.cooldowns.get(player_id, 0) > now
            for player_id in players
        ):
            return

        expires = now + self.interaction_cooldown

        self.cooldowns[user.id] = expires
        self.cooldowns[target.id] = expires

        self.busy.update(players)

        first_emote, second_emote, delay, repeats, interval = interaction

        pause_event = None
        finish_at = time.monotonic()

        async def send_interaction(emote_id, player_id):
            nonlocal finish_at

            await self.bot.highrise.send_emote(
                emote_id, player_id
            )

            duration = emote_command.emote_durations.get(
                emote_id, 10.0
            )

            finish_at = max(
                finish_at,
                time.monotonic()
                + duration
                + self.finish_margin
            )

        try:
            # Suspender os loops dos dois jogadores
            pause_event = emote_command.pause_interaction(
                *players
            )

            # Aguardar eventuais envios de loop em andamento
            await emote_command.wait_for_loop_sends(
                *players
            )

            for cycle in range(repeats):

                if not self.is_nearby(user.id, target.id):
                    break

                started = time.monotonic()

                if delay == 0:
                    results = await asyncio.gather(
                        send_interaction(
                            first_emote, user.id
                        ),
                        send_interaction(
                            second_emote, target.id
                        ),
                        return_exceptions=True
                    )

                    for result in results:
                        if isinstance(result, BaseException):
                            raise result

                else:
                    await send_interaction(
                        first_emote, user.id
                    )

                    elapsed = time.monotonic() - started

                    await asyncio.sleep(
                        max(delay - elapsed, 0)
                    )

                    if not self.is_nearby(user.id, target.id):
                        break

                    await send_interaction(
                        second_emote, target.id
                    )

                if cycle + 1 < repeats:
                    elapsed = time.monotonic() - started

                    await asyncio.sleep(
                        max(interval - elapsed, 0)
                    )

        except Exception as e:
            print(f"[INTERACAO] Erro: {e}", flush=True)

        finally:
            if repeats > 1:
                expires = (
                    time.monotonic()
                    + self.interaction_cooldown
                )

                self.cooldowns[user.id] = expires
                self.cooldowns[target.id] = expires

            try:
                # Aguardar o fim das animacoes
                remaining = max(
                    finish_at - time.monotonic(), 0
                )

                await asyncio.sleep(remaining)

            finally:
                # Liberar os loops novamente
                if pause_event is not None:
                    emote_command.finish_interaction(
                        pause_event, *players
                    )

                self.busy.difference_update(players)
