import os
import json
import asyncio
import urllib.request
import urllib.error


MODEL = "@cf/meta/llama-3.1-8b-instruct-fp8-fast"

AI_PERSONALITY = """
Você é XD_bot_, um personagem virtual do Highrise,
criado por @xd_yago.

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


def _ask_cloudflare(message: str) -> str:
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
        "messages": [
            {
                "role": "system",
                "content": AI_PERSONALITY
            },
            {
                "role": "user",
                "content": message
            }
        ],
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
            result = json.loads(
                response.read().decode("utf-8")
            )

        answer = result.get("result", {}).get(
            "response", ""
        ).strip()

        if answer:
            print("[AI] Resposta gerada com sucesso.")
            return answer[:250]

        print("[AI] Resposta vazia.")
        return ""

    except urllib.error.HTTPError as e:
        print(f"[AI] Erro HTTP: {e.code}")
        return ""

    except Exception as e:
        print(f"[AI] Erro: {type(e).__name__}")
        return ""


async def ask_cloudflare(message: str) -> str:
    return await asyncio.to_thread(
        _ask_cloudflare, message
    )


async def ask_gemini(message: str) -> str:
    return await ask_cloudflare(message)
