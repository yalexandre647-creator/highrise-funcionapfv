import math
from highrise.models import Position, User
from config.config import config


class Proximity:
    def __init__(self, bot):
        self.bot = bot
        self.radius = 3.0
        self.positions = {}

    async def sync(self):
        try:
            response = await self.bot.highrise.get_room_users()

            self.positions = {
                user.id: (user, position)
                for user, position in response.content
            }

        except Exception as e:
            self.positions.clear()
            print(f"[PROXIMITY] Erro: {e}")

        if self.bot.bot_user_id not in self.positions:
            coords = config.coordinates

            self.update(
                User(
                    id=self.bot.bot_user_id,
                    username=config.botName
                ),
                Position(
                    coords["x"],
                    coords["y"],
                    coords["z"],
                    coords["facing"]
                )
            )

        print(
            f"[PROXIMITY] {len(self.positions)} "
            "posicoes sincronizadas.",
            flush=True
        )
