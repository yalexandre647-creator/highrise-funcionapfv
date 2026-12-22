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

    def update(self, user, position):
        self.positions[user.id] = (user, position)

    def remove(self, user_id):
        self.positions.pop(user_id, None)

    def get_distance(self, user_id):
        bot_data = self.positions.get(
            self.bot.bot_user_id
        )

        user_data = self.positions.get(user_id)

        if not bot_data or not user_data:
            return float("inf")

        bot_position = bot_data[1]
        user_position = user_data[1]

        if not isinstance(bot_position, Position):
            return float("inf")

        if not isinstance(user_position, Position):
            return float("inf")

        return math.dist(
            (
                bot_position.x,
                bot_position.y,
                bot_position.z
            ),
            (
                user_position.x,
                user_position.y,
                user_position.z
            )
        )

    def is_nearby(self, user_id):
        return self.get_distance(user_id) <= self.radius

    def get_nearby_users(self):
        return [
            user
            for user_id, (user, position)
            in self.positions.items()
            if user_id != self.bot.bot_user_id
            and self.is_nearby(user_id)
        ]
