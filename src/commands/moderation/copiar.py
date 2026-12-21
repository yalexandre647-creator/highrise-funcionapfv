from highrise.models import User
from config.config import permissions


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "copiar"
        self.description = "Copiar a roupa do dono"
        self.cooldown = 3

    async def execute(self, user: User, args: list, message: str):
        if user.id not in permissions.owners:
            return

        try:
            response = await self.bot.highrise.get_user_outfit(user.id)

            await self.bot.highrise.set_outfit(response.outfit)

            await self.bot.highrise.chat(
                "Pronto, pai! Agora somos gêmeos! 😂"
            )

        except Exception as e:
            print(f"[COPIAR] Erro: {e}", flush=True)

            await self.bot.highrise.send_whisper(
                user.id,
                "Não consegui copiar esse look. Verifique os itens."
            )
