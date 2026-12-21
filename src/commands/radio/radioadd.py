from src.radio import add_youtube_track


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "radioadd"
        self.aliases = []
        self.permissions = []
        self.cooldown = 0

    async def execute(self, user, args, message):
        if user.username.lower() != "xd_yago":
            return

        if len(args) < 1:
            await self.bot.highrise.send_whisper(
                user.id,
                "Use /radioadd ID_DO_VIDEO"
            )
            return

        try:
            result = await add_youtube_track(
                video_id=args[0],
                title="Teste API",
                author="Teste",
                duration=0
            )

            print(
                f"[RADIO ADD] {result}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id,
                "Música adicionada pela API!"
            )

        except Exception as e:
            print(
                f"[RADIO ADD] Erro: {e}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id,
                f"Erro: {e}"
            )
