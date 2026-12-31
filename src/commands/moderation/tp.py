from highrise.models import User, Position


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "tp"
        self.description = "Trazer jogador até você"
        self.permissions = ["bring"]
        self.cooldown = 2

    async def execute(self, user: User, args: list, message: str):

        if len(args) != 1:
            return

        if args[0].lower() == "grab":
            await self.bot.highrise.teleport(
                user.id,
                Position(9, 0, 19, "BackLeft")
            )
            return

        response = await self.bot.highrise.get_room_users()

        destination = next(
            (position for player, position in response.content
             if player.id == user.id),
            None
        )

        if not isinstance(destination, Position):
            return

        username = args[0].lstrip("@").lower()

        if username == "bot":
            target_id = self.bot.bot_user_id
        else:
            target_id = next(
                (player.id for player, position in response.content
                 if player.username.lower() == username),
                None
            )

        if not target_id:
            return

        await self.bot.highrise.teleport(
            target_id, destination
        )

        if target_id == self.bot.bot_user_id:
            self.bot.follow_user_id = None
            self.bot.last_follow_move = 0
