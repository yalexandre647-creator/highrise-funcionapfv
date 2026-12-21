from src.radio import get_station, get_tracks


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
            station = await get_station()
            tracks = await get_tracks()

            print(
                f"[RADIO] Estação: {station}",
                flush=True
            )

            print(
                f"[RADIO] Músicas: {tracks}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id,
                "Conexão com Wavecast realizada!"
            )

        except Exception as e:
            print(
                f"[RADIO] Erro: {e}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id,
                f"Erro na rádio: {e}"
            )
