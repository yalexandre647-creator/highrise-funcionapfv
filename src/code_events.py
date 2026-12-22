import asyncio
from uuid import uuid4
from src.database import request_database


async def register_code(code, source="manual", event_id=None):

    code = code.strip()

    if not code:
        raise ValueError("Codigo vazio.")

    if event_id is None:
        event_id = str(uuid4())

    data = {
        "event_id": event_id,
        "code": code,
        "source": source,
        "status": "pending"
    }

    result = await asyncio.to_thread(
        request_database,
        "POST",
        "code_events?on_conflict=event_id",
        data,
        "resolution=ignore-duplicates,return=representation"
    )

    return bool(result)


async def get_recent_codes(limit=5):

    limit = max(1, min(int(limit), 20))

    result = await asyncio.to_thread(
        request_database,
        "GET",
        "code_events?select=code,created_at"
        "&status=eq.sent"
        "&order=id.desc"
        f"&limit={limit}"
    )

    return result or []


async def get_latest_code():

    codes = await get_recent_codes(1)

    return codes[0] if codes else None
