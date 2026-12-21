import os
import json
import asyncio
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar


BASE_URL = "https://dj.sparko-lab.com"


def testar_radio():
    username = os.getenv("WAVECAST_USERNAME")
    password = os.getenv("WAVECAST_PASSWORD")
    station_id = os.getenv("WAVECAST_STATION_ID")

    if not username or not password or not station_id:
        raise RuntimeError("Configuração incompleta.")

    cookies = http.cookiejar.CookieJar()

    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cookies)
    )

    opener.addheaders = [
        ("User-Agent", "XD-Radio-Bot/1.0"),
        ("Accept", "application/json")
    ]

    with opener.open(
        BASE_URL + "/api/auth/csrf",
        timeout=15
    ) as response:
        csrf = json.loads(response.read())["csrfToken"]

    data = urllib.parse.urlencode({
        "username": username,
        "password": password,
        "rememberMe": "true",
        "csrfToken": csrf,
        "callbackUrl": BASE_URL,
        "json": "true"
    }).encode("utf-8")

    request = urllib.request.Request(
        BASE_URL + "/api/auth/callback/credentials",
        data=data,
        headers={
            "Content-Type":
                "application/x-www-form-urlencoded"
        },
        method="POST"
    )

    with opener.open(request, timeout=15):
        pass

    with opener.open(
        BASE_URL + "/api/auth/session",
        timeout=15
    ) as response:
        session = json.loads(response.read())

    if not session.get("user"):
        raise RuntimeError("Login não autenticado.")

    print(
        "[WAVECAST] Login confirmado.",
        flush=True
    )

    track = json.dumps({
        "sourceType": "direct",
        "sourceUrl": "https://example.com/stream.mp3",
        "title": "Teste de autenticacao"
    }).encode("utf-8")

    request = urllib.request.Request(
        BASE_URL + f"/api/stations/{station_id}/tracks",
        data=track,
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with opener.open(
            request, timeout=20
        ) as response:
            print(
                f"[WAVECAST] HTTP {response.status}",
                flush=True
            )

            return "Faixa adicionada com sucesso!"

    except urllib.error.HTTPError as e:
        details = e.read().decode(
            "utf-8", errors="replace"
        )

        print(
            f"[WAVECAST] HTTP {e.code}: {details[:1000]}",
            flush=True
        )

        return f"Erro ao adicionar faixa: HTTP {e.code}"


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "radioteste"
        self.aliases = []
        self.permissions = []
        self.cooldown = 30

    async def execute(self, user, args, message):
        if user.username.lower() != "xd_yago":
            return

        try:
            result = await asyncio.to_thread(
                testar_radio
            )

            await self.bot.highrise.send_whisper(
                user.id, result
            )

        except Exception as e:
            result = f"Erro: {type(e).__name__}"

            print(
                f"[WAVECAST] {result}",
                flush=True
            )

            await self.bot.highrise.send_whisper(
                user.id, result
            )
