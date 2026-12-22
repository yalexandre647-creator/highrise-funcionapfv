import os
import json
import asyncio
from urllib.request import Request, urlopen


SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")


def request_database(method, path, data=None):

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("Supabase nao configurado.")

    headers = {
        "apikey": SUPABASE_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    body = None

    if data is not None:
        body = json.dumps(data).encode("utf-8")

    request = Request(
        f"{SUPABASE_URL}/rest/v1/{path}",
        data=body,
        headers=headers,
        method=method
    )

    with urlopen(request, timeout=15) as response:
        content = response.read()

        if content:
            return json.loads(content)

        return None


async def test_connection():

    try:
        await asyncio.to_thread(
            request_database,
            "GET",
            "code_subscribers?select=user_id&limit=1"
        )

        print(
            "[SUPABASE] Conexao realizada com sucesso!",
            flush=True
        )

        return True

    except Exception as e:

        print(
            f"[SUPABASE] Erro de conexao: {e}",
            flush=True
        )

        return False
