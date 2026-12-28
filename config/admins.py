import json
from pathlib import Path


PERMISSIONS_FILE = Path(__file__).with_name(
    "permissions.json"
)


def is_admin(user_id):

    try:
        with PERMISSIONS_FILE.open(
            "r", encoding="utf-8"
        ) as f:
            data = json.load(f)

        return any(
            entry.get("user_id") == user_id
            and "admin" in entry.get("permissions", [])
            for entry in data.get("permissions", [])
        )

    except Exception as e:
        print(f"[ADMIN] Erro: {e}", flush=True)
        return False
