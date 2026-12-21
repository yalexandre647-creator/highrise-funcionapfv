import os
import json
import asyncio
import urllib.request
import urllib.error


BASE_URL = "https://dj.sparko-lab.com"
API_KEY = os.getenv("WAVECAST_API_KEY")
STATION_ID = os.getenv("WAVECAST_STATION_ID")


def _request(method, path, data=None):
    if not API_KEY or not STATION_ID:
        raise RuntimeError(
            "Wavecast não configurado."
        )

    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "XD-Radio-Bot/1.0"
    }

    body = None

    if data is not None:
        body = json.dumps(data).encode("utf-8")

    request = urllib.request.Request(
        BASE_URL + path,
        data=body,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(
            request, timeout=15
        ) as response:
            content = response.read()

            if not content:
                return {}

            return json.loads(content)

    except urllib.error.HTTPError as e:
        details = e.read().decode(
            "utf-8", errors="replace"
        )

        print(
            f"[WAVECAST] Endpoint: {path}",
            flush=True
        )

        print(
            f"[WAVECAST] HTTP {e.code}: {details[:1500]}",
            flush=True
        )

        raise


async def request(method, path, data=None):
    return await asyncio.to_thread(
        _request, method, path, data
    )


async def get_station():
    return await request(
        "GET",
        f"/api/stations/{STATION_ID}"
    )


async def get_tracks():
    return await request(
        "GET",
        f"/api/stations/{STATION_ID}/tracks"
    )


async def now_playing():
    return await request(
        "GET",
        f"/api/radio/now-playing/{STATION_ID}"
    )

async def add_youtube_track(
    video_id, title, author, duration
):
    return await request(
        "POST",
        f"/api/stations/{STATION_ID}/tracks",
        {
            "sourceType": "youtube",
            "youtubeId": video_id,
            "title": title,
            "author": author,
            "duration": duration
        }
    )
    
