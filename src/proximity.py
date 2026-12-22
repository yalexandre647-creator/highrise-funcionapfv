import math
from highrise.models import Position


class Proximity:
    def __init__(self, bot):
        self.bot = bot
        self.radius = 3.0

    async def get_nearby_users(self):
        try:
            response = await self.bot.highrise.get_room_users()
            users = response.content

            bot_position = None

            for user, position in users:
                if user.id == self.bot.bot_user_id:
                    bot_position = position
                    break

            if not isinstance(bot_position, Position):
                return []

            nearby = []

            for user, position in users:
                if user.id == self.bot.bot_user_id:
                    continue

                if not isinstance(position, Position):
                    continue

                distance = math.dist(
                    (bot_position.x, bot_position.y, bot_position.z),
                    (position.x, position.y, position.z)
                )

                if distance <= self.radius:
                    nearby.append(user)

            return nearby

        except Exception as e:
            print(f"[PROXIMITY] Erro: {e}")
            return []

    async def is_nearby(self, user_id):
        users = await self.get_nearby_users()

        return any(
            user.id == user_id
            for user in users
        )
