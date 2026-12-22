import os
import hmac
import json
import re
import asyncio

from src.code_filter import extract_code
from src.code_events import register_code


WEBHOOK_SECRET = os.environ.get(
    "CODE_WEBHOOK_SECRET", ""
)


def handle_code_webhook(handler):

    if not WEBHOOK_SECRET:

        return 503, {
            "status": "unavailable"
        }

    authorization = handler.headers.get(
        "Authorization", ""
    )

    expected = f"Bearer {WEBHOOK_SECRET}"

    if not hmac.compare_digest(
        authorization.encode("utf-8"),
        expected.encode("utf-8")
    ):

        return 401, {
            "status": "unauthorized"
        }

    try:

        length = int(
            handler.headers.get("Content-Length", "0")
        )

        if length <= 0 or length > 16384:

            return 400, {
                "status": "invalid_size"
            }

        raw = handler.rfile.read(length)

        data = json.loads(raw.decode("utf-8"))

        if not isinstance(data, dict):

            return 400, {
                "status": "invalid_data"
            }

    except (ValueError, UnicodeError):

        return 400, {
            "status": "invalid_data"
        }

    channel = data.get("channel", "")
    text = data.get("text", "")
    event_id = data.get("event_id", "")

    if not all(
        isinstance(value, str)
        for value in (channel, text, event_id)
    ):

        return 400, {
            "status": "invalid_data"
        }

    if channel.strip().casefold() != "highrise updates":

        return 200, {
            "status": "ignored",
            "reason": "different_channel"
        }

    if not re.fullmatch(
        r"[A-Za-z0-9_-]{1,128}",
        event_id
    ):

        return 400, {
            "status": "invalid_event_id"
        }

    code = extract_code(text)

    if not code:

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
