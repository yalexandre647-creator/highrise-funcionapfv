import asyncio

from datetime import datetime, timezone
from src.database import request_database


async def create_deliveries(event_id, subscribers):

    for start in range(0, len(subscribers), 100):

        batch = subscribers[start:start + 100]

        data = [
            {
                "event_id": event_id,
                "user_id": subscriber["user_id"],
                "conversation_id": subscriber["conversation_id"],
                "status": "pending"
            }
            for subscriber in batch
        ]

        await asyncio.to_thread(
            request_database,
            "POST",
            "code_deliveries?on_conflict=event_id,user_id",
            data,
            "resolution=ignore-duplicates,return=minimal"
        )


async def get_pending_deliveries(event_id):

    result = await asyncio.to_thread(
        request_database,
        "GET",
        f"code_deliveries?event_id=eq.{int(event_id)}"
        "&status=eq.pending"
        "&order=id.asc"
        "&limit=100"
    )

    return result or []


async def mark_delivery_sent(delivery_id):

    await asyncio.to_thread(
        request_database,
        "PATCH",
        f"code_deliveries?id=eq.{int(delivery_id)}",
        {
            "status": "sent",
            "sent_at": datetime.now(timezone.utc).isoformat(),
            "last_error": None
        },
        "return=minimal"
    )


async def mark_delivery_error(delivery_id, attempts, error):

    attempts = int(attempts) + 1

    status = "failed" if attempts >= 3 else "pending"

    await asyncio.to_thread(
        request_database,
        "PATCH",
        f"code_deliveries?id=eq.{int(delivery_id)}",
        {
            "status": status,
            "attempts": attempts,
            "last_error": str(error)[:500]
        },
        "return=minimal"
    )


async def mark_delivery_skipped(delivery_id):

    await asyncio.to_thread(
        request_database,
        "PATCH",
        f"code_deliveries?id=eq.{int(delivery_id)}",
        {
            "status": "skipped"
        },
        "return=minimal"
    )
