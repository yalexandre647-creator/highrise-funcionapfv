from src.radio import request, STATION_ID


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
                "POST",
                f"/api/stations/{STATION_ID}/tracks",
                {
                    "sourceType": "direct",
                    "sourceUrl": "https://example.com/stream.mp3",
                    "title": "My Stream"
                }
            )

            print(
                f"[RADIO TESTE] {result}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id,
                "Teste realizado com sucesso!"
            )

        except Exception as e:
            print(
                f"[RADIO TESTE] Erro: {e}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id,
                f"Erro: {e}"
            )
