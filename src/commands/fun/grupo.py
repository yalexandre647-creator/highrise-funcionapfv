from highrise.models import User, Position


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "grupo"
        self.aliases = ["group"]"
        self.description = "Join a nearby dance"
        self.cooldown = 3
        self.radius = 3.0

    async def execute(self, user: User, args: list, message: str):
        emote = self.bot.command_handler.commands.get("emote")

        if emote is None:
            return

        if user.id in emote.user_groups:
            await self.bot.highrise.send_whisper(
                user.id,
                "You're already in a group!"
            )
            return

        room_users = await self.bot.highrise.get_room_users()

        my_position = None

        for player, position in room_users.content:
            if player.id == user.id:
                my_position = position
                break

        if not isinstance(my_position, Position):
            await self.bot.highrise.send_whisper(
                user.id,
                "Stand up to join a group."
            )
            return

        nearest = None
        nearest_distance = self.radius

        for player, position in room_users.content:
            if player.id == user.id:
                continue

            if not isinstance(position, Position):
                continue

            if player.id not in emote.user_groups:
                if player.id not in emote.active_loops:
                    continue

                if player.id not in emote.active_emotes:
                    continue

            distance = (
                (position.x - my_position.x) ** 2
                + (position.y - my_position.y) ** 2
                + (position.z - my_position.z) ** 2
            ) ** 0.5

            if distance <= nearest_distance:
                nearest = player
                nearest_distance = distance

        if nearest is None:
            await self.bot.highrise.send_whisper(
                user.id,
                "No available dances nearby."
            )
            return

        group_id = emote.user_groups.get(nearest.id)

        if group_id is not None:
            joined = await emote.join_group(
                user.id, group_id
            )

            if not joined:
                await self.bot.highrise.send_whisper(
                    user.id,
                    "Group is full or unavailable."
                )
                return

        else:
            selected = emote.active_emotes.get(nearest.id)

            if selected is None:
                return

            emote_id, duration = selected

            group_id = await emote.create_group(
                [nearest.id, user.id],
                emote_id,
                duration
            )

            if group_id is None:
                return

        await self.bot.highrise.send_whisper(
            user.id,
            f"You joined @{nearest.username}'s dance!"
        )
