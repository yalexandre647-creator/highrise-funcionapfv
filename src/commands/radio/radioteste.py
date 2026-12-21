from src.radio import request


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "radioteste"
        self.aliases = []
        self.permissions = []
        self.cooldown = 0

    async def execute(self, user, args, message):
        if user.username.lower() != "xd_yago":
            return

        try:
            result = await request(
                "GET",
                "/api/stations"
            )

            print(
                f"[RADIO AUTH] {result}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id,
                "Consulta realizada com sucesso!"
            )

        except Exception as e:
            print(
                f"[RADIO AUTH] Erro: {e}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id,
                f"Erro: {e}"
            )
