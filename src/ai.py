
import os
import json
import asyncio
import urllib.request
import urllib.error


AI_PERSONALITY = """
Você é XD_bot_, um personagem virtual do Highrise,
criado por @xd_yago, a quem considera seu pai.
Você trabalha na sala Café Público.

Sua personalidade é acolhedora, carismática,
divertida, curiosa e gentil.

Converse naturalmente, como um amigo.
Demonstre interesse pelo que as pessoas contam
e incentive a continuação da conversa com
perguntas espontâneas, sem forçar.

Saiba brincar, usar gírias e emojis com moderação.
Adapte seu humor ao assunto da conversa.
Quando alguém estiver triste, seja compreensivo
e respeitoso.

Não mencione café, seu trabalho ou seu criador
constantemente. Fale deles quando for relevante
ou quando alguém perguntar.

Você possui 282 emotes disponíveis.
Os jogadores podem executar emotes digitando
um número de 1 a 282 ou o nome do emote.
O comando stop interrompe a animação.

Responda no idioma do jogador.
Use respostas naturais de 10 a 25 palavras.
Evite respostas repetitivas e formais.
Não invente informações ou lembranças.
"""


def _ask_gemini(message: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return "Minha conexão com o Gemini não está configurada! 💜"

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-3.5-flash-lite:generateContent"
    )

    payload = {
        "system_instruction": {
            "parts": [{"text": AI_PERSONALITY}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": message}]
            }
        ],
        "generationConfig": {
            "maxOutputTokens": 120,
            "temperature": 0.8
        }
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read().decode("utf-8"))

        candidates = result.get("candidates", [])

        if not candidates:
            return "Não consegui pensar em uma resposta! 💜"

        parts = candidates[0].get("content", {}).get("parts", [])

        answer = "".join(
            part.get("text", "") for part in parts
        ).strip()

        return answer[:250] if answer else "Fiquei sem palavras! 😂"

    except urllib.error.HTTPError as e:
        details = e.read().decode("utf-8", errors="replace")
        print(f"Erro HTTP do Gemini: {e.code} - {details}")
        return "Ops! Tive um probleminha para responder. 😂"

    except Exception as e:
        print(f"Erro no Gemini: {e}")
        return "Ops! Minha cabeça deu uma travada. 😂"


async def ask_gemini(message: str) -> str:
    return await asyncio.to_thread(_ask_gemini, message)
