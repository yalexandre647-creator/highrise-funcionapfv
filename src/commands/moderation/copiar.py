from highrise.models import User


from config.admins import is_admin


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "copiar"
        self.description = "Copiar a roupa do dono"
        self.cooldown = 3

    async def execute(self, user: User, args: list, message: str):
        print("[COPIAR] Comando recebido", flush=True)

        if not is_admin(user.id):
            return

        try:
            response = await self.bot.highrise.get_user_outfit(user.id)

            print("[COPIAR] Look encontrado", flush=True)

            await self.bot.highrise.set_outfit(response.outfit)

            print("[COPIAR] Look aplicado", flush=True)

            await self.bot.highrise.chat(
                "Pronto, pai! Agora somos gêmeos! 😂"
            )

        except Exception as e:
            print(f"[COPIAR] Erro: {e}", flush=True)

            await self.bot.highrise.send_whisper(
                user.id,
                f"Erro ao copiar: {e}"
            )
