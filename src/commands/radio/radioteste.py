import os
import json
import asyncio
import urllib.request
import urllib.parse
import http.cookiejar


BASE_URL = "https://dj.sparko-lab.com"


def testar_login():
    username = os.getenv("WAVECAST_USERNAME")
    password = os.getenv("WAVECAST_PASSWORD")

    if not username or not password:
        raise RuntimeError("Credenciais não configuradas.")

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

    return bool(session.get("user"))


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
            success = await asyncio.to_thread(
                testar_login
            )

            if success:
                result = "Login Wavecast bem-sucedido!"
            else:
                result = "Sessão não autenticada."

            print(f"[WAVECAST] {result}", flush=True)

            await self.bot.highrise.send_whisper(
                user.id, result
            )

        except Exception as e:
            result = f"Erro no login: {type(e).__name__}"

            if hasattr(e, "code"):
                result += f" HTTP {e.code}"

            print(f"[WAVECAST] {result}", flush=True)

            await self.bot.highrise.send_whisper(
                user.id, result
            )
