import os
import hmac
import json
import hashlib
import asyncio

from src.code_filter import extract_code
from src.code_events import register_code


WEBHOOK_SECRET = os.environ.get(
    "CODE_WEBHOOK_SECRET", ""
)


def handle_code_webhook(handler):

    if not WEBHOOK_SECRET:
        return 503, {"status": "unavailable"}

    authorization = handler.headers.get(
        "Authorization", ""
    )

    expected = f"Bearer {WEBHOOK_SECRET}"

    if not hmac.compare_digest(
        authorization.encode("utf-8"),
        expected.encode("utf-8")
    ):
        return 401, {"status": "unauthorized"}

    try:

        length = int(
            handler.headers.get("Content-Length", "0")
        )

        if length <= 0 or length > 32768:
            return 400, {"status": "invalid_size"}

        raw = handler.rfile.read(length).decode("utf-8")

        content_type = handler.headers.get(
            "Content-Type", ""
        ).lower()

        if "application/json" in content_type:

            data = json.loads(raw)

            if not isinstance(data, dict):
                return 400, {"status": "invalid_data"}

            channel = data.get("channel", "")
            event_id = data.get("event_id", "")
            texts = [data.get("text", "")]

        elif "text/plain" in content_type:

            parts = raw.split("\n---HR---\n", 5)

            if len(parts) != 6:
                return 400, {"status": "invalid_format"}

            channel = parts[0].strip()
            notification_id = parts[1].strip()
            timestamp = parts[2].strip()

            if not notification_id or not timestamp:
                return 400, {"status": "missing_event_id"}

            event_id = hashlib.sha256(
                f"{notification_id}:{timestamp}".encode("utf-8")
            ).hexdigest()

            texts = [
                parts[3],
                parts[4],
                parts[5]
            ]

        else:
            return 415, {"status": "unsupported_type"}

    except (ValueError, UnicodeError):
        return 400, {"status": "invalid_data"}

    if not all(
        isinstance(value, str)
        for value in [channel, event_id, *texts]
    ):
        return 400, {"status": "invalid_data"}

    if channel.strip().casefold() != "highrise updates":

        return 200, {
            "status": "ignored",
            "reason": "different_channel"
        }

    if not event_id.strip() or len(event_id) > 128:
        return 400, {"status": "invalid_event_id"}

    code = None

    for text in sorted(texts, key=len, reverse=True):

        code = extract_code(text)

        if code:
            break

    if not code:

        print(
            "[WEBHOOK] Notificacao sem codigo.",
            flush=True
        )

        return 200, {
            "status": "ignored",
            "reason": "no_code"
        }

    try:

        registered = asyncio.run(
            register_code(
                code,
                source="instagram",
                event_id=f"instagram-{event_id}"
            )
        )

        if registered:

            print(
                f"[WEBHOOK] Novo codigo: {code}",
                flush=True
            )

            return 200, {
                "status": "registered",
                "code": code
            }

        print(
            "[WEBHOOK] Evento duplicado ignorado.",
            flush=True
        )

        return 200, {
            "status": "duplicate"
        }

    except Exception as e:

        print(
            f"[WEBHOOK] Erro: {e}",
            flush=True
        )

        return 503, {
            "status": "database_error"
        }
