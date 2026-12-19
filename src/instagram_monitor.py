import os
import traceback
from instagrapi import Client


def test_connection():
    username = os.getenv("INSTAGRAM_USERNAME")
    password = os.getenv("INSTAGRAM_PASSWORD")

    if not username or not password:
        print("[INSTAGRAM] Credenciais não configuradas.")
        return False

    try:
        client = Client()

        print("[INSTAGRAM] Testando conexão...", flush=True)

        client.login(username, password)

        print("[INSTAGRAM] Login realizado com sucesso!", flush=True)

        return True

    except Exception as e:
        print(
            f"[INSTAGRAM] Falha: {type(e).__name__}",
            flush=True
        )

        for frame in traceback.extract_tb(e.__traceback__):
            print(
                f"[INSTAGRAM] {frame.filename}:"
                f"{frame.lineno} - {frame.name}",
                flush=True
            )

        return False


if __name__ == "__main__":
    test_connection()
