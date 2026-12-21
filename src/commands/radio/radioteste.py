import asyncio
import json
import shutil

from src.radio import BASE_URL, API_KEY, STATION_ID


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
            if not shutil.which("curl"):
                raise RuntimeError(
                    "CURL não instalado no Render."
                )

            if not API_KEY:
                raise RuntimeError(
                    "Chave API não encontrada."
                )

            data = json.dumps({
                "sourceType": "direct",
                "sourceUrl": "https://example.com/stream.mp3",
                "title": "My Stream"
            })

            process = await asyncio.create_subprocess_exec(
                "curl",
                "--silent",
                "--show-error",
                "--max-time", "20",
                "--request", "POST",
                f"{BASE_URL}/api/stations/{STATION_ID}/tracks",
                "--header", "Content-Type: application/json",
                "--header", f"X-API-Key: {API_KEY}",
                "--header", "User-Agent: XD-Radio-Bot/1.0",
                "--data", data,
                "--write-out", "\nHTTP %{http_code}\n",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            print(
                f"[CURL] {stdout.decode()[:1500]}",
                flush=True
            )

            if stderr:
                print(
                    f"[CURL ERRO] {stderr.decode()[:500]}",
                    flush=True
                )

            await self.bot.highrise.send_whisper(
                user.id,
                "Teste CURL concluído. Confira os logs."
            )

        except Exception as e:
            print(
                f"[CURL ERRO] {e}",
                flush=True
            )
