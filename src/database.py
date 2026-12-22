import os
import json
import asyncio
from urllib.request import Request, urlopen
from urllib.parse import quote


SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")


def request_database(method, path, data=None, prefer=None):

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("Supabase nao configurado.")

    headers = {
        "apikey": SUPABASE_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    if prefer:
        headers["Prefer"] = prefer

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


async def activate_subscriber(user_id, conversation_id):

    data = {
        "user_id": user_id,
        "conversation_id": conversation_id,
        "active": True
    }

    await asyncio.to_thread(
        request_database,
        "POST",
        "code_subscribers?on_conflict=user_id",
        data,
        "resolution=merge-duplicates,return=minimal"
    )


async def deactivate_subscriber(user_id):

    user_id = quote(user_id, safe="")

    await asyncio.to_thread(
        request_database,
        "PATCH",
        f"code_subscribers?user_id=eq.{user_id}",
        {"active": False},
        "return=minimal"
    )


async def subscriber_status(user_id):

    user_id = quote(user_id, safe="")

    result = await asyncio.to_thread(
        request_database,
        "GET",
        f"code_subscribers?user_id=eq.{user_id}&select=active&limit=1"
    )

    return bool(result and result[0]["active"])


async def get_active_subscribers():

    subscribers = []
    offset = 0
    limit = 100

    while True:

        result = await asyncio.to_thread(
            request_database,
            "GET",
            f"code_subscribers?active=eq.true"
            f"&select=user_id,conversation_id"
            f"&order=user_id.asc"
            f"&limit={limit}&offset={offset}"
        )

        if not result:
            break

        subscribers.extend(result)
        offset += len(result)

    return subscribers
