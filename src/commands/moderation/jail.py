from highrise.models import User


OWNER_ID = "634dc0002878f7dc55944959"
JAIL_ROOM_ID = "665dca186654339f9ee278c7"


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "jail"
        self.description = "Send a player to jail"
        self.cooldown = 0

    async def execute(self, user: User, args: list, message: str):

        if user.id != OWNER_ID:
            return

        if not args:
            await self.bot.highrise.send_whisper(
                user.id, "Use: /jail @username"
            )
            return

        target_name = args[0].lstrip("@").lower()

        try:
            room_users = await self.bot.highrise.get_room_users()

            for player, position in room_users.content:

                if player.username.lower() != target_name:
                    continue

                if player.id == self.bot.bot_user_id:
                    return

                await self.bot.highrise.move_user_to_room(
                    player.id,
                    JAIL_ROOM_ID
                )

                print(
                    f"[JAIL] {player.username} enviado para a cadeia.",
                    flush=True
                )
                return

            await self.bot.highrise.send_whisper(
                user.id, "Player not found."
            )

        except Exception as e:
            print(f"[JAIL] Erro: {e}", flush=True)
