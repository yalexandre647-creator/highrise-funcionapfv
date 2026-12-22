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

async def get_next_event():

    result = await asyncio.to_thread(
        request_database,
        "GET",
        "code_events?status=in.(pending,processing)"
        "&order=id.asc"
        "&limit=1"
    )

    return result[0] if result else None


async def mark_event_processing(event_id):

    await asyncio.to_thread(
        request_database,
        "PATCH",
        f"code_events?id=eq.{int(event_id)}",
        {"status": "processing"},
        "return=minimal"
    )


async def mark_event_sent(event_id):

    from datetime import datetime, timezone

    await asyncio.to_thread(
        request_database,
        "PATCH",
        f"code_events?id=eq.{int(event_id)}",
        {
            "status": "sent",
            "sent_at": datetime.now(timezone.utc).isoformat()
        },
        "return=minimal"
    )
