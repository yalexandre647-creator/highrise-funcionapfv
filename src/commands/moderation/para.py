from highrise.models import User


from config.admins import is_admin


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "para"
        self.description = "Parar de seguir um jogador"
        self.cooldown = 0

    async def execute(self, user: User, args: list, message: str):
        if not is_admin(user.id):
            return

        self.bot.follow_user_id = None
        self.bot.last_follow_move = 0

        await self.bot.highrise.send_whisper(
            user.id,
            "🤖 Parei de seguir!"
        )
