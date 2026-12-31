from highrise.models import User, Position
from config.admins import is_admin


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "locate"
        self.description = "Mostrar suas coordenadas"
        self.cooldown = 2

    async def execute(self, user: User, args: list, message: str):

        if not is_admin(user.id):
            return

        try:
            response = await self.bot.highrise.get_room_users()

            for player, position in response.content:

                if player.id != user.id:
                    continue

                if not isinstance(position, Position):
                    await self.bot.highrise.send_whisper(
                        user.id, "Você precisa estar em pé."
                    )
                    return

                await self.bot.highrise.send_whisper(
                    user.id,
                    f"📍 Suas coordenadas:\n"
                    f"X: {position.x}\n"
                    f"Y: {position.y}\n"
                    f"Z: {position.z}\n"
                    f"Direção: {position.facing}"
                )

                return

        except Exception as e:
            print(f"[LOCATE] Erro: {e}", flush=True)
