from highrise.models import User, Position
from config.admins import is_admin


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "vip"
        self.description = "Enviar jogador para a área VIP"
        self.cooldown = 2

    async def execute(self, user: User, args: list, message: str):

        if not is_admin(user.id):
            return

        if len(args) != 1:
            await self.bot.highrise.send_whisper(
                user.id, "Use: /vip @usuario"
            )
            return

        username = args[0].lstrip("@").lower()

        try:
            response = await self.bot.highrise.get_room_users()

            for player, position in response.content:

                if player.username.lower() != username:
                    continue

                await self.bot.highrise.teleport(
                    player.id,
                    Position(12, 25, 6, "FrontLeft")
                )

                return

            await self.bot.highrise.send_whisper(
                user.id, "Jogador não encontrado."
            )

        except Exception as e:
            print(f"[VIP] Erro: {e}", flush=True)
