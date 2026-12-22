import os
import json
import time
import asyncio
import urllib.request
import urllib.error


MODEL = "@cf/meta/llama-3.1-8b-instruct-fp8-fast"

MEMORY_DURATION = 3600
HISTORY_LIMIT = 6

memory = {}
ai_lock = asyncio.Lock()


AI_PERSONALITY = """
Você é XD_bot_, um personagem virtual do Highrise,
criado por @XD_Yago.

Você é amigável, divertido, curioso e gentil.
Converse naturalmente, sem parecer um atendente.
Use gírias e emojis com moderação.
Demonstre interesse sem insistir.
Não faça perguntas em todas as respostas.
Não invente informações ou lembranças.
Não finja ser humano.
Responda no idioma do jogador.
Use respostas curtas de 10 a 25 palavras.
"""


def _ask_cloudflare(messages):
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")

    if not account_id or not api_token:
        print("[AI] Cloudflare nao configurada.")
        return ""

    url = (
        "https://api.cloudflare.com/client/v4/"
        f"accounts/{account_id}/ai/run/{MODEL}"
    )

    payload = {
        "messages": messages,
        "max_tokens": 60,
        "temperature": 0.7
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            request, timeout=30
        ) as response:
            result = json.loads(response.read())

        answer = result.get("result", {}).get(
            "response", ""
        ).strip()

        return answer[:250]

    except urllib.error.HTTPError as e:
        print(f"[AI] Erro HTTP: {e.code}")
        return ""

    except Exception as e:
        print(f"[AI] Erro: {type(e).__name__}")
        return ""


async def ask_gemini(
    message, user_id=None, username=None
):
    if ai_lock.locked():
        return ""

    async with ai_lock:

        now = time.monotonic()

        # Limpar memorias expiradas
        for player_id, data in list(memory.items()):
            if now - data["last_activity"] >= MEMORY_DURATION:
                memory.pop(player_id, None)

        previous = memory.get(user_id, {})
        history = previous.get("messages", [])

        personality = AI_PERSONALITY

        if username:
            personality += f"\nNome do jogador: {username}."

        current_message = {
            "role": "user",
            "content": message[:300]
        }

        messages = [
            {
                "role": "system",
                "content": personality
            },
            *history,
            current_message
        ]

        answer = await asyncio.to_thread(
            _ask_cloudflare, messages
        )

        if answer and user_id is not None:

            history = history + [
                current_message,
                {
                    "role": "assistant",
                    "content": answer
                }
            ]

            memory[user_id] = {
                "last_activity": time.monotonic(),
                "messages": history[-HISTORY_LIMIT:]
            }

        return answer
